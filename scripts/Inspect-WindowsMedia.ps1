# Inspect Windows installation media for ARCHIST-9
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$MediaPath = (Get-Location).Path
)

$ErrorActionPreference = 'Stop'
$media = (Resolve-Path -LiteralPath $MediaPath).Path
$sources = Join-Path $media 'sources'
$images = @(
    (Join-Path $sources 'install.esd'),
    (Join-Path $sources 'install.wim')
) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf }

if (-not $images) {
    throw "No sources\install.esd or sources\install.wim found under: $media"
}

$dism = Join-Path $env:SystemRoot 'System32\dism.exe'
if (-not (Test-Path -LiteralPath $dism)) {
    throw "DISM was not found at: $dism"
}

Write-Host "ARCHIST-9 Windows media inspection" -ForegroundColor Cyan
Write-Host "Media: $media"
foreach ($image in $images) {
    Write-Host "`nImage: $image" -ForegroundColor Yellow
    & $dism /English /Get-WimInfo "/WimFile:$image"
    if ($LASTEXITCODE -ne 0) {
        throw "DISM failed while inspecting $image (exit code $LASTEXITCODE)."
    }
}
