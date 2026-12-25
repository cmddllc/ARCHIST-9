"""Headless tests for ARCHIST Gaming Center discovery helpers."""
import ast
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-gaming-center"


def load_helpers():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {"detect_steam", "gpu_summary"}
    helpers = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    namespace = {"subprocess": subprocess, "STEAM_ID": "com.valvesoftware.Steam"}
    exec(compile(ast.fix_missing_locations(ast.Module(body=helpers, type_ignores=[])),
                 str(SOURCE), "exec"), namespace)
    return namespace


class GamingCenterTests(unittest.TestCase):
    def setUp(self):
        self.helpers = load_helpers()

    def test_detects_native_steam(self):
        found = self.helpers["detect_steam"](lambda name: "/usr/bin/steam" if name == "steam" else None,
                                              lambda *a, **k: None)
        self.assertEqual(found, ["Native Steam command is available."])

    def test_detects_user_flatpak_steam(self):
        def runner(*args, **kwargs):
            return subprocess.CompletedProcess(args[0], 0, "org.mozilla.firefox\ncom.valvesoftware.Steam\n", "")
        found = self.helpers["detect_steam"](lambda name: "/usr/bin/flatpak" if name == "flatpak" else None,
                                              runner)
        self.assertEqual(found, ["Steam Flatpak is installed for this user."])

    def test_reports_steam_missing(self):
        found = self.helpers["detect_steam"](lambda _name: None, lambda *a, **k: None)
        self.assertEqual(found, [])

    def test_gpu_inventory_includes_kernel_driver(self):
        def runner(*args, **kwargs):
            output = ("00:02.0 VGA compatible controller: Intel Corporation UHD Graphics\n"
                      "\tKernel driver in use: i915\n"
                      "03:00.0 3D controller: NVIDIA Corporation Device 1234\n"
                      "\tKernel driver in use: nouveau\n")
            return subprocess.CompletedProcess(args[0], 0, output, "")
        report = self.helpers["gpu_summary"](runner)
        self.assertIn("Intel Corporation UHD Graphics", report)
        self.assertIn("Kernel driver in use: i915", report)
        self.assertIn("NVIDIA Corporation", report)

    def test_gpu_inventory_handles_command_failure(self):
        def runner(*args, **kwargs):
            return subprocess.CompletedProcess(args[0], 1, "", "failed")
        self.assertIn("returned an error", self.helpers["gpu_summary"](runner))

    def test_setup_requires_confirmation_and_documents_proton(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("messagebox.askyesno", source)
        self.assertIn("Enable Steam Play for supported titles", source)
        self.assertIn("Not every Windows game works", source)

    def test_install_uses_policykit_and_existing_setup_helper(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('["pkexec", helper]', source)
        self.assertIn("/usr/local/bin/archist-setup-steam", source)


if __name__ == "__main__":
    unittest.main()
