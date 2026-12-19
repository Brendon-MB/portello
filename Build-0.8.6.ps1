[CmdletBinding()]
param([string]$Image = 'portello:0.8.6')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath 'Dockerfile')) { throw 'Run this script from the extracted Portello source folder.' }
    & docker version
    if ($LASTEXITCODE -ne 0) { throw 'Docker Desktop must be running.' }
    & docker build --pull --tag $Image --label 'org.opencontainers.image.version=0.8.6' .
    if ($LASTEXITCODE -ne 0) { throw 'Container build failed. The existing deployment has not been changed.' }
    & docker run --rm --entrypoint python $Image -c "from app.release import VERSION; assert VERSION == '0.8.6', VERSION; print('Verified Portello ' + VERSION)"
    if ($LASTEXITCODE -ne 0) { throw 'Image version verification failed.' }
    Write-Host "Built and verified $Image. Follow docs/deploy-0.8.6.md to back up and upgrade your existing deployment."
} finally {
    Pop-Location
}
