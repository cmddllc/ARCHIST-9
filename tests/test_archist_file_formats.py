"""Regression tests for ARCHIST Files MIME detection and generic opening."""
import mimetypes
import subprocess
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "os/config/includes.chroot/usr/local/bin/archist-files"


def load_helpers():
    import ast
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    wanted = {"quick_access_locations", "detect_mime_type", "format_type_label", "build_open_command", "archive_preview_entries", "safe_extract_archive"}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    namespace = {
        "Path": Path, "PurePosixPath": __import__("pathlib").PurePosixPath, "mimetypes": mimetypes, "subprocess": subprocess, "zipfile": __import__("zipfile"), "tarfile": __import__("tarfile"), "stat": __import__("stat"), "shutil": __import__("shutil"), "tempfile": __import__("tempfile"), "os": __import__("os"),
        "MIME_LABELS": {
            "application/pdf": "PDF document",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Word document",
            "video/mp4": "MP4 video",
        },
    }
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(SOURCE), "exec"), namespace)
    return namespace


class FileFormatTests(unittest.TestCase):
    def setUp(self):
        self.helpers = load_helpers()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_detects_common_office_pdf_and_media_formats(self):
        detect = self.helpers["detect_mime_type"]
        self.assertEqual(detect(self.root / "report.pdf"), "application/pdf")
        self.assertEqual(detect(self.root / "report.docx"),
                         "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        self.assertEqual(detect(self.root / "clip.mp4"), "video/mp4")

    def test_labels_known_types_and_preserves_unknown_mime(self):
        label = self.helpers["format_type_label"]
        self.assertEqual(label(self.root / "manual.pdf"), "PDF document")
        self.assertEqual(label(self.root / "report.docx"), "Word document")
        def unavailable(command, **kwargs):
            return type("Result", (), {"returncode": 1, "stdout": ""})()
        self.assertEqual(label(self.root / "unknown.custom", unavailable), "application/octet-stream")

    def test_extensionless_file_uses_file_mime_probe(self):
        item = self.root / "README"
        item.write_text("ARCHIST")
        calls = []
        def runner(command, **kwargs):
            calls.append(command)
            return type("Result", (), {"returncode": 0, "stdout": "text/plain; charset=utf-8\n"})()
        self.assertEqual(self.helpers["detect_mime_type"](item, runner), "text/plain")
        self.assertEqual(calls[0][:5], ["file", "--brief", "--mime-type", "--", str(item)])

    def test_failed_mime_probe_falls_back_to_binary(self):
        def runner(command, **kwargs):
            return type("Result", (), {"returncode": 1, "stdout": ""})()
        self.assertEqual(self.helpers["detect_mime_type"](self.root / "unknown", runner),
                         "application/octet-stream")

    def test_open_command_is_shell_free_and_preserves_special_filename(self):
        item = self.root / "report ; $draft.docx"
        item.write_text("test")
        command = self.helpers["build_open_command"](item)
        self.assertEqual(command, ["/usr/bin/xdg-open", str(item.resolve())])
        self.assertEqual(len(command), 2)


    def test_lists_zip_contents_without_extracting(self):
        import zipfile
        item = self.root / "sample.zip"
        with zipfile.ZipFile(item, "w") as archive:
            archive.writestr("docs/readme.txt", "hello")
            archive.writestr("images/", "")
        result = self.helpers["archive_preview_entries"](item)
        self.assertEqual(result["format"], "ZIP")
        self.assertEqual([row[0] for row in result["entries"]], ["docs/readme.txt", "images/"])
        self.assertFalse(result["truncated"])
        self.assertFalse((self.root / "docs").exists())

    def test_lists_tar_gzip_contents_without_extracting(self):
        import tarfile
        import io
        item = self.root / "sample.tar.gz"
        payload = b"ARCHIST"
        info = tarfile.TarInfo("notes/readme.txt")
        info.size = len(payload)
        with tarfile.open(item, "w:gz") as archive:
            archive.addfile(info, io.BytesIO(payload))
        result = self.helpers["archive_preview_entries"](item)
        self.assertEqual(result["format"], "TAR")
        self.assertEqual(result["entries"][0], ("notes/readme.txt", len(payload), False))
        self.assertFalse((self.root / "notes").exists())

    def test_archive_preview_caps_displayed_entries(self):
        import zipfile
        item = self.root / "many.zip"
        with zipfile.ZipFile(item, "w") as archive:
            for index in range(8):
                archive.writestr(f"item-{index}.txt", "x")
        result = self.helpers["archive_preview_entries"](item, max_entries=3)
        self.assertEqual(len(result["entries"]), 3)
        self.assertEqual(result["total"], 8)
        self.assertTrue(result["truncated"])

    def test_archive_preview_rejects_symlinks_and_non_archives(self):
        item = self.root / "ordinary.txt"
        item.write_text("not an archive")
        self.assertIsNone(self.helpers["archive_preview_entries"](item))
        link = self.root / "linked.zip"
        link.symlink_to(item)
        with self.assertRaises(ValueError):
            self.helpers["archive_preview_entries"](link)

    def test_desktop_apps_cover_common_document_media_and_image_workflows(self):
        packages = (Path(__file__).resolve().parents[1] / "os/config/package-lists/archist.list.chroot").read_text(encoding="utf-8")
        for package in ("libreoffice", "gimp", "inkscape", "audacity", "ffmpeg",
                        "gstreamer1.0-libav", "gstreamer1.0-plugins-good",
                        "gstreamer1.0-plugins-bad", "gstreamer1.0-plugins-ugly", "file"):
            with self.subTest(package=package):
                self.assertRegex(packages, rf"(?m)^{package}$")

    def test_open_command_rejects_missing_or_non_file_targets(self):
        with self.assertRaises(FileNotFoundError):
            self.helpers["build_open_command"](self.root / "missing")
        folder = self.root / "folder"
        folder.mkdir()
        with self.assertRaises(ValueError):
            self.helpers["build_open_command"](folder)


    def test_quick_access_lists_only_existing_standard_folders(self):
        helper = self.helpers.get("quick_access_locations")
        self.assertIsNotNone(helper)
        home = self.root / "home"
        home.mkdir()
        (home / "Downloads").mkdir()
        (home / ".local/share/Trash/files").mkdir(parents=True)
        locations = helper(home)
        self.assertEqual([(label, path.name) for label, path in locations],
                         [("Home", "home"), ("Downloads", "Downloads"), ("Trash", "files")])

    def test_file_manager_exposes_quick_access_sidebar(self):
        source = SOURCE.read_text(encoding="utf-8")
        for label in ("QUICK ACCESS", "Desktop", "Documents", "Downloads",
                      "Pictures", "Music", "Videos", "Trash"):
            with self.subTest(label=label):
                self.assertIn(label, source)


    def test_safe_extracts_zip_into_new_folder_without_overwrite(self):
        import zipfile
        item = self.root / "bundle.zip"
        with zipfile.ZipFile(item, "w") as archive:
            archive.writestr("docs/readme.txt", "ARCHIST")
            archive.writestr("images/", "")
        output = self.helpers["safe_extract_archive"](item, self.root)
        self.assertEqual((output / "docs/readme.txt").read_text(), "ARCHIST")
        self.assertTrue((output / "images").is_dir())
        with self.assertRaises(FileExistsError):
            self.helpers["safe_extract_archive"](item, self.root)

    def test_safe_extract_rejects_zip_path_traversal_and_symlinks(self):
        import zipfile
        item = self.root / "unsafe.zip"
        with zipfile.ZipFile(item, "w") as archive:
            archive.writestr("../escape.txt", "bad")
        with self.assertRaises(ValueError):
            self.helpers["safe_extract_archive"](item, self.root)
        self.assertFalse((self.root.parent / "escape.txt").exists())

    def test_safe_extract_rejects_tar_symlinks(self):
        import tarfile
        import io
        item = self.root / "linked.tar"
        link = tarfile.TarInfo("link")
        link.type = tarfile.SYMTYPE
        link.linkname = "../../outside"
        with tarfile.open(item, "w") as archive:
            archive.addfile(link)
        with self.assertRaises(ValueError):
            self.helpers["safe_extract_archive"](item, self.root)

    def test_safe_extract_rejects_duplicate_normalized_paths(self):
        import zipfile
        item = self.root / "duplicate.zip"
        with zipfile.ZipFile(item, "w") as archive:
            archive.writestr("folder/../same.txt", "one")
            archive.writestr("same.txt", "two")
        with self.assertRaises(ValueError):
            self.helpers["safe_extract_archive"](item, self.root)

    def test_safe_extract_enforces_entry_and_uncompressed_size_limits(self):
        import zipfile
        item = self.root / "large.zip"
        with zipfile.ZipFile(item, "w") as archive:
            archive.writestr("one.txt", "12345")
        with self.assertRaises(ValueError):
            self.helpers["safe_extract_archive"](item, self.root, max_total_size=4)
        self.assertFalse((self.root / "large").exists())

    def test_file_manager_exposes_confirmed_background_archive_extraction(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('("Extract…", self.extract_archive)', source)
        self.assertIn("messagebox.askyesno(", source)
        self.assertIn('"Confirm extraction"', source)
        self.assertIn("threading.Thread(target=worker, daemon=True).start()", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
