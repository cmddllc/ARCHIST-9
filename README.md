# ARCHIST OS

ARCHIST OS is an open-source, Debian 13 (Trixie) and KDE Plasma based desktop operating system. It aims to provide a familiar Windows 10-inspired desktop while keeping Linux as its native platform.

## Current alpha capabilities

- Debian 13 amd64 live ISO with KDE Plasma, SDDM, NetworkManager and common desktop applications.
- ARCHIST branding, wallpaper, welcome guide, searchable Start Menu alpha and compatibility status utility.
- Animated ARCHIST Plymouth boot/shutdown theme using the complete 20-frame 16:9 artwork sequence, with encrypted-volume password and question prompt callbacks.
- Calamares graphical installer package with ARCHIST branding overlay.
- APT and Flatpak/Flathub software installation through KDE Discover; ARCHIST Store also supports confirmed installation of local amd64/architecture-independent `.deb` packages through APT.
- Wine 64-bit and 32-bit runtime foundations, plus DOSBox for legacy DOS programs.
- Optional Steam/Proton setup helper and Android/Waydroid readiness/install helper.
- BIOS/UEFI ISO build, boot-catalog validation, in-ISO ARCHIST identity/component checks and QEMU process smoke tests in GitHub Actions.
- Read-only hardware diagnostics report for troubleshooting CPU, memory, storage, graphics, USB, network and audio; Driver Center can export the visible report to a new mode-0600 file without overwriting existing files.
- Driver Center quick links open the installed KDE/network, Bluetooth, audio and printer settings tools without invoking a shell or changing system configuration.
- Driver Center also offers confirmed, administrator-authorized setup bundles for Wi-Fi firmware, Bluetooth, PipeWire/ALSA audio, printers and scanners using only the currently configured APT repositories.
- ClamAV on-demand malware scanning from ARCHIST Security Center; this is not real-time antivirus and does not automatically delete or quarantine files.
- Security Center creates home-folder backups without overwriting existing destinations, safely restores missing files, and opens Update Center for package-version recovery.
- Security Center can refresh UFW status and explicitly enable or disable the firewall with PolicyKit confirmation; the UI re-reads status after each operation.
- Update Center creates private, atomic package-version recovery points before upgrades, previews rollback with APT simulation, and offers a separately confirmed downgrade-capable rollback that never automatically removes packages. Package manifests are not full-disk snapshots; old package versions must remain available in configured repositories or APT cache.

## Build and download

The latest alpha ISO is built by the [Build ARCHIST OS Live ISO workflow](https://github.com/cmddllc/ARCHIST-9/actions/workflows/build-archist-os.yml). Download the `ARCHIST-OS-Alpha-amd64` artifact from a successful run and verify its accompanying SHA256 file.

To build locally, use Debian Trixie with `live-build`, `debootstrap`, `squashfs-tools`, `xorriso`, GRUB BIOS/UEFI tools and run `lb config && lb build` from `os/`.

## Compatibility truth

| App type | Current state |
|---|---|
| Linux packages | Native; APT and Flatpak/Discover |
| Local Debian `.deb` | ARCHIST Store validates package metadata and asks for confirmation before installing with APT; install only trusted files |
| AppImage | Manual execution; compatibility varies |
| Windows EXE/MSI | Wine runtime foundations; not every app works |
| DOS | DOSBox |
| Steam/Proton | Optional setup helper; requires compatible GPU and Debian contrib/non-free repositories |
| Android APK | Waydroid setup helper; kernel, graphics and session support required; not bundled by default |
| macOS apps | Darling research only; experimental and highly limited |
| iOS apps | No general-purpose PC compatibility |

Wine is not Windows, Waydroid is not a guarantee that every APK works, and macOS/iOS compatibility is not universal. Apple operating-system components are not included or redistributed.

## Hardware guidance

For the live desktop, 4 GB RAM is a constrained minimum. A VM starting point is 2 CPU cores, 2–3 GB RAM, 30 GB virtual disk, VMSVGA graphics, 128 MB video memory and 3D acceleration disabled if display problems occur. More memory and a capable GPU are recommended for Wine, Steam and Android workloads.

## Install safety

ARCHIST is alpha software. Test in a virtual machine first. Calamares disk erase/partition operations can destroy data; back up files and verify the target disk before confirming installation. BIOS/UEFI manufacturer logos are firmware-controlled and cannot be replaced by an OS theme.

## Development status

See [ARCHIST-OS-ARCHITECTURE.md](ARCHIST-OS-ARCHITECTURE.md) and [os/README.md](os/README.md) for implemented features, limitations and remaining work. Remaining release blockers include interactive VirtualBox/physical-hardware validation, installer end-to-end checks, signed update design, localization and accessibility review. A successful ISO build or QEMU timeout is not proof that every graphical feature works; interactive VirtualBox and physical-hardware testing remains necessary.
