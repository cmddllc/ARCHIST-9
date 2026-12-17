[CmdletBinding()]
param(
    [string]$MountPath = "D:\Build\ARCHIST-9-Mount",
    [string]$IsoRoot = "D:\Build\ARCHIST-9-ISO-Staging",
    [string]$OutputIso = "D:\Build\ARCHIST-9-Shell.iso"
)

$ErrorActionPreference = "Stop"

function Assert-LastExitCode([string]$Operation) {
    if ($LASTEXITCODE -ne 0) { throw "$Operation failed with exit code $LASTEXITCODE." }
}

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Run this script from an Administrator PowerShell window."
}

$installWim = Join-Path $IsoRoot "sources\install.wim"
if (-not (Test-Path $installWim)) { throw "ISO staging folder is incomplete: '$installWim' was not found." }

$artifactZip = Join-Path $PSScriptRoot "ARCHIST-Shell-Win-x64-SelfContained.zip"
if (-not (Test-Path $artifactZip)) { throw "The Shell artifact ZIP must be beside this script." }

New-Item -ItemType Directory -Path $MountPath -Force | Out-Null
$mountedWindows = Join-Path $MountPath "Windows\System32"
if (-not (Test-Path $mountedWindows)) {
    Write-Host "Mounting Windows Pro image (WIM index 1)..."
    & dism.exe /Mount-Image "/ImageFile:$installWim" /Index:1 "/MountDir:$MountPath"
    Assert-LastExitCode "DISM image mount"
}
if (-not (Test-Path $mountedWindows)) { throw "Windows image did not mount correctly at '$MountPath'." }

$temp = Join-Path $env:TEMP ("ARCHIST-Shell-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Expand-Archive -LiteralPath $artifactZip -DestinationPath $temp -Force
    $exe = Get-ChildItem -LiteralPath $temp -Filter "Archist.Shell.exe" -Recurse | Select-Object -First 1
    if (-not $exe) { throw "Archist.Shell.exe is missing from the downloaded build artifact." }
    $publishPath = $exe.Directory.FullName
    if (-not (Test-Path (Join-Path $publishPath "Archist.Shell.runtimeconfig.json"))) {
        throw "The Shell runtime configuration file is missing."
    }

    $destination = Join-Path $MountPath "Program Files\ARCHIST\Shell"
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    Copy-Item -Path (Join-Path $publishPath "*") -Destination $destination -Recurse -Force

    $shellExe = Join-Path $destination "Archist.Shell.exe"
    $wsh = New-Object -ComObject WScript.Shell

    $startMenu = Join-Path $MountPath "ProgramData\Microsoft\Windows\Start Menu\Programs\ARCHIST"
    New-Item -ItemType Directory -Path $startMenu -Force | Out-Null
    $startMenuShortcut = $wsh.CreateShortcut((Join-Path $startMenu "ARCHIST Shell Preview.lnk"))
    $startMenuShortcut.TargetPath = $shellExe
    $startMenuShortcut.WorkingDirectory = $destination
    $startMenuShortcut.Description = "Launch ARCHIST Shell Preview"
    $startMenuShortcut.Save()

    # Safe first-run integration: launch after sign-in while retaining Explorer as recovery.
    $startup = Join-Path $MountPath "ProgramData\Microsoft\Windows\Start Menu\Programs\Startup"
    New-Item -ItemType Directory -Path $startup -Force | Out-Null
    $startupShortcut = $wsh.CreateShortcut((Join-Path $startup "ARCHIST Shell Preview.lnk"))
    $startupShortcut.TargetPath = $shellExe
    $startupShortcut.WorkingDirectory = $destination
    $startupShortcut.Description = "Start ARCHIST Shell after Windows sign-in"
    $startupShortcut.Save()

    Write-Host "ARCHIST Shell files, Start Menu shortcut, and safe sign-in startup shortcut added." -ForegroundColor Green
    Write-Host "Explorer is intentionally retained as the recovery desktop."
    Write-Host "Committing the offline Windows image..."
    & dism.exe /Unmount-Image "/MountDir:$MountPath" /Commit
    Assert-LastExitCode "DISM image commit"

    $oscdimg = "C:\Program Files (x86)\Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe"
    if (-not (Test-Path $oscdimg)) { throw "oscdimg.exe not found. Install the Windows ADK Deployment Tools." }
    $biosBoot = Join-Path $IsoRoot "boot\etfsboot.com"
    $uefiBoot = Join-Path $IsoRoot "efi\microsoft\boot\efisys.bin"
    if (-not (Test-Path $biosBoot)) { throw "BIOS boot file missing: $biosBoot" }
    if (-not (Test-Path $uefiBoot)) { throw "UEFI boot file missing: $uefiBoot" }

    $outputDirectory = Split-Path -Parent $OutputIso
    if ($outputDirectory) { New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null }
    $bootData = "-bootdata:2#p0,e,b$biosBoot#pEF,e,b$uefiBoot"
    & $oscdimg -m -o -u2 -udfver102 $bootData $IsoRoot $OutputIso
    Assert-LastExitCode "ISO creation"

    $file = Get-Item -LiteralPath $OutputIso
    Write-Host ""
    Write-Host "ARCHIST Shell ISO created: $($file.FullName)" -ForegroundColor Green
    Write-Host ("Size: {0:N2} GB" -f ($file.Length / 1GB))
    Write-Host "ARCHIST Shell will launch after sign-in; Explorer remains available as recovery."
}
finally {
    Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
}