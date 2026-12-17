# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution built on Debian 13 (Trixie) with KDE Plasma. The project targets a Windows 10-inspired desktop while remaining Linux-based.

## Desktop and app experience

- KDE Plasma desktop with ARCHIST branding and wallpaper.
- ARCHIST App Store shortcut opens KDE Discover with Debian and configured Flathub sources. This is a branded entry point, not yet a custom store frontend.
- ARCHIST Compatibility Center provides status checks and optional compatibility setup.
- Stock Plasma panel and launcher remain in use; a fully custom ARCHIST taskbar/start menu is still under development.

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
| ARCHIST Start Menu/Taskbar | KDE Plasma defaults with ARCHIST branding | Fully custom shell remains in development. |

## Build and validation

GitHub Actions creates a hybrid BIOS/UEFI ISO, validates its boot catalog and runs QEMU process smoke tests. A QEMU timeout only shows QEMU did not exit early; it does not prove the graphical desktop rendered. Test interactively in VirtualBox.

## Hardware and safety

Optional Steam/Proton and Waydroid workloads need more memory, storage and graphics capability than the base desktop. This is an alpha live image, not a production-ready release. Test in a VM before installing on physical disks and back up data before disk installation. Compatibility depends on the application, CPU, GPU, drivers, kernel and licensing.
