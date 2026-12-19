> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Prepare Portello 0.8.7 for testing

The patch targets the deployed 0.8.6 source (the release applied and committed as `68aabff` on GitHub). Apply it in the existing development checkout, not the demo deployment folder. It contains all pending changes and the newsletter preview. Do not reapply the 0.8.6 patch.

## Apply and publish the testing build

Save the patch in `D:\Downloads`, then use PowerShell:

```powershell
Set-Location "C:\Users\Brendon\portello-development"
git status
if ($LASTEXITCODE -ne 0) { throw 'Not in the repository.' }
if (git status --porcelain) { throw 'Working tree is not clean; stop before applying the patch.' }
git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw 'Pull failed; stop here.' }
git apply --check "D:\Downloads\portello-0.8.7-complete.patch"
if ($LASTEXITCODE -ne 0) { throw 'Patch check failed; stop here.' }
git apply "D:\Downloads\portello-0.8.7-complete.patch"
if ($LASTEXITCODE -ne 0) { throw 'Patch failed; stop here.' }
git diff --check
if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed; stop here.' }
git status
git add .
if ($LASTEXITCODE -ne 0) { throw 'Staging failed; stop here.' }
git commit -m "Release Portello 0.8.7 Public Beta"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed; stop here.' }
git push origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed; stop here.' }
```

The existing GitHub Actions workflow tests the commit, runs its Docker smoke and publishes the `edge` testing image. Main alone does not publish the `0.8.7` version tag. Wait for Actions to finish successfully before pulling. No stable release tag is created by these commands.

## Local Docker Desktop alternative

From the development checkout:

```powershell
.\Build-0.8.7.ps1
```

This builds and verifies `portello:0.8.7`; it does not replace running containers. PowerShell and Docker execution are validated by your machine/CI, not by the patch alone.

## Upgrade an existing isolated test deployment

Run from its existing Compose directory and preserve the existing project, `.env` and data-volume settings. Keep the demo separate from production. Back up the complete stopped test data volume before migration 0040. For the normal Compose image setting, use the following pattern; retain any additional Compose `-f` or `-p` options used by that deployment.

```powershell
$backup = Join-Path (Get-Location) ('backup-portello-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup | Out-Null
docker compose stop portello
if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
docker compose cp portello:/data "$backup/data"
if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Backup failed.' }
$env:PORTELLO_IMAGE = 'ghcr.io/brendon-mb/portello:edge'
docker compose pull portello
if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Image pull failed.' }
docker compose up -d --no-build --wait portello
if ($LASTEXITCODE -ne 0) { throw 'Startup failed; inspect logs.' }
docker compose logs --tail 100 portello
```

The dedicated `compose.demo.yaml` builds its image locally. Use its existing project and volumes with `docker compose -f compose.demo.yaml up -d --build --wait` after backing them up. It explicitly sets `PORTELLO_DEMO=true`, which makes verification default off when there is no saved policy. An explicitly saved setting is preserved.

Confirm 0.8.7, migration success and the checks in `docs/review-0.8.7.md`. Roll back with the previous image and the pre-upgrade data backup together. Do not use an old image with the migrated database.
