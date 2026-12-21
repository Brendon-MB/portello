# Portello 0.2.3 Public Beta — Review Notes and PowerShell Commands

Apply this complete patch to the current **0.2.2 Public Beta source checkout**. It contains the pending review fixes and the fixed-template newsletter changes. This release is named **Release Portello 0.2.3 Public Beta** throughout the commit/release process.

## Changed Since 0.2.2

- Newsletters now has one sidebar entry and one Newsletter Templates panel with three fixed slots: **Administrator**, **Viewing Roundup** and **Recently Added**. Create/delete controls and Admin News / Media News submenu items are removed. Server-side checks reject creation/deletion and prevent renaming fixed identities; content and subjects remain editable.
- Repair first/middle/last block selection and drag-and-drop from the palette or within the newsletter. Parent-document controls handle input over the script-free canvas; insertion markers, cancelled/outside drops, click suppression and resize alignment are covered by executable regressions. Move Up/Down remains available.
- Add separate Viewing Roundup and Recently Added account email opt-ins, **both Off by default**. Migration **0042** preserves existing email/statistics preferences and verification flags. A confirmed email is required to opt in. Seerr synchronisation uses the final committed preference version.
- Remove the redundant text-block foreground colour field. **Block Colour** now controls background fill, with **Transparent Background** available, while selected-text colour stays in the WYSIWYG toolbar. Existing stored text colours are preserved.
- System-email variable buttons/hints are specific to the selected template. Buttons sit below Alignment in both email editors; Block Colour is labelled to the right of its selector.
- In Users, the user-name heading/cells align left; all other headings/cells and API badge groups centre. Email-confirmation and Active/Disabled badge pairs have matching padded widths.
- Email guidance now reads **“Applies to confirmation and password recovery links”** and **“Require users to add a valid email address and confirm it before accessing the portal.”** Notification logs identify saved preference states.

## Newsletter Status and Remaining Work

| Area | In this build | Still needed |
| --- | --- | --- |
| Fixed templates and authoring | Three fixed editors, rich text, Image/Logo, colours, block controls, save/preview | Your visual confirmation of the repaired interactions |
| Viewing statistics | Existing movie/show/artist/summary data blocks and available artwork | Live Tracearr review for each scope/period/filter |
| Recently Added | Album-addition data and artwork | Recently added films and TV data blocks |
| Notification preferences | Independent account opt-ins stored, default Off | Delivery-time enforcement of consent, verified email, active account and access |
| Newsletter test emails | Browser Sample/Live previews only | Newsletter-specific Send a Test to My Email |
| Administrator sends | Template editing only | Manual recipient selection, confirmation, queueing and logs |
| Media schedules | No schedules or sends | Delivery cadence, scheduler and recipient jobs |
| Unsubscribe/delivery protection | Account preference toggles; no newsletter send path | Email unsubscribe links, duplicate/frequency limits, retry rules and delivery records |
| Email clients/languages | Preview artwork and inline-image preparation helper; interface fallbacks | Wire CID images into delivery, Outlook/mobile checks and newsletter language variants |

**No newsletter is sent by this release.** Turning an account toggle On does not start delivery. Last 7/30 Days is a data window, not a schedule. Fixed templates constrain authoring; delivery safeguards remain a separate implementation stage.

Old ad-hoc newsletter rows remain stored but are no longer listed/editable through these fixed routes. The fixed slots start from defaults; this build does not guess which old custom template to import or delete old content. Older verification restoration, test-template cleanup and GitHub history cleanup are not repeated. The later split into CHANGELOG_UPSTREAM.md remains outside this release.

## Review Checklist

### 1. Navigation and Fixed Slots

- [ ] Newsletters appears once between Email and Maintenance, without Admin News / Media News children.
- [ ] Landing page resembles Email Templates: one panel, exactly Administrator / Viewing Roundup / Recently Added buttons, no Create or Delete Template options.
- [ ] Open all three editors. Their identities are fixed; subjects and blocks remain editable. Save and reopen each. Attempting to create/delete a slot through an old bookmarked action should fail.
- [ ] Defaults are not persisted just by opening a page/preview. Explicit Save persists the correct slot, and stale saves report a conflict.
- [ ] Legacy test/custom templates do not reappear as active slots. There is no newsletter send or schedule action to trigger accidentally.

### 2. Selection and Dragging — Highest-Priority Visual Check

