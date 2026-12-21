# Portello 0.2.4 Public Beta — Review Notes and PowerShell Commands

One complete patch for the reviewed **0.2.3 Public Beta source checkout**. Use the release/commit name **Release Portello 0.2.4 Public Beta**. This document describes the final build, including every pending review correction; earlier intermediate On-default proposals do not apply.

## Delivery Safety Before Testing

**All four media account switches and all media schedules start Off.** Installation, upgrade, opening an editor, Save Draft and Message Preview do not publish or start newsletter delivery. No publication is created by migration.

**Send a Test to My Email** sends only to the initiating administrator’s confirmed profile address. It uses the current unsaved draft and selected language, bypasses that administrator’s media opt-in switches for this explicit test, and uses the administrator’s own personal activity data even when another preview recipient is selected.

**Administrator Publish is a real broadcast.** Its confirmation shows the selected language and eligible active, confirmed-email recipient count. Confirming queues individual emails for those users. Administrator means an announcement from the administrator to users, not an administrator-only audience. Do not use that action merely to test formatting; use Send a Test to My Email first.

Media Publish stores the selected language’s published content. Automatic delivery additionally requires **Enable Schedule**, an explicit schedule save/publish, and the recipient’s matching opt-in. Later draft edits remain private. Pausing prevents pending media delivery; already accepted/in-flight SMTP mail cannot be recalled.

## Included Changes

- Add separate **Viewing Roundup (7 days)**, **Viewing Roundup (30 days)**, **Recently Added (7 days)** and **Recently Added (30 days)** editions. Retain the existing 7-day identities/layouts; the new 30-day editions start as independent copies, including available language content. Data windows are fixed to each edition.
- Add Save Draft, own-address test email, confirmed publishing, published snapshots, weekly/monthly schedules, durable deduplicated recipient queues and recent-run status. New Season Notification remains its existing event-driven notification, linked from Newsletters rather than system emails.
- Add Template / Language / Open selectors and independently saved/versioned newsletter language variants. Unsaved languages/editions start from copied content and show a review hint; no automatic translation is claimed. Remove the system editor’s far-right Language link.
- Viewing palettes contain Viewing Summary, Most Watched Shows, Most Popular Movies and Most Played Artists. Recently Added palettes contain Albums, Movies and Shows. Recently Added Shows refers to newly added show catalogue entries, not new episodes/seasons of existing shows.
- Repair blank Sample/Live Message Preview using a script-free same-origin frame and an actual content/load check before reporting success. Preserve existing editing, selection and dragging.
- Match Block Colour padding to text colour; put Transparent Background directly below the editor and above Block Colour. Place Alignment beside a compact dropdown and Apply Text Colour immediately after its selector in shared WYSIWYG controls.
- Title-case system email templates and retire Invitation from the editor. Individual-user **Save Email and Notify** now requests confirmation; remove its separate Invitation/Confirmation button, retaining a pending badge.
- Keep the existing profile address active until the new address is confirmed. Invalidate outstanding sessions/recovery links on an administrative change request, notify the old address and send verification to the proposed address. Unverified addresses cannot request password recovery. Custom templates are retained; fresh-install default wording describes a requested change.
- Classify everyone’s authentication and personal activity under User, administrative operations under Admin, and combine them under General. Correct historical display classification without rewriting records. Improve CAPTCHA/request labels, background-verification context, target/schedule/queue details, safe error metadata, native-proxy audit coverage and SMTP acceptance wording. Scheduled delivery is attributed to System.
- Remove the My Account photo synchronisation hint, the Emby Users heading and the leading dot on email-verification badges. Keep matched badge widths and hide required Seerr notifications from the optional account panel.

## Newsletter Review Checklist

### 1. Defaults, Templates and Languages

