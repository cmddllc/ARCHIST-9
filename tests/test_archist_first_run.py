import os
import pathlib
import subprocess
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / (
    "os/config/includes.chroot/usr/local/bin/archist-first-run"
)


class ArchistFirstRunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        self.home = self.root / "home"
        self.bin = self.root / "bin"
        self.home.mkdir()
        self.bin.mkdir()
        self.calls = self.root / "welcome-calls"
        self.welcome = self.bin / "archist-welcome"
        self.welcome.write_text(
            "#!/bin/sh\nprintf 'shown\\n' >> \"$WELCOME_CALLS\"\n",
            encoding="utf-8",
        )
        self.welcome.chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def run_first_run(self, graphical=True, include_welcome=True):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        env["WELCOME_CALLS"] = str(self.calls)
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)
        if graphical:
            env["WAYLAND_DISPLAY"] = "wayland-test"
        if not include_welcome:
            self.welcome.unlink()
        return subprocess.run(
            ["/bin/sh", str(SCRIPT)],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_headless_session_does_not_consume_first_run_marker(self):
        result = self.run_first_run(graphical=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / ".config/archist/welcome-shown").exists())
        self.assertFalse(self.calls.exists())

    def test_missing_welcome_application_does_not_create_marker(self):
        result = self.run_first_run(include_welcome=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / ".config/archist/welcome-shown").exists())

    def test_failed_welcome_does_not_create_marker(self):
        self.welcome.write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
        self.welcome.chmod(0o755)
        result = self.run_first_run()
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertFalse((self.home / ".config/archist/welcome-shown").exists())

    def test_existing_marker_skips_welcome(self):
        marker = self.home / ".config/archist/welcome-shown"
        marker.parent.mkdir(parents=True)
        marker.touch()
        result = self.run_first_run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(marker.read_text(encoding="utf-8"), "")
        self.assertFalse(self.calls.exists())

    def test_welcome_runs_once_and_then_creates_marker(self):
        first = self.run_first_run()
        second = self.run_first_run()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertTrue((self.home / ".config/archist/welcome-shown").is_file())
        self.assertEqual(self.calls.read_text(encoding="utf-8").splitlines(), ["shown"])


if __name__ == "__main__":
    unittest.main()
