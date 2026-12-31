"""Regression checks for the one-shot ARCHIST Plymouth boot animation."""
from pathlib import Path
import unittest

SCRIPT = (Path(__file__).resolve().parents[1] /
          "os/config/includes.chroot/usr/share/plymouth/themes/archist/archist.script")


class PlymouthOneShotTests(unittest.TestCase):
    def test_loads_exactly_twenty_frames(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("for (i = 0; i < 20; i++)", source)
        self.assertIn('filename = "frame_0" + number + ".png";', source)
        self.assertIn('filename = "frame_" + number + ".png";', source)

    def test_animation_clamps_at_last_frame_and_never_wraps(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("Plymouth.SetBootProgressFunction(progress_callback)", source)
        self.assertIn("frame_index = Math.Int(progress * 19);", source)
        self.assertIn("if (frame_index > 19)", source)
        self.assertIn("frame_index = 19;", source)
        self.assertNotIn("Plymouth.SetRefreshFunction", source)
        self.assertNotIn("% 20", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
