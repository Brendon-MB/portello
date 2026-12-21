> Archived 0.2.2 release instructions. For the current release use [review-0.2.3.md](../review-0.2.3.md) and [UPGRADING.md](../../UPGRADING.md).

# Portello 0.2.2 Public Beta — Review Notes and PowerShell Commands

This release contains **all changes since former 0.8.7**, including the former 0.8.8 changes and subsequent review fixes. The patch applies to the **former 0.8.8 source checkout** currently used for review. It is not another copy of the 0.8.8 patch.

## Version Sequence

| Former beta | Corrected Portello history |
| --- | --- |
| 0.8.0–0.8.6 | 0.1.0–0.1.6 |
| 0.8.7 — newsletters introduced | 0.2.0 |
| 0.8.8 | 0.2.1 |
| This release | **0.2.2 Public Beta** |

Historical dates and changes are preserved. Gatearr/fork history is retained separately; migration revisions stay unchanged. Old beta tags cached by the update checker do not appear as newer updates after the reset. Historical renumbered entries are not linked to GitHub tags that were never published.

## What to Check

### Newsletter Navigation and Saved Templates

- [ ] Newsletters appears between Email and Maintenance. Its landing page contains Admin News Templates and Media News Templates panels with saved-template buttons.
- [ ] Admin News and Media News submenu items open their respective editors. Email settings no longer contain the old newsletter section.
- [ ] Create, rename, save and reopen a template. Saved/unsaved/error badges accurately reflect its state; undo/redo works.
- [ ] Delete a disposable saved template: confirmation identifies it, Cancel leaves it intact, and deletion stays red with **Deleting… / Deleted** feedback. Ordinary save feedback still uses Saving… / Saved.
- [ ] No previously removed test drafts reappear. This build does not repeat the earlier one-time cleanup.

### Newsletter Email Canvas and Block Settings

- [ ] Edit presents a white email canvas rather than dark page-builder summary cards. Template Name, Preview Recipient and Preview Data align at the top.
- [ ] Heading, Text, Image, Logo, Button, Divider and Spacing entries have icons. Tracearr data entries use the Tracearr icon.
- [ ] Logo inserts the configured site logo; Image offers upload controls. Image description, width and alignment survive save/reopen and Message Preview.
- [ ] Selecting a block opens its settings on the right. Move Up/Down, Duplicate and Delete stay in that inspector. Dragging blocks changes their order.
- [ ] Test desktop and phone widths. Check canvas sizing, content clipping, selection outlines and page overflow.
- [ ] Message Preview substitutes the preview recipient and variables; Edit retains the literal `{variable_name}` tokens. Saving does not send a newsletter.

### Text Formatting — Email and Newsletter Editors

- [ ] Test bold, italic, underline, font sizes, lists, alignment, selected-text colour and variable insertion. Reopen the saved template and confirm formatting persists.
- [ ] Select bold/italic/underlined text: matching toolbar buttons show the active state. Select differently formatted text and check mixed states.
- [ ] Select coloured text: the swatch and HEX field reflect its colour. Select text with different colours: the control indicates a mixed selection.
- [ ] Selecting text alone must not mark a saved template as changed. Applying formatting must mark it changed.
- [ ] HEX editing does not have an inner button-like blue border. Its surrounding colour control still indicates keyboard focus.
- [ ] **Block Text Colour** sets the block default. Toolbar colour affects selected text; an existing explicit inline colour overrides the block default. Check both independently.
- [ ] Page-builder and device-guide rich-text controls still work after the shared-toolbar changes.

### Live Tracearr Data and Artwork

- [ ] Preview movie and series rankings using live data for the configured server. Compare the overall ranking to Tracearr for the same period, server and filters.
- [ ] Test top 5 and top 10, seven-day and thirty-day periods, and personal versus overall scope where offered.
- [ ] Check movie and series portrait covers, recently added album square covers and artist images. Repeated covers should not require repeated identical fetches in one preview.
- [ ] Check a recipient with library restrictions and one without statistics consent: their restricted/personal information must not leak through previews or cached results.
- [ ] If a data block or image cannot load, its warning identifies the affected block while healthy blocks remain visible. Live mode must not silently substitute sample rankings.
- [ ] Recent successful aggregates are cached for 60 seconds. During temporary API failures, eligible cached aggregates under ten minutes old are explicitly labelled with their timestamp; authentication/identity/consent errors do not use that fallback.
- [ ] Change the recipient or template while a slow preview is loading: an older response must not overwrite the newer selection. Duplicate preview clicks are disabled while loading.
- [ ] Check artist name, image, caption and track-play count in Your Activity: no missing name or overlapping lines. Artist rankings use album artist; compilation exclusions remain configurable.

