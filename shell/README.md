# ARCHIST Shell Preview 0.2.0

This is the first native WPF shell prototype for ARCHIST-9. It is a normal desktop application, not a replacement for Windows Explorer yet.

## Build and publish

The GitHub Actions workflow builds the WPF project and publishes a self-contained Windows x64 application. The self-contained publish includes the .NET runtime needed by the app, so a separate .NET Desktop Runtime installation is not required on the target Windows installation.

Workflow: [Build ARCHIST Shell](https://github.com/cmddllc/ARCHIST-9/actions/workflows/build-archist-shell.yml)

After a successful run, download the `ARCHIST-Shell-Win-x64-SelfContained` artifact from that run. Extract the ZIP; the folder should contain `Archist.Shell.exe` and its supporting files.

## Add to an offline Windows image

1. Prepare and mount the Windows image using the existing image preparation process.
2. Extract the self-contained artifact to a local folder.
3. From an elevated PowerShell session on the Windows technician PC, run:

```powershell
.\scripts\Add-ArchistShellToImage.ps1 -MountPath "D:\Build\ARCHIST-9-Mount" -PublishPath "D:\Build\ARCHIST-Shell-Win-x64-SelfContained"
```

Change the two paths to the actual mount and extracted artifact folders. The script copies the app to `Windows\Program Files\ARCHIST\Shell` inside the mounted image and adds a Start Menu shortcut.

Then commit the mounted image with DISM and rebuild the ISO using the existing preparation/build workflow.

## Safety

The integration script deliberately does **not** change Winlogon, replace Explorer, or configure automatic startup. After installing Windows from the test ISO, launch **ARCHIST Shell Preview** from the Start Menu. Explorer remains available as the recovery desktop. Do not make ARCHIST the default logon shell until the preview has been tested successfully in a virtual machine and on target hardware.

## Current features

- ARCHIST light desktop preview
- Start panel and taskbar-style bottom bar
- Live clock
- Shortcuts to Explorer, Notepad, CMD and Windows Settings
- Fade-in on launch

## Not implemented yet

- Native ARCHIST file manager, audio player, threat detector or real-time protection
- Window manager / click-outside minimize behavior
- Windows logon shell replacement
- Full custom Windows Setup / boot branding

The current ISO is still a branded Windows baseline until a published Shell artifact is added to the offline image and a new ISO is built and tested.
