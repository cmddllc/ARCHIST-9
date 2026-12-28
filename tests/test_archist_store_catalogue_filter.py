"""Regression tests for ARCHIST Store catalogue filtering."""
import ast
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "os/config/includes.chroot/usr/local/bin/archist-app-store"


def load_filter():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name == "filter_catalog"]
    namespace = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(SOURCE), "exec"), namespace)
    return namespace["filter_catalog"]


class StoreCatalogueFilterTests(unittest.TestCase):
    def setUp(self):
        self.filter = load_filter()
        self.catalog = [
            ("Firefox ESR", "Internet", "firefox-esr", "org.mozilla.firefox"),
            ("VLC Media Player", "Multimedia", "vlc", "org.videolan.VLC"),
            ("GIMP Image Editor", "Graphics", "gimp", "org.gimp.GIMP"),
        ]

    def test_search_is_case_insensitive_and_matches_package_ids(self):
        self.assertEqual([x[0] for x in self.filter(self.catalog, "FIREFOX")],
                         ["Firefox ESR"])
        self.assertEqual([x[0] for x in self.filter(self.catalog, "org.gimp")],
                         ["GIMP Image Editor"])

    def test_category_and_search_filters_combine(self):
        self.assertEqual([x[0] for x in self.filter(self.catalog, "media", "Multimedia")],
                         ["VLC Media Player"])
        self.assertEqual(self.filter(self.catalog, "firefox", "Graphics"), [])

    def test_installed_only_matches_either_package_source(self):
        self.assertEqual(
            [x[0] for x in self.filter(self.catalog, installed_only=True,
                                       installed_apt={"vlc"},
                                       installed_flatpak={"org.gimp.GIMP"})],
            ["VLC Media Player", "GIMP Image Editor"],
        )

    def test_installed_filter_can_be_combined_with_search(self):
        self.assertEqual(
            [x[0] for x in self.filter(self.catalog, "gimp", installed_only=True,
                                       installed_flatpak={"org.gimp.GIMP"})],
            ["GIMP Image Editor"],
        )
        self.assertEqual(
            self.filter(self.catalog, "firefox", installed_only=True), [],
        )

    def test_filter_does_not_mutate_catalogue(self):
        original = list(self.catalog)
        self.filter(self.catalog, "vlc", installed_only=True)
        self.assertEqual(self.catalog, original)

    def test_ui_exposes_installed_filter_and_search_shortcuts(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('text="Installed only"', source)
        self.assertIn('self.root.bind_all("<Control-f>"', source)
        self.assertIn('self.root.bind_all("<Control-r>"', source)
        self.assertIn("def focus_search(self, _event=None):", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