Recently Added Albums is library-addition data, not album listening history. Artist rankings may include compilation album artists when exclusion is disabled. Newsletters remain **save/preview only**; manual sends, routine scheduling and subscriber controls are future work.

### Users, Account, Groups, Variables and Logs

- [ ] User headings read USER, ROLE, STATUS, EMAIL, VERIFIED and API SYNCH. Headings are centred and the VERIFIED badges match Edit User. No invitation column or its buttons remain.
- [ ] Admin email changes remain available by opening a username. Existing verification flags survive the upgrade; completed mailbox restoration is not repeated.
- [ ] Account email/password panels have matching heights, the same brief text colour and appropriate spacing below password requirements. Email brief wording uses the agreed comma.
- [ ] General Email Settings puts forced verification and link lifetime on the same row on desktop; mobile remains usable. Check the saved policy and link lifetime were retained.
- [ ] Group Settings and Group Language match in size, permission guidance sits below the tabs, Emby accordions share the Seerr-style outer panel, and all permission accordions start closed.
- [ ] Custom application and group deletion still require confirmation. The group warning explains inherited-permission effects. Cancel must not delete anything.
- [ ] General, User and Admin log Action headings align left with their contents; other requested columns remain centred. User/admin entries retain IP information and meaningful action details. Email retention guidance appears when selecting the Email tab.
- [ ] `/admin/variables` remains administrator-only, uses Title Case panel headings and documents brace syntax consistently. Series/season variables are in their newsletter/notification context; maintenance uses `{maintenance_title}` and `{maintenance_reason}`.
- [ ] Existing email template tests and Classic Outlook logo/button rendering remain correct. Check an actual received email as well as the in-browser preview. SMTP acceptance alone is not proof of inbox delivery.

### Clean Build and Version Display

- [ ] Portal displays **0.2.2 Public Beta** and its release history contains the corrected Portello 0.1 and 0.2 series.
- [ ] Old `Build-0.8.6.ps1`, `Build-0.8.7.ps1`, `Build-0.8.8.ps1` and the completed repository-creation helper are absent. `Build.ps1` reads the current version automatically.
- [ ] Superseded release/development notes are under `docs/history`; current instructions are in UPGRADING.md and this checklist.
- [ ] Image contents exclude docs, tests, host build scripts, environment examples and development review tools. Required licence notices and migrations remain.
- [ ] Existing branding, uploads, pages, service links, users, groups, sessions and verification policy remain usable. There is no data reset.

## Apply the Patch, Commit and Push

Save `portello-0.2.2-complete.patch` in Downloads. Run this complete block in PowerShell. It recognises both profile Downloads and `D:\Downloads`. Keep the consistent commit title exactly as shown. No history rewrite or force push is required.

```powershell
$ErrorActionPreference = 'Stop'
Set-Location "$HOME\portello-development" -ErrorAction Stop
git status
if ($LASTEXITCODE -ne 0) { throw 'Not in the development repository.' }
if (git status --porcelain) { throw 'Working tree is not clean; stop before applying the patch.' }
git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw 'Pull failed; stop here.' }
$releaseSource = Get-Content -LiteralPath 'app/release.py' -Raw
if ($releaseSource -notmatch "VERSION = '0\.8\.8'") { throw 'This patch requires the reviewed 0.8.8 source checkout. Stop and check the checkout version.' }
$patch = @("$HOME\Downloads\portello-0.2.2-complete.patch", 'D:\Downloads\portello-0.2.2-complete.patch') | Where-Object { Test-Path -LiteralPath $_ -ErrorAction SilentlyContinue } | Select-Object -First 1
if (-not $patch) { throw 'The 0.2.2 patch was not found in either Downloads folder.' }
git apply --check $patch
if ($LASTEXITCODE -ne 0) { throw 'Patch check failed; stop here.' }
git apply $patch
if ($LASTEXITCODE -ne 0) { throw 'Patch application failed; stop here.' }
git diff --check
if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed; stop here.' }
git status --short
git add -A
if ($LASTEXITCODE -ne 0) { throw 'Staging failed; stop here.' }
git commit -m "Release Portello 0.2.2 Public Beta"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed; stop here.' }
git push origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed; inspect the error before retrying.' }
```

