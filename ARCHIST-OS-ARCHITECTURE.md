# ARCHIST OS — Open Compatibility Desktop

## Product direction

ARCHIST OS is an open-source, Linux-kernel-based desktop operating system with a Windows 10-inspired interface. It is not a Windows NT respin. The first target is Debian 13 Trixie amd64 with KDE Plasma.

## Current alpha scope

- Debian live ISO with KDE Plasma and ARCHIST branding.
- Standalone searchable ARCHIST Start Menu alpha, Welcome guide, Control Center, system/compatibility utilities and read-only hardware diagnostics.
- APT, Flatpak and Discover for native Linux software.
- Wine64 and wine32:i386 runtime foundations, DOSBox and optional Steam/Waydroid setup helpers.
- Plymouth splash and Calamares installer branding overlay.

## Desktop roadmap

1. Integrate ARCHIST Start Menu into the Plasma panel.
2. Deliver a cohesive taskbar, tray, search, notifications and quick settings.
3. Build ARCHIST Settings / Control Center and a dedicated App Store frontend.
4. Add reliable fallback/recovery behavior before replacing any core Plasma component.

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

- Complete Plasma panel integration and custom system UI.
- Validate Plymouth boot/shutdown rendering and Calamares end-to-end installation.
- Implement a dedicated software center, update/recovery flow and system settings frontend.
- Improve Wine/Proton onboarding; publish per-app compatibility results.
- Add optional Waydroid packaging only after kernel/graphics compatibility testing.
- Test networking, audio, graphics, sleep, storage and firmware on physical hardware.
- Add signed update/recovery strategy, accessibility, localization, documentation and release automation.

## Release criteria

A successful ISO build and QEMU process smoke test are not sufficient for a stable release. Require interactive VM install/boot tests, upgrade tests, real-hardware reports, package/license review, checksum verification and documented known limitations.
