# ARCHIST Shell Preview 0.1.0

This is the first native WPF shell prototype for ARCHIST-9. It is a normal desktop application, not a replacement for Windows Explorer yet.

## Requirements
- Windows 10 or Windows 11 x64
- .NET 8 SDK (Windows Desktop development workload / WPF targeting pack)
- Visual Studio 2022 or the .NET CLI

## Build
Open PowerShell in the repository root:

```powershell
dotnet --info
dotnet build .\shell\Archist.Shell\Archist.Shell.csproj -c Release
```

The executable is produced under:

```text
shell\Archist.Shell\bin\Release\net8.0-windows\Archist.Shell.exe
```

## Run safely
Run the EXE from the normal Windows desktop first. Explorer remains the active Windows shell, so you can close ARCHIST Shell Preview normally and recover without changing Winlogon settings.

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
- Setup branding or integration into the generated ISO

Do not replace the Windows shell or install this into the ISO until the app has built and been tested in a VM. The current ISO remains a branded Windows baseline.
