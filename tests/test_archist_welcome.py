import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / (
    "os/config/includes.chroot/usr/local/bin/archist-welcome"
)
# The CI runner is intentionally headless and may not have python3-tk installed.
tk_stub = types.ModuleType("tkinter")
messagebox_stub = types.ModuleType("tkinter.messagebox")
tk_stub.messagebox = messagebox_stub
LOADER = SourceFileLoader("archist_welcome", str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
WELCOME = importlib.util.module_from_spec(SPEC)
with mock.patch.dict(sys.modules, {"tkinter": tk_stub, "tkinter.messagebox": messagebox_stub}):
    LOADER.exec_module(WELCOME)


class ArchistWelcomeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.progress_file = pathlib.Path(self.temp.name) / ".config/archist/setup-progress.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_application_is_available_when_command_is_on_path(self):
        with mock.patch.object(WELCOME.shutil, "which", return_value="/usr/bin/archist-files"):
            self.assertTrue(WELCOME.application_available("archist-files"))

    def test_application_is_unavailable_when_command_is_missing(self):
        with mock.patch.object(WELCOME.shutil, "which", return_value=None):
            self.assertFalse(WELCOME.application_available("archist-files"))

    def test_empty_or_missing_command_is_not_reported_as_available(self):
        with mock.patch.object(WELCOME.shutil, "which", return_value=None) as which:
            self.assertFalse(WELCOME.application_available("archist-not-installed"))
            which.assert_called_once_with("archist-not-installed")

    def test_missing_progress_starts_with_all_steps_pending(self):
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), set())

    def test_progress_is_saved_and_reloaded(self):
        result = WELCOME.update_setup_progress(self.progress_file, "personalize")
        self.assertEqual(result, {"personalize"})
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), {"personalize"})
        payload = json.loads(self.progress_file.read_text(encoding="utf-8"))
        self.assertEqual(payload, {"version": 1, "completed": ["personalize"]})

    def test_progress_can_be_reopened_and_marked_incomplete(self):
        WELCOME.update_setup_progress(self.progress_file, "apps")
        result = WELCOME.update_setup_progress(self.progress_file, "apps", completed=False)
        self.assertEqual(result, set())
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), set())

    def test_unknown_steps_are_rejected(self):
        with self.assertRaises(ValueError):
            WELCOME.update_setup_progress(self.progress_file, "../outside")
        with self.assertRaises(ValueError):
            WELCOME.save_setup_progress(self.progress_file, {"not-a-step"})

    def test_malformed_or_future_version_progress_is_ignored(self):
        self.progress_file.parent.mkdir(parents=True)
        self.progress_file.write_text("{broken", encoding="utf-8")
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), set())
        self.progress_file.write_text(json.dumps({"version": 99, "completed": ["apps"]}),
                                      encoding="utf-8")
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), set())

    def test_unknown_entries_are_filtered_from_progress(self):
        self.progress_file.parent.mkdir(parents=True)
        self.progress_file.write_text(
            json.dumps({"version": 1, "completed": ["apps", "unknown", 42]}),
            encoding="utf-8")
        self.assertEqual(WELCOME.load_setup_progress(self.progress_file), {"apps"})

    def test_progress_file_is_private(self):
        WELCOME.update_setup_progress(self.progress_file, "files")
        self.assertEqual(os.stat(self.progress_file).st_mode & 0o777, 0o600)

    def test_symbolic_link_progress_file_is_rejected(self):
        self.progress_file.parent.mkdir(parents=True)
        target = pathlib.Path(self.temp.name) / "outside"
        target.write_text("keep", encoding="utf-8")
        self.progress_file.symlink_to(target)
        with self.assertRaises(ValueError):
            WELCOME.save_setup_progress(self.progress_file, {"files"})
        self.assertEqual(target.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main(verbosity=2)
