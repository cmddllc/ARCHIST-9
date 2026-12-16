# Prepare a baseline ARCHIST-9 Windows ISO from complete Windows installation media.
# This does not modify Windows system files or create a custom desktop yet.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$MediaPath,

    [Parameter(Mandatory = $true)]
    [string]$OutputIso,

    [int]$ImageIndex = 0,

    [string]$OscdimgPath = ''
)

$ErrorActionPreference = 'Stop'

function Invoke-Native {
    param([string]$FilePath, [string[]]$Arguments)
    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$FilePath failed with exit code $LASTEXITCODE."
    }
}

$media = (Resolve-Path -LiteralPath $MediaPath).Path
$output = [System.IO.Path]::GetFullPath($OutputIso)
$sources = Join-Path $media 'sources'
$esd = Join-Path $sources 'install.esd'
$wim = Join-Path $sources 'install.wim'
$bootWim = Join-Path $sources 'boot.wim'
$bootEtfs = Join-Path $media 'boot\etfsboot.com'
$bootEfi = Join-Path $media 'efi\microsoft\boot\efisys.bin'
$dism = Join-Path $env:SystemRoot 'System32\dism.exe'

if (-not (Test-Path -LiteralPath $dism)) { throw "DISM not found: $dism" }
if (-not (Test-Path -LiteralPath $sources -PathType Container)) { throw "Missing sources directory: $sources" }
if (-not (Test-Path -LiteralPath $bootWim -PathType Leaf)) { throw "Missing Windows Setup boot image: $bootWim. Complete Windows media is required; a bootable ISO cannot be built without boot.wim." }
if (-not (Test-Path -LiteralPath $bootEtfs -PathType Leaf)) { throw "Missing BIOS boot image: $bootEtfs" }
if (-not (Test-Path -LiteralPath $bootEfi -PathType Leaf)) { throw "Missing UEFI boot image: $bootEfi" }
if ((Test-Path -LiteralPath $esd) -eq (Test-Path -LiteralPath $wim)) {
    throw 'Media must contain exactly one of sources\install.esd or sources\install.wim.'
}
if ($ImageIndex -lt 0) { throw 'ImageIndex must be zero or a positive DISM image index.' }

if ([string]::IsNullOrWhiteSpace($OscdimgPath)) {
    $kits = @(
        (Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe'),
        (Join-Path ${env:ProgramFiles} 'Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe')
    )
    $OscdimgPath = $kits | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if (-not $OscdimgPath -or -not (Test-Path -LiteralPath $OscdimgPath -PathType Leaf)) {
    throw 'oscdimg.exe not found. Install Windows ADK Deployment Tools or pass -OscdimgPath.'
}

$outputDirectory = Split-Path -Parent $output
if (-not (Test-Path -LiteralPath $outputDirectory)) {
    New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
}
$stage = Join-Path $outputDirectory 'ARCHIST-9-ISO-Staging'
if (([System.IO.Path]::GetFullPath($stage)).StartsWith($media, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Output staging directory must not be inside the source media directory.'
}
if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage -Force | Out-Null

Write-Host 'Copying Windows setup media...' -ForegroundColor Cyan
& robocopy.exe $media $stage /E /COPY:DAT /DCOPY:DAT /R:2 /W:2 /XF install.esd install.wim /XD '$RECYCLE.BIN' 'System Volume Information'
$robocopyCode = $LASTEXITCODE
if ($robocopyCode -ge 8) { throw "Robocopy failed with exit code $robocopyCode." }

$stageSources = Join-Path $stage 'sources'
New-Item -ItemType Directory -Path $stageSources -Force | Out-Null
$destinationWim = Join-Path $stageSources 'install.wim'

if (Test-Path -LiteralPath $esd) {
    if ($ImageIndex -eq 0) {
        throw 'For install.esd, specify -ImageIndex after checking available editions with Inspect-WindowsMedia.ps1.'
    }
    Write-Host "Exporting ESD image index $ImageIndex to install.wim..." -ForegroundColor Cyan
    Invoke-Native -FilePath $dism -Arguments @('/Export-Image', "/SourceImageFile:$esd", "/SourceIndex:$ImageIndex", "/DestinationImageFile:$destinationWim", '/Compress:max', '/CheckIntegrity')
} else {
    Write-Host 'Copying existing install.wim...' -ForegroundColor Cyan
    Copy-Item -LiteralPath $wim -Destination $destinationWim
}

if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output -Force }
$bootData = "-bootdata:2#p0,e,b$bootEtfs#pEF,e,b$bootEfi"
Write-Host 'Creating BIOS + UEFI bootable ISO...' -ForegroundColor Cyan
Invoke-Native -FilePath $OscdimgPath -Arguments @('-m', '-o', '-u2', '-udfver102', $bootData, $stage, $output)

Write-Host "Baseline ISO created: $output" -ForegroundColor Green
Write-Host 'Next: boot-test this baseline ISO in a virtual machine before applying ARCHIST-9 customizations.'
