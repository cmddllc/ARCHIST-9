# Add the self-contained ARCHIST Shell preview to an offline Windows image.
# This intentionally does NOT replace Explorer or change Winlogon shell settings.
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Container })]
    [string]$MountPath,

    [Parameter(Mandatory = $true)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Container })]
    [string]$PublishPath
)

$ErrorActionPreference = 'Stop'

$mount = (Resolve-Path -LiteralPath $MountPath).Path
$publish = (Resolve-Path -LiteralPath $PublishPath).Path
$windows = Join-Path $mount 'Windows'
$sourceExe = Join-Path $publish 'Archist.Shell.exe'

if (-not (Test-Path -LiteralPath $windows -PathType Container)) {
    throw "MountPath does not look like an offline Windows image (missing Windows folder): $mount"
}
if (-not (Test-Path -LiteralPath $sourceExe -PathType Leaf)) {
    throw "Published Archist.Shell.exe not found in PublishPath: $publish"
}
$runtimeConfig = Join-Path $publish 'Archist.Shell.runtimeconfig.json'
if (-not (Test-Path -LiteralPath $runtimeConfig -PathType Leaf)) {
    throw "PublishPath is incomplete (missing runtimeconfig): $runtimeConfig"
}

$destination = Join-Path $windows 'Program Files\ARCHIST\Shell'
$programs = Join-Path $windows 'ProgramData\Microsoft\Windows\Start Menu\Programs\ARCHIST'
$shortcut = Join-Path $programs 'ARCHIST Shell Preview.lnk'

if ($PSCmdlet.ShouldProcess($destination, 'Copy self-contained ARCHIST Shell files')) {
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    Copy-Item -Path (Join-Path $publish '*') -Destination $destination -Recurse -Force
}
if ($PSCmdlet.ShouldProcess($shortcut, 'Create Start Menu shortcut')) {
    New-Item -ItemType Directory -Path $programs -Force | Out-Null
    $shell = New-Object -ComObject WScript.Shell
    $link = $shell.CreateShortcut($shortcut)
    $link.TargetPath = Join-Path $destination 'Archist.Shell.exe'
    $link.WorkingDirectory = $destination
    $link.Description = 'Launch ARCHIST Shell Preview'
    $link.Save()
}

Write-Host 'ARCHIST Shell files added to the offline image.' -ForegroundColor Green
Write-Host "Application: $destination"
Write-Host "Start Menu shortcut: $shortcut"
Write-Host 'Explorer remains the default Windows shell. Launch ARCHIST Shell manually for safe testing.'
