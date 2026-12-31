"""Headless regression tests for ARCHIST desktop and installer logic."""
import ast
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-files"
STORE_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-app-store"
SECURITY_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-security-center"
INSTALLER_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-installer"
HUB_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-hub"
UPDATE_SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-update-center"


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


def load_restore_archive():
    tree = ast.parse(SECURITY_SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "restore_archive")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {"Path": Path, "PurePosixPath": __import__("pathlib").PurePosixPath,
                 "tarfile": tarfile, "shutil": shutil}
    exec(compile(ast.fix_missing_locations(module), str(SECURITY_SOURCE), "exec"), namespace)
    return namespace["restore_archive"]


class BackupRestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.archive = self.root / "backup.tar.gz"
        self.restore_archive = load_restore_archive()

    def tearDown(self):
        self.temp.cleanup()

    def make_archive(self, entries):
        import io
        with tarfile.open(self.archive, "w:gz") as archive:
            for name, kind, data in entries:
                info = tarfile.TarInfo(name)
                if kind == "dir":
                    info.type = tarfile.DIRTYPE
                    archive.addfile(info)
                elif kind == "file":
                    payload = data.encode("utf-8")
                    info.size = len(payload)
                    archive.addfile(info, io.BytesIO(payload))
                elif kind == "symlink":
                    info.type = tarfile.SYMTYPE
                    info.linkname = data
                    archive.addfile(info)

    def test_restores_regular_file(self):
        self.make_archive([("home/Documents/note.txt", "file", "ARCHIST")])
        self.assertEqual(self.restore_archive(self.archive, self.home), (1, 0))
        self.assertEqual((self.home / "Documents/note.txt").read_text(), "ARCHIST")

    def test_existing_file_is_never_overwritten(self):
        target = self.home / "note.txt"
        target.write_text("keep me")
        self.make_archive([("home/note.txt", "file", "replace me")])
        self.assertEqual(self.restore_archive(self.archive, self.home), (0, 1))
        self.assertEqual(target.read_text(), "keep me")

    def test_parent_traversal_is_rejected_before_restore(self):
        self.make_archive([("home/safe.txt", "file", "safe"),
                           ("home/../../outside.txt", "file", "bad")])
        with self.assertRaises(ValueError):
            self.restore_archive(self.archive, self.home)
        self.assertFalse((self.home / "safe.txt").exists())

    def test_symlink_archive_member_is_rejected(self):
        self.make_archive([("home/link", "symlink", "/tmp/outside")])
        with self.assertRaises(ValueError):
            self.restore_archive(self.archive, self.home)

    def test_existing_symlink_cannot_escape_home(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.home / "escape").symlink_to(outside, target_is_directory=True)
        self.make_archive([("home/escape/payload.txt", "file", "bad")])
        with self.assertRaises(ValueError):
            self.restore_archive(self.archive, self.home)
        self.assertFalse((outside / "payload.txt").exists())


def load_installer_helpers():
    tree = ast.parse(INSTALLER_SOURCE.read_text(encoding="utf-8"))
    names = {"is_supported_architecture", "has_graphical_session", "parse_disk_inventory", "preflight_blockers", "format_preflight_status", "authorized_installer_command"}
    helpers = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name in names]
    module = ast.Module(body=helpers, type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(INSTALLER_SOURCE), "exec"), namespace)
    return namespace


