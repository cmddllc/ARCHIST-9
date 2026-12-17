# ARCHIST OS live image

This directory builds the first ARCHIST OS alpha as a Debian 13 (Trixie) amd64 live ISO with KDE Plasma.

## Build on Debian/Ubuntu

Install `live-build`, `debootstrap`, `squashfs-tools`, `xorriso`, GRUB BIOS/UEFI tools, then run:

```sh
cd os
sudo lb config
sudo lb build
```

The first image uses KDE Plasma as a stable desktop foundation. ARCHIST-specific Windows 10-inspired theming and custom shell work will be layered on after the base image boots reliably.

## Current limitations

- This is an early Linux live image, not a finished OS installer.
- Windows apps, Android apps and Apple apps are not yet integrated.
- Wine, Proton, Waydroid and Darling are future compatibility milestones; support will vary by application and hardware.
- Test the ISO in a virtual machine before using it on physical disks.
