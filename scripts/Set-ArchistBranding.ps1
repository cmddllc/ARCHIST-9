[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateScript({ Test-Path $_ -PathType Container })]
    [string]$MountPath,

    [string]$LogoPath = (Join-Path $PSScriptRoot '..\assets\archist-logo.svg')
)

$ErrorActionPreference = 'Stop'
$windowsPath = Join-Path (Resolve-Path $MountPath).Path 'Windows'
$softwareHive = Join-Path $windowsPath 'System32\config\SOFTWARE'
if (-not (Test-Path $softwareHive -PathType Leaf)) {
    throw "No offline Windows SOFTWARE hive found under: $MountPath"
}
if (-not (Test-Path $LogoPath -PathType Leaf)) {
    throw "Logo asset not found: $LogoPath"
}

$targetLogoDir = Join-Path $windowsPath 'System32\oobe\info'
New-Item -ItemType Directory -Path $targetLogoDir -Force | Out-Null
$targetLogo = Join-Path $targetLogoDir 'ARCHIST-logo.svg'
Copy-Item -LiteralPath $LogoPath -Destination $targetLogo -Force

$mountName = 'ARCHIST_SOFTWARE'
$hiveLoaded = $false
try {
    & reg.exe load "HKLM\$mountName" $softwareHive | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not load the offline SOFTWARE registry hive.' }
    $hiveLoaded = $true

    $oemKey = "Registry::HKEY_LOCAL_MACHINE\$mountName\Microsoft\Windows\CurrentVersion\OEMInformation"
    New-Item -Path $oemKey -Force | Out-Null
    New-ItemProperty -Path $oemKey -Name Manufacturer -Value 'ARCHIST' -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $oemKey -Name Model -Value 'ARCHIST-9' -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $oemKey -Name SupportProvider -Value 'ARCHIST Support' -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $oemKey -Name SupportURL -Value 'https://github.com/cmddllc/ARCHIST-9' -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $oemKey -Name Logo -Value $targetLogo -PropertyType String -Force | Out-Null

    $brandKey = "Registry::HKEY_LOCAL_MACHINE\$mountName\SOFTWARE\ARCHIST"
    New-Item -Path $brandKey -Force | Out-Null
    New-ItemProperty -Path $brandKey -Name Edition -Value 'ARCHIST-9' -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $brandKey -Name BrandingVersion -Value '0.1.0' -PropertyType String -Force | Out-Null
}
finally {
    if ($hiveLoaded) {
        [gc]::Collect()
        [gc]::WaitForPendingFinalizers()
        & reg.exe unload "HKLM\$mountName" | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Warning 'Registry hive unload failed. Reboot before servicing this image again.' }
    }
}

Write-Host 'ARCHIST offline OEM branding applied.' -ForegroundColor Green
Write-Host "Logo copied to: $targetLogo"
Write-Host 'Note: Windows boot animation/logo and Setup UI branding are not replaced by this script.'