class InstallerPreflightTests(unittest.TestCase):
    def setUp(self):
        self.helpers = load_installer_helpers()

    def test_root_launches_calamares_without_privilege_wrapper(self):
        build = self.helpers["authorized_installer_command"]
        self.assertEqual(build("/usr/bin/calamares", 0, None),
                         ["/usr/bin/calamares"])

    def test_unprivileged_launch_uses_pkexec(self):
        build = self.helpers["authorized_installer_command"]
        self.assertEqual(build("/usr/bin/calamares", 1000, "/usr/bin/pkexec"),
                         ["/usr/bin/pkexec", "/usr/bin/calamares"])

    def test_unprivileged_launch_is_blocked_without_pkexec(self):
        build = self.helpers["authorized_installer_command"]
        self.assertIsNone(build("/usr/bin/calamares", 1000, None))

    def test_missing_calamares_command_cannot_be_launched(self):
        build = self.helpers["authorized_installer_command"]
        self.assertIsNone(build(None, 0, "/usr/bin/pkexec"))

    def test_supported_64_bit_x86_names(self):
        check = self.helpers["is_supported_architecture"]
        self.assertTrue(check("x86_64"))
        self.assertTrue(check("AMD64"))
        self.assertTrue(check(" x86_64 "))

    def test_unsupported_architectures_are_rejected(self):
        check = self.helpers["is_supported_architecture"]
        for machine in ("i686", "aarch64", "armv7l", ""):
            with self.subTest(machine=machine):
                self.assertFalse(check(machine))

    def test_graphical_session_accepts_x11(self):
        check = self.helpers["has_graphical_session"]
        self.assertTrue(check({"DISPLAY": ":0"}))

    def test_graphical_session_accepts_wayland(self):
        check = self.helpers["has_graphical_session"]
        self.assertTrue(check({"WAYLAND_DISPLAY": "wayland-0"}))

    def test_graphical_session_rejects_headless_environment(self):
        check = self.helpers["has_graphical_session"]
        self.assertFalse(check({}))

    def test_disk_inventory_keeps_only_whole_disks(self):
        parse = self.helpers["parse_disk_inventory"]
        output = (
            "/dev/sda  512G  Samsung SSD  disk\n"
            "/dev/sda1  512G  Samsung SSD  part\n"
            "/dev/nvme0n1  1.8T  NVMe Drive  disk\n"
            "/dev/loop0  2G  loop  loop\n"
            "\n"
        )
        self.assertEqual(parse(output), [
            "/dev/sda  512G  Samsung SSD  disk",
            "/dev/nvme0n1  1.8T  NVMe Drive  disk",
        ])

    def test_all_mandatory_preflight_checks_must_pass(self):
        blockers = self.helpers["preflight_blockers"]
        checks = [
            ("Calamares installer is available", True),
            ("Running from a graphical desktop", False),
            ("System architecture: x86_64", True),
            ("At least one storage disk detected", False),
        ]
        self.assertEqual(blockers(checks), [
            "Running from a graphical desktop",
            "At least one storage disk detected",
        ])

    def test_no_preflight_blockers_when_every_check_passes(self):
        blockers = self.helpers["preflight_blockers"]
        self.assertEqual(blockers([("Calamares", True), ("Disk", True)]), [])

    def test_preflight_status_renders_pass_fail_and_disks(self):
        render = self.helpers["format_preflight_status"]
        status = render(
            [("Calamares available", True), ("Disk detected", False)],
            ["/dev/sda 512G SSD disk"])
        self.assertIn("✓  Calamares available", status)
        self.assertIn("⚠  Disk detected", status)
        self.assertIn("/dev/sda 512G SSD disk", status)

    def test_preflight_status_explains_missing_disk_inventory(self):
        render = self.helpers["format_preflight_status"]
        status = render([("Disk detected", False)], [])
        self.assertIn("No disk inventory available", status)

    def test_disk_inventory_handles_empty_and_malformed_output(self):
        parse = self.helpers["parse_disk_inventory"]
        self.assertEqual(parse(""), [])
        self.assertEqual(parse("not-a-device\n/dev/sda1 100G part"), [])


def load_desktop_exec_parser():
    tree = ast.parse(HUB_SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "parse_desktop_exec")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(HUB_SOURCE), "exec"), namespace)
    return namespace["parse_desktop_exec"]


class HubDesktopExecTests(unittest.TestCase):
    def setUp(self):
        self.parse = load_desktop_exec_parser()

    def test_expands_application_name_and_desktop_file(self):
        self.assertEqual(
            self.parse('demo --title "%c" --desktop %k',
                       "ARCHIST Editor", "/usr/share/applications/editor.desktop"),
            ["demo", "--title", "ARCHIST Editor", "--desktop",
             "/usr/share/applications/editor.desktop"])

    def test_expands_icon_field_code(self):
        self.assertEqual(self.parse("demo %i", icon="archist-editor"),
                         ["demo", "--icon", "archist-editor"])

    def test_omits_file_and_url_fields_without_launch_targets(self):
        self.assertEqual(self.parse("demo %f %F %u %U"), ["demo"])

    def test_preserves_escaped_percent(self):
        self.assertEqual(self.parse("demo --zoom=100%%"), ["demo", "--zoom=100%"])

    def test_malformed_or_unknown_field_codes_are_not_launched(self):
        self.assertEqual(self.parse('demo "unterminated'), [])
        self.assertEqual(self.parse("demo %Z"), ["demo"])


