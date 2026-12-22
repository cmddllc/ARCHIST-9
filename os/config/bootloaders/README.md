# ARCHIST bootloader branding

The live-build binary hook `095-brand-bootloader.hook.binary` applies the
shared ARCHIST A-symbol artwork to both BIOS Syslinux and UEFI GRUB after
live-build has generated its bootloader files.

- `archist-splash.svg` is the editable master boot-menu artwork.
- The hook renders a 640×480 PNG for BIOS and copies it for GRUB.
- BIOS menu title and live/installer labels are branded without rewriting
  kernel, initrd, or boot-argument directives.
- UEFI GRUB receives an ARCHIST theme and branded menu labels.

The ISO build validates that the splash image and both menu configurations
are present. QEMU boot smoke tests are not a substitute for visual testing
of the menu on a real display.

## Live USB and optional persistence

The BIOS Syslinux and UEFI GRUB live entries pass Debian live-boot's
`persistence` option. A normal USB made from the ISO still boots as a live
system; changes are kept only when a separate writable persistence volume is
present and configured. Without that volume, the live session remains
non-persistent.

To add persistence, create a second **ext4** partition on the USB drive and
set its filesystem label to exactly `persistence`. At the root of that
partition, create a text file named `persistence.conf` containing this line:

```text
/ union
```

Safely unmount/eject the USB before booting it. Creating or repartitioning a
USB drive can erase data; back it up first. The persistence partition must be
writable and large enough for the files and settings you want to keep. Use a
Linux partitioning tool such as GParted to create the ext4 partition; Windows
File Explorer does not natively create ext4 filesystems.

Persistence is optional and has not yet been verified on physical USB hardware.
The CI checks verify boot arguments in the generated ISO, not that every
firmware/USB controller supports booting it.
