# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution based on Debian 13 (Trixie) and KDE Plasma. It targets a familiar Windows 10-inspired desktop while remaining Linux-based.

## Implemented in this alpha

- KDE Plasma desktop, SDDM, NetworkManager, common daily applications and ARCHIST wallpaper/branding.
- ARCHIST Start Menu alpha: searchable application launcher with categories and quick links. It remains a standalone launcher and is not yet integrated as the default Plasma panel launcher.
- ARCHIST Welcome first-run guide, System Information, Update Manager and Compatibility Center utilities.
- ARCHIST App Store entry point opens KDE Discover with Debian and configured Flathub sources; it is not yet a separate custom store frontend.
- Wine64 and wine32:i386 runtime foundations, DOSBox, and helpers for Steam/Proton and Waydroid/APK setup.
- Plymouth ARCHIST theme configured for boot and shutdown/restart transitions.
- Calamares package and branding overlay using Debian's installer modules.

## Still incomplete / experimental

- The stock KDE Plasma panel/taskbar remains; a fully custom ARCHIST taskbar, tray, notification center, quick settings and Start-menu panel integration are not complete.
- Boot animation, shutdown animation, installer flow and disk installation require interactive VM testing. Firmware/BIOS splash screens are manufacturer-controlled and cannot be changed by the OS.
- Steam/Proton is optional and requires Debian contrib/non-free repositories and capable graphics hardware.
- Waydroid is not bundled by default. The helper checks binder support and explains setup; Android app support depends on kernel, GPU and session compatibility.
- Darling/macOS app compatibility is not included in this image and remains research-only. iOS apps are not generally supported on ordinary PCs.
- A custom App Store, atomic updates/rollback, recovery environment, full driver manager and broad hardware certification remain future work.

## Build and validation

GitHub Actions builds a hybrid BIOS/UEFI ISO, validates the boot catalog, and runs QEMU process smoke tests. Those tests do not prove graphical rendering, animation playback or a complete Calamares installation. Test interactively in VirtualBox before installing to physical hardware.

## Hardware and safety

4 GB RAM is a constrained minimum for the KDE desktop. For VirtualBox, start with 2 CPU cores, 2–3 GB RAM, 30 GB disk, VMSVGA, 128 MB video memory and 3D acceleration off if rendering is unstable. Wine, Steam and Android workloads need more resources.

This is alpha software. Calamares partitioning can erase data; back up files and verify the target disk before confirming installation.
