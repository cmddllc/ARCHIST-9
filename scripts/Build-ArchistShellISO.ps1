[CmdletBinding()]
param(
    [string]$MountPath = "D:\Build\ARCHIST-9-Mount",
    [string]$IsoRoot = "D:\Build\ARCHIST-9-ISO-Staging",
    [string]$OutputIso = "D:\Build\ARCHIST-9-Shell.iso"
)

$ErrorActionPreference = "Stop"

function Assert-LastExitCode([string]$Operation) {
    if ($LASTEXITCODE -ne 0) {
        throw "$Operation failed with exit code $LASTEXITCODE."
    }
}

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Run this script from an Administrator PowerShell window."
}

if (-not (Test-Path (Join-Path $MountPath "Windows\System32"))) {
    throw "Mounted Windows image not found at '$MountPath'. Mount install.wim there first."
}
if (-not (Test-Path (Join-Path $IsoRoot "sources\install.wim"))) {
    throw "ISO staging folder is incomplete: sources\install.wim was not found under '$IsoRoot'."
}

$artifactZip = Join-Path $PSScriptRoot "ARCHIST-Shell-Win-x64-SelfContained.zip"
if (-not (Test-Path $artifactZip)) {
    throw "Place ARCHIST-Shell-Win-x64-SelfContained.zip beside this script."
}

$temp = Join-Path $env:TEMP ("ARCHIST-Shell-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Expand-Archive -LiteralPath $artifactZip -DestinationPath $temp -Force
    $exe = Get-ChildItem -LiteralPath $temp -Filter "Archist.Shell.exe" -Recurse | Select-Object -First 1
    if (-not $exe) { throw "Archist.Shell.exe is missing from the downloaded build artifact." }
    $publishPath = $exe.Directory.FullName
    if (-not (Test-Path (Join-Path $publishPath "Archist.Shell.runtimeconfig.json"))) {
        throw "The self-contained Shell runtime configuration file is missing."
    }

    $destination = Join-Path $MountPath "Program Files\ARCHIST\Shell"
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    Copy-Item -Path (Join-Path $publishPath "*") -Destination $destination -Recurse -Force

    $startMenu = Join-Path $MountPath "ProgramData\Microsoft\Windows\Start Menu\Programs\ARCHIST"
    New-Item -ItemType Directory -Path $startMenu -Force | Out-Null
    $shortcutPath = Join-Path $startMenu "ARCHIST Shell Preview.lnk"
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = Join-Path $destination "Archist.Shell.exe"
    $shortcut.WorkingDirectory = $destination
    $shortcut.Description = "ARCHIST Shell Preview"
    $shortcut.Save()

    Write-Host "ARCHIST Shell files and Start Menu shortcut added." -ForegroundColor Green
    Write-Host "Committing the offline Windows image..."
    & dism.exe /Unmount-Image "/MountDir:$MountPath" /Commit
    Assert-LastExitCode "DISM image commit"

    $oscdimg = "C:\Program Files (x86)\Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe"
    if (-not (Test-Path $oscdimg)) {
        throw "oscdimg.exe not found. Install the Windows ADK Deployment Tools."
    }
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
    Write-Host "Note: Explorer remains the default Windows shell; ARCHIST Shell is available from the Start Menu."
}
finally {
    Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
}