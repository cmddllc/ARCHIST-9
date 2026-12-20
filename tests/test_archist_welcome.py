import importlib.util
import pathlib
import unittest
from importlib.machinery import SourceFileLoader
from unittest import mock


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / (
    "os/config/includes.chroot/usr/local/bin/archist-welcome"
)
LOADER = SourceFileLoader("archist_welcome", str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
WELCOME = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(WELCOME)


class ArchistWelcomeTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
