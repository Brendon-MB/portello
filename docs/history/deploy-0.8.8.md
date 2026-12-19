> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.8 Public Beta — PowerShell Commands

The complete patch targets the corrected **0.8.7 Public Beta** source. Apply it in the development Git checkout. Do not reapply older patches. These commands publish a commit with the consistent title **Release Portello 0.8.8 Public Beta**; the existing workflow uses that commit title for its run.

## Apply, commit and push

Save the patch in your Downloads folder. The commands recognise both the profile Downloads folder and `D:\Downloads` used in earlier releases.

```powershell
$ErrorActionPreference = 'Stop'
Set-Location "$HOME\portello-development" -ErrorAction Stop
git status
if ($LASTEXITCODE -ne 0) { throw 'Not in the repository.' }
if (git status --porcelain) { throw 'Working tree is not clean; stop before applying the patch.' }
git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw 'Pull failed; stop here.' }
$patch = @("$HOME\Downloads\portello-0.8.8-complete.patch", 'D:\Downloads\portello-0.8.8-complete.patch') | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $patch) { throw 'The 0.8.8 patch was not found in either Downloads folder.' }
git apply --check $patch
if ($LASTEXITCODE -ne 0) { throw 'Patch check failed; stop here.' }
git apply $patch
if ($LASTEXITCODE -ne 0) { throw 'Patch failed; stop here.' }
git diff --check
if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed; stop here.' }
git status
git add .
if ($LASTEXITCODE -ne 0) { throw 'Staging failed; stop here.' }
git commit -m "Release Portello 0.8.8 Public Beta"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed; stop here.' }
git push origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed; stop here.' }
```

Wait for **Release Portello 0.8.8 Public Beta** in GitHub Actions to finish successfully before updating containers. Main publishes the `edge` image; these commands do not create a stable release tag or a version-tagged image.

## Update the existing Compose deployment

Run this section from the deployment's existing Compose directory. Keep its existing project, additional `-f`/`-p` options, `.env`, secret key, public URL and persistent volume. Do not run `down -v`.

```powershell
$ErrorActionPreference = 'Stop'
$env:PORTELLO_IMAGE = 'ghcr.io/brendon-mb/portello:edge'
docker compose pull portello
if ($LASTEXITCODE -ne 0) { throw 'Image pull failed; existing deployment is unchanged.' }
$backup = Join-Path (Get-Location) ('backup-portello-0.8.7-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup | Out-Null
docker compose stop portello
if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
docker compose cp portello:/data "$backup\data"
if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Backup failed; previous container restarted.' }
docker compose up -d --no-build --wait portello
if ($LASTEXITCODE -ne 0) { throw 'Startup failed; inspect container logs.' }
docker compose exec -T portello python -c "from app.release import VERSION; assert VERSION == '0.8.8', VERSION; print('Portello ' + VERSION + ' Public Beta')"
if ($LASTEXITCODE -ne 0) { throw 'The running image is not 0.8.8.' }
docker compose logs --tail 100 portello
```

Migration **0041** converts supported saved placeholders to braces. It retains templates, users and verification flags. It does not run the completed one-time mailbox or newsletter-testing cleanups. Keep the old image and backup until review is complete. Roll back the image and data together, not the image alone.

## Local Docker build alternative

```powershell
Set-Location "$HOME\portello-development"
.\Build-0.8.8.ps1
```

This builds/verifies `portello:0.8.8` without replacing the running deployment. The isolated demo Compose file builds locally; from its existing separate project, back up its data and use its normal `docker compose -f compose.demo.yaml up -d --build --wait` command. Preserve any explicit verification policy. Do not mix demo volumes with production.

Review [0.8.8 checklist](review-0.8.8.md) after deployment. Newsletter blocks still require user evaluation; delivery and scheduling are not enabled by this release.
