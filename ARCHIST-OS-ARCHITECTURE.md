# ARCHIST OS — Open Compatibility Desktop

## Product direction

ARCHIST OS is an open-source, Linux-kernel-based desktop operating system with a Windows 10-inspired interface. It is not a Windows NT respin. The first target is Debian 13 Trixie amd64 with KDE Plasma.

## Current alpha scope

- Debian live ISO with KDE Plasma and ARCHIST branding.
- Standalone searchable ARCHIST Start Menu alpha, Welcome guide, Control Center, system/compatibility utilities and read-only hardware diagnostics.
- APT, Flatpak and Discover for native Linux software.
- Wine64 and wine32:i386 runtime foundations, DOSBox and optional Steam/Waydroid setup helpers.
- Plymouth splash and Calamares installer branding overlay.

## Desktop implementation status

- ARCHIST Start and Hub are integrated into the KDE Plasma panel; the native Plasma taskbar, tray, notification center and quick settings remain the stable desktop backend.
- ARCHIST Store and Files provide curated app management and multi-tab file operations, including guarded archive preview/extraction.
- Control Center, Welcome, Compatibility, Gaming, Driver, Security and Update utilities provide focused system workflows.
- Core Plasma components are intentionally retained so a failed ARCHIST utility does not prevent the desktop from starting.

## Compatibility strategy

| App family | Technology | Expectation |
|---|---|---|
| Linux | Debian packages, Flatpak, AppImage | Primary/native; package-specific |
| Windows EXE/MSI | Wine; Proton for supported games | Compatibility layer; not every app works |
| DOS | DOSBox | Legacy DOS programs |
| Android APK | Waydroid | Optional; kernel, graphics and app limitations |
| macOS | Darling research / legally licensed VM where supported | Experimental and very limited |
| iOS | No general-purpose PC runtime | Not generally supported |

Do not promise universal compatibility or bundle proprietary Windows/Apple components.

## Remaining engineering milestones

- Validate Plymouth boot/shutdown rendering and Calamares installation end-to-end in interactive VirtualBox and on physical hardware.
- Complete signed update/recovery design; current package rollback is APT-based and is not a full filesystem snapshot.
- Review keyboard navigation, screen-reader labels, contrast and scaling across all ARCHIST utilities; add localization infrastructure and translations.
- Improve Wine/Proton onboarding and publish reproducible per-app compatibility results; do not promise universal EXE/APK/macOS/iOS support.
- Validate Waydroid only on supported kernel, binder and graphics combinations.
- Test networking, audio, graphics, sleep, storage, firmware, suspend/resume and installer partition flows on physical hardware.
- Keep documentation, checksums, package/license review and release automation aligned with every ISO build.

## Release criteria

A successful ISO build and QEMU process smoke test are not sufficient for a stable release. Require interactive VM install/boot tests, upgrade tests, real-hardware reports, package/license review, checksum verification and documented known limitations.
