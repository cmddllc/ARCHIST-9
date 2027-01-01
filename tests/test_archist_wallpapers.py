"""Regression tests for the bundled ARCHIST 4K wallpaper collection."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "os/config/includes.chroot/usr/local/bin/archist-generate-wallpapers"
DESKTOP = ROOT / "os/config/includes.chroot/etc/skel/.config/autostart/archist-wallpaper.desktop"

class ArchistWallpaperTests(unittest.TestCase):
    def test_generates_twelve_unique_4k_wallpapers(self):
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([str(GENERATOR), "--output-dir", temp], check=True)
            files = sorted(Path(temp).glob("archist-*.svg"))
            self.assertEqual(len(files), 12)
            contents = [p.read_text(encoding="utf-8") for p in files]
            self.assertEqual(len(set(contents)), 12)
            for content in contents:
                self.assertIn('width="3840" height="2160"', content)
                self.assertIn("<svg", content)

    def test_default_wallpaper_uses_collection(self):
        self.assertIn("collection/archist-01.svg", DESKTOP.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
