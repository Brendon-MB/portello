[CmdletBinding()]
param([string]$Image = '')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Push-Location $PSScriptRoot
try {
    $release = Get-Content -LiteralPath 'app/release.py' -Raw
    if ($release -notmatch "(?m)^VERSION = '(\d+\.\d+\.\d+)'\r?$") { throw 'Cannot read the Portello version.' }
    $version = $Matches[1]
    if (-not $Image) { $Image = "portello:$version" }
    & docker version
    if ($LASTEXITCODE -ne 0) { throw 'Docker Desktop must be running.' }
    & docker build --pull --tag $Image --label "org.opencontainers.image.version=$version" .
    if ($LASTEXITCODE -ne 0) { throw 'Container build failed. The existing deployment has not been changed.' }
    & docker run --rm --entrypoint python $Image -c "from app.release import VERSION; assert VERSION == '$version', VERSION; print('Verified Portello ' + VERSION)"
    if ($LASTEXITCODE -ne 0) { throw 'Image version verification failed.' }
    Write-Host "Built and verified $Image. Follow UPGRADING.md before upgrading an existing deployment."
} finally {
    Pop-Location
}