- [ ] Footer and Updates show **0.2.4 Public Beta**; release history still contains 0.2.3.
- [ ] Newsletters has five builder slots plus New Season Notification; no arbitrary creation/deletion controls or sidebar submenus return.
- [ ] Existing subjects, authored text, formatting, logos, images and block order are retained. New 30-day copies do not overwrite their 7-day source.
- [ ] All four media account switches are Off after this initial feature upgrade. Changing one does not change the other three; a preference save sends nothing. Other request/season/statistics choices remain intact.
- [ ] No schedules are enabled automatically, and no newsletter is sent merely by opening editors or saving drafts.
- [ ] Template / Language / Open switches all editions and the season editor while preserving the selected enabled language. Save different content in two languages and reopen each; changes and revision conflicts remain isolated.
- [ ] Administrator has no Sample/Live Tracearr selector or viewing sample banner. Recipient selection remains for username preview. The system email editor retains Language/Open but has no far-right Language link.

### 2. Canvas, Controls and Data

- [ ] Select first/middle/last blocks; insert from the palette, drag/reorder, duplicate/delete, Undo/Redo and Move Up/Down on desktop and touch.
- [ ] In Sample Message Preview, headings, text, metrics and covers are visible. In Live mode, healthy blocks appear and failures show specific warnings rather than a blank document or silent sample fallback.
- [ ] Viewing editions offer exactly their four Tracearr block types; Recently Added editions offer Albums, Movies and Shows. Image/Logo remain separate; Logo uses the site logo.
- [ ] Each edition’s data/captions use its fixed 7/30-day period. Compare recent dates to catalogue additions, and overall popular movies/shows to Tracearr counted plays rather than a different ranking metric.
- [ ] Movie/show covers are portrait; album/artist covers square. Missing covers retain a readable title/placeholder. Verify the artist name, compilation exclusion and selected result count.
- [ ] Block Colour/Transparent Background, compact Alignment and Apply Text Colour placement are tidy. Selected formatting/colour indication and existing saved text styles still work.

### 3. Own-Address Test Email

- [ ] Configure SMTP and confirm your own profile address. Use **Send a Test to My Email** for Administrator and each media edition, first with Sample and then Live data as appropriate.
- [ ] Only your address receives tests; another selected preview recipient does not receive mail or supply personal test data. Tests do not save/publish drafts or start schedules.
- [ ] Outlook desktop and mobile display logo, text formatting, links/buttons and CID covers correctly. A media email’s preference link opens My Account without changing choices by itself.
- [ ] Email logs identify the edition and Newsletter Template Test context. Success means **Accepted by SMTP**, not proof of inbox arrival. Verify the actual inbox/junk result.
- [ ] Rate-limit feedback/countdown and unavailable live-data feedback are clear. Do not hammer the test action; normal email-test limits apply.

### 4. Published Content and Administrator Announcement

- [ ] Save Draft changes only the draft. Publish confirms the correct audience and language; stale revisions/audience changes cannot silently publish.
- [ ] Only when ready for a real broadcast, confirm Administrator Publish. Recent Runs shows the queued count; individual email/activity entries identify actual outcomes and recipients.
- [ ] A later draft edit does not alter an already queued/published message. Publishing unchanged content again is blocked; editing an announcement is required for a new broadcast.
- [ ] Administrator announcements target eligible active confirmed-email users regardless of the four optional media switches. The selected language is explicit for that announcement’s audience.

### 5. Weekly/Monthly Schedules

- [ ] Publish the intended language; leave the schedule Off to confirm publication alone sends nothing.
- [ ] For a controlled media check, explicitly opt a test user into just one edition, enable its schedule and verify the next future run in Portello’s configured timezone/date format.
- [ ] Weekly editions choose weekday/time. Monthly editions choose date/time; shorter months clamp an absent date to their final day. A monthly edition still uses the last 30 days, not the previous calendar month.
- [ ] Save Schedule can pause/adjust published delivery without saving a draft. A schedule cannot be enabled before any content is published.
- [ ] The queued message uses published content, current eligibility/confirmed address, the matching switch and accessible library data. Viewing mail also respects activity-statistics consent.
- [ ] Opt-out, pause, address change, loss of verification or deactivation prevents pending media mail. Test a normal non-admin account’s library restrictions, including overall-title blocks.
- [ ] Repeated scheduler ticks/restarts do not duplicate a run. The next date advances. Short outages can catch up one due occurrence within 24 hours; older occurrences are skipped without replaying a backlog.
- [ ] Recent Runs distinguishes queued/in-progress, accepted, failed, skipped and uncertain. Uncertain SMTP attempts are not automatically resent; there is no automatic bulk retry control.