- [ ] Click the **first, middle and last** blocks in each template; every selection highlights the correct block and opens its inspector.
- [ ] Add a Logo, Image and Text block by dragging from the palette to the beginning, middle and end. Check the insertion marker and final order.
- [ ] Drag existing blocks up/down, including moving the logo from first to last and back. Verify no extra block is added by the release click.
- [ ] Drop outside the canvas or cancel a gesture; order/content must stay unchanged. Move Up/Down should still work.
- [ ] Select blocks by keyboard (Tab, then Enter/Space). Check selection remains clear after Undo/Redo and save/reopen.
- [ ] Repeat at desktop and phone widths, after images load and after changing canvas width. Check hit targets still match visible blocks and there is no page overflow.
- [ ] Test dragging and normal scrolling on available mouse/touch devices. An actual browser interaction pass was not available in this workspace.

### 3. Text Blocks, Variables and Backgrounds

- [ ] In newsletter and system-email text/heading blocks, test bold/italic/underline, size, lists, alignment and selected-text colour. Save/reopen preserves them.
- [ ] Block Colour changes the **background**, not foreground text. The label is to the right of the selector. Transparent Background clears the fill and leaves existing text formatting intact.
- [ ] Variable buttons are below Alignment, at the bottom of the text inspector. Insertion occurs at the retained cursor/selection, not at an unrelated position.
- [ ] Account invitation/verification/recovery templates offer app name, username, link and minutes. Email/password change notifications offer the common name/link fields.
- [ ] Maintenance offers maintenance title/reason, and new-season notification offers series title/season. No unrelated maintenance/series buttons appear in other templates. The Available Variables hint matches the buttons.
- [ ] Newsletter text offers only `{app_name}` and `{username}`. Edit keeps placeholders literal; Message Preview substitutes the chosen recipient.
- [ ] Selected formatting and HEX colour feedback still work after moving these controls. Inspecting text alone must not mark a saved template dirty.

### 4. Tracearr Preview and Artwork

- [ ] Sample mode is visibly labelled. Live mode uses the selected recipient/server and never silently inserts sample rankings on failure.
- [ ] Check overall movies/series against the same Tracearr period/server/filters, and personal movies/series against the user's data. Personal series rank watch time; overall popularity uses counted plays and tie handling.
- [ ] Check movie/series portrait covers, album/artist square covers and missing-artwork placeholders. Missing images keep titles visible.
- [ ] Recently Added Albums shows library additions, not album listens. Do not treat Most Popular Movies or Most Watched Series as recent-addition blocks; film/TV addition support is future work.
- [ ] Check compilation exclusions for album-artist rankings; `Various Artists` should be excluded when that option is On. Check artist name/image/caption in the page builder's Your Activity as well.
- [ ] Test a restricted library account, a statistics opt-out account and an unmapped recipient. No inaccessible personal data should leak through previews or caches.
- [ ] A failed API block should identify the issue while healthy blocks remain visible. Eligible recent cached fallback data is explicitly timestamped; authentication/consent/identity failures must not use it.
- [ ] Change recipient/template while a slow preview is loading. Old responses must not replace the current selection.

### 5. Account Preferences and Existing Mail

- [ ] With SMTP configured and a confirmed account email, Email Notifications shows Viewing Roundup and Recently Added, both initially Off.
- [ ] Enable one, save/reload, then enable the other independently. Disable both and verify the choices persist. These actions must send no newsletter.
- [ ] Existing request/new-season choices and statistics consent survive. Saving Seerr/request and newsletter choices together should still synchronise the request setting.
- [ ] New opt-ins cannot be enabled for an unconfirmed address; users can change only their own preferences. Existing confirmed emails must remain confirmed after upgrade.
- [ ] Check the two shortened General Email Settings guidance lines.
- [ ] Test a system email and check the received message where possible. SMTP acceptance is not inbox-delivery proof. Newsletter-specific sending is not yet available for email-client checks.

### 6. Users and General Sanity

- [ ] User names and their heading align left; Role, Status, Email, Verified and API SYNCH headings/cells centre.
- [ ] Email Confirmed / Email Not Confirmed have matching padded widths, as do Active / Disabled. Check both the list and Edit User verification badge.
- [ ] Search/pagination, user editing, sign-in, groups, saved pages, logo uploads and existing service links still work.
- [ ] Notification audit entries identify Viewing Roundup / Recently Added states and any applicable request/new-season setting. Existing user/admin IP logging remains available.
- [ ] Footer/Updates display **0.2.3 Public Beta**, with 0.2.2 retained in the history. Existing cleaned-up GitHub history/screenshots should not return.

## Apply, Commit and Push

