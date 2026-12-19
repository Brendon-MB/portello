> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.8 Public Beta — Review Notes

This beta packages the changes reviewed after 0.8.7. The main review priority is the reorganised newsletter builder. Newsletter block functions have **not yet been fully reviewed by the user** after these editor changes.

## 1. Upgrade and variables

- [ ] Confirm the portal reports **0.8.8** after deployment and database migration **0041** completes.
- [ ] Open existing custom and translated email templates. Supported variables should now use `{app_name}`, `{username}`, `{link}`, `{minutes}`, `{series_title}`, `{season}`, `{maintenance_title}` and `{maintenance_reason}` as appropriate.
- [ ] Check a custom browser title, saved newsletter text and any customised portal/device-guide text. Supported saved dollar-style placeholders are converted automatically; existing brace placeholders remain intact.
- [ ] Send an address-verification template test: the action link works, names render correctly, and email-link validity matches the configured value.
- [ ] Open `/admin/variables`: all examples use braces, panel headings use title case, maintenance variables are in Maintenance Notifications, and series/season variables are in Newsletter Templates with their new-season notification context explained.

Variables remain context-specific. The newsletter builder supplies `{app_name}` and `{username}`; its viewing data comes from configured blocks. Unsupported old `title` and `details` variable names are not renamed or kept as aliases. The one-time migration preserves recognised current translation associations and does not reactivate stale translations.

## 2. Newsletter navigation and template panels

- [ ] **Newsletters** appears between **Email** and **Maintenance**, with **Admin News** and **Media News** submenu items. The old Newsletter Templates panel is absent from Email settings.
- [ ] Clicking Newsletters shows **Admin News Templates** followed by **Media News Templates**, with saved template buttons and Create Template controls. There is no separate Saved Drafts list.
- [ ] Each submenu shows its matching template panel. A saved template opens its individual editor and keeps the correct submenu highlighted, including during in-place navigation.
- [ ] Create, rename and save one template of each type; reload and confirm the saved content is retained.
- [ ] Delete a disposable template using its trash button. The confirmation names the template; cancelling retains it and confirming removes it. Check the admin log identifies the deleted template.

Previously completed test-newsletter cleanup is not repeated. Newly created templates are retained.

## 3. Newsletter editor and blocks — primary evaluation

- [ ] Check the compact fields and full-width subject above one editor frame. Undo/Redo are on the left, Edit/Message Preview and device icons in the centre, Saved/Unsaved Changes and Save Template on the right.
- [ ] Check palette icons: standard blocks use matching builder icons and all Tracearr data blocks use the Tracearr icon.
- [ ] Select blocks: Move Up, Move Down, Duplicate and Delete appear in the right-hand Block Settings panel, with no action buttons inside the block cards.
- [ ] Test click-to-add, drag ordering, movement at first/last boundaries, duplication, deletion, Undo/Redo and saved/unsaved state. Names and content should survive saving/reloading.
- [ ] Test Heading, Text, Image/Logo, Button, Divider and Spacing blocks. Verify image upload/width/alignment, links, text and subject variables.
- [ ] In Media News, test Viewing Summary, Most Popular Movies, Most Watched Series, Recently Added Albums and Most Played Artists.
- [ ] Test personal/overall scope, 7/30-day periods and top/latest 5/10 choices where offered. Check artist compilation exclusions.
- [ ] Compare sample and live previews for a selected recipient. Samples must be clearly identified; live failures must not silently show sample data.
- [ ] Confirm movie/show covers are portrait, artist/album covers square, and titles/placeholders remain readable when an image is unavailable.
- [ ] Check desktop/phone preview widths, long titles and settings wrapping on a narrow screen.

**Current capability:** save reusable templates and preview them. No bulk/manual newsletter delivery or scheduling is enabled yet. The intended next delivery model is manual, logged Admin News sends and routine Media News sends. Recently Added Albums is not album-listening statistics; artist rankings use album-artist mapping from track history. See [newsletter data definitions](newsletters-preview.md).

## 4. Users and email settings

- [ ] Users has six centred headings: **USER | ROLE | STATUS | EMAIL | VERIFIED | API SYNCH**. The Invitation column and per-row send controls are removed.
- [ ] VERIFIED uses the same confirmed/unconfirmed badges as Edit User, including users without an address.
- [ ] Open an individual user: no saved email offers Send Invitation; any saved email offers Send Confirmation. Pending states last for the issued link lifetime. Email changes remain on this individual page.
- [ ] In General Email Settings, forced verification and email-link validity sit side by side, with their descriptions below; they stack on narrow screens. Save and reload to verify persistence.

## 5. My Account and Your Activity

- [ ] Change Email and Change Password panels match height when side by side and keep natural heights when stacked. Existing field/button spacing remains usable.
- [ ] Most Played Artist shows its name even after artwork loads. The metric label and album-artist/play-count caption have separate readable lines, with no overlap.
- [ ] Check long artist names, unavailable artwork and Show Artist Image off. The series-cover fallback should still work.

## 6. Groups

- [ ] The “Select the permissions this group manages…” guidance is directly below the permissions tab menu.
- [ ] The redundant “← User Groups” heading button is removed.
- [ ] Emby/Jellyfin and Seerr group permission accordions start closed. Expand categories and switch tabs to check their content and controls remain usable.

## 7. Logs and already confirmed items

- [ ] General, User and Admin logs keep other headings/cells centred while **Action** heading and action text are left-aligned. Check user/admin IP information remains visible.
- [ ] Template save/create/delete log entries identify the affected newsletter.
- Classic Outlook logo centring and action-button rendering were confirmed by the user during 0.8.7 review. Cosmetic email-template styling is deferred to later work; this release does not replace customised templates with a new design.
- Existing email verification restoration and test-newsletter cleanup were confirmed completed. This release does not repeat either operation.

## Deployment

Follow [PowerShell deployment instructions](deploy-0.8.8.md). Back up persistent data first. A rollback needs both the prior image and matching pre-upgrade database backup because old email renderers expect dollar-style variables.
