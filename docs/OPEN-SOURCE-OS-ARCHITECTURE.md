# ARCHIST OS — Open-Source Portability Architecture

## Project direction

ARCHIST is moving from a Windows-image customization prototype to an independent, Linux-kernel-based desktop operating system. The goal is a coherent desktop that can launch native Linux software and integrate compatibility environments for Android and Windows software.

This project does **not** claim that every APK, EXE/MSI, Linux package, macOS app, or iOS app will run. Compatibility depends on CPU architecture, graphics/audio drivers, app APIs, DRM, anti-cheat, Google services, Apple signing, and licensing.

## Proposed foundation (x86_64 PC first)

- Linux kernel (GPL-2.0-only), using a supported distribution base and its security updates.
- Wayland desktop session with a custom ARCHIST shell/launcher and system settings.
- Native Linux applications through the distribution package system and Flatpak.
- Android APKs through Waydroid (Android-in-Linux container); requires compatible kernel features, binder support, and graphics integration. Google Play services are not guaranteed.
- Windows EXE/MSI through Wine; optional Proton for supported games. This is an API compatibility layer, not a Windows kernel. Some apps, drivers, anti-cheat, DRM, and installers will not work.
- macOS software as an experimental, best-effort target through Darling. GUI compatibility is incomplete and varies by application.
- iOS/iPadOS apps are **not a supported target**. They depend on Apple's platform frameworks, signing, entitlements, and hardware/runtime assumptions. Darling itself describes iOS support as a future goal.

## Product promises

1. Prefer open-source components and publish ARCHIST-owned code under clearly stated licenses.
2. Keep third-party components in their own upstream packages; do not bundle proprietary Windows or Apple system binaries.
3. Show compatibility status per app: Native, Compatible, Experimental, or Unsupported.
4. Never describe Wine, Waydroid, or Darling as universal or guaranteed compatibility.
5. Ship a recovery mode and test in virtual machines before recommending installation on physical disks.

## Build phases

### Phase 0 — Architecture and bootable base
- Select a stable Linux base and x86_64 target.
- Produce a reproducible live ISO with UEFI and BIOS boot where supported.
- Validate boot, networking, storage, graphics, audio, suspend, and installer in VirtualBox/QEMU.

### Phase 1 — ARCHIST desktop
- Create a branded Wayland desktop, launcher, taskbar/dock, file manager, settings, terminal, notes, and media player.
- Preserve a standard desktop/recovery session.
- Add an app center with clear source and license information.

### Phase 2 — Compatibility services
- Integrate Wine/Proton for Windows applications.
- Integrate Waydroid for APKs on supported hardware.
- Add Darling as experimental only after platform and packaging tests.
- Add per-format install handlers and clear failure reporting.

### Phase 3 — Security and release engineering
- Signed updates, rollback/recovery, firewall, application permissions, sandboxing, and security updates.
- Automated ISO build and boot tests.
- Hardware compatibility matrix and app compatibility database.

## First release scope

The first useful release should target x86_64 PCs and deliver a stable live desktop plus native Linux apps. Windows and Android support will be integrated and tested incrementally. macOS support remains experimental; iOS apps are not promised.

## References

- Linux kernel licensing: https://docs.kernel.org/process/license-rules.html
- Waydroid: https://docs.waydro.id/
- Wine: https://www.winehq.org/
- Darling: https://www.darlinghq.org/
