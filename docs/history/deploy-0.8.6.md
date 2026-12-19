> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Deploy Portello 0.8.6

This is the consolidated release source. It includes the original 0.8.6 changes and all subsequent changes requested in this conversation. The complete patch targets the uploaded 0.8.5 source. Do not apply the older individual 0.8.6 patches on top of this package.

## Build on Windows with Docker Desktop

Extract the source archive to a new folder and run PowerShell there:

```powershell
.\Build-0.8.6.ps1
```

This builds `portello:0.8.6` locally and verifies its embedded version. It does not change a running container. If PowerShell policy prevents running local scripts, run the equivalent commands directly:

```powershell
docker build --pull --tag portello:0.8.6 --label org.opencontainers.image.version=0.8.6 .
docker run --rm --entrypoint python portello:0.8.6 -c "from app.release import VERSION; assert VERSION == '0.8.6'; print(VERSION)"
```

## Upgrade the existing Compose deployment

Use the existing deployment directory and its `.env`, Compose project name and data-volume settings. Do not create a replacement production volume. Apply the complete patch to a clean matching 0.8.5 checkout, or copy the release source into a separate checkout while retaining the deployment configuration outside it.

After the new image has built, stop the old container and copy its complete data directory. Run these commands in the existing Compose deployment directory; retain any additional Compose `-f` or project options you normally use.

```powershell
$backup = Join-Path (Get-Location) ('backup-portello-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup | Out-Null
docker compose stop portello
if ($LASTEXITCODE -ne 0) { throw 'Stop failed; upgrade halted.' }
docker compose cp portello:/data "$backup/data"
if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Backup failed; upgrade halted.' }
$env:PORTELLO_IMAGE = 'portello:0.8.6'
docker compose up -d --no-build --pull never --wait
if ($LASTEXITCODE -ne 0) { throw 'Upgrade did not become healthy. Inspect logs before continuing.' }
docker compose logs --tail 100 portello
```

Save the chosen image in your existing `.env` after validation so later Compose commands use the same image. Preserve the existing secret key, public URL, trusted proxies, ports and `PORTELLO_DATA_VOLUME`.

Startup runs migration 0039. Forced email verification defaults to On. Existing accounts must confirm once because older versions did not keep reliable confirmation state. The administrator can still open Email settings to configure SMTP or turn the new policy off.

## Check after startup

- Confirm the portal displays 0.8.6, the container is healthy and migration completed.
- In Administration → Email, check General email settings above Email templates and save the verification policy you want.
- Test a user without a confirmed email: normal portal access must require confirmation when On, and resume after confirming the email link. Toggle Off and On to verify the policy persists.
- Check email editor badges, palette heading and variable hint; test a template save and a test email.
- Check account password wording and requirement placement, regular-weight maintenance badges, builder desktop/tablet/phone switching and detailed activity entries.

## Roll back

Stop the upgraded container. Restore the complete pre-upgrade data backup to the original data volume, then restart the previously used image with the original configuration. Do not run an older image against the migrated production data as a substitute for restoring the backup. The backup contains account data and secrets; retain it privately.

## Publish through GitHub instead

Commit the complete release source in `Brendon-MB/portello`. The existing workflow verifies the application and isolated Compose smoke before publishing AMD64/ARM64 images. A new version on main publishes the stable version and latest manifest. After the workflow succeeds, use `ghcr.io/brendon-mb/portello:0.8.6` in the existing deployment and follow the same backup and upgrade sequence, using `docker compose pull portello` rather than the local build.

No GHCR image was built or published from this workspace. Docker is unavailable here and GitHub is not authenticated. The source build and production deployment must complete on Docker Desktop or GitHub Actions.
