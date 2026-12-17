# ARCHIST OS — Open Compatibility Desktop

## Product direction

ARCHIST OS is an open-source, Linux-kernel-based desktop operating system with a familiar Windows 10-style interface. It is a new OS project, not a Windows respin and not a Windows NT-kernel product.

**Initial base:** Debian 13.8 “Trixie” stable, x86_64 (amd64), using KDE Plasma. Pin package sources and build inputs for repeatable ISO creation. Debian is the upstream base; ARCHIST branding, configuration, applications and release engineering are maintained in this repository.

The first supported hardware target is x86_64 UEFI PCs. ARM64 can be considered after the first stable release.

## Desktop experience

The desktop should feel familiar and polished:
- Windows 10-inspired Start menu, taskbar, system tray, search, notifications and window controls.
- File manager, Settings / Control Center, terminal, text editor, audio player and software center.
- Light theme by default, optional dark theme, subtle transitions and keyboard shortcuts.
- Recovery mode and a safe fallback desktop so a shell crash cannot leave the user with a black screen.

Use KDE Plasma as the maintained desktop foundation for the first releases, then progressively add ARCHIST branding and custom shell components. Do not replace the login/session manager or core desktop until recovery and upgrade paths are tested.

## App compatibility strategy

| App family | Planned technology | Support expectation |
|---|---|---|
| Linux apps | Debian packages, Flatpak, AppImage | Primary / native |
| Windows EXE, MSI, Win32 | Wine; Proton for supported games | Compatibility layer; not every app works |
| Android APK | Waydroid on supported Linux kernels and graphics stacks | Android container; hardware and app limitations apply |
| macOS apps | Darling where compatible; otherwise a legally licensed macOS virtual machine on supported Apple hardware | Experimental / limited |
| iPhone/iPad apps | No general-purpose compatibility promise | Not generally supported on ordinary PCs |

Apple platforms have signing, hardware, virtualization and licensing restrictions. ARCHIST must not claim universal Apple-app support or distribute Apple proprietary operating-system components.

## System architecture

1. **Kernel and drivers:** Linux kernel, standard upstream drivers and firmware with clear license notices.
2. **Base system:** Debian 13.8 stable, reproducible package selection, signed repositories and updateable system.
3. **Display/session:** Wayland-first with a tested fallback path.
4. **Desktop:** KDE Plasma foundation, ARCHIST theme, launcher, panel and system settings integration.
5. **Compatibility services:** isolated Wine/Proton prefixes, Waydroid container, optional Darling experiments.
6. **Software center:** curated native packages and Flatpak first; compatibility apps clearly labeled with their runtime requirements.
7. **Security:** signed updates, application sandboxing, firewall controls, permission prompts and rollback/recovery.
8. **Installer and live mode:** UEFI boot, live session, hardware checks, disk install and recovery tools.

## Milestones

### M0 — Architecture and bootable base
- Pin Debian 13.8 amd64 package sources and build configuration.
- Produce a reproducible x86_64 live ISO.
- Boot in VirtualBox and on physical UEFI hardware.
- Verify networking, storage, audio, graphics and recovery.

### M1 — ARCHIST desktop
- Apply Windows 10-inspired layout and visual design.
- Add Start menu, taskbar, search, notifications and Control Center.
- Add file manager, terminal, notes and audio player.
- Ensure the default desktop remains recoverable if the ARCHIST shell fails.

### M2 — Application compatibility
- Integrate Wine and Proton with per-app prefixes.
- Integrate Flatpak/AppImage and native Linux packages in the software center.
- Prototype Waydroid; publish a compatibility matrix for devices and APKs.
- Research Darling and macOS virtualization without promising unsupported apps.

### M3 — Security and release engineering
- Signed, atomic updates and rollback.
- Secure defaults, firewall and app isolation.
- Automated ISO boot tests and hardware compatibility reports.
- Publish source, build instructions, licenses and known limitations.

## Non-goals and honest limitations

- Do not reuse Windows installation media, Windows binaries, Apple binaries or proprietary drivers in the open-source repository or ISO.
- Do not describe Wine as native Windows execution.
- Do not promise every EXE, APK, Linux app or Apple app will work.
- Do not call an ISO stable until it has passed repeatable VM and real-hardware boot tests.

## First implementation decision

The project should stop modifying Windows 10 WIM/ESD images as its OS foundation. Those experiments may remain archived as a separate Windows-shell prototype, but the new ARCHIST OS release pipeline must build from Debian 13.8 and KDE Plasma.
