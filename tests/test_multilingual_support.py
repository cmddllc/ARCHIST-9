import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACKAGE_LIST = ROOT / "os/config/package-lists/archist.list.chroot"
HOOK = ROOT / "os/config/hooks/normal/096-configure-multilingual.hook.chroot"
GUI = ROOT / "os/config/includes.chroot/usr/local/bin/archist-language-settings"
HELPER = ROOT / "os/config/includes.chroot/usr/local/sbin/archist-set-locale"
DESKTOP = ROOT / "os/config/includes.chroot/usr/share/applications/archist-language-settings.desktop"


class MultilingualSupportTests(unittest.TestCase):
    def test_language_packages_are_installed(self):
        packages = PACKAGE_LIST.read_text(encoding="utf-8")
        for package in ("locales", "keyboard-configuration", "ibus", "ibus-m17n",
                        "fonts-noto-core", "fonts-noto-extra", "fonts-noto-cjk",
                        "plasma-workspace-l10n"):
            self.assertIn(package, packages)

    def test_english_us_is_the_default_locale(self):
        hook = HOOK.read_text(encoding="utf-8")
        self.assertIn("en_US.UTF-8 UTF-8", hook)
        self.assertIn("update-locale LANG=en_US.UTF-8", hook)

    def test_language_settings_ui_and_safe_helper_exist(self):
        gui = GUI.read_text(encoding="utf-8")
        helper = HELPER.read_text(encoding="utf-8")
        self.assertIn("/usr/share/i18n/SUPPORTED", gui)
        self.assertIn("plasma-localerc", gui)
        self.assertIn("pkexec /usr/local/sbin/archist-set-locale", gui)
        self.assertIn("locale-gen", helper)
        self.assertIn("/usr/share/i18n/SUPPORTED", helper)
        self.assertTrue(DESKTOP.is_file())


if __name__ == "__main__":
    unittest.main()
