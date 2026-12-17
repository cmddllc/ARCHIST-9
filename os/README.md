# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution built on Debian 13 (Trixie) with KDE Plasma. The project targets a Windows 10-inspired desktop while remaining Linux-based.

## Desktop and app experience

- KDE Plasma desktop with ARCHIST branding and wallpaper.
- **ARCHIST Start Menu alpha:** a lightweight searchable application launcher with category filters and quick links to Files and Settings. It is launched from the ARCHIST Start Menu application entry; it does not yet replace Plasma's panel launcher.
- ARCHIST App Store shortcut opens KDE Discover with Debian and configured Flathub sources. This is a branded entry point, not yet a custom store frontend.
- ARCHIST Compatibility Center provides status checks and optional compatibility setup.
- Stock Plasma panel remains in use; a fully custom ARCHIST taskbar/system tray is still under development.

## Boot, power and installer experience

- **ARCHIST Plymouth theme:** animated spinner, ARCHIST logo and dark-blue background during boot. Plymouth's same theme is configured for shutdown and restart transitions; visibility depends on graphics/KMS support and the system shutdown path.
- **ARCHIST Setup Wizard:** Calamares provides graphical language, keyboard, disk partitioning, user-account and install-confirmation steps. It uses Debian's maintained Calamares installer modules with ARCHIST branding and a separate ARCHIST component profile. Installing to a disk is destructive when a disk is erased; review the selected target carefully.
- Firmware/BIOS splash screens happen before Linux starts and are controlled by the computer manufacturer, not by the OS theme.

## Compatibility

| Feature | Current implementation | Limitations |
|---|---|---|
| Linux apps | APT and Flatpak via Discover | Internet required for downloads. |
| AppImage | Manual execution | May need executable permission and compatible libraries. |
| Windows 64-bit | Wine 64-bit | App-specific compatibility; not every EXE/MSI works. |
| Windows 32-bit | i386 architecture and wine32:i386 added during image build | Still requires app-specific Wine configuration; not universal. |
| DOS apps | DOSBox | Intended for legacy DOS software. |
| Steam/Proton | Optional command: `sudo archist-compatibility steam` | Requires Debian contrib/non-free repositories and capable GPU; not installed by default. |
| Android APK | Waydroid readiness check: `archist-compatibility waydroid` | Waydroid itself is not bundled; compatible kernel binder support, graphics and session setup required. |
| ARCHIST App Store | Branded launcher for Discover | Not yet a custom store implementation. |
| ARCHIST Start Menu | Custom Python/Tk application launcher alpha | Needs graphical testing and integration into the Plasma panel. |
| ARCHIST Taskbar/System Tray | KDE Plasma defaults with ARCHIST branding | Fully custom shell remains in development. |

## Build and validation

GitHub Actions creates a hybrid BIOS/UEFI ISO, validates its boot catalog and runs QEMU process smoke tests. A QEMU timeout only shows QEMU did not exit early; it does not prove the graphical desktop or Plymouth animation rendered. Test interactively in VirtualBox.

## Hardware and safety

Optional Steam/Proton and Waydroid workloads need more memory, storage and graphics capability than the base desktop. This is an alpha live image, not a production-ready release. Test in a VM before installing on physical disks and back up data before disk installation. Compatibility depends on the application, CPU, GPU, drivers, kernel and licensing.
