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
