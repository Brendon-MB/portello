> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.7 — testing checklist

This release combines the 0.8.6 review fixes with the initial newsletter builder and music activity options. Apply the complete patch once to the matching 0.8.6 checkout. Back up test data before migration 0040.

## Check first

- [ ] Footer and Updates display **0.8.7**. Existing accounts, groups, branding, uploaded images and layouts remain intact.
- [ ] Existing **confirmed 0.8.6 users stay confirmed** after the upgrade. Historical pre-0.8.6 verification cannot be reconstructed safely from email fields or revoked tokens; accounts that have not reverified may still need to do so.
- [ ] The isolated demo defaults to verification **Off**, unless an explicit policy was saved. Production continues to default **On**. Do not enable `PORTELLO_DEMO` in production.
- [ ] An unverified administrator is also directed to verification. Direct `/admin/emails` access is the repair exception for SMTP/policy changes; it is not a general administrator bypass.

## Saved email templates: rename these variables

| Old use | New variable | Value |
| --- | --- | --- |
| `${title}` in a series notification | `${series_title}` | Series title |
| `${title}` in maintenance | `${maintenance_title}` | Notice title |
| `${details}` in maintenance | `${maintenance_reason}` | Reason / Description only |

There are **no old-name aliases**. Update subjects, text, HTML and translated saved templates. The editor can open old templates for correction, but their sends/tests require supported variables. `${maintenance_reason}` does not include the former combined status/services/timing summary. Keep a link to the maintenance page where those details are needed.

- [ ] Available Variables is centred beneath the email editor, with only its label bold.
- [ ] `/admin/variables` is administrator-only, unlinked from navigation, and lists supported variables and their meanings.
- [ ] Send real tests of invitation, confirmation, password recovery, maintenance and new-season templates.
- [ ] In **classic Outlook for Microsoft 365**, verify the logo is centred and the button has its background, padding and correct alignment. Compare with mobile. Email layout now uses presentation tables; this still requires a real Outlook check.
- [ ] Verify ordinary text links remain clickable and variable substitution escapes names safely.

## Email settings and account flows

- [ ] General Email Settings appears above Email Templates. Toggle forced verification and save.
- [ ] Change Email Link Validity (5–1440 minutes). Newly issued invitation/confirmation/recovery links, `${minutes}`, pending buttons and outbox expiry agree.
- [ ] Changing the setting does not alter links already issued. Test one expired link and confirm it fails.
- [ ] Verification screen has no Sign Out button or Configure Email Delivery text link.
- [ ] Password requirements sit directly below Confirm New Password, with spacing before Change Password. Its description colour matches the email panel.
- [ ] Email description reads “Your email address lets you recover your account, any change must be confirmed by email.”

## Users

- [ ] Role is beside the username in its own column: **User** or **Administrator**. No Emby source subtitle. Rows are more compact.
- [ ] Synchronisation heading is **API SYNCH**, with compact indicators. Email verification is shown from its actual verification flag, not just the presence of an address.
- [ ] A user who has not used the portal gets **Send Invitation**. A previously signed-in user gets **Send Confirmation**. This does not change their media-server account or permissions.
- [ ] Sending changes the button to **Invite Pending** or **Confirmation Pending**. Refreshing preserves the state. At expiry the appropriate send button returns. Repeated submissions while a link is pending are rejected.
- [ ] Check both the users list and individual user panel. Confirming the email clears the pending token and marks the address confirmed.

## Newsletter preview

- [ ] Newsletter Templates appears under Email Templates. Create **Admin News** and **Viewing Round-Up**.
- [ ] Save/reopen a draft. Test drag/drop, move buttons, duplication, removal, undo/redo and desktop/phone preview widths.
- [ ] Add headings, text, uploaded image/logo, button, divider and spacing. Check `${app_name}` and `${username}`.
- [ ] Sample output is clearly labelled. Live data never silently falls back to samples.
- [ ] Try movie and series top 5/10, personal/overall scope, and last 7/30 days. Compare overall ranks against Tracearr using the same server and period. Its Library shelf applies additional active-copy/canonical filters, so removed/merged titles may differ.
- [ ] Movie/show covers are portrait; album/artist images are square. Unavailable art leaves a placeholder and title.
- [ ] **Recently Added Albums** shows additions, not listening totals. Check latest 5/10 and the added-date window. Personal previews respect native library access.
- [ ] **Most Played Artists** explicitly uses album artist, derived from track history. Dashboard aggregate totals may differ. Enable/disable compilation exclusion and edit its exact names; `Various Artists` is excluded by default. Filtering occurs before choosing the top 5/10.
- [ ] Test different recipients, missing mappings, statistics opt-out and unavailable Tracearr. Unsupported music API responses must show an unavailable notice.
- [ ] No bulk-send or scheduling buttons are present. Previewing does not queue email. The newsletter feature is a draft/preview testing release.

## Your Activity

- [ ] In the page builder, select **Most Played Artist**. Check this week, this month and last 30 days.
- [ ] Toggle **Show Artist Image** independently from series artwork. Check a missing image leaves the name visible.
- [ ] Check compilation exclusions and confirm settings survive save/publish/reload.
- [ ] A user who disables statistics must not expose artist statistics or artist images.

## Groups, deletion, maintenance and logs

- [ ] Group Settings and Group Language panels have matching sizing. Language help is shortened to its first sentence.
- [ ] Emby/Jellyfin permissions sit inside a matching outer card, consistent with Seerr. Manage Access uses title case.
- [ ] Deleting a custom application asks for confirmation. Cancel leaves it intact.
- [ ] Deleting a group warns that inherited permissions may increase or decrease. Existing stronger confirmation for deleting users remains.
- [ ] Maintenance guidance is centred; **AFTER** and **NOTE:** are bold. Maintenance badges use regular weight.
- [ ] General, user and administrator log headings/cells are centred; action contents remain left aligned. Email log alignment stays unchanged.
- [ ] New user/admin activity includes a valid client IP where available. Historical entries may have none. Forwarded IP handling uses configured trusted proxies.
- [ ] Email retention guidance is visible on the Email tab. Check template/guide/settings names remain specific in audit events.

## Testing boundaries

Final automated suite: **976 passed, 1 skipped**. Isolated HTTP/SMTP smoke and the 0039 → 0040 preservation check passed. Details and remaining manual checks are recorded in `VALIDATION.md`. Outlook rendering, live third-party data parity and the actual Docker build/deployment must be checked on the testing setup. Review `docs/newsletters-preview.md` for API scope, ranking definitions and preview limitations.

## PowerShell: apply and push the testing build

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
