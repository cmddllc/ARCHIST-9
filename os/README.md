# ARCHIST OS live image

ARCHIST OS is an amd64 Linux distribution based on Debian 13 (Trixie) and KDE Plasma. It aims for a polished, familiar desktop experience while remaining Linux-based.

## ARCHIST 9 desktop experience

- ARCHIST 9 visual identity with a custom dark-blue/electric-blue KDE color scheme, branded wallpaper, login/boot identity and Noto Sans typography.
- Windows 10-inspired 48-pixel bottom taskbar with an ARCHIST-branded Start launcher, left-aligned pinned apps and running-window buttons, expanding space before the right-aligned system tray, date-enabled clock and show-desktop control. Task grouping, stable launcher ordering and audio-stream indicators are enabled through native Plasma widgets.
- ARCHIST Start provides searchable application tiles, app categories, pinned everyday apps including ARCHIST Store and Files, working arrow-key/Enter keyboard navigation, real desktop-file icons, and search across application names, descriptions and keywords. Tile descriptions use desktop-entry metadata. Ctrl+R or F5 reloads the application catalogue; quick links open Settings, Files and ARCHIST Store, with session power actions.
- ARCHIST Hub is the integrated ARCHIST dashboard companion with system overview, application search/launch, Wi-Fi/Bluetooth toggles, live audio-volume and display-brightness sliders when supported tools and hardware are available, plus direct KDE settings shortcuts. KDE's native notification center and system tray remain the notification/quick-settings backend.
- ARCHIST Control Center provides system information and maintenance shortcuts.
- ARCHIST Welcome is a first-run dashboard with shortcuts to settings, Store, Files, compatibility tools and updates.

## Live USB

- The BIOS and UEFI live boot entries enable optional Debian live-boot persistence. A standard USB works as a non-persistent live session; to keep changes, add a second ext4 USB partition labeled `persistence` with `/ union` in its root `persistence.conf`. See [the Live USB and persistence guide](config/bootloaders/README.md). Back up the USB before repartitioning; physical USB testing is still required.

## Installer and first boot

- The ARCHIST installer launcher performs availability, graphical-session, amd64 architecture, administrator authorization (root or PolicyKit) and detected-storage inventory checks before opening Calamares. Authorization readiness is checked before the Continue button is enabled and rechecked immediately before launch. It never chooses or formats a disk automatically.
- It displays an explicit disk/partition warning before handing control to the system installer.
- The first-run Welcome dashboard is shown once for each new user profile and provides a five-step setup checklist (personalization, apps, files, compatibility and updates/safety). Completion state is saved privately per user and can be changed later from the dashboard.
- Calamares and its Debian settings are included in the image. Partitioning, installation, bootloader setup and post-install first boot still require end-to-end interactive testing on virtual and physical machines.

## Architecture and honest scope

The desktop shell is built on KDE Plasma. ARCHIST Start and ARCHIST Hub are custom ARCHIST applications integrated into the Plasma taskbar; they do not replace KWin, Plasma panels, the login manager or the full desktop session. This keeps the desktop recoverable and uses mature Linux components for window management, notifications and hardware integration. The theme is Windows 10-inspired, not a copy of Microsoft Windows.

## Applications and compatibility

