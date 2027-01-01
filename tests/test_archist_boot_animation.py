import pathlib
import unittest
import zipfile


ROOT = pathlib.Path(__file__).resolve().parents[1]
THEME_DIR = ROOT / "os/config/includes.chroot/usr/share/plymouth/themes/archist"
THEME_FILE = THEME_DIR / "archist.plymouth"
SCRIPT_FILE = THEME_DIR / "archist.script"
PLYMOUTH_CONF = ROOT / "os/config/includes.chroot/etc/plymouth/plymouthd.conf"
PACKAGE_LIST = ROOT / "os/config/package-lists/archist.list.chroot"
ANIMATION_ZIP = ROOT / "assets/frames.zip"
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
        self.assertIn("plymouth\n", PACKAGE_LIST.read_text(encoding="utf-8"))

    def test_native_plymouth_integration_is_used(self):
        self.assertFalse(CUSTOM_INITRAMFS_HOOK.exists(),
                         "Use Debian's packaged Plymouth initramfs hook, not a custom copy hook.")
        configure = (ROOT / "os/config/hooks/normal/092-configure-archist-experience.hook.chroot").read_text(encoding="utf-8")
        self.assertIn("plymouth-set-default-theme archist", configure)

    def test_uploaded_zip_contains_seventy_png_frames(self):
        self.assertTrue(ANIMATION_ZIP.is_file(), "Missing assets/frames.zip")
        with zipfile.ZipFile(ANIMATION_ZIP) as archive:
            pngs = [name for name in archive.namelist()
                    if name.lower().endswith(".png") and not name.endswith("/")]
            self.assertEqual(len(pngs), 70, f"Expected 70 PNG frames, found {len(pngs)}")
            for name in pngs:
                info = archive.getinfo(name)
                self.assertGreater(info.file_size, 0, name)

    def test_theme_script_loops_all_seventy_zero_padded_frames(self):
        script = SCRIPT_FILE.read_text(encoding="utf-8")
        self.assertIn("for (i = 0; i < 70; i++)", script)
        self.assertIn('filename = "frame_0" + number + ".png"', script)
        self.assertIn('filename = "frame_" + number + ".png"', script)
        self.assertIn("Plymouth.SetRefreshFunction(refresh_callback)", script)
        self.assertIn("Math.Int(progress / 2) % 70", script)
        self.assertIn("frames[frame_index]", script)
        self.assertNotIn("refresh_ticks < 70", script)

    def test_theme_keeps_password_and_question_callbacks(self):
        script = SCRIPT_FILE.read_text(encoding="utf-8")
        self.assertIn("Plymouth.SetDisplayPasswordFunction", script)
        self.assertIn("Plymouth.SetDisplayQuestionFunction", script)
        self.assertIn("Plymouth.SetDisplayNormalFunction", script)

    def test_iso_workflow_extracts_and_checks_all_seventy_frames(self):
        workflow = (ROOT / ".github/workflows/build-archist-os.yml").read_text(encoding="utf-8")
        self.assertIn("assets/frames.zip", workflow)
        self.assertIn("Extract 70-frame ARCHIST boot animation", workflow)
        self.assertIn("seq -w 1 70", workflow)
        self.assertNotIn("seq -w 1 20", workflow)
        self.assertIn("-extract /live/initrd.img /tmp/archist-initrd.img", workflow)
        self.assertIn("lsinitramfs /tmp/archist-initrd.img", workflow)


if __name__ == "__main__":
    unittest.main(verbosity=2)
