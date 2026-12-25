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
    wanted = {"detect_mime_type", "format_type_label", "build_open_command"}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    namespace = {
        "Path": Path, "mimetypes": mimetypes, "subprocess": subprocess,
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
        self.assertEqual(label(self.root / "unknown.custom"), "application/octet-stream")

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
        self.assertEqual(command, ["xdg-open", str(item.resolve())])
        self.assertEqual(len(command), 2)

    def test_open_command_rejects_missing_or_non_file_targets(self):
        with self.assertRaises(FileNotFoundError):
            self.helpers["build_open_command"](self.root / "missing")
        folder = self.root / "folder"
        folder.mkdir()
        with self.assertRaises(ValueError):
            self.helpers["build_open_command"](folder)


if __name__ == "__main__":
    unittest.main(verbosity=2)
