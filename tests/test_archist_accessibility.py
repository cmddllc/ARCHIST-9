import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-accessibility"
DESKTOP = ROOT / "os/config/includes.chroot/usr/share/applications/archist-accessibility.desktop"


def load_command_builders():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {"SETTINGS", "build_settings_command", "build_screen_reader_command"}
    body = [node for node in tree.body
            if (isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
            or (isinstance(node, ast.FunctionDef)
                and node.name in {"build_settings_command", "build_screen_reader_command"})]
    module = ast.Module(body=body, type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["build_settings_command"], namespace["build_screen_reader_command"]


class AccessibilityCenterTests(unittest.TestCase):
    def setUp(self):
        self.build_settings, self.build_reader = load_command_builders()

    def test_only_allowlisted_plasma_modules_can_be_opened(self):
        self.assertEqual(self.build_settings("kcm_access", "/usr/bin/systemsettings"),
                         ["/usr/bin/systemsettings", "kcm_access"])
        self.assertEqual(self.build_settings("kcm_keyboard", "/usr/bin/systemsettings"),
                         ["/usr/bin/systemsettings", "kcm_keyboard"])
        with self.assertRaises(ValueError):
            self.build_settings("arbitrary-command", "/usr/bin/systemsettings")

    def test_settings_executable_must_be_absolute(self):
        with self.assertRaises(ValueError):
            self.build_settings("kcm_access", "systemsettings")

    def test_screen_reader_command_is_shell_free_and_requires_absolute_path(self):
        self.assertEqual(self.build_reader("/usr/bin/orca"), ["/usr/bin/orca"])
        with self.assertRaises(ValueError):
            self.build_reader("orca")

    def test_launcher_has_keyboard_shortcuts_and_focusable_controls(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("<Alt-Key-{index}>", source)
        self.assertIn("<Alt-Key-5>", source)
        self.assertIn("takefocus=True", source)
        self.assertIn("Tab moves between controls", source)
        self.assertIn("Start Screen Reader (Orca)", source)
        self.assertIn("subprocess.Popen(", source)
        self.assertNotIn("shell=True", source)

    def test_desktop_entry_registers_accessibility_center(self):
        entry = DESKTOP.read_text(encoding="utf-8")
        self.assertIn("Name=ARCHIST Accessibility", entry)
        self.assertIn("Exec=archist-accessibility", entry)
        self.assertIn("Categories=Settings;Accessibility;", entry)


if __name__ == "__main__":
    unittest.main(verbosity=2)
