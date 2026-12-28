# ARCHIST-9 Branding (stage 1)

This folder contains the first real branding assets and offline-image branding step.

## Included

- `assets/archist-logo.svg`: original ARCHIST geometric A mark.
- `scripts/Set-ArchistBranding.ps1`: copies the logo into an offline Windows image and writes OEMInformation plus ARCHIST edition metadata into its SOFTWARE registry hive.

## Apply to a mounted Windows image

Run PowerShell as Administrator after applying the Windows image with DISM:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\Set-ArchistBranding.ps1 -MountPath 'D:\Build\Mount'
```

Then commit the image with DISM:

```powershell
dism /Unmount-Image /MountDir:'D:\Build\Mount' /Commit
```

Use a disposable copy of the image first and keep the original baseline ISO unchanged.

## Current limitations

This stage adds ARCHIST OEM identity and stores the logo in the image. The standard Windows boot animation/logo and Windows Setup screens are not replaced here; those require separate, platform-specific work and validation. The script does not change Microsoft's kernel, core binaries, activation, or licensing state. It also does not claim that the SVG is a supported OEM Control Panel bitmap on every Windows build.
