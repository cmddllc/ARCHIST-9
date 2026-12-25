"""Regression tests for local Debian package validation in ARCHIST Store."""
import ast
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "os/config/includes.chroot/usr/local/bin/archist-app-store"


def load_inspector():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name == "inspect_deb_package"]
    namespace = {"Path": Path, "re": re, "subprocess": subprocess}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(SOURCE), "exec"), namespace)
    return namespace["inspect_deb_package"]


class LocalDebTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.package = self.root / "demo.deb"
        self.package.write_bytes(b"fake package")
        self.inspect = load_inspector()

    def tearDown(self):
        self.temp.cleanup()

    def runner(self, stdout="demo-app\t1.2.3\tamd64", returncode=0, stderr=""):
        def run(command, **kwargs):
            self.assertEqual(command[:2], ["dpkg-deb", "--show"])
            self.assertEqual(command[-1], str(self.package.resolve()))
            self.assertNotIn("shell", kwargs)
            return type("Result", (), {"stdout": stdout, "stderr": stderr,
                                        "returncode": returncode})()
        return run

    def test_reads_valid_amd64_package_metadata_without_shell(self):
        result = self.inspect(self.package, self.runner())
        self.assertEqual(result, {"path": str(self.package.resolve()), "package": "demo-app",
                                  "version": "1.2.3", "architecture": "amd64"})

    def test_accepts_architecture_independent_package(self):
        result = self.inspect(self.package, self.runner("demo-app\t1.2.3\tall"))
        self.assertEqual(result["architecture"], "all")

    def test_rejects_non_deb_file_before_running_inspector(self):
        wrong = self.root / "setup.exe"
        wrong.write_text("not a package")
        with self.assertRaises(ValueError):
            self.inspect(wrong, lambda *_a, **_k: self.fail("must not inspect"))

    def test_rejects_symlink_package(self):
        link = self.root / "linked.deb"
        link.symlink_to(self.package)
        with self.assertRaises(ValueError):
            self.inspect(link, lambda *_a, **_k: self.fail("must not inspect"))

    def test_rejects_invalid_package_metadata(self):
        for output in ("Bad Name\t1.0\tamd64", "demo-app\t\tamd64",
                       "demo-app\t1.0\tarm64", "demo-app\t1.0\tamd64\textra"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                self.inspect(self.package, self.runner(output))

    def test_reports_dpkg_deb_failure(self):
        with self.assertRaisesRegex(ValueError, "corrupt archive"):
            self.inspect(self.package, self.runner("", 1, "corrupt archive"))

    def test_store_uses_confirmation_and_apt_without_a_shell(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("Install Local .deb", source)
        self.assertIn("messagebox.askyesno", source)
        self.assertIn('["pkexec", "apt", "install", "-y", metadata["path"]]', source)
        self.assertIn("threading.Thread(target=worker, daemon=True).start()", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