## Account, Users and Logging Review

- [ ] Administrative Save Email and Notify retains the old verified address until confirmation, sends its security notice only to the old address and sends verification to the proposed address. The separate send button is absent, and duplicate pending requests do not queue duplicate mail.
- [ ] Confirming activates the new address; unconfirmed addresses cannot initiate recovery. Existing verified addresses and sign-in/password flows remain usable.
- [ ] Email verification badges have no leading dot, keep equal widths and match Edit User; user-name alignment/status sizing remain correct. Emby Users and the photo-sync hint are gone.
- [ ] Sign out/in as an administrator: User and General include both events; Admin shows administrative operations instead. Pre-login CAPTCHA events remain legitimately anonymous with meaningful labels.
- [ ] Your already-corrected trusted-proxy setting remains intact. New 5G sign-ins show the public client address. No Caddy reload or broad trust setting is needed. Historical missing/gateway IPs cannot be reconstructed.
- [ ] Maintenance queue actions identify the notice, revision and count. Email logs distinguish SMTP acceptance/failure; schedule/delivery entries identify edition, language, revision/run and outcome without logging secrets.

## Upgrade and Rollback Notes

Migrations **0043–0044** initialise this feature’s four media controls Off and add publication, schedule, run and recipient-delivery tables. Existing user/verification/token data, saved templates and non-newsletter preferences are retained. The initial media reset is intentional because the owner confirmed these controls had not been used for delivery. Subsequent user choices are saved normally.

Keep the complete pre-upgrade data backup and previous image digest. An older image must be restored with its matching old data, not pointed at a database that may contain publication/delivery state. Do not run migrations down on live data as a shortcut, delete data volumes, rerun the old verification restoration, or repeat the completed GitHub/workflow cleanup.

## Apply, Commit and Push

