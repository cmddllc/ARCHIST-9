# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution built on Debian 13 (Trixie) with KDE Plasma. The project is being developed toward a Windows 10-inspired desktop while retaining a Linux base.

## Build

On Debian/Ubuntu, install `live-build`, `debootstrap`, `squashfs-tools`, `xorriso`, GRUB BIOS/UEFI tools, then run:

```sh
cd os
sudo lb config
sudo lb build
```

The GitHub Actions workflow builds a hybrid BIOS/UEFI ISO and performs boot-catalog validation plus QEMU process smoke tests. A QEMU timeout test confirms only that QEMU did not exit early; it does not prove that a graphical desktop rendered. The desktop must also be tested interactively in VirtualBox or another VM.

## Included in the current alpha

- Debian 13 Trixie amd64 live system with KDE Plasma and SDDM.
- ARCHIST release identity, logo, wallpaper, and first-login wallpaper setup.
- KDE system settings, Discover with Flatpak backend, Firefox ESR, Dolphin, document and media utilities.
- Flathub system remote configured during image build, so Discover can browse Flatpak applications.
- Wine 64-bit baseline and DOSBox for legacy DOS software.
- Firmware management utility and Btrfs administration tools.

## Compatibility status

| App type | Current status | Notes |
|---|---|---|
| Linux packages | Available | Install Debian packages with APT. |
| Flatpak | Available | Discover Flatpak backend and Flathub remote are preconfigured; internet is required to browse/download apps. |
| AppImage | Manual support | Downloaded AppImages may require executable permission and compatible system libraries. |
| Windows EXE/MSI | Partial foundation | Wine 64-bit is included. 32-bit Windows apps need i386 multiarch and additional packages; not every Windows app works. |
| Windows games | Not integrated | Proton/Steam setup is a separate milestone and compatibility varies. |
| Android APK | Not integrated | Waydroid needs compatible kernel features, graphics and host configuration; not promised on every PC. |
| macOS apps | Not integrated | Darling has limited compatibility; a licensed macOS VM is restricted to supported Apple hardware and Apple's terms. |
| iOS/iPadOS apps | Not supported on ordinary PCs | These apps generally require Apple's platforms and services. |

## Next engineering milestones

1. Finish ARCHIST-branded Plasma panel, launcher, taskbar, and system identity without breaking the working desktop.
2. Add and test i386 multiarch plus broader Wine/Win32 support.
3. Prototype optional Proton/Steam and Waydroid profiles with explicit hardware checks.
4. Evaluate Darling separately and document its limitations.
5. Build a dedicated ARCHIST settings/update/recovery experience and a proper installer.
6. Add repeatable graphical VM tests; boot-catalog checks alone are insufficient.

## Safety and test notes

- This is an alpha live image, not a finished production installer.
- Test in a virtual machine before installing on physical disks.
- Back up data before any disk installation.
- Compatibility depends on the app, CPU architecture, GPU, drivers, kernel and licensing restrictions.
