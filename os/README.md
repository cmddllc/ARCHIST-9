# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution based on Debian 13 (Trixie) and KDE Plasma. It aims for a polished, familiar desktop experience while remaining Linux-based.

## Desktop experience

- KDE Plasma desktop with ARCHIST visual identity, a full-width bottom taskbar, pinned ARCHIST Start launcher, application task manager, system tray, clock and show-desktop control.
- Redesigned ARCHIST Start experience with searchable application tiles, app categories, pinned everyday apps, quick access to Settings, Files and Discover, plus session power actions.
- ARCHIST Control Center dashboard with live OS, kernel, memory, storage, uptime and desktop-session information, plus shortcuts to settings, software, diagnostics, compatibility, system monitor and updates.
- First-run Welcome guide with clear setup paths and compatibility notes.
- ARCHIST wallpaper, desktop shortcuts, SDDM branding and Plymouth theme.

## Applications and compatibility

- KDE Discover is the software-center entry point; it is not yet a separately developed custom storefront.
- Wine64 and wine32:i386 runtime foundations, DOSBox, Windows EXE/MSI associations and helpers for Steam/Proton and Waydroid/APK setup.
- Steam/Proton and Waydroid are optional and depend on repositories, kernel support, graphics drivers and hardware.
- Darling/macOS application compatibility is not included; iOS applications are not generally supported on ordinary PCs.

## Installer, validation and remaining work

- Calamares package and branding overlay are included, but the complete installation flow still needs interactive testing.
- The taskbar, tray, notifications and window manager are KDE Plasma components configured for ARCHIST, not a wholly custom shell.
- Boot/shutdown animation playback, recovery/rollback, a dedicated custom App Store frontend, full driver management and broad physical-hardware certification remain future work.
- GitHub Actions validates the hybrid BIOS/UEFI boot catalog, selected ARCHIST files in the built image and QEMU boot smoke tests. These checks do not prove graphical rendering, every desktop interaction or a complete installer run.
- Firmware/BIOS manufacturer splash screens are controlled by device firmware and cannot be replaced by the OS.

ARCHIST is alpha software. Test in a virtual machine first, and back up important files before installing or changing disk partitions.