- ARCHIST Store is a custom searchable catalogue with category filtering, a selected-app details pane showing category and package identifiers, APT/per-user Flatpak installed-state refresh, explicit install and uninstall actions, and per-user Flathub setup when needed. It is an alpha curated catalogue, not a complete Discover replacement.
- ARCHIST Files provides multi-tab browsing with independent folder locations and back/forward histories per tab, keyboard shortcuts (new/close/switch tabs and address focus), hidden-file visibility, live filename filtering, address-bar navigation, create-folder, copy, move, rename, text/image/folder preview for small supported files, MIME-aware file type labels, default-app opening through the desktop MIME system, and Trash operations. Office documents use LibreOffice; PDFs and supported document formats use Okular; images use Gwenview/GIMP; audio/video use VLC and installed GStreamer/FFmpeg codecs; archives use Ark and 7-Zip. Unknown extensions are inspected with the file utility and passed to the desktop's default-app handler, which may offer an application chooser. Format coverage depends on the installed application, codec and licensing support; no operating system can guarantee every proprietary or damaged format. Deletion uses the desktop Trash service; it does not permanently erase files from this interface. Copy/move operations reject same-folder no-ops and prevent copying or moving a folder into itself or a descendant, avoiding recursive operations. Keyboard shortcuts: Ctrl+T new tab, Ctrl+W close tab, Ctrl+Tab/Ctrl+Shift+Tab switch tabs, Ctrl+L focus the location bar, Ctrl+N new folder, F2 rename, Delete move to Trash, F5 refresh, and Alt+Left/Alt+Right navigate history. Right-click a selected item for Open, Preview, Copy, Move, Rename and Trash actions.
- KDE Discover remains available as an alternative software center.
- The Wine launcher, 64-bit runtime and Windows fonts are included. ARCHIST registers `.exe` and `.msi` file handlers so opening these installers from the file manager invokes the ARCHIST Wine flow. It checks the Windows MZ signature, offers guided Wine and optional 32-bit runtime setup, and asks before running the installer. This signature check is not a malware scan; only run trusted files. Run `archist-setup-wine` to enable i386 multiarch and install the 32-bit runtime for older 32-bit applications. Windows app compatibility varies: many desktop apps work, but kernel drivers, some anti-cheat/DRM systems, and some .NET or hardware-dependent software may not.
- Android `.apk` files are registered with the ARCHIST Waydroid installer. It checks the APK ZIP structure and Android manifest, offers guided Waydroid setup when missing, confirms before installing and starts the container when needed. Initial setup should be run from a Plasma Wayland session. This requires Binder/binderfs kernel support; ARM-only APKs may not work on amd64 and Google Play services are not included.
- Steam/Proton remains optional and depends on repositories, graphics drivers and hardware.
- macOS apps are not currently installable in this ARCHIST alpha because Darling is not bundled. Darling support is a separate future integration; iPhone/iPad apps are not generally supported on ordinary PCs.

## ARCHIST system tools

- ARCHIST Security Center: ClamAV on-demand folder scanning (read-only; no automatic deletion/quarantine or real-time protection), UFW status and opt-in firewall enablement, package audit, home-folder archive backup and safe restore of missing regular files (existing files are never overwritten). Restore validates the complete archive before writing, rejects traversal paths, duplicate/conflicting paths, links/special files and existing symlink components, caps archive entries, and checks available disk space before restoring. It is not an antivirus product and does not yet implement system snapshots or update rollback.
- ARCHIST Update Center: visible APT update checks and confirmed upgrades. Before installing upgrades it saves a private, timestamped installed-package/version manifest under `/var/lib/archist/update-history`, keeps the 20 newest recovery points, and runs upgrades with `--no-remove`. Preview Recovery runs an APT `--simulate --no-remove` plan only; it does not change packages. This is a package-version recovery aid, not a filesystem snapshot or guaranteed rollback: APT can restore only versions still available from configured repositories/cache, and user data/configuration are not captured.
- ARCHIST Driver Center: background-safe PCI/GPU/Wi-Fi, USB/printer, Bluetooth, audio, input/touchpad and storage inventory plus fwupd firmware status. Common Debian firmware packages are included where available. It does not guarantee every proprietary GPU/Wi-Fi driver or install firmware updates automatically.
- ARCHIST Diagnostics creates a read-only system and hardware report on the user's Desktop. Review it for private device/network details before sharing.

## Validation and remaining work

- GitHub Actions validates shell/Python syntax, runs headless regression tests for ARCHIST Files copy/move destination safety, Security Center backup-restore path safety, Installer architecture/graphical-session preflight and Store catalogue integrity, checks the hybrid BIOS/UEFI boot catalog, inspects selected ARCHIST files in the built image and performs QEMU boot smoke tests.
- These checks do not prove graphical rendering, every desktop interaction, successful installation, Android/Windows app compatibility or real hardware support. Update Center regression tests validate recovery-point creation and simulated rollback planning; they do not claim transactional system rollback. Installer storage inventory is diagnostic only; Calamares remains responsible for partition selection and validation.
- KDE Plasma supplies the notification center, system tray and native quick-settings controls; ARCHIST Hub adds Wi-Fi/Bluetooth controls and audio/brightness sliders where supported. A separate ARCHIST notification daemon is intentionally not introduced; KDE's native notification center remains in use. Multi-tab file browsing is implemented; interactive desktop verification remains outstanding. Boot/shutdown animation playback, transactional recovery/update rollback, full proprietary driver management and broad physical-hardware certification remain future work.
- Firmware/BIOS manufacturer splash screens are controlled by device firmware and cannot be replaced by the OS.

ARCHIST 9 is alpha software. Test in a virtual machine first, and back up important files before installing or changing disk partitions.