Save `portello-0.2.4-complete.patch` in Downloads. Run the **whole block together** in Windows PowerShell 5.1. The enclosing block stops after a failed step, preventing a failed patch from being followed by an unrelated commit/push.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location "$HOME\portello-development" -ErrorAction Stop
    git status
    if ($LASTEXITCODE -ne 0) { throw 'Not in the development repository.' }
    if (git status --porcelain) { throw 'Working tree is not clean; stop here.' }
    if ((git branch --show-current) -ne 'main') { throw 'Switch to the intended main checkout before applying this release.' }
    git pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw 'Pull failed; stop here.' }
    $source = Get-Content -LiteralPath 'app/release.py' -Raw
    if ($source -notmatch "VERSION = '0\.2\.3'") { throw 'This patch targets the 0.2.3 source checkout. Stop and check the installed source version.' }
    $patch = @(
        'D:\Downloads\portello-0.2.4-complete.patch'
        "$HOME\Downloads\portello-0.2.4-complete.patch"
    ) | Where-Object {
        Test-Path -LiteralPath $_ -ErrorAction SilentlyContinue
    } | Select-Object -First 1
    if (-not $patch) { throw 'The 0.2.4 patch was not found in either Downloads folder.' }
    git apply --check $patch
    if ($LASTEXITCODE -ne 0) { throw 'Patch check failed; stop here. Do not overwrite unrelated changes or continue with commit/push.' }
    git apply $patch
    if ($LASTEXITCODE -ne 0) { throw 'Patch application failed; stop here.' }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed.' }
    $source = Get-Content -LiteralPath 'app/release.py' -Raw
    if ($source -notmatch "VERSION = '0\.2\.4'") { throw 'The patched source does not report 0.2.4.' }
    git status --short
    git add -A
    if ($LASTEXITCODE -ne 0) { throw 'Staging failed.' }
    git commit -m "Release Portello 0.2.4 Public Beta"
    if ($LASTEXITCODE -ne 0) { throw 'Commit failed.' }
    git push origin main
    if ($LASTEXITCODE -ne 0) { throw 'Push failed; inspect the error.' }
}
```

Wait for **Release Portello 0.2.4 Public Beta** to succeed in Actions, including publication and automatic release creation. Verify the **v0.2.4** release and **0.2.4** container tag before deployment. Do not force-push or rewrite old commits. This workspace has no authenticated remote configured; these commands perform the push from your checkout.

## Back Up and Update the Existing Deployment

Run from the live deployment's **existing Compose directory**, using its normal project and additional `-f` options. Preserve the deployment configuration; do not replace it with a new example. These commands use the existing `portello` service and container `portello-portello-1`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $env:PORTELLO_IMAGE = 'ghcr.io/brendon-mb/portello:0.2.4'
    $resolved = docker compose config --format json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve the existing Compose configuration.' }
    if ($resolved.services.portello.image -ne $env:PORTELLO_IMAGE) { throw 'Compose is not using the 0.2.4 image. Correct the existing image setting before continuing.' }
    docker compose pull portello
    if ($LASTEXITCODE -ne 0) { throw 'Image pull failed; the existing deployment is unchanged.' }
    $backup = Join-Path $HOME ('PortelloBackups\before-0.2.4-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    New-Item -ItemType Directory -Path $backup -Force | Out-Null
    docker inspect portello-portello-1 | Set-Content -LiteralPath (Join-Path $backup 'container-inspect.json') -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { throw 'Cannot record the current container configuration.' }
    docker compose stop portello
    if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
    docker compose cp portello:/data "$backup\data"
    if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Data backup failed; the previous container was restarted.' }
    docker compose up -d --no-build --wait portello
    if ($LASTEXITCODE -ne 0) { throw 'Startup failed; inspect the logs and retain the backup.' }
    docker compose exec -T portello python -c "from app.release import VERSION; assert VERSION == '0.2.4', VERSION; print('Portello ' + VERSION + ' Public Beta')"
    if ($LASTEXITCODE -ne 0) { throw 'The running image is not 0.2.4.' }
    docker compose logs --tail 100 portello
}
```

Startup applies migrations **0043–0044**. They initialise this feature’s media switches Off and create publication/schedule/delivery storage without publishing or enabling anything. The copy operation reads out of the stopped container; it does not copy a script into the read-only root filesystem. Keep the private inspection file, existing Compose/environment files and old image digest with the backup. Do not run `down -v`.

If the existing `.env`/Compose file pins an old image, persist the same 0.2.4 pin there after retaining its backup; `$env:PORTELLO_IMAGE` lasts only for the current PowerShell session. For rollback, restore the previous image **and matching pre-upgrade data backup** together. GitHub cleanup is already complete and need not be repeated.

## Local Build or Isolated Demo

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location "$HOME\portello-development"
    .\Build.ps1
}
```

The reusable helper builds/verifies `portello:0.2.4`; it does not replace production. For the existing separate demo project, back up demo data and use its usual `docker compose -f compose.demo.yaml up -d --build --wait` command. Keep demo and live volumes separate and never set PORTELLO_DEMO on production.


## Validation and Limits

Final release checks are recorded in VALIDATION.md. Automated coverage includes fixed editions, defaults, migrations, language isolation, CSRF/admin restrictions, published-vs-draft separation, own-address tests, MIME images, schedule calendar/DST cases, deduplication, eligibility/pause/native-access checks, SMTP ambiguity and executable JavaScript state/preview controls.

Local Docker/Compose is unavailable in this workspace. The packaged runtime is checked through isolated HTTP/media mocks and a local SMTP sink; actual Docker build/publication remains the GitHub Actions gate. Browser pixel/touch layout, your live Tracearr instance, real SMTP inbox arrival and Outlook/mobile rendering remain owner checks above. New interface labels have English fallbacks until reviewed translations are supplied.