def load_audio_volume_parser():
    tree = ast.parse(HUB_SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "parse_audio_percent")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(HUB_SOURCE), "exec"), namespace)
    return namespace["parse_audio_percent"]


class HubAudioParsingTests(unittest.TestCase):
    def setUp(self):
        self.parse = load_audio_volume_parser()

    def test_parses_normal_pipewire_volume(self):
        self.assertEqual(self.parse("Volume: 0.45"), 45)

    def test_parses_muted_pipewire_volume(self):
        self.assertEqual(self.parse("Volume: 0.72 [MUTED]"), 72)

    def test_clamps_out_of_range_values(self):
        self.assertEqual(self.parse("Volume: 1.25"), 100)
        self.assertEqual(self.parse("Volume: -0.2"), 0)

    def test_malformed_output_returns_none(self):
        self.assertIsNone(self.parse("Audio device unavailable"))

    def test_non_finite_volume_returns_none(self):
        self.assertIsNone(self.parse("Volume: nan inf"))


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


def load_update_commands():
    tree = ast.parse(UPDATE_SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "build_update_commands")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(UPDATE_SOURCE), "exec"), namespace)
    return namespace["build_update_commands"]


class UpdateCenterCommandTests(unittest.TestCase):
    def setUp(self):
        self.build = load_update_commands()

    def test_check_refreshes_indexes_and_lists_upgradable_packages(self):
        self.assertEqual(self.build("/usr/bin/pkexec"), [
            ["/usr/bin/pkexec", "apt-get", "update"],
            ["apt-get", "list", "--upgradable"],
        ])

    def test_install_uses_upgrade_without_automatic_package_removal(self):
        commands = self.build("/usr/bin/pkexec", install=True)
        self.assertEqual(commands, [
            ["/usr/bin/pkexec", "apt-get", "update"],
            ["/usr/bin/pkexec", "/usr/local/bin/archist-update-center", "--snapshot"],
            ["/usr/bin/pkexec", "apt-get", "upgrade", "-y", "--no-remove"],
        ])
        self.assertFalse(any("full-upgrade" in command for command in commands))

    def test_missing_policykit_blocks_package_operations(self):
        self.assertEqual(self.build(None), [])
        self.assertEqual(self.build(None, install=True), [])


class ArchistTaskbarBrandingTests(unittest.TestCase):
    def test_plasma_start_button_uses_archist_logo(self):
        layout = (ROOT / "os/config/includes.chroot/usr/share/plasma/shells/org.kde.plasma.desktop/contents/layout.js").read_text(encoding="utf-8")
        self.assertIn('panel.addWidget("org.kde.plasma.kickoff")', layout)
        self.assertIn('start.writeConfig("icon", "archist-logo")', layout)
        self.assertNotIn("start-here-kde", layout)
        self.assertNotIn('start.writeConfig("icon", "start-here-kde")', layout)
        self.assertIn('start.writeConfig("label", "ARCHIST")', layout)

    def test_archist_logo_is_registered_in_hicolor_icon_theme(self):
        hook = (ROOT / "os/config/hooks/normal/093-configure-archist-desktop.hook.chroot").read_text(encoding="utf-8")
        self.assertIn('/usr/share/icons/hicolor/scalable/apps', hook)
        self.assertIn('archist-logo.svg', hook)


class ArchistBootSplashTests(unittest.TestCase):
    def test_plymouth_theme_uses_archist_script_animation(self):
        theme = (ROOT / "os/config/includes.chroot/usr/share/plymouth/themes/archist/archist.plymouth").read_text(encoding="utf-8")
        script = (ROOT / "os/config/includes.chroot/usr/share/plymouth/themes/archist/archist.script").read_text(encoding="utf-8")
        self.assertIn("ModuleName=script", theme)
        self.assertIn("ScriptFile=/usr/share/plymouth/themes/archist/archist.script", theme)
        self.assertIn("Window.SetBackgroundTopColor(0.027, 0.078, 0.145)", script)
        self.assertIn("Plymouth.SetBootProgressFunction(progress_callback)", script)
        self.assertIn("frame_index = Math.Int(progress * 19)", script)
        self.assertIn("if (frame_index > 19)", script)

    def test_build_hook_generates_logo_and_loading_assets(self):
        hook = (ROOT / "os/config/hooks/normal/093-configure-archist-desktop.hook.chroot").read_text(encoding="utf-8")
        self.assertIn('rsvg-convert -w 256 -h 256 -o "$PLYMOUTH_DIR/watermark.png"', hook)
        self.assertIn('rsvg-convert -w 96 -h 96 -o "$PLYMOUTH_DIR/throbber-0.png"', hook)
        self.assertIn('plymouth-set-default-theme archist', hook)
        self.assertIn('Theme=archist', hook)
        self.assertIn('update-initramfs -u -k all', hook)


