"""Headless regression tests for ARCHIST desktop file-management logic."""
import ast
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-files"
STORE_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-app-store"


def load_safe_destination():
    tree = ast.parse(FILES_SOURCE.read_text(encoding="utf-8"))
    browser = next(node for node in tree.body
                   if isinstance(node, ast.ClassDef) and node.name == "BrowserTab")
    method = next(node for node in browser.body
                  if isinstance(node, ast.FunctionDef) and node.name == "safe_destination")
    module = ast.Module(body=[method], type_ignores=[])
    namespace = {"Path": Path}
    exec(compile(ast.fix_missing_locations(module), str(FILES_SOURCE), "exec"), namespace)
    return namespace["safe_destination"]


class FileDestinationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.destination = self.root / "destination"
        self.destination.mkdir()
        self.safe_destination = load_safe_destination()

    def tearDown(self):
        self.temp.cleanup()

    def test_file_destination_is_valid(self):
        item = self.source / "notes.txt"
        item.write_text("ARCHIST", encoding="utf-8")
        self.assertEqual(self.safe_destination(item, self.destination),
                         self.destination / "notes.txt")

    def test_same_folder_is_rejected(self):
        with self.assertRaises(ValueError):
            self.safe_destination(self.source, self.source)

    def test_folder_into_descendant_is_rejected(self):
        child = self.source / "nested"
        child.mkdir()
        with self.assertRaises(ValueError):
            self.safe_destination(self.source, child)

    def test_folder_into_sibling_is_allowed(self):
        self.assertEqual(self.safe_destination(self.source, self.destination),
                         self.destination / "source")

    def test_missing_source_is_rejected(self):
        with self.assertRaises(FileNotFoundError):
            self.safe_destination(self.root / "missing", self.destination)

    def test_destination_must_be_directory(self):
        target = self.root / "not-a-folder"
        target.write_text("x", encoding="utf-8")
        with self.assertRaises(NotADirectoryError):
            self.safe_destination(self.source, target)


class StoreCatalogueTests(unittest.TestCase):
    def test_catalogue_has_unique_names_and_flatpak_ids(self):
        tree = ast.parse(STORE_SOURCE.read_text(encoding="utf-8"))
        assignment = next(node for node in tree.body
                          if isinstance(node, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == "CATALOG"
                                  for t in node.targets))
        catalogue = ast.literal_eval(assignment.value)
        names = [row[0] for row in catalogue]
        flatpak_ids = [row[3] for row in catalogue]
        self.assertGreaterEqual(len(catalogue), 10)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(flatpak_ids), len(set(flatpak_ids)))
        for name, category, apt_package, app_id in catalogue:
            self.assertTrue(name.strip())
            self.assertTrue(category.strip())
            self.assertTrue(apt_package.strip())
            self.assertRegex(app_id, r"^[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+$")


if __name__ == "__main__":
    unittest.main(verbosity=2)