Wait for **Release Portello 0.2.2 Public Beta** to complete successfully in Actions, including container publication and automatic release creation. Confirm the **v0.2.2** GitHub release and **0.2.2** image exist before deployment. If an old inherited `v0.2.2` tag already exists, stop and inspect it before publishing; never silently move a published tag.

## Update the Existing Deployment

The old 0.8.8 updater may not advertise the lower-numbered replacement. Pull the explicit 0.2.2 image after Actions succeeds.

Run from the **existing live Compose directory**, using its normal project and `-f` options. Do not replace its Compose file with a new example. The commands below use the standard `portello` service and existing `PORTELLO_IMAGE` override. If the deployment hard-codes an image, update that existing image setting to the same 0.2.2 tag first.

```powershell
$ErrorActionPreference = 'Stop'
$env:PORTELLO_IMAGE = 'ghcr.io/brendon-mb/portello:0.2.2'
$resolved = docker compose config --format json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve the existing Compose configuration.' }
if ($resolved.services.portello.image -ne $env:PORTELLO_IMAGE) { throw 'Compose is not using the 0.2.2 image. Correct its image setting before continuing.' }
docker compose pull portello
if ($LASTEXITCODE -ne 0) { throw 'Image pull failed; existing deployment is unchanged.' }
$backup = Join-Path $HOME ('PortelloBackups\before-0.2.2-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup -Force | Out-Null
docker inspect portello-portello-1 | Set-Content -LiteralPath (Join-Path $backup 'container-inspect.json') -Encoding UTF8
if ($LASTEXITCODE -ne 0) { throw 'Cannot record the existing container configuration.' }
docker compose stop portello
if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
docker compose cp portello:/data "$backup\data"
if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Data backup failed; previous container restarted.' }
docker compose up -d --no-build --wait portello
if ($LASTEXITCODE -ne 0) { throw 'Startup failed; inspect the container logs. Retain the backup.' }
docker compose exec -T portello python -c "from app.release import VERSION; assert VERSION == '0.2.2', VERSION; print('Portello ' + VERSION + ' Public Beta')"
if ($LASTEXITCODE -ne 0) { throw 'The running image is not 0.2.2.' }
docker compose logs --tail 100 portello
```

Persist the same image pin in the deployment's existing `.env`/image setting if it is currently pinned to an old version; `$env:PORTELLO_IMAGE` only lasts for the current PowerShell session.

Keep the saved inspection file private: it may contain deployment settings/secrets. Also retain the existing Compose/environment files and previous image digest. Copying **out** of a read-only container is supported; these commands do not copy a script into `/tmp`. Keep backups and the previous image until review is complete. Rollback restores the previous image **and matching data**, not the image alone.

For the isolated demo, from its existing separate project use its normal `docker compose -f compose.demo.yaml up -d --build --wait` command after backing up demo data. Preserve any explicitly saved verification policy; never enable `PORTELLO_DEMO` on production.

## Optional Local Image Build

```powershell
Set-Location "$HOME\portello-development"
.\Build.ps1
```

This builds and verifies `portello:0.2.2` without replacing the running deployment. GitHub Actions remains the release publishing path.

## Clean Historical GitHub Runs and Retired Release Labels

Only run this **after the 0.2.2 workflow/release and deployment have been verified**. This is the cleanup you approved for the private beta history. It deletes old completed Actions runs (including their logs/artifacts) and the retired 0.6/0.7/0.8 release/tag labels if present. It preserves the new release/run, workflow definitions, source commits, changelog and container images used for rollback. It does not reset GitHub's internal run counter.

