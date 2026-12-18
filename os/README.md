# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution based on Debian 13 (Trixie) and KDE Plasma. It aims for a polished, familiar desktop experience while remaining Linux-based.

## ARCHIST desktop experience

- KDE Plasma desktop with ARCHIST visual identity, full-width bottom taskbar, pinned ARCHIST Start and ARCHIST Hub launchers, application task manager, system tray, clock and show-desktop control.
- ARCHIST Start provides searchable application tiles, app categories, pinned everyday apps, quick access to Settings, Files and Discover, plus session power actions.
- ARCHIST Hub is the integrated ARCHIST dashboard companion with system overview, application search/launch, and quick settings for Wi-Fi and Bluetooth where supported.
- ARCHIST Control Center provides system information and maintenance shortcuts.
- ARCHIST Welcome provides first-run guidance.
- ARCHIST wallpaper, desktop shortcuts, SDDM branding and Plymouth theme.

## Architecture and honest scope

The desktop shell is built on KDE Plasma. ARCHIST Start and ARCHIST Hub are custom ARCHIST applications integrated into the Plasma taskbar; they do not replace KWin, Plasma panels, the login manager or the full desktop session. This keeps the desktop recoverable and uses mature Linux components for window management, notifications and hardware integration.

## Applications and compatibility

- ARCHIST Store is a custom searchable catalogue with category filtering and explicit APT or Flathub installation. It adds the Flathub per-user remote on first Flatpak install when needed. It is an alpha curated catalogue, not a complete Discover replacement.
- ARCHIST Files provides directory browsing, hidden-file visibility, path navigation, create-folder, copy, move, rename, open and Trash operations. Deletion uses the desktop Trash service; it does not permanently erase files from this interface.
- KDE Discover remains available as an alternative software center.
- Wine64 and wine32:i386 runtime foundations, DOSBox, Windows EXE/MSI associations and helpers for Steam/Proton and Waydroid/APK setup.
- Steam/Proton and Waydroid are optional and depend on repositories, kernel support, graphics drivers and hardware.
- Darling/macOS application compatibility is not included; iOS applications are not generally supported on ordinary PCs.

## ARCHIST system tools

- ARCHIST Security Center: UFW status and opt-in firewall enablement, home-folder archive backup and recovery guidance. It is not an antivirus product and does not yet implement system snapshots or rollback.
- ARCHIST Update Center: APT update and full-upgrade actions with visible command output.
- ARCHIST Driver Center: PCI/USB inventory and fwupd firmware status. It does not install every proprietary GPU/Wi-Fi driver automatically.

## Installer, validation and remaining work

- Calamares package and branding overlay are included, but the complete installation flow still needs interactive testing.
- Boot/shutdown animation playback, recovery/rollback, full driver management and broad physical-hardware certification remain future work.
- GitHub Actions validates the hybrid BIOS/UEFI boot catalog, selected ARCHIST files in the built image and QEMU boot smoke tests. These checks do not prove graphical rendering, every desktop interaction or a complete installer run.
- Firmware/BIOS manufacturer splash screens are controlled by device firmware and cannot be replaced by the OS.

ARCHIST is alpha software. Test in a virtual machine first, and back up important files before installing or changing disk partitions.
