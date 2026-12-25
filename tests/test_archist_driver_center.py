"""Headless regression tests for ARCHIST Driver Center diagnostics."""
import ast
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "os/config/includes.chroot/usr/local/bin/archist-driver-center"
SUPPORT_HELPER = ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-device-support"


def load_split_available_commands():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef)
                  and node.name == "split_available_commands")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["split_available_commands"]


def load_launch_first_available():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef)
                  and node.name == "launch_first_available")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["launch_first_available"]


def load_write_private_report():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef)
                  and node.name == "write_private_report")
    module = ast.Module(body=[helper], type_ignores=[])
    namespace = {"os": os}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["write_private_report"]


class DriverCenterCommandTests(unittest.TestCase):
    def setUp(self):
        self.split = load_split_available_commands()

    def test_separates_available_and_missing_optional_tools(self):
        commands = [["lspci", "-nnk"], ["lsusb"], ["fwupdmgr", "get-devices"]]
        ready, missing = self.split(commands, lambda name: "/usr/bin/" + name
                                    if name in {"lspci", "lsusb"} else None)
        self.assertEqual(ready, [["lspci", "-nnk"], ["lsusb"]])
        self.assertEqual(missing, ["fwupdmgr"])

    def test_preserves_command_order(self):
        commands = [["uname", "-a"], ["lsblk"], ["rfkill", "list"]]
        ready, missing = self.split(commands, lambda name: "/bin/" + name)
        self.assertEqual(ready, commands)
        self.assertEqual(missing, [])

    def test_empty_inventory_is_reported_as_empty(self):
        ready, missing = self.split([], lambda _name: None)
        self.assertEqual(ready, [])
        self.assertEqual(missing, [])

    def test_driver_center_displays_nonzero_command_exit_status(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("result.returncode", source)
        self.assertIn("diagnostic(s) need attention", source)
        self.assertIn("[SKIP] Optional tool not installed:", source)

    def test_settings_launcher_uses_first_available_command_without_shell(self):
        launch = load_launch_first_available()
        calls = []
        candidates = [["kcmshell6", "kcm_networkmanagement"], ["nm-connection-editor"]]
        selected = launch(candidates, lambda name: "/usr/bin/" + name
                          if name == "nm-connection-editor" else None,
                          lambda command, **kwargs: calls.append((command, kwargs)))
        self.assertEqual(selected, ["nm-connection-editor"])
        self.assertEqual(calls, [(["nm-connection-editor"], {"close_fds": True})])

    def test_settings_launcher_falls_back_when_first_command_fails(self):
        launch = load_launch_first_available()
        calls = []
        def popen(command, **kwargs):
            calls.append(command)
            if command[0] == "kcmshell6":
                raise OSError("module unavailable")
        selected = launch([["kcmshell6", "kcm_bluetooth"], ["blueman-manager"]],
                          lambda _name: "/usr/bin/tool", popen)
        self.assertEqual(selected, ["blueman-manager"])
        self.assertEqual(calls, [["kcmshell6", "kcm_bluetooth"], ["blueman-manager"]])

    def test_settings_launcher_returns_none_when_no_tool_exists(self):
        launch = load_launch_first_available()
        self.assertIsNone(launch([["missing-tool"]], lambda _name: None,
                                 lambda *_args, **_kwargs: self.fail("must not launch")))

    def test_device_support_helper_accepts_only_fixed_profiles(self):
        source = SUPPORT_HELPER.read_text(encoding="utf-8")
        for profile in ("wifi", "bluetooth", "audio", "printer", "scanner"):
            with self.subTest(profile=profile):
                self.assertIn(profile + ")", source)
        self.assertIn("apt-get update", source)
        self.assertIn('apt-get install -y --no-install-recommends "${packages[@]}"', source)
        self.assertNotIn("add-apt-repository", source)
        result = subprocess.run(["bash", "-n", str(SUPPORT_HELPER)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_device_support_helper_installs_only_allowlisted_profile_packages(self):
        expected = {
            "wifi": "network-manager plasma-nm iw rfkill",
            "bluetooth": "bluez blueman rfkill",
            "audio": "pipewire-audio pipewire-pulse wireplumber",
            "printer": "cups system-config-printer ipp-usb printer-driver-all",
            "scanner": "sane-airscan simple-scan",
        }
        for profile, package_prefix in expected.items():
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as folder:
                bindir = Path(folder) / "bin"
                bindir.mkdir()
                id_tool = bindir / "id"
                id_tool.write_text("#!/bin/sh\\nprintf '0\\\\n'\\n", encoding="utf-8")
                id_tool.chmod(0o755)
                apt_tool = bindir / "apt-get"
                apt_tool.write_text("#!/bin/sh\\nprintf '%s\\\\n' \\"$*\\" >> \\"$ARCHIST_APT_LOG\\"\\n",
                                    encoding="utf-8")
                apt_tool.chmod(0o755)
                log = Path(folder) / "apt.log"
                env = dict(os.environ, PATH=str(bindir) + os.pathsep + "/usr/bin:/bin",
                           ARCHIST_APT_LOG=str(log))
                result = subprocess.run(["bash", str(SUPPORT_HELPER), profile],
                                        env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                commands = log.read_text(encoding="utf-8")
                self.assertIn("update", commands)
                self.assertIn("install -y --no-install-recommends " + package_prefix, commands)
                self.assertNotIn("untrusted-package", commands)

    def test_device_support_helper_refuses_non_root_execution(self):
        with tempfile.TemporaryDirectory() as folder:
            bindir = Path(folder) / "bin"
            bindir.mkdir()
            id_tool = bindir / "id"
            id_tool.write_text("#!/bin/sh\\nprintf '1000\\\\n'\\n", encoding="utf-8")
            id_tool.chmod(0o755)
            result = subprocess.run(["bash", str(SUPPORT_HELPER), "bluetooth"],
                                    env=dict(os.environ, PATH=str(bindir) + os.pathsep + "/usr/bin:/bin"),
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("through PolicyKit", result.stderr)

    def test_device_support_helper_rejects_unknown_profile(self):
        result = subprocess.run(["bash", str(SUPPORT_HELPER), "arbitrary-package"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown device-support profile", result.stderr)

    def test_driver_center_exposes_device_support_setup_buttons(self):
        source = SOURCE.read_text(encoding="utf-8")
        for text in ("Set Up Wi-Fi", "Set Up Bluetooth", "Set Up Audio",
                     "Set Up Printers", "Set Up Scanner", "archist-install-device-support"):
            with self.subTest(text=text):
                self.assertIn(text, source)

    def test_device_setup_requires_policykit_and_explicit_confirmation(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('if not shutil.which("pkexec") or not os.path.isfile(helper):', source)
        self.assertIn("messagebox.askyesno", source)
        self.assertIn('["pkexec", helper, profile]', source)
        self.assertIn("no third-party repositories are added", source.lower())

    def test_support_controls_are_disabled_during_device_setup(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("for button in self.open_buttons + self.support_buttons:", source)
        self.assertIn('button.configure(state="disabled")', source)
        self.assertIn('button.configure(state="normal")', source)

    def test_driver_center_exposes_wifi_bluetooth_audio_and_printer_shortcuts(self):
        source = SOURCE.read_text(encoding="utf-8")
        for text in ("Wi-Fi Settings", "Bluetooth", "Audio", "Printers",
                     "kcm_networkmanagement", "kcm_bluetooth", "kcm_pulseaudio",
                     "blueman-manager", "pavucontrol", "system-config-printer"):
            with self.subTest(text=text):
                self.assertIn(text, source)

    def test_report_writer_creates_private_file(self):
        writer = load_write_private_report()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.txt")
            self.assertEqual(writer(path, "hardware report"), path)
            with open(path, encoding="utf-8") as report:
                self.assertEqual(report.read(), "hardware report")
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)

    def test_report_writer_never_overwrites_existing_file(self):
        writer = load_write_private_report()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.txt")
            with open(path, "w", encoding="utf-8") as report:
                report.write("keep this")
            with self.assertRaises(FileExistsError):
                writer(path, "replacement")
            with open(path, encoding="utf-8") as report:
                self.assertEqual(report.read(), "keep this")

    def test_report_writer_rejects_symlink_destination(self):
        writer = load_write_private_report()
        with tempfile.TemporaryDirectory() as folder:
            target = os.path.join(folder, "target.txt")
            link = os.path.join(folder, "report.txt")
            with open(target, "w", encoding="utf-8") as report:
                report.write("safe")
            os.symlink(target, link)
            with self.assertRaises(OSError):
                writer(link, "unsafe")
            with open(target, encoding="utf-8") as report:
                self.assertEqual(report.read(), "safe")

    def test_report_button_is_available_and_disabled_during_scan(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('text="Save Report", command=self.save_report', source)
        self.assertIn('self.save_button.configure(state="disabled")', source)
        self.assertIn('self.save_button.configure(state="normal")', source)
        self.assertIn("filedialog.asksaveasfilename", source)

    def test_scan_clears_previous_results_before_new_run(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('self.output.delete("1.0", "end")', source)

    def test_worker_always_sends_completion_event(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("finally:", source)
        self.assertIn("self.events.put((None, failures))", source)
        self.assertIn("No requested diagnostic tools are available.", source)

    def test_controls_are_disabled_while_diagnostics_run(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('self.scan_button.configure(state="disabled")', source)
        self.assertIn('self.firmware_button.configure(state="disabled")', source)
        self.assertIn('self.scan_button.configure(state="normal")', source)
        self.assertIn('self.firmware_button.configure(state="normal")', source)


    def test_scan_covers_network_wireless_bluetooth_and_audio_readiness(self):
        source = SOURCE.read_text(encoding="utf-8")
        for command in (
            '["nmcli", "general", "status"]',
            '["nmcli", "device", "status"]',
            '["iw", "dev"]',
            '["rfkill", "list", "all"]',
            '["bluetoothctl", "show"]',
            '["wpctl", "status"]',
            '["pactl", "info"]',
            '["aplay", "-l"]',
            '["arecord", "-l"]',
        ):
            with self.subTest(command=command):
                self.assertIn(command, source)

    def test_scan_includes_firmware_inventory_without_flashing(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('["fwupdmgr", "get-devices"]', source)
        self.assertIn('["fwupdmgr", "get-updates"]', source)
        self.assertNotIn('["fwupdmgr", "update"]', source)

    def test_diagnostic_messages_use_real_newlines(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        escaped_newlines = [
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and "\\n" in node.value
        ]
        self.assertEqual(escaped_newlines, [])

    def test_nvidia_installer_requires_explicit_confirmation_and_policykit(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("messagebox.askyesno", source)
        self.assertIn('["pkexec", helper]', source)
        self.assertIn("Install NVIDIA Driver", source)
        self.assertIn("Secure Boot", source)

    def test_nvidia_helper_checks_hardware_before_package_changes(self):
        helper = ROOT / "os/config/includes.chroot/usr/local/bin/archist-install-nvidia-driver"
        source = helper.read_text(encoding="utf-8")
        self.assertLess(source.index("No NVIDIA PCI device was detected"), source.index("apt-get update"))
        self.assertIn("grep -Eqi 'NVIDIA|\\[10de:'", source)
        self.assertIn("apt-get install -y nvidia-driver", source)

    def test_driver_center_disables_all_actions_during_scan(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn('self.nvidia_button.configure(state="disabled")', source)
        self.assertIn('self.nvidia_button.configure(state="normal")', source)


if __name__ == "__main__":
    unittest.main()
