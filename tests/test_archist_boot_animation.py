import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
THEME_DIR = ROOT / "os/config/includes.chroot/usr/share/plymouth/themes/archist"
THEME_FILE = THEME_DIR / "archist.plymouth"
SCRIPT_FILE = THEME_DIR / "archist.script"
PLYMOUTH_CONF = ROOT / "os/config/includes.chroot/etc/plymouth/plymouthd.conf"
PACKAGE_LIST = ROOT / "os/config/package-lists/archist.list.chroot"
ASSET_DIR = ROOT / "assets/boot-animation"
CUSTOM_INITRAMFS_HOOK = ROOT / "os/config/includes.chroot/etc/initramfs-tools/hooks/archist-plymouth-assets"


class ArchistBootAnimationTests(unittest.TestCase):
    def test_plymouth_uses_archist_script_theme(self):
        theme = THEME_FILE.read_text(encoding="utf-8")
        self.assertIn("ModuleName=script", theme)
        self.assertIn("[script]", theme)
        self.assertIn("ScriptFile=/usr/share/plymouth/themes/archist/archist.script", theme)

    def test_system_default_theme_is_archist(self):
        config = PLYMOUTH_CONF.read_text(encoding="utf-8")
        self.assertIn("Theme=archist", config)
        self.assertIn("plymouth\\n", PACKAGE_LIST.read_text(encoding="utf-8"))

    def test_native_plymouth_integration_is_used(self):
        self.assertFalse(CUSTOM_INITRAMFS_HOOK.exists(),
                         "Use Debian's packaged Plymouth initramfs hook, not a custom copy hook.")
        configure = (ROOT / "os/config/hooks/normal/092-configure-archist-experience.hook.chroot").read_text(encoding="utf-8")
        self.assertIn("plymouth-set-default-theme archist", configure)

    def test_all_twenty_uploaded_frames_are_present_and_nonempty(self):
        for number in range(1, 21):
            frame = ASSET_DIR / f"frame_{number:02d}.png"
            self.assertTrue(frame.is_file(), f"Missing boot animation frame: {frame.name}")
            self.assertGreater(frame.stat().st_size, 0, frame.name)
            installed = THEME_DIR / frame.name
            self.assertTrue(installed.is_file(), f"Missing installed theme frame: {installed.name}")
            self.assertGreater(installed.stat().st_size, 0, installed.name)

    def test_theme_script_constructs_the_full_zero_padded_frame_sequence(self):
        script = SCRIPT_FILE.read_text(encoding="utf-8")
        self.assertIn("for (i = 0; i < 20; i++)", script)
        self.assertIn('filename = "frame_0" + number + ".png"', script)
        self.assertIn('filename = "frame_" + number + ".png"', script)
        self.assertIn("Plymouth.SetRefreshFunction(refresh_callback)", script)
        self.assertIn("if (refresh_ticks < 57)", script)
        self.assertIn("Math.Int(refresh_ticks / 3)", script)
        self.assertIn("if (frame_index > 19)", script)
        self.assertIn("frame_index = 19;", script)
        self.assertNotIn("% 20", script)

    def test_theme_keeps_password_and_question_callbacks(self):
        script = SCRIPT_FILE.read_text(encoding="utf-8")
        self.assertIn("Plymouth.SetDisplayPasswordFunction", script)
        self.assertIn("Plymouth.SetDisplayQuestionFunction", script)
        self.assertIn("Plymouth.SetDisplayNormalFunction", script)

    def test_iso_workflow_checks_plymouth_theme_inside_initramfs(self):
        workflow = (ROOT / ".github/workflows/build-archist-os.yml").read_text(encoding="utf-8")
        self.assertIn("-extract /live/initrd.img /tmp/archist-initrd.img", workflow)
        self.assertIn("lsinitramfs /tmp/archist-initrd.img", workflow)
        self.assertIn("etc/plymouth/plymouthd.conf", workflow)
        self.assertIn("plymouth/script\\.so", workflow)
        self.assertIn('frame_${frame}.png', workflow)


if __name__ == "__main__":
    unittest.main(verbosity=2)