This section requires GitHub CLI (`gh`) installed and authenticated. Run in the development checkout. Metadata snapshots are kept outside the repository. If anything fails, stop; do not broaden the deletion filters.

```powershell
$ErrorActionPreference = 'Stop'
Set-Location "$HOME\portello-development"
$repo = 'Brendon-MB/portello'
gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Sign in using gh auth login before running cleanup.' }
$keep = gh release view v0.2.2 --repo $repo --json tagName,publishedAt,url | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $keep.tagName -ne 'v0.2.2') { throw 'Verified v0.2.2 release is required before cleanup.' }
$keepSha = gh api "repos/$repo/git/ref/tags/v0.2.2" --jq '.object.sha'
if ($LASTEXITCODE -ne 0 -or $keepSha -notmatch '^[0-9a-f]{40}$') { throw 'Cannot identify the replacement release commit.' }
$backup = Join-Path $HOME ('PortelloBackups\github-history-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$runsJson = @(gh api --paginate "repos/$repo/actions/runs?per_page=100" --jq '.workflow_runs[] | @json')
if ($LASTEXITCODE -ne 0) { throw 'Cannot list historical workflow runs.' }
$releasesJson = @(gh api --paginate "repos/$repo/releases?per_page=100" --jq '.[] | @json')
if ($LASTEXITCODE -ne 0) { throw 'Cannot list historical releases.' }
$tags = @(gh api --paginate "repos/$repo/tags?per_page=100" --jq '.[].name')
if ($LASTEXITCODE -ne 0) { throw 'Cannot list historical tags.' }
$runsJson | Set-Content -LiteralPath (Join-Path $backup 'runs.jsonl') -Encoding UTF8
$releasesJson | Set-Content -LiteralPath (Join-Path $backup 'releases.jsonl') -Encoding UTF8
$tags | Set-Content -LiteralPath (Join-Path $backup 'tags.txt') -Encoding UTF8
$retired = @((0..4 | ForEach-Object { "v0.6.$_" }), (0..6 | ForEach-Object { "v0.7.$_" }), (0..8 | ForEach-Object { "v0.8.$_" })) | ForEach-Object { $_ }
$oldReleases = @($releasesJson | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.tag_name -in $retired })
$oldTags = @($tags | Where-Object { $_ -in $retired })
$oldRuns = @($runsJson | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.status -eq 'completed' -and $_.head_sha -ne $keepSha -and [DateTimeOffset]$_.created_at -lt [DateTimeOffset]$keep.publishedAt })
$oldReleases | Select-Object tag_name,name
$oldTags
$oldRuns | Select-Object id,display_title,head_sha
foreach ($release in $oldReleases) {
    gh release delete $release.tag_name --repo $repo --yes
    if ($LASTEXITCODE -ne 0) { throw 'Release deletion failed; stop and inspect.' }
}
foreach ($tag in $oldTags) {
    gh api --method DELETE "repos/$repo/git/refs/tags/$tag"
    if ($LASTEXITCODE -ne 0) { throw 'Tag deletion failed; stop and inspect.' }
    if (git tag --list $tag) { git tag -d $tag }
}
foreach ($run in $oldRuns) {
    gh run delete $run.id --repo $repo
    if ($LASTEXITCODE -ne 0) { throw 'Workflow-run deletion failed; stop and inspect.' }
}
Write-Host 'Retired beta history removed. The 0.2.2 release, source commits, build workflow and rollback images are retained.'
```

GitHub cleanup has **not** been performed from this workspace; there is no authenticated GitHub session here. No force push or rewriting of application commits is needed.

## Validation

**1,033 tests passed, 2 optional visual-review exports skipped.** HTTP/SMTP smoke checks passed from both the full source and the runtime-only layout; the existing-data upgrade check passed. New shared-toolbar and delete-feedback regressions are included in CI. Fifteen focused casing/version checks also passed after adding the new interface labels. Full details and environment limits are recorded in [VALIDATION.md](../VALIDATION.md). Docker/Compose publication is verified by GitHub Actions after pushing; real Tracearr, touch layouts and desktop/mobile email-client checks above remain deployment review items.
