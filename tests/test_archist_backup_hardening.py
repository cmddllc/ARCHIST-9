"""Security regression tests for ARCHIST backup restoration hardening."""
import io
import shutil
import tarfile
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "os/config/includes.chroot/usr/local/bin/archist-security-center"


def load_firewall_commands():
    import ast
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "build_firewall_commands")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["build_firewall_commands"]


def load_backup_helpers():
    import ast
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {"create_home_backup", "recovery_guidance_text"}
    helpers = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    module = ast.Module(body=helpers, type_ignores=[])
    namespace = {"Path": Path, "HOME": Path.home(), "tarfile": tarfile}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


def load_restore_archive():
    import ast
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "restore_archive")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {"Path": Path, "PurePosixPath": PurePosixPath,
                 "tarfile": tarfile, "shutil": shutil}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["restore_archive"]


class BackupCreationHardeningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.helpers = load_backup_helpers()

    def tearDown(self):
        self.temp.cleanup()

    def test_backup_creates_archive_and_keeps_existing_destination_unchanged(self):
        (self.home / "note.txt").write_text("ARCHIST", encoding="utf-8")
        destination = self.root / "backup.tar.gz"
        created = self.helpers["create_home_backup"](destination, self.home)
        self.assertEqual(created, destination)
        with tarfile.open(destination, "r:gz") as archive:
            self.assertEqual(archive.extractfile("home/note.txt").read(), b"ARCHIST")
        with self.assertRaisesRegex(FileExistsError, "already exists"):
            self.helpers["create_home_backup"](destination, self.home)
        self.assertEqual(tarfile.open(destination, "r:gz").getnames(), ["home", "home/note.txt"])

    def test_backup_rejects_symlink_destination_without_touching_target(self):
        target = self.root / "important.txt"
        target.write_text("keep", encoding="utf-8")
        link = self.root / "backup.tar.gz"
        link.symlink_to(target)
        with self.assertRaisesRegex(FileExistsError, "already exists"):
            self.helpers["create_home_backup"](link, self.home)
        self.assertEqual(target.read_text(encoding="utf-8"), "keep")

    def test_backup_rejects_missing_destination_folder(self):
        with self.assertRaises(FileNotFoundError):
            self.helpers["create_home_backup"](self.root / "missing" / "backup.tar.gz", self.home)

    def test_recovery_guidance_distinguishes_package_rollback_from_full_snapshot(self):
        guidance = self.helpers["recovery_guidance_text"]()
        self.assertIn("preview an APT rollback", guidance)
        self.assertIn("not a full-disk snapshot", guidance)
        self.assertIn("personal files/settings are not restored", guidance)


class BackupRestoreHardeningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.archive_path = self.root / "backup.tar.gz"
        self.restore = load_restore_archive()

    def tearDown(self):
        self.temp.cleanup()

    def make_archive(self, entries):
        with tarfile.open(self.archive_path, "w:gz") as archive:
            for name, kind, data in entries:
                info = tarfile.TarInfo(name)
                if kind == "dir":
                    info.type = tarfile.DIRTYPE
                    archive.addfile(info)
                else:
                    payload = data if isinstance(data, bytes) else data.encode("utf-8")
                    info.size = len(payload)
                    archive.addfile(info, io.BytesIO(payload))

    def test_duplicate_normalized_paths_are_rejected_before_writing(self):
        self.make_archive([
            ("home/docs/./note.txt", "file", "first"),
            ("home/docs/note.txt", "file", "second"),
        ])
        with self.assertRaisesRegex(ValueError, "Duplicate archive path"):
            self.restore(self.archive_path, self.home)
        self.assertFalse((self.home / "docs").exists())

    def test_file_cannot_be_used_as_an_archive_parent_directory(self):
        self.make_archive([
            ("home/cache", "file", "not a directory"),
            ("home/cache/item.txt", "file", "payload"),
        ])
        with self.assertRaisesRegex(ValueError, "parent directory"):
            self.restore(self.archive_path, self.home)
        self.assertFalse((self.home / "cache").exists())

    def test_existing_internal_symlink_is_rejected(self):
        target = self.home / "real"
        target.mkdir()
        (self.home / "alias").symlink_to(target, target_is_directory=True)
        self.make_archive([("home/alias/payload.txt", "file", "payload")])
        with self.assertRaisesRegex(ValueError, "symbolic links"):
            self.restore(self.archive_path, self.home)
        self.assertFalse((target / "payload.txt").exists())

    def test_insufficient_space_is_detected_before_writing(self):
        self.make_archive([("home/large.bin", "file", b"x" * 4096)])
        usage = type("Usage", (), {"free": 1024, "total": 1024, "used": 0})()
        with patch("shutil.disk_usage", return_value=usage):
            with self.assertRaisesRegex(OSError, "free disk space"):
                self.restore(self.archive_path, self.home)
        self.assertFalse((self.home / "large.bin").exists())

    def test_valid_archive_still_restores_nested_files(self):
        self.make_archive([
            ("home/Documents", "dir", ""),
            ("home/Documents/note.txt", "file", "ARCHIST"),
        ])
        self.assertEqual(self.restore(self.archive_path, self.home), (1, 0))
        self.assertEqual((self.home / "Documents/note.txt").read_text(), "ARCHIST")


class FirewallCommandTests(unittest.TestCase):
    def test_enable_uses_safe_default_policy_and_enable_sequence(self):
        self.assertEqual(load_firewall_commands()("enable"), (
            ["pkexec", "ufw", "default", "deny", "incoming"],
            ["pkexec", "ufw", "default", "allow", "outgoing"],
            ["pkexec", "ufw", "--force", "enable"],
        ))

    def test_disable_is_one_explicit_ufw_command(self):
        self.assertEqual(load_firewall_commands()("disable"),
                         (["pkexec", "ufw", "--force", "disable"],))

    def test_custom_executable_paths_are_passed_as_arguments(self):
        commands = load_firewall_commands()("disable", "/usr/bin/pkexec", "/usr/sbin/ufw")
        self.assertEqual(commands[0], ["/usr/bin/pkexec", "/usr/sbin/ufw", "--force", "disable"])

    def test_unsupported_action_and_empty_paths_are_rejected(self):
        helper = load_firewall_commands()
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            helper("reset")
        with self.assertRaisesRegex(ValueError, "non-empty"):
            helper("enable", "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
