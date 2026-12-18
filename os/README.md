# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution based on Debian 13 (Trixie) and KDE Plasma. It aims for a familiar Windows 10-inspired desktop while remaining Linux-based.

## Included in this alpha

- KDE Plasma desktop, SDDM, NetworkManager, common daily applications and ARCHIST wallpaper/branding.
- ARCHIST Start Menu: searchable application launcher with categories and quick links; pinned to the Plasma taskbar alongside common apps. The native KDE Kickoff launcher remains available too.
- Windows-inspired bottom taskbar with pinned ARCHIST Start, Dolphin, Firefox and Konsole launchers; native Plasma system tray, clock, notifications and quick settings handle their desktop services.
- ARCHIST Welcome first-run guide, Control Center, System Information, Update Manager and Compatibility Center utilities.
- ARCHIST App Store entry point opens KDE Discover with Debian and configured Flathub sources; it is not a separate custom store frontend.
- Wine64 and wine32:i386 runtime foundations, DOSBox, Windows EXE/MSI file associations and helpers for Steam/Proton and Waydroid/APK setup.
- Plymouth ARCHIST theme configured from Debian's two-step spinner assets for boot progress.
- Calamares package and branding overlay using Debian's installer modules, plus a desktop installer shortcut.

## Still incomplete / experimental

- The taskbar, tray, notification center and quick settings are KDE Plasma components configured for ARCHIST, not a fully custom replacement shell.
- Boot/shutdown animation playback and the Calamares installation flow require interactive VM testing. Firmware/BIOS manufacturer splash screens cannot be replaced by the OS.
- Steam/Proton is optional and requires Debian contrib/non-free repositories and capable graphics hardware.
- Waydroid is not bundled by default. The helper checks binder support and explains setup; Android app support depends on kernel, GPU and session compatibility.
- Darling/macOS app compatibility is not included and remains research-only. iOS apps are not generally supported on ordinary PCs.
- A dedicated custom App Store frontend, atomic updates/rollback, recovery environment, full driver manager and broad hardware certification remain future work.
- ARCHIST Hardware Diagnostics generates a read-only report for CPU, memory, storage, graphics, USB, networking, audio and failed services.

## Build and validation

GitHub Actions builds a hybrid BIOS/UEFI ISO, validates the boot catalog and runs QEMU process smoke tests. Those tests do not prove graphical rendering, animation playback or a complete Calamares installation. Test interactively in VirtualBox before installing to physical hardware.

## Hardware and safety

4 GB RAM is a constrained minimum for KDE Plasma. The default KWin profile disables selected visual effects to reduce overhead. For VirtualBox, start with 2 CPU cores, 2–3 GB RAM, 30 GB disk, VMSVGA, 128 MB video memory and 3D acceleration off if rendering is unstable. Wine, Steam and Android workloads need more resources.

This is alpha software. Calamares partitioning can erase data; back up files and verify the target disk before confirming installation.
