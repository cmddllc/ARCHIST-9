"""Headless safety regression tests for the ARCHIST installer preflight."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-installer"


def load_helpers():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {
        "is_supported_architecture",
        "has_graphical_session",
        "authorized_installer_command",
        "preflight_blockers",
        "format_preflight_status",
        "parse_disk_inventory",
    }
    helpers = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    namespace = {}
    module = ast.Module(body=helpers, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


class InstallerPreflightTests(unittest.TestCase):
    def setUp(self):
        self.helpers = load_helpers()

    def test_accepts_supported_amd64_architecture_aliases(self):
        check = self.helpers["is_supported_architecture"]
        self.assertTrue(check("x86_64"))
        self.assertTrue(check(" AMD64 "))
        self.assertFalse(check("aarch64"))
        self.assertFalse(check("i686"))

    def test_requires_graphical_session(self):
        check = self.helpers["has_graphical_session"]
        self.assertTrue(check({"DISPLAY": ":0"}))
        self.assertTrue(check({"WAYLAND_DISPLAY": "wayland-0"}))
        self.assertFalse(check({}))

    def test_authorization_command_is_argument_safe(self):
        build = self.helpers["authorized_installer_command"]
        self.assertEqual(build("/usr/bin/calamares", 0, None),
                         ["/usr/bin/calamares"])
        self.assertEqual(build("/usr/bin/calamares", 1000, "/usr/bin/pkexec"),
                         ["/usr/bin/pkexec", "/usr/bin/calamares"])
        self.assertIsNone(build("/usr/bin/calamares", 1000, None))
        self.assertIsNone(build(None, 0, "/usr/bin/pkexec"))

    def test_preflight_blockers_include_only_failed_checks(self):
        blockers = self.helpers["preflight_blockers"]
        self.assertEqual(blockers([("Calamares available", True),
                                   ("Disk detected", False)]),
                         ["Disk detected"])
        self.assertEqual(blockers([("All good", True)]), [])

    def test_disk_inventory_excludes_partitions_and_formats_models(self):
        parse = self.helpers["parse_disk_inventory"]
        output = """{
            "blockdevices": [
                {"name": "sda", "size": "500G", "model": "Samsung SSD 870", "type": "disk"},
                {"name": "sda1", "size": "512M", "model": null, "type": "part"},
                {"name": "nvme0n1", "size": "1T", "model": "NVMe Drive", "type": "DISK"},
                {"name": "sdb", "size": "32G", "model": null, "type": "disk"},
                {"name": "", "size": "8G", "model": "Invalid", "type": "disk"}
            ]
        }"""
        self.assertEqual(parse(output), [
            "/dev/sda — 500G — Samsung SSD 870",
            "/dev/nvme0n1 — 1T — NVMe Drive",
            "/dev/sdb — 32G — Unknown model",
        ])

    def test_disk_inventory_rejects_invalid_json(self):
        parse = self.helpers["parse_disk_inventory"]
        self.assertEqual(parse("not-json"), [])
        self.assertEqual(parse('{"blockdevices": null}'), [])

    def test_status_summary_warns_when_no_disk_inventory(self):
        render = self.helpers["format_preflight_status"]
        summary = render([("Disk detected", False)], [])
        self.assertIn("⚠  Disk detected", summary)
        self.assertIn("No disk inventory available", summary)


if __name__ == "__main__":
    unittest.main()
