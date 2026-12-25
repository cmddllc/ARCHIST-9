"""Headless safety regression tests for the ARCHIST installer preflight."""
import ast
import subprocess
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
        "find_pkexec",
        "has_installer_authorization",
        "preflight_blockers",
        "format_preflight_status",
        "parse_disk_inventory",
        "query_disk_inventory",
        "writable_disk_inventory",
    }
    helpers = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    namespace = {"subprocess": subprocess}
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

    def test_authorization_readiness_allows_root_or_policykit(self):
        ready = self.helpers["has_installer_authorization"]
        self.assertTrue(ready(0, None))
        self.assertTrue(ready(1000, "/usr/bin/pkexec"))
        self.assertFalse(ready(1000, None))

    def test_pkexec_lookup_uses_path_resolver(self):
        lookup = self.helpers["find_pkexec"]
        self.assertEqual(lookup(lambda name: "/usr/bin/pkexec" if name == "pkexec" else None),
                         "/usr/bin/pkexec")
        self.assertIsNone(lookup(lambda name: None))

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
                {"name": "sda", "size": "500G", "model": "Samsung SSD 870", "type": "disk", "rm": false, "ro": false, "mountpoints": [null]},
                {"name": "sda1", "size": "512M", "model": null, "type": "part"},
                {"name": "nvme0n1", "size": "1T", "model": "NVMe Drive", "type": "DISK", "rm": 0, "ro": 1},
                {"name": "sdb", "size": "32G", "model": null, "type": "disk", "rm": 1, "ro": 0, "mountpoints": [null], "children": [{"name": "sdb1", "type": "part", "mountpoints": ["/run/live/medium"]}]},
                {"name": "", "size": "8G", "model": "Invalid", "type": "disk"}
            ]
        }"""
        self.assertEqual(parse(output), [
            "/dev/sda — 500G — Samsung SSD 870",
            "/dev/nvme0n1 — 1T — NVMe Drive — READ-ONLY",
            "/dev/sdb — 32G — Unknown model — LIVE MEDIA, REMOVABLE",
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

    def test_status_warns_about_removable_and_read_only_disks(self):
        render = self.helpers["format_preflight_status"]
        summary = render(
            [("Disk detected", True)],
            ["/dev/sda — 32G — USB — REMOVABLE",
             "/dev/nvme0n1 — 1T — SSD — READ-ONLY"])
        self.assertIn("Removable storage detected", summary)
        self.assertIn("Read-only storage cannot be used", summary)

    def test_status_warns_when_live_media_is_detected(self):
        render = self.helpers["format_preflight_status"]
        summary = render(
            [("Writable storage detected", True)],
            ["/dev/sdb — 32G — USB — LIVE MEDIA, REMOVABLE"])
        self.assertIn("Live USB/DVD media is excluded", summary)

    def test_writable_disk_inventory_excludes_read_only_targets(self):
        writable = self.helpers["writable_disk_inventory"]
        self.assertEqual(writable([
            "/dev/sda — 500G — SSD",
            "/dev/sdb — 32G — USB — REMOVABLE",
            "/dev/sdc — 16G — Live USB — LIVE MEDIA, REMOVABLE",
            "/dev/nvme0n1 — 1T — SSD — READ-ONLY",
        ]), [
            "/dev/sda — 500G — SSD",
            "/dev/sdb — 32G — USB — REMOVABLE",
        ])
        self.assertEqual(writable(["/dev/nvme0n1 — 1T — SSD — READ-ONLY"]), [])
        self.assertEqual(writable([]), [])

    def test_disk_query_uses_bounded_json_lsblk_command(self):
        query = self.helpers["query_disk_inventory"]
        calls = []

        def fake_run(command, **kwargs):
            calls.append((command, kwargs))
            return type("Result", (), {
                "returncode": 0,
                "stdout": '{"blockdevices":[{"name":"sda","size":"500G","model":"SSD","type":"disk","rm":0,"ro":0}]}',
            })()

        self.assertEqual(query(fake_run), ["/dev/sda — 500G — SSD"])
        self.assertEqual(calls, [(
            ["lsblk", "--json", "--output", "NAME,SIZE,MODEL,TYPE,RM,RO,MOUNTPOINTS"],
            {"text": True, "capture_output": True, "timeout": 10},
        )])

    def test_disk_query_fails_closed_on_nonzero_exit(self):
        query = self.helpers["query_disk_inventory"]
        result = type("Result", (), {"returncode": 1, "stdout": '{"blockdevices":[]}'} )()
        self.assertEqual(query(lambda *args, **kwargs: result), [])

    def test_disk_query_fails_closed_on_timeout_and_os_error(self):
        query = self.helpers["query_disk_inventory"]

        def timeout(*args, **kwargs):
            raise subprocess.TimeoutExpired("lsblk", 10)

        def unavailable(*args, **kwargs):
            raise OSError("lsblk unavailable")

        self.assertEqual(query(timeout), [])
        self.assertEqual(query(unavailable), [])


if __name__ == "__main__":
    unittest.main()
