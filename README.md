# ARCHIST-9

ARCHIST-9 is a Windows 10-based customization project. It retains Microsoft's Windows NT kernel; this repository contains build and customization tooling, not a new kernel.

## Current build stage

The repository currently provides:
- A media inspection script to list Windows editions in `install.esd` or `install.wim`.
- A local ISO preparation script that exports a selected ESD edition (when needed) and creates a BIOS + UEFI bootable baseline ISO.
- An original ARCHIST-9 SVG logo and an offline-image OEM branding script.
- A GitHub Actions workflow that checks PowerShell syntax.

This creates a **baseline Windows setup ISO only**. It does not yet include the ARCHIST desktop, Start menu, taskbar, bundled apps, or security UI. The desktop, Start menu, taskbar, bundled apps, and security UI are still later customization stages and must be tested separately. Stage 1 branding instructions are in `branding/README.md`.

## Requirements

- Windows 10/11 x64 PC.
- Complete, legally obtained Windows installation media containing `boot\etfsboot.com`, `efi\microsoft\boot\efisys.bin`, and either `sources\install.esd` or `sources\install.wim`.
- Windows ADK Deployment Tools (for `oscdimg.exe`).
- Administrator PowerShell and sufficient free disk space (allow at least 30–40 GB for staging and image work; more may be needed depending on the edition).

Do not upload proprietary Windows ESD/WIM images or Microsoft binaries to this public repository. Keep the source media and generated ISO on your own PC.

## Build a baseline ISO locally

1. Mount or extract the complete Windows installation media. In this example, its root is `E:\`.
2. Open PowerShell as Administrator and run:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\scripts\Inspect-WindowsMedia.ps1 -MediaPath 'E:\'
   ```

3. Read the DISM output and note the index for the Windows edition you are licensed to use.
4. Create the ISO. For ESD media, supply the index reported by DISM:

   ```powershell
   .\scripts\Prepare-ArchistImage.ps1 -MediaPath 'E:\' -ImageIndex 6 -OutputIso 'D:\Build\ARCHIST-9-baseline.iso'
   ```

   Replace `6` with the actual edition index. If the media already contains `install.wim`, `-ImageIndex` is not needed.

5. Boot-test the resulting ISO in VirtualBox before proceeding with customization.

If ADK is installed in a non-default location, pass its executable explicitly with `-OscdimgPath 'C:\path\to\oscdimg.exe'`.

## Important

A successful ISO creation does not prove that Windows installs or boots correctly on every PC. Validate the ISO in a virtual machine first, then test hardware compatibility. Windows licensing and redistribution requirements still apply.
