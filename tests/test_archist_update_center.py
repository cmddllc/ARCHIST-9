"""Regression tests for ARCHIST Update Center recovery points."""
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

SOURCE = Path(__file__).resolve().parents[1] / "os/config/includes.chroot/usr/local/bin/archist-update-center"


def load_helpers():
    import ast
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    wanted = {"build_update_commands", "snapshot_installed_packages", "load_recovery_manifest", "build_rollback_command", "build_rollback_apply_command"}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    namespace = {
        "datetime": datetime, "json": json, "os": os, "re": __import__("re"),
        "shutil": shutil, "subprocess": subprocess, "sys": __import__("sys"),
        "tempfile": tempfile, "Path": Path, "SNAPSHOT_DIR": Path("/tmp/archist-test"),
        "MAX_SNAPSHOTS": 20, "MAX_PACKAGES": 50000, "MAX_MANIFEST_BYTES": 8 * 1024 * 1024,
        "PACKAGE_RE": __import__("re").compile(r"^[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?$"),
        "APT_VERSION_RE": __import__("re").compile(r"^[A-Za-z0-9.+:~_-]+$"),
    }
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(SOURCE), "exec"), namespace)
    return namespace


class UpdateRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.helpers = load_helpers()

    def tearDown(self):
        self.temp.cleanup()

    def test_update_installs_snapshot_before_non_removing_upgrade(self):
        commands = self.helpers["build_update_commands"]("/usr/bin/pkexec", True, "/usr/bin/archist-update-center")
        self.assertEqual(commands[1], ["/usr/bin/pkexec", "/usr/bin/archist-update-center", "--snapshot"])
        self.assertEqual(commands[2][-3:], ["upgrade", "-y", "--no-remove"])

    def test_snapshot_is_atomic_private_and_contains_installed_versions(self):
        runner = Mock(return_value=type("Result", (), {
            "returncode": 0, "stdout": "bash\t5.2.37\nlibc6:amd64\t2.41\n", "stderr": ""
        })())
        fixed = datetime.datetime(2026, 12, 25, tzinfo=datetime.timezone.utc)
        path = self.helpers["snapshot_installed_packages"](self.root / "history", runner, fixed)
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["packages"]["bash"], "5.2.37")
        self.assertEqual(data["packages"]["libc6:amd64"], "2.41")
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)
        self.assertFalse(list(path.parent.glob("*.tmp")))

    def test_snapshot_rejects_malformed_dpkg_output(self):
        runner = Mock(return_value=type("Result", (), {
            "returncode": 0, "stdout": "../escape\t1.0\n", "stderr": ""
        })())
        with self.assertRaisesRegex(ValueError, "Invalid package/version"):
            self.helpers["snapshot_installed_packages"](self.root / "history", runner)

    def test_rollback_preview_is_simulated_and_prevents_removals(self):
        manifest = self.root / "point.json"
        manifest.write_text(json.dumps({"format": 1, "system": "ARCHIST OS", "packages": {"bash": "5.2.37", "libc6:amd64": "2.41"}}))
        command = self.helpers["build_rollback_command"](manifest, "/usr/bin/apt-get")
        self.assertEqual(command[:5], ["/usr/bin/apt-get", "--simulate", "--no-remove", "--allow-downgrades", "install"])
        self.assertIn("bash=5.2.37", command)
        self.assertIn("libc6:amd64=2.41", command)

    def test_rollback_preview_rejects_invalid_package_name(self):
        manifest = self.root / "bad.json"
        manifest.write_text(json.dumps({"format": 1, "system": "ARCHIST OS", "packages": {"../../bad": "1.0"}}))
        with self.assertRaisesRegex(ValueError, "invalid package/version"):
            self.helpers["build_rollback_command"](manifest)


    def test_rollback_simulation_includes_downgrades_but_never_removes(self):
        manifest = self.root / "downgrade.json"
        manifest.write_text(json.dumps({"format": 1, "system": "ARCHIST OS",
            "packages": {"bash": "5.1.0"}}))
        command = self.helpers["build_rollback_command"](manifest)
        self.assertIn("--allow-downgrades", command)
        self.assertIn("--no-remove", command)
        self.assertIn("bash=5.1.0", command)

    def test_apply_rollback_requires_pkexec_and_disallows_removals(self):
        manifest = self.root / "apply.json"
        manifest.write_text(json.dumps({"format": 1, "system": "ARCHIST OS",
            "packages": {"bash": "5.1.0"}}))
        command = self.helpers["build_rollback_apply_command"](manifest,
            "/usr/bin/pkexec", "/usr/bin/apt-get")
        self.assertEqual(command[:6], ["/usr/bin/pkexec", "/usr/bin/apt-get",
            "--yes", "--no-remove", "--allow-downgrades", "install"])
        self.assertIn("bash=5.1.0", command)
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.helpers["build_rollback_apply_command"](manifest, "")

    def test_rollback_rejects_non_archist_manifest(self):
        manifest = self.root / "foreign.json"
        manifest.write_text(json.dumps({"format": 1, "system": "Other OS",
            "packages": {"bash": "5.2.37"}}))
        with self.assertRaisesRegex(ValueError, "not a supported ARCHIST"):
            self.helpers["build_rollback_command"](manifest)

    def test_rollback_rejects_symlink_manifest(self):
        target = self.root / "target.json"
        target.write_text(json.dumps({"format": 1, "system": "ARCHIST OS",
            "packages": {"bash": "5.2.37"}}))
        link = self.root / "linked.json"
        link.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "symbolic links"):
            self.helpers["build_rollback_command"](link)


if __name__ == "__main__":
    unittest.main(verbosity=2)