class ArchistBootloaderBrandingTests(unittest.TestCase):
    def test_master_splash_is_archist_branded_svg(self):
        splash = (ROOT / "os/config/bootloaders/archist-splash.svg").read_text(encoding="utf-8")
        self.assertIn('<svg', splash)
        self.assertIn('width="640" height="480"', splash)
        self.assertIn("ARCHIST OS", splash)
        self.assertIn("#39f1e8", splash)

    def test_binary_hook_brands_bios_and_uefi_without_replacing_boot_arguments(self):
        hook = (ROOT / "os/config/hooks/normal/095-brand-bootloader.hook.binary").read_text(encoding="utf-8")
        self.assertIn('isolinux/splash.png', hook)
        self.assertIn('boot/grub/splash.png', hook)
        self.assertIn('ARCHIST OS - Boot Menu', hook)
        self.assertIn('desktop-image: "/isolinux/splash.png"', hook)
        self.assertIn('Start ARCHIST OS', hook)
        self.assertIn('ARCHIST BIOS/UEFI branding and live persistence boot arguments applied.', hook)

    def test_bootloader_branding_is_validated_in_iso_pipeline(self):
        workflow = (ROOT / ".github/workflows/build-archist-os.yml").read_text(encoding="utf-8")
        self.assertIn("librsvg2-bin", workflow)
        self.assertIn("095-brand-bootloader.hook.binary", workflow)
        self.assertIn("Inspect ARCHIST BIOS and UEFI boot branding", workflow)
        self.assertIn("640 x 480", workflow)


class ArchistLivePersistenceTests(unittest.TestCase):
    def test_bios_and_uefi_live_entries_enable_optional_persistence(self):
        hook = (ROOT / "os/config/hooks/normal/095-brand-bootloader.hook.binary").read_text(encoding="utf-8")
        self.assertIn('append .*boot=live', hook)
        self.assertIn('linux[[:space:]].*boot=live', hook)
        self.assertIn('persistence', hook)
        self.assertIn('splash', hook)
        self.assertIn('quiet', hook)
        self.assertIn('^[[:space:]]*linux[[:space:]].*boot=live', hook)
        self.assertIn('^[[:space:]]*append .*boot=live', hook)
        self.assertIn('Keep generated kernel/initrd paths', hook)

    def test_live_usb_persistence_guide_documents_volume_label_and_union(self):
        guide = (ROOT / "os/config/bootloaders/README.md").read_text(encoding="utf-8")
        self.assertIn('persistence', guide)
        self.assertIn('persistence.conf', guide)
        self.assertIn('/ union', guide)