Save `portello-0.2.3-complete.patch` in Downloads. Run the **whole block together** in Windows PowerShell 5.1. The enclosing block stops after a failed step, preventing a failed patch from being followed by an unrelated commit/push.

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
    if ($source -notmatch "VERSION = '0\.2\.2'") { throw 'This patch targets the 0.2.2 source checkout. Stop and check the installed source version.' }
    $patch = @(
        "$HOME\Downloads\portello-0.2.3-complete.patch"
        'D:\Downloads\portello-0.2.3-complete.patch'
    ) | Where-Object {
        Test-Path -LiteralPath $_ -ErrorAction SilentlyContinue
    } | Select-Object -First 1
    if (-not $patch) { throw 'The 0.2.3 patch was not found in either Downloads folder.' }
    git apply --check $patch
    if ($LASTEXITCODE -ne 0) { throw 'Patch check failed; stop here. Do not overwrite unrelated changes or continue with commit/push.' }
    git apply $patch
    if ($LASTEXITCODE -ne 0) { throw 'Patch application failed; stop here.' }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'Whitespace check failed.' }
    $source = Get-Content -LiteralPath 'app/release.py' -Raw
    if ($source -notmatch "VERSION = '0\.2\.3'") { throw 'The patched source does not report 0.2.3.' }
    git status --short
    git add -A
    if ($LASTEXITCODE -ne 0) { throw 'Staging failed.' }
    git commit -m "Release Portello 0.2.3 Public Beta"
    if ($LASTEXITCODE -ne 0) { throw 'Commit failed.' }
    git push origin main
    if ($LASTEXITCODE -ne 0) { throw 'Push failed; inspect the error.' }
}
```

Wait for **Release Portello 0.2.3 Public Beta** to succeed in Actions, including publication and automatic release creation. Verify the **v0.2.3** release and **0.2.3** container tag before deployment. Do not force-push or rewrite old commits. This workspace has no authenticated remote configured; these commands perform the push from your checkout.

## Back Up and Update the Existing Deployment

Run from the live deployment's **existing Compose directory**, using its normal project and additional `-f` options. Preserve the deployment configuration; do not replace it with a new example. These commands use the existing `portello` service and container `portello-portello-1`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $env:PORTELLO_IMAGE = 'ghcr.io/brendon-mb/portello:0.2.3'
    $resolved = docker compose config --format json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve the existing Compose configuration.' }
    if ($resolved.services.portello.image -ne $env:PORTELLO_IMAGE) { throw 'Compose is not using the 0.2.3 image. Correct the existing image setting before continuing.' }
    docker compose pull portello
    if ($LASTEXITCODE -ne 0) { throw 'Image pull failed; the existing deployment is unchanged.' }
    $backup = Join-Path $HOME ('PortelloBackups\before-0.2.3-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    New-Item -ItemType Directory -Path $backup -Force | Out-Null
    docker inspect portello-portello-1 | Set-Content -LiteralPath (Join-Path $backup 'container-inspect.json') -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { throw 'Cannot record the current container configuration.' }
    docker compose stop portello
    if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
    docker compose cp portello:/data "$backup\data"
    if ($LASTEXITCODE -ne 0) { docker compose start portello; throw 'Data backup failed; the previous container was restarted.' }
    docker compose up -d --no-build --wait portello
    if ($LASTEXITCODE -ne 0) { throw 'Startup failed; inspect the logs and retain the backup.' }
    docker compose exec -T portello python -c "from app.release import VERSION; assert VERSION == '0.2.3', VERSION; print('Portello ' + VERSION + ' Public Beta')"
    if ($LASTEXITCODE -ne 0) { throw 'The running image is not 0.2.3.' }
    docker compose logs --tail 100 portello
}
```

Startup applies migration **0042**. The copy operation reads out of the stopped container; it does not copy a script into the read-only root filesystem. Keep the private inspection file, existing Compose/environment files and old image digest with the backup. Do not run `down -v`.

If the existing `.env`/Compose file pins an old image, persist the same 0.2.3 pin there after retaining its backup; `$env:PORTELLO_IMAGE` lasts only for the current PowerShell session. For rollback, restore the previous image **and matching pre-upgrade data backup** together. GitHub cleanup is already complete and need not be repeated.

## Local Build or Isolated Demo

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location "$HOME\portello-development"
    .\Build.ps1
}
```

The reusable helper builds/verifies `portello:0.2.3`; it does not replace production. For the existing separate demo project, back up demo data and use its usual `docker compose -f compose.demo.yaml up -d --build --wait` command. Keep demo and live volumes separate and never set PORTELLO_DEMO on production.

## Validation

**1,049 tests passed, 2 optional browser exports skipped.** HTTP/SMTP smoke, runtime-only newsletter save/preview/rejected-action/opt-in checks and the existing-data 0041→0042 upgrade/repeat-startup check passed. All four executable shared-editor/interaction scripts, syntax/casing/document-link/whitespace checks passed. See VALIDATION.md for detail. Actual Docker/Compose publication remains the GitHub Actions gate; real Tracearr, desktop/touch interaction and email-client review remain checklist items. New interface labels use English fallbacks until reviewed translations are supplied.