class WineRuntimeOnboardingTests(unittest.TestCase):
    def test_exe_launcher_detects_missing_32_bit_runtime_and_offers_setup(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-exe").read_text(encoding="utf-8")
        self.assertIn("dpkg-query -W -f='${Status}' wine32:i386", script)
        self.assertIn("32-bit Wine runtime is not configured", script)
        self.assertIn("setup_wine", script)
        self.assertIn("Continuing with the installed Wine runtime", script)

    def test_wine_setup_installs_i386_runtime_after_enabling_multiarch(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-setup-wine").read_text(encoding="utf-8")
        self.assertLess(script.index("dpkg --add-architecture i386"), script.index("apt-get update"))
        self.assertIn("wine32:i386", script)


class ArchistCompatibilityInstallerTests(unittest.TestCase):
    def test_wine_setup_enables_i386_and_installs_both_runtimes(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-setup-wine").read_text(encoding="utf-8")
        self.assertIn("dpkg --add-architecture i386", script)
        self.assertIn("wine32:i386", script)
        self.assertIn("wine64", script)
        self.assertIn("wineboot -u", script)

    def test_exe_launcher_checks_wine_and_warns_about_untrusted_files(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-exe").read_text(encoding="utf-8")
        self.assertIn("archist-setup-wine", script)
        self.assertIn("konsole -e /usr/local/bin/archist-setup-wine", script)
        self.assertIn("Wine setup did not complete successfully", script)
        self.assertIn("Only run software from sources you trust", script)
        self.assertIn('*.msi) exec wine msiexec /i "$FILE"', script)
        self.assertIn('*) exec wine "$FILE"', script)

    def test_wine_launcher_is_preinstalled_and_32_bit_setup_is_available(self):
        packages = (ROOT / "os/config/package-lists/archist.list.chroot").read_text(encoding="utf-8")
        setup = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-setup-wine").read_text(encoding="utf-8")
        self.assertRegex(packages, r"(?m)^wine$")
        self.assertIn("wine64", packages)
        self.assertIn("dpkg --add-architecture i386", setup)
        self.assertIn("wine32:i386", setup)

    def test_android_setup_installs_waydroid_from_trixie_backports(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-setup-android").read_text(encoding="utf-8")
        self.assertIn("trixie-backports", script)
        self.assertIn("apt-get install -y -t trixie-backports waydroid", script)
        self.assertIn("WAYLAND_DISPLAY", script)
        self.assertIn("binder_linux", script)
        hook = (ROOT / "os/config/hooks/normal/093-configure-archist-desktop.hook.chroot").read_text(encoding="utf-8")
        self.assertIn("chmod 0755", hook)

    def test_apk_and_exe_file_associations_exist(self):
        exe = (ROOT / "os/config/includes.chroot/usr/share/applications/archist-exe-install.desktop").read_text(encoding="utf-8")
        apk = (ROOT / "os/config/includes.chroot/usr/share/applications/archist-apk-install.desktop").read_text(encoding="utf-8")
        self.assertIn("application/x-ms-dos-executable", exe)
        self.assertIn("archist-install-exe %f", exe)
        self.assertIn("application/vnd.android.package-archive", apk)
        self.assertIn("archist-install-apk %f", apk)
        wine_setup = (ROOT / "os/config/includes.chroot/usr/share/applications/archist-setup-wine.desktop").read_text(encoding="utf-8")
        android_setup = (ROOT / "os/config/includes.chroot/usr/share/applications/archist-setup-android.desktop").read_text(encoding="utf-8")
        self.assertIn("archist-setup-wine", wine_setup)
        self.assertIn("archist-setup-android", android_setup)

    def test_apple_apps_are_not_claimed_as_supported(self):
        guide = (ROOT / "os/README.md").read_text(encoding="utf-8")
        self.assertIn("Darling is not bundled", guide)
        self.assertIn("iPhone/iPad apps", guide)



def load_scan_command():
    tree = ast.parse(SECURITY_SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "build_scan_command")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {"Path": Path}
    exec(compile(ast.fix_missing_locations(module), str(SECURITY_SOURCE), "exec"), namespace)
    return namespace["build_scan_command"]


class MalwareScanCommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.build = load_scan_command()

    def tearDown(self):
        self.temp.cleanup()

    def test_builds_shell_free_recursive_scan_for_folder(self):
        command = self.build(self.root, "/usr/bin/clamscan")
        self.assertEqual(command, ["/usr/bin/clamscan", "--infected",
                                   "--recursive", "--cross-fs=no", str(self.root)])

    def test_accepts_a_single_regular_file(self):
        item = self.root / "sample.txt"
        item.write_text("ARCHIST")
        self.assertEqual(self.build(item)[-1], str(item))

    def test_rejects_missing_target(self):
        with self.assertRaises(FileNotFoundError):
            self.build(self.root / "missing")

    def test_rejects_non_absolute_scanner_path(self):
        with self.assertRaises(ValueError):
            self.build(self.root, "clamscan")

    def test_scan_does_not_request_delete_or_quarantine(self):
        command = self.build(self.root)
        self.assertNotIn("--remove", command)
        self.assertNotIn("--move", command)



class WorkflowValidationTests(unittest.TestCase):
    def test_iso_workflow_checks_clamav_without_broken_grep_pipeline(self):
        workflow = (ROOT / ".github/workflows/build-archist-os.yml").read_text(encoding="utf-8")
        packages = (ROOT / "os/config/package-lists/archist.list.chroot").read_text(encoding="utf-8")
        self.assertIn("clamav\nclamav-freshclam", packages)
        self.assertIn("assert_installed_package clamav", workflow)
        self.assertIn("assert_installed_package clamav-freshclam", workflow)
        self.assertIn("var/lib/dpkg/status > /tmp/archist-dpkg-status", workflow)
        self.assertNotIn("grep -A5 '^Package: clamav", workflow)

    def test_iso_workflow_validates_all_archist_desktop_entrypoints(self):
        workflow = (ROOT / ".github/workflows/build-archist-os.yml").read_text(encoding="utf-8")
        for component in ("archist-start-menu", "archist-hub", "archist-files",
                          "archist-app-store", "archist-installer",
                          "archist-security-center", "archist-driver-center",
                          "archist-update-center", "archist-install-exe",
                          "archist-install-apk", "archist-compatibility"):
            self.assertIn(component, workflow)


class WindowsAndroidInstallerIntegrationTests(unittest.TestCase):
    def test_exe_msi_launcher_checks_pe_signature_and_confirms_execution(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-exe").read_text(encoding="utf-8")
        self.assertIn('*.exe|*.msi)', script)
        self.assertIn('!= "MZ"', script)
        self.assertIn('Run this Windows installer with Wine?', script)
        self.assertIn('wine msiexec /i "$FILE"', script)

    def test_apk_launcher_validates_archive_manifest_and_confirms_install(self):
        script = (ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-apk").read_text(encoding="utf-8")
        self.assertIn('unzip -tq "$FILE"', script)
        self.assertIn("AndroidManifest.xml", script)
        self.assertIn("Set up Android app support now?", script)
        self.assertIn("Install this APK in the Waydroid Android environment?", script)
        self.assertIn('waydroid app install "$FILE"', script)

    def test_desktop_handlers_register_exe_msi_and_apk_types(self):
        apps = ROOT / "os/config/includes.chroot/usr/share/applications"
        exe = (apps / "archist-install-exe.desktop").read_text(encoding="utf-8")
        apk = (apps / "archist-install-apk.desktop").read_text(encoding="utf-8")
        self.assertIn("application/x-msi", exe)
        self.assertIn("application/x-ms-dos-executable", exe)
        self.assertIn("application/vnd.android.package-archive", apk)
        self.assertIn("%f", exe)
        self.assertIn("%f", apk)


class ArchistDesktopShellIntegrationTests(unittest.TestCase):
    """Guard the shipped Plasma panel and ARCHIST launchers as one integration."""

    def setUp(self):
        self.layout = (ROOT / "os/config/includes.chroot/usr/share/plasma/shells/org.kde.plasma.desktop/contents/layout.js").read_text(encoding="utf-8")
        self.apps = ROOT / "os/config/includes.chroot/usr/share/applications"

    def test_panel_is_bottom_aligned_and_has_archist_start_branding(self):
        self.assertIn('panel.location = "bottom"', self.layout)
        self.assertIn('panel.height = 48', self.layout)
        self.assertIn('panel.addWidget("org.kde.plasma.kickoff")', self.layout)
        self.assertIn('start.writeConfig("icon", "archist-logo")', self.layout)
        self.assertIn('start.writeConfig("label", "ARCHIST")', self.layout)

    def test_archist_start_and_hub_are_pinned_before_standard_apps(self):
        launchers = next(line for line in self.layout.splitlines() if 'writeConfig("launchers"' in line)
        self.assertLess(launchers.index("archist-start-menu.desktop"), launchers.index("archist-hub.desktop"))
        self.assertLess(launchers.index("archist-hub.desktop"), launchers.index("archist-app-store.desktop"))
        for desktop, command in (("archist-start-menu.desktop", "/usr/local/bin/archist-start-menu"),
                                 ("archist-hub.desktop", "Exec=archist-hub")):
            content = (self.apps / desktop).read_text(encoding="utf-8")
            self.assertIn(command, content)
            self.assertIn("Type=Application", content)

    def test_panel_keeps_native_tray_clock_and_show_desktop_controls(self):
        for widget in ("org.kde.plasma.icontasks", "org.kde.plasma.panelspacer",
                       "org.kde.plasma.systemtray", "org.kde.plasma.digitalclock",
                       "org.kde.plasma.showdesktop"):
            self.assertIn(f'panel.addWidget("{widget}")', self.layout)
        self.assertIn('clock.writeConfig("showDate", "true")', self.layout)

    def test_default_plasma_layout_is_shipped_at_the_shell_layout_path(self):
        layout_path = ROOT / "os/config/includes.chroot/usr/share/plasma/shells/org.kde.plasma.desktop/contents/layout.js"
        self.assertTrue(layout_path.is_file())
        hook = (ROOT / "os/config/hooks/normal/093-configure-archist-desktop.hook.chroot").read_text(encoding="utf-8")
        self.assertNotIn("rm -rf /etc/skel/.config", hook)
