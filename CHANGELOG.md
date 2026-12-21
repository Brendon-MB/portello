# Portello 0.2.4 Public Beta

- Add Viewing Roundup (7 days), Viewing Roundup (30 days), Recently Added (7 days) and Recently Added (30 days), preserving existing layouts and language variants. All four account switches and all media schedules start Off.
- Add Save Draft, Send a Test to My Email and confirmed Publish actions. Administrator Publish queues an immediate announcement to active users with confirmed email; published media snapshots use explicit weekly/monthly schedules in Portello’s timezone.
- Use durable deduplicated runs and recipient queues, delivery-time eligibility/native-access checks, inline CID artwork, published-language selection, visible run states and conservative handling of interrupted or uncertain SMTP attempts.
- Add newsletter template/language selectors with independently saved revisions, recent movie/show blocks and per-family palettes; repair blank Message Preview loading without enabling iframe scripts.
- Tidy shared text controls: compact Block Colour, Transparent Background above it, Alignment beside a compact dropdown and Apply Text Colour to the right of its selector. Remove the system-editor Language link.
- Title-case system template names, move New Season Notification to Newsletters and retire the Invitation editor. Consolidate individual-user email changes into Save Email and Notify with a confirmation request.
- Keep the current profile email active until the replacement is confirmed, invalidate outstanding recovery links on an admin change request and require verified email for password recovery. Preserve custom email templates.
- Classify authentication/personal activity under User regardless of role, improve CAPTCHA/request/admin/maintenance/delivery labels and error metadata, retain safe trusted-proxy handling and attribute scheduled delivery to System.
- Remove the My Account photo synchronisation hint, the Emby Users heading and leading dots from shared email verification badges. Hide required Seerr notifications from the optional account panel.

Migrations **0043–0044** keep this initial newsletter rollout opt-in, add the 30-day preferences and create publication, schedule, run and delivery tables. Installation and upgrade do not publish content or enable schedules. Save Draft never sends. Administrator Publish is a real broadcast after audience/language confirmation.

# Portello 0.2.3 Public Beta

- Provide exactly three fixed newsletter templates: Administrator, Viewing Roundup and Recently Added. Remove template creation/deletion controls and sidebar children, enforce fixed identities server-side and retain old ad-hoc template data without exposing it as active templates.
- Repair newsletter block selection and palette/canvas dragging through parent-document hit targets with pointer capture, insertion markers, resize alignment, cancellation and keyboard-accessible selection; retain the script-free email canvas.
- Add independent Viewing Roundup and Recently Added account email opt-ins, default Off, with migration 0042. Preserve existing email/statistics preferences and verification state; commit combined notification changes before Seerr synchronisation.
- Replace the redundant text-block colour field with Block Colour for background fill and a Transparent Background option. Keep text colour in the rich-text toolbar and preserve existing formatting.
- Offer only the selected system-email template’s supported variables; move insertion buttons below Alignment in both email editors and align Block Colour to the right of its selector.
- Left-align the user-name heading and column, centre the other user-list columns and API badges, and give email-verification/status badge pairs matching padded widths.
- Shorten General Email Settings guidance and log meaningful notification preference states. Newsletter delivery, test sending and scheduling remain future work.

Migration 0042 adds two newsletter opt-in preferences, both Off by default. No newsletter delivery is enabled by this release.

# Portello 0.2.2 Public Beta

- Render newsletter editing on a white email canvas with the shared email rich-text toolbar, separate Image and site Logo blocks, aligned metadata controls and persistent block formatting.
- Correct movie-cover lookup and active-server artwork mapping; fetch covers in bounded parallel workers, cache live aggregates and identify partial failures without replacing live results with sample data.
- Reflect selected bold, italic, underline, list, alignment, size and colour in shared text toolbars; distinguish Block Text Colour from selected-text colour and remove the inner HEX focus outline.
- Keep destructive form feedback red and show Deleting / Deleted instead of Saving / Saved.
- Restart Portello versioning at its own 0.1 series, with newsletters introduced in 0.2.0; retain dated release history separately from Gatearr and handle cached former beta versions.
- Replace version-specific local build scripts with Build.ps1 and limit the container image to application/runtime files, migrations, licences and the CI smoke script.

Portello history below is renumbered from the former 0.8.x beta sequence; original dates and changes are retained. Database migration IDs are unchanged.

# Portello 0.2.1 Public Beta

- Organise reusable newsletters under a dedicated Newsletters menu with Admin News Templates and Media News Templates, saved template buttons and confirmed deletion.
- Match the newsletter editor to the existing builders: one toolbar/frame, palette icons, right-hand block controls and clear saved/unsaved state.
- Standardise authored variables to {variable_name} across editors and the administrator reference; migrate saved supported placeholders and their translations with migration 0041.
- Simplify the user list to USER, ROLE, STATUS, EMAIL, VERIFIED and API SYNCH, sharing email-confirmation badges with Edit User and keeping email actions on the individual account.
- Keep artist names visible when artwork loads and separate artist caption/play-count lines; match account email/password panel heights and compact General Email Settings.
- Polish group guidance, remove the group back button, start group permission accordions closed and left-align Action headings in General, User and Admin logs.

Migration 0041 converts supported saved placeholders to brace syntax. Newsletter delivery/scheduling remain future work; block functions need user evaluation in this beta.

# Portello 0.2.0 Public Beta

- Add draft newsletter builders for administrator news and viewing round-ups, with sample/live Tracearr previews, automatic movie/series/album/artist artwork and no bulk sending controls.
- Add recently added albums, album-artist rankings, configurable compilation exclusions and an optional artist image in Your Activity.
- Render email logos and buttons with presentation tables for classic Outlook; use explicit series and maintenance variables and centre the editor variable reference.
- Add configurable account-link expiry, persisted invitation/confirmation pending states, compact user rows with role and API SYNCH columns, and demo-only verification defaults.
- Tidy account verification, password and email panels; align group cards and permission sections; confirm custom-application/group deletion and warn about inherited permissions.
- Centre activity logs, capture user/admin IP addresses, restore email-log retention guidance and add an unlinked administrator variable reference.

Upgrade: migration 0040 preserves existing verification flags and adds first-use tracking and immutable link lifetimes. Update saved email templates to the explicit variable names; see docs/review-0.2.0.md.

# Portello 0.1.6 Public Beta

- Use consistent desktop, tablet and phone preview viewports, scaled to the builder canvas, with matching block selection and drag coordinates and content-based preview height.
- Refine header controls, application button sizing, maintenance save alignment and guide breadcrumbs.
- Require confirmation before deleting a maintenance notice, including after in-place navigation.
- Simplify Activity Logs guidance and remove the redundant activity toggle.
- Update dashboard personalisation links and maintenance shortcuts, and place group settings and language side by side.
- Clarify permanent content-reset confirmation and refresh the Portello roadmap.

- Add General email settings with an administrator-controlled Force email verification switch, enabled by default.
- Require a valid confirmed email before portal and service access when enforcement is enabled; include resending, rate limits, SMTP recovery and explicit verification state.
- Identify email templates, languages, pages, guides, applications and committed settings changes in activity logs; distinguish failed requests, previews and anonymous actors.
- Match email editor draft, published and error badges to the other editors, centre Add a Block, update Available Variables and remove the bottom email-log shortcut.
- Move account password requirements above Change password and clarify that existing Emby sessions will be signed out.
- Use regular font weight for maintenance badges and replace the README introduction with the Portello overview and feature list.

Upgrade: migration 0039 adds explicit mailbox verification state. Existing accounts require confirmation once when forced verification is enabled, because earlier versions did not retain reliable verification evidence. Administrators can configure SMTP or turn the policy off under Email → General email settings. Existing addresses and other portal data are retained. Back up the data volume before starting the new version.

# Portello 0.1.5 Public Beta

- Refine Portal Settings and Portal Logo sections, rename Portal Name and Save Identity, and remove extra spacing beneath timezone selectors.
- Simplify page-directory, language, user-creation and maintenance instructions; use consistent English Title Case for built-in buttons and headings.
- Reorder Appearance and Applications navigation, use Applications and Email labels, and add Email Settings, Activity Logs, Maintenance and Portal Updates dashboard blocks.
- Move theme restoration beside appearance controls, tidy Security tabs and Captcha headings, and keep configured Emby settings collapsed.
- Separate API Apps and Custom Apps into tabbed pages; return custom-link edits and deletions to Custom Apps.
- Add an administrator schedule view that retains the admin sidebar while preserving the public maintenance page.
- Add General, User, Admin, Email and Maintenance log tabs, clearer audit labels, historical category fallback and category snapshots for new events.
- Add 7, 30, 60 and 90-day log filters with text search and preserved filter selections across tabs and pagination.
- Clean up page-editor headings and help text, move the home template selector before Undo, and rename Page Settings.
- Simplify Guide Builder navigation and add Publish All to publish device menus and linked saved guide drafts together, with validation and stale-edit protection.
- Keep individual Publish Guide available and leave unrelated guide drafts private.
- Register missing interface labels, align bundled language catalogs, preserve saved translations and document language and casing conventions.
- Fix the container smoke test to verify the email persisted by the isolated Seerr simulator instead of matching translated UI text.
- Match Page Settings to block-button sizing, centre Add a Block and standardise palette labels using conventional British English Title Case.
- Replace page and guide toolbar status text with green published, orange unpublished-draft and red error badges, retaining actionable error details.
- Right-align the shortened guide/device-menu publication banners and centre desktop/mobile icon preview controls.
- Move current page titles into editor breadcrumbs and restore the System Pages breadcrumb.
- Keep {app_name} working after footer text edits, with escaped rich text and automatic updates when the portal name changes.
- Move Tracearr immediately after Seerr in both API connection tiles and settings.
- Refine custom-application edit controls, use Open in New Tab, move access-guide actions beside Name and URL, and confirm Delete Application beneath Save.
- Equalise the Users action-button spacing, remove the Email log introduction and tighten maintenance date-field help spacing.
- Add automated heading/button casing checks while preserving translation keys, saved overrides, product names and placeholders.

This revised 0.1.5 includes the review adjustments and the CI smoke-test correction. No database migration is added. Existing branding, users, layouts, guides, notices and saved translations are preserved.

Publish All publishes saved drafts linked from the current device menu. Incomplete or stale linked guides prevent partial publication. Publishing maintenance notices and sending advisory emails remain separate actions. Activity retention remains 90 days; date/search filters only change the displayed results.

Back up the data volume before upgrading. Review the demo first using docs/review-0.1.5.md.

# Portello 0.1.4 Public Beta

- Move Timezone and Date Format beneath Application Name and reduce the gap before their help text.
- Remove duplicate translation, header-editor and portal navigation links from administration pages.
- Simplify administration page headings and move the page-directory introduction above its tabs, retaining instructions inside the builder.
- Rename the language page to Language and move its sidebar entry into Appearance; rename user creation to Create User and clarify cloning.
- Use consistent maintenance badges: green for no scheduled maintenance and completed or resolved work, orange for scheduled work, red for active maintenance or service issues, and yellow for cancelled work.
- Move View schedule into the Maintenance sidebar submenu and place Save notice beside Publish to users.
- Allow administrators to delete unchanged draft notices only when no advisory emails have been queued or sent.
- Rename the builder block to Maintenance, position it above Library Updates and remove Maintenance Schedule from the add-block menu while preserving existing schedule blocks.
- Simplify the theme introduction and remove the redundant appearance-policy heading.
- Correct bundled English interface spelling to British English while preserving translation keys and saved content.
- Rename the account-page label to MY ACCOUNT.

No database migration is added in this release. Existing branding, accounts, layouts, notices and saved language overrides are preserved. The dedicated maintenance page continues to show published notices automatically. Advisory emails remain a separate administrator action.

Back up the data volume before upgrading. Review the demo first using docs/review-0.1.4.md.

# Portello 0.1.3 Public Beta

- Refine maintenance headings and explanatory text, including a clearer Add new maintenance notice section.
- Remove the per-notice timezone selector; use the timezone selected under Logo and Identity, preserving saved instants when editing.
- Improve maintenance-page spacing, italicize the reason, and bold the Start, Expected End and Affected Services labels.
- Use matching status badges: green for scheduled or completed, red for in progress, and orange for cancelled.
- Add a shared Date Format selector beside Timezone under Logo and Identity.
- Apply the shared date format to Your Activity, maintenance tiles and schedules, the maintenance page, synchronization dates and maintenance advisory emails.
- Remove the widget-specific date-format selector; preserve a consistent published legacy preference when migrating.
- Keep activity and email delivery logs in their standardized server timestamp format.

This update adds migration 0038 for the shared date-format preference. A consistent published widget preference is retained; new installations or conflicting preferences use YYYY-MM-DD until an administrator chooses a format. Dates and timestamps remain stored in their existing machine-readable forms.

Existing branding, layouts, notices and accounts are preserved. Maintenance notices remain drafts until published, and emails remain a separate administrator action.

Back up the data volume before upgrading. See docs/review-0.1.3.md for the review checklist.

---

# Portello 0.1.2 Public Beta

- Add an administrator area for planned maintenance and unexpected service incidents, with drafts, publication, timezone-aware dates, status and completion updates.
- Automatically populate the signed-in maintenance page; retain resolved and cancelled notices in its history.
- Add Maintenance tile and Maintenance schedule blocks for member pages, including existing custom schedule pages.
- Queue optional maintenance emails for active users with confirmed addresses, with an editable template and per-revision duplicate protection.
- Raise administrator invitation limits to 100 attempts per 15 minutes, retain 5 attempts per recipient, and allow 30 template/SMTP tests per administrator.
- Separate administrator email quotas from shared network addresses while retaining public account-recovery protections.
- Add neutral public-beta defaults and checks that reject accidentally tracked private configuration and cleanup files.

New installations start with no maintenance notices, no automatic notification emails, and a maintenance tile showing that no work is scheduled. New notices are drafts until an administrator publishes them. Existing page designs, branding, accounts and timezone settings are preserved.

Manage notices under Administration → Maintenance. Add a Maintenance schedule block to an existing custom page, or use the built-in /maintenance page. Expected end times are estimates; an administrator confirms completion.

Choose the desired display timezone under Logo and Identity. Server local time follows the container timezone, which may be UTC.

This release adds database migration 0037. Back up the data volume before upgrading.

---

# Portello 0.1.1 Public Beta

- Keep queued mail processing independent of integration and maintenance jobs; recover and log background failures.
- Roll back failed mail transactions before scheduling another delivery attempt.
- Add a worldwide timezone selector under Logo and Identity, with Server local time as the default.
- Display email logs, activity logs and last synchronization in the configured server timezone, including daylight saving.
- Display email action rate limits on two lines with an accurate retry countdown and disable retry until available.
- Retain the selected users-per-page option after sending invitations or refreshing the users list.

Choose your timezone under Administration → Appearance → Logo and Identity. Docker installations can use this setting without editing TZ manually.

Existing data, accounts and page designs are retained.

---

# Portello 0.1.0 Public Beta

Portello continues the Gatearr 0.6.0 codebase with the improvements developed through 0.7.6 and a new identity. Original copyright and third-party notices are retained.

## Changes since Gatearr 0.6.0

- Portello identity, original portal branding and standalone repository; application version 0.1.0 Public Beta.
- Optional persistent login and cached credential sign-in during Emby outages.
- Tracearr application tiles, tutorial links and service status; optional custom application monitoring.
- Page builder video embeds, rich text cards, independent column alignment and collapsible accordion editing.
- Activity posters, optional poster visibility, compact layout and selectable date formats.
- Identity logo favicon, aligned service tiles and configurable themed outage ribbons.
- Consistent user and group permission panels, clearer group rules and collapsible large option lists.
- Signed-out home redirects to login; redundant login navigation removed.
- Transparent text blocks, tutorial address headers and editable sign-in copy corrected.
- Email template test feedback uses full-width ribbons and visible retry countdowns.
- API entries distinguished from custom links; permission badges and application access spacing improved.

Existing installations must follow UPGRADING.md before changing containers. Back up data and retain the existing secret key.

---

# Gatearr and Fork Development History

The following history predates Portello. Its original versions and attribution are preserved.

# Gatearr 0.7.6

## Interface fixes

- Add comfortable internal padding to Seerr permission badges, including Via administrator role, Yes and No.
- Match individual Application access to the group two-column layout: administration and subtitle settings on the left, a vertical application list on the right.
- Align application switches, icons and labels, with explanatory notes inline beside each application name.
- Use a single-column layout on smaller screens.


# Gatearr 0.7.5

## Interface adjustments

- Match Seerr group and individual-user permission accordions to the Emby card style, including icons and spacing.
- Compact permission lists and keep indicators beside their labels. Use three columns on wide screens and fewer on smaller screens.
- Collapse large Emby user permission selections by default and limit overly wide value controls.
- Increase wide-screen group member lists to five columns.
- Place Date format directly below Period in the Statistics / Your Activity block editor.


# Gatearr 0.7.4

## Improvements

- Add a Date format selector to Your Activity / Statistics blocks: DD-MM-YYYY, YYYY-MM-DD, MM-DD-YYYY, DD/MM/YYYY and MM/DD/YYYY. Existing blocks keep their format until changed.
- Add bold, italic, underline, colours, font sizes and lists to Text card content. Existing plain text is preserved.
- Use three permission-selection columns and four member columns on wide screens, with responsive layouts for smaller screens.
- Keep permission indicators next to their labels and limit overly wide rule dropdowns.
- Make success and failure email-test ribbons span the full editor width.


# Gatearr 0.7.3

## Features

- Simplify Emby group switches to Leave unchanged / Enabled / Disabled. Other values use Leave unchanged / Set for group, with their controls shown only when managed.
- Collapse large group selections such as excluded subfolders, allowed devices, text lists and schedules. Existing saved policies and permission application remain compatible.
- Add Text card blocks with editable headings and text, icon or image watermarks, application-card effects, and optional portal-page or web links.
- Show email test feedback as centered ribbons at the top of the editor. Success fades after six seconds; rate-limit failures count down and temporarily disable the test button. Other sending failures remain visible.

## Fixes

- Keep unsaved subject and template content in the editor after a failed or rate-limited test.
- Hide the redundant header Sign in link on the login page and its preview.
- Keep the API suffix on built-in application choices, and show custom link names without a suffix.


# Gatearr 0.7.2

## Fixes

- Redirect signed-out visits to /home to /login, including expired sessions.
- Use shorter API / Custom labels for application choices in Page builder.
- Remove excess space above collapsed accordion question headings.
- Disable frosted-glass blur on transparent page blocks, including text blocks on My Account.
- Clearly state that rate-limited email template tests send no email, with the actual remaining wait in seconds.
- Add coverage confirming that season template tests send independently of personal notification preferences. The existing five-tests-per-15-minutes limit remains unchanged.


# Gatearr 0.7.1

## Interface improvements

- Show Online / Offline on monitored application tiles, with editable translated labels.
- Distinguish built-in applications and custom links in Page builder, preserving published tile names.
- Add Show service warning ribbons under Page colours and layout. This per-page setting is independent of tile warnings and defaults to enabled.
- Center warning ribbon text and use service brand colours, with a neutral fallback for unrecognised custom applications.
- Collapse each accordion question editor under its question heading. New questions open automatically; expanded items stay open during editing and reordering.
- Rename the Access guide block to Device Tutorials. Hide its Add block option when already present, and restore the option when the block is deleted.
- Remove the duplicate Administration tools shortcut, retaining its empty slot so Manage access stays the same size beside Personalize.


# Gatearr 0.7.0

## Features

- Add a Show poster toggle to Statistics blocks. Disable it to display the series title instead.
- Add Monitor connection status to each custom application link. Monitoring is off by default; enable it per link and enable Show connection status on the Applications block.
- Check custom application URLs from Gatearr in the background about once a minute. Sign-in redirects and authentication prompts count as online. Custom status is visible to administrators.
- Use the Logo and Identity image as the browser favicon, updating it when the logo changes.
- Add Video blocks with optional titles and descriptions, YouTube embeds and direct MP4/WebM video URLs, playback controls and no autoplay.

## Fixes

- Align icons and text across application tiles by reserving the status row on tiles without monitoring.


# Gatearr 0.6.4

## Interface adjustments

- Lift the series cover and metric values by 36 pixels when the four-metric activity layout fits on one row.
- Preserve cover size and aligned metric labels, with normal spacing for narrower layouts.

## Fixes

- Use the existing editable sign-in instruction for Tracearr tutorial headers.
- Apply saved language customizations to both draft previews and published tutorials.


# Gatearr 0.6.3

## Interface adjustments

- Align all viewing-activity labels on a shared row.
- Center the most-watched series cover over its label, with numeric values aligned to the cover's lower edge.
- Add Horizontal alignment (Left, Center, Right) and Vertical alignment (Top, Middle, Bottom) controls to Columns blocks.
- Position column content within the full available block height.

## Fixes

- Resolve the public Tracearr tutorial address for existing guides, editor previews and address placeholders.
- Show a Tracearr account sign-in hint in its tutorials.
- Preserve existing column alignment until a vertical alignment is explicitly selected.


# Gatearr 0.6.2

## Interface adjustments

- Center the keep-me-logged-in toggle and its label as a single row.
- Display the most-watched series cover using user-scoped Emby/Jellyfin artwork.
- Show the full series title when artwork cannot be loaded.

## Improvements

- Restore Tracearr in the Applications picker with Direct link and Access guide options.
- Allow portal members to open Tracearr and published tutorials with their own native sign-in.
- Preserve the card's selected row through draft saves, reloads and publication.
- Display cached online/offline status and connection warnings for Tracearr.
- Probe its public interface when no Tracearr API connection is configured.
- Synchronize published Tracearr browser addresses with card links and health checks.


# Gatearr 0.6.1

## Improvements

- Verify the last successfully used Emby or Jellyfin password locally during connection failures or upstream server errors.
- Keep valid portal sessions, portal settings, and locally authorized service proxies available during media-server outages.
- Show connection-problem notices for the configured services visible to each user, refreshed every minute.


# 0.5.1 — 2 November 2026

## 0.6.0 — 2026-11-04

### New features

- **Themes:** Six new light and dark themes with matching Gatearr logos and a visual preset gallery.
- **Text editing:** Insert guide and email variables at the cursor with convenient buttons.

### Fixes

- Keep theme previews separate from saved palettes and prevent overlapping theme saves.
- Preserve the selected appearance mode when applying and publishing a theme.


## Improvements

- **Text editing:** Use shared font-size and colour controls, reapply colours to new selections and adjust text-block spacing.
- **Application status:** Show optional connection indicators and compact warnings, with automatic checks every minute.
- **Page links:** Choose Gatearr pages directly in buttons; links follow address changes and page permissions.

## Fixes

- Save notification emails without a link; keep action links required for invitations, verification and password recovery.
- Keep breadcrumbs through the final device and choose whether guide-page blocks appear only at the start or throughout the guide.
- Use consistent button styling and spacing; remove redundant page-creation and navigation controls.
- Restrict shared header and footer editing to their own builders; remove Accordion from the footer palette.
- Refine interface wording and complete new labels in all 21 bundled languages.

# 0.5.0 — 29 October 2026

## New features

- **Page builder:** Create pages with shared blocks, FAQ accordions, compact titles and page menus; manage drafts, visibility and deleted pages.
- **Access guides:** Build application guides inside editable pages, with optional device-navigation buttons and guides for custom URL applications.
- **System pages:** Customize the header, footer, sign-in, password recovery and My account pages; restore missing functional blocks from the builder.
- **Permissions:** Use one audience selector for pages, blocks and widgets, combining administrators and selected groups; menus follow the same access rules.
- **Statistics:** Keep Emby and Seerr in the user row, place configured Tracearr statistics below, and reserve native Tracearr access for administrators.

## Fixes

- Explain which unpublished guide blocks access-guide publication, while keeping draft content private.
- Preserve text alignment in edited email templates, previews and sent messages, including multiline email addresses.
- Keep image alignment, saved upload previews and pixel/percentage sizing consistent in the builder and published pages.
- Keep application-card destinations independent and distinguish native applications from custom URL applications with the same name.
- Separate page activation from publishing drafts; show the correct relative guide addresses and flag guides unused by Home.
- Provide clear duplicate-address errors and safe page deletion, restoration and permanent deletion with confirmation.
- Reset custom content and presets completely while retaining accounts, permissions, configured integrations and SMTP settings.
- Use the same compact rich-text toolbar for page content and guide steps, with underline, lists, colour and alignment.
- Prevent clipped page actions, translation filters, Seerr permission statuses and guest-header controls on phone and tablet layouts; keep switches at a fixed width.
- Expose shared-header navigation labels in Translations and retain localized page, accordion, account and header content across all bundled languages.

# 0.4.4 — 27 October 2026

## Improvements

- Upload separate light and dark logos; existing single logos remain compatible.
- Choose light, dark or automatic appearance before signing in when the administrator permits it.
- Add smooth, accessible transitions to device choices and guides.
- Group changelog highlights by topic in compact independent columns.
- Review interface wording and fill missing translations across all 21 bundled language packs.

## Fixes

- Accept email templates up to 50,000 characters, retain sanitization and explain oversized input; improve subject/editor spacing.
- Keep group Seerr permission switches compact and aligned.
- Show unavailable embedded-tool access with an explanation while retaining direct links.
- Allow disabling an offline integration without revalidating its saved settings.

# 0.4.3 — 26 October 2026

## Improvements

- Choose opening behavior per application card: direct link, embedded tool or media guide. Unconfigured tools offer a direct URL field.
- Size images in pixels or percent; resize/crop large uploads and see saved-image previews.
- Group release history by series and add a GitHub roadmap shortcut.
- Refresh guide cards, simplify guide editing and unify builder navigation. Keep templates exclusive to Portal; add My account background artwork.

## Fixes

- Keep same-named custom applications editable and independent; isolate each card’s destination and draft changes (#4, #6).
- Correct image alignment, responsive sizing and empty placeholders (#8).
- Fix Tdarr resources with hash-based URLs and improve connection guidance.
- Preserve media ports/paths and safely fall back to the public Emby interface when automatic sign-in is unavailable.
- Restore theme persistence, spacing and color-control alignment; remove duplicate widget titles. Place Library updates and Statistics last, preserving the Tracearr logo.

The deployment-specific Emby port report (#5) still needs confirmation from the reporter. Music support remains on the roadmap without an ETA.

# 0.4.2 — 25 October 2026

## Interface and navigation

- Refresh the portal and administration with a shared diffuse landscape, palette-derived glass surfaces, consistent rounded controls and animated ON/OFF switches. Improve contrast and responsive layouts across Blue Boréal, Electric Lime and Neon Rose in light and dark appearances.
- Reorganize the administration landing page into a compact card directory. Smooth sidebar selection and submenu expansion without stretched panels or page jumps; preserve the header and keyboard focus during dynamic navigation.
- Simplify the account menu onto one glass surface, distinguish the active language from a subtle hover state, and reuse the existing muted red for Sign out.
- Save supported preferences dynamically with animated feedback and preserved scroll, including subtitle choices and Bazarr configuration.

## Portal and builders

- Integrate Emby/Jellyfin library counts and Seerr request quotas directly into their application cards, replacing the two standalone widgets. Portal builder offers optional card information, enabled in default presets, while retaining existing settings and audiences.
- Make application purposes clearer: Access media and Request new movies & series appear below application names, before statistics. Large cropped service artwork adds depth without hiding content.
- Offer exact or promotional media counts, rounded down to tens or hundreds, including optional episode counts. Explain Seerr quotas with real periods, limits, remaining counts and aligned progress bars, including unlimited/unavailable states.
- Fix Portal builder layouts after dynamic navigation by preserving stylesheet order. Adapt tools and editing panels to the builder's available width, keep labels readable, and group application switches and reorder controls consistently.
- Add matching Choose another device buttons above and below every access guide.

## Bazarr subtitle preferences

- Let authorized users select subtitle languages from My account for one administrator-selected shared Bazarr language profile. This permission is independent of access to the Bazarr interface and is available only after complete integration setup.
- Set individual or group language limits, with a selected/allowed counter and add/remove controls. Already-configured languages remain selectable and count toward personal capacity without duplicate profile updates or warnings.
- Choose free replacement, a configurable lock in days, or an indefinite lock with administrative unlocking. Enforce locks on the server. Removing a personal choice does not remove shared Bazarr languages or downloaded subtitles; availability still depends on each library title.
- Preserve existing profile options and languages, detect concurrent changes, and verify the native API readback.

## Administration and fixes

- Add administrator-only SMTP history under Activity log, with shortcuts at the bottom of Emails and the mail editor. Record recipient, subject, purpose, SMTP acceptance and safe failure details without retaining message bodies, private links or SMTP credentials. SMTP acceptance does not prove delivery to the recipient's inbox.
- Manage language by user or group, falling back to Gatearr's default when a group has no active language. Apply the effective language to the interface, emails and Seerr synchronization without overwriting personal preferences.
- Refresh published theme colors and backgrounds together, including during navigation. Improve mobile user rows and prevent persistent mouse-focus outlines on page titles while retaining keyboard focus indicators.
- Fix Tdarr runtime resources, CSS paths, APIs and WebSockets through the protected proxy, with retry feedback for incomplete loading. An isolated native Tdarr 3.01.00 server was exercised through signup, dashboard and WebSocket traffic; deployment-specific compatibility still requires verification.

# 0.4.1 — 23 October 2026

- Remove nested scrolling from portal-builder side panels and size its preview to the full page content.
- Size access-guide previews to their full content, including phone preview widths, and use the builder page for scrolling.
- Flatten access-guide choice and step rows, group reorder arrows beside editing actions and give every breadcrumb the same height.
- Replace the account-menu language dropdown with direct flag/name buttons and a visible active-language check.
- Add a complete access-guide breadcrumb through the final device, clickable parent menus and an explicit device-picker return; fix the preview back link and save pending drafts before leaving.
- Keep the global header stationary between portal and wide admin pages and preserve the capsule slide during dynamic navigation.
- Implement the approved structured user profile, full-width user/group permission accordions and automatic account-menu language selection.
- Add the approved fixed administration sidebar and unify local navigation as sliding capsules with service logos and dynamic loading.
- Align user-list controls and add proportional logo resizing with an interactive crop/zoom tool in identity and setup.
- Improve text, links, capsules, account badges, focus indicators and bundled wordmarks across all six theme variants, especially Electric Lime light.
- Add dynamic user search/pagination, compact group settings, full-width password settings and consistent image upload controls.
- Test entered integration settings before saving; improve URL Base, authentication and network diagnostics.
- Proxy the Tdarr WebUI through authenticated Gatearr routes, including assets, native cookies and WebSockets.
- Limit customizable labels to public user journeys, show the edit language and retain native admin translations.
- Offer active email languages only and improve the factory invitation while preserving custom templates.
- Preserve existing grants while disabling new grants to unconfigured tools.
- Center CAPTCHA forms, remove the Member caption, fix quota spacing and make assistance language changes session-local.
- Keep default media/request widgets aligned with their apps and Tracearr on its own row.


# 0.4.0 — 23 October 2026

## New features

- Installer: five-stage multilingual installation with dynamic navigation, logo upload and initial preset selection; native PNG application logos and separate server/API tests.
- Conditional fresh-install portal defaults, editable afterward without replacing saved layouts; rename the blue preset to Blue Boréal.
- Capsule top navigation, native Emby/Jellyfin user photos, consolidated email-only preferences and guarded group rename/deletion.

- Three editable theme presets: Blue Boréal, Electric Lime and Neon Rose, each with light/dark variants and an animated personal appearance capsule.
- Tracearr personal statistics, explicit server/account matching, native interface access, and admin-only Tdarr interface access.
- Independent compact media, Seerr, Tracearr and Library updates blocks with optional app logos and audience priorities.
- Personal request availability and new-season announcements, optional Tracearr-dependent season email template and notification preferences.
- Locally bundled Cap protection for sign-in and password recovery, with per-form controls and aggregate statistics in Security → Captcha.

## Interface adjustments

- Keep all five setup steps aligned on small screens and show group permission differences as readable stacked comparisons on phones.
- Preserve the Jellyfin address placeholder and selected preset logo when switching installation languages.

- Review current native media-server and Seerr rights before adding group members; show only differences with a paginated, per-user confirmation and reject stale reviews.
- Apply the approved compact language panel with flags and inline settings; remove the assistance explanatory sentence from user account settings.

- Align email-template actions in a responsive grid and compact the appearance-policy controls.
- Use application logos for widget palette entries and disable them until their services are connected, including Jellyfin equivalents.

- Color presets preview immediately without changing navigation geometry; improve theme and translation spacing.
- Save themes, connections, emails, translations, security and notification preferences without reloading the page; the appearance capsule also switches in place.

- Media widgets automatically count the current user’s authorized content, without an administrator library selector or sums of overlapping views.
- Unified Applications & API overview, expandable service settings and read-only diagnostics, separate from saving.
- Existing compact controls and red/green status indicators are retained across light and dark themes.

## Security hardening

- Update the vulnerable Certifi trust store to 2026.10.19.
- Revalidate native account status for administrator requests and native-tool proxies; block privileged actions if verification fails.
- Refuse blank/passwordless native authentication, keep native administrator tokens out of automatic-login URLs, reject encoded proxy traversal, and suppress recovery-token referrers.
- Document public deployment requirements and the privileged native-service trust boundary.

## Bug fixes

- Align nested widget columns with application cards at every breakpoint, and keep metrics inside narrow blocks.
- Restore the Tracearr-dependent new-season template link in the main email menu.
- Keep captcha-required alerts on the current form and show a visible local checkmark after completion.

## Improvements

- Allow PNG/SVG uploads up to 5 MiB, remove remote image URLs across editors, and enforce the rule on legacy writes and public pages.
- Enforce Tracearr dependencies across mail editing and translation routes.

- User-scoped data, server-bound Tracearr identities, incremental library baselines and send-time notification authorization checks.
- Cap Core and solver assets run locally inside the Gatearr container, without a dashboard, Redis or cloud CAPTCHA account.

# Gatearr 0.3.4

## Bug fixes

- Recompute update availability against the installed version, including cached results; identical versions no longer trigger an update badge.
- Image widths set in the email builder are respected in editing, preview and saved messages.

## Interface adjustments

- Permission selections expand with the page, without nested scroll regions; library controls use the available width.
- Email template and language selectors, subject, save status and editing actions use an aligned responsive header.
- Email block deletion uses the same red danger button as the portal builder.
- Updates and feedback share the left overview column; customization reset is on the right.
- Release history shows each version once, expands only the installed version and marks it with a green current-version indicator.

## Improvements

- Reviewed interface terminology across all 21 bundled languages, with natural app wording for navigation, accounts, permissions, guides, email editing and updates; administrator overrides are preserved.

# Gatearr 0.3.3

## Bug fixes

- Public Emby/Jellyfin browser links and Emby automatic login share the application URL; legacy branding addresses migrate without replacing an existing application address.

- Group editors now share typed media-server controls with user editors, including schedules, devices, ratings and folders; unavailable settings are preserved.
- Uploaded identity logos are accepted and reused on the portal and sign-in page.

- Existing guide steps can be selected and edited, including older guides without step identifiers.
- Email account forms submit to the correct endpoint; changing the administrator email returns to sign-in.
- Unauthorized applications no longer reserve empty grid columns.
- Device icons are consistent in the guide editor, live preview and published pages.
- Responsive builder palettes, form controls and application selectors no longer overflow narrow screens.

## Interface adjustments

- Group editing separates members, media-server permissions, Seerr permissions and admin tools into tabs, preserving unsaved changes between tabs. Group headers and user/group admin tools share compact, consistent spacing.

- The full-width Logged as banner remains visible while scrolling. Account safety panels, clone forms and integration sections use consistent spacing.
- Email editing uses the portal builder layout: draggable block palette, central message canvas and property inspector, with undo/redo and desktop/phone previews.

- Compact user account cards, categorized native permission controls and named selections replace long permission tables and JSON fields.

- Transparent footer, clearer titles and consistent red/green library-access indicators. Shared 40 px form controls, compact utilities and understated horizontal navigation tabs.
- Invitation column shows confirmed emails and retains pending addresses for resending.
- Security settings are grouped under Users.
- Personalized portal-view action beside the user name and a full-width red Logged as banner.
- More natural navigation labels across supported languages, including Appearance instead of a literal branding translation in French.
- Collapsible application settings show one application at a time, with full-width fields, ordering controls and compact inactive entries.
- Guide step editing separates optional buttons, image uploads and duplicate/delete actions, with clear destination guidance and responsive spacing.

## Improvements

- Branding supports PNG/SVG logo uploads, logo/name display modes and a customizable browser-tab title.

- Read-only media-server and Seerr permission snapshots refresh every five minutes; stale forms are rejected without overwriting newer remote changes.
- Emby and Jellyfin policy editors use native device, folder and rating metadata, preserve unrelated settings and verify writes by reading them back.

- Block-based email editing with text, headings, images, dividers, buttons and live preview.
- Editable and translatable application subtitles.
- Release notes organized by category.
- Connection tests show resolved IP, reachability, response time and API status; SMTP connection testing verifies saved settings without sending an email.

# Gatearr 0.3.2

- Sign in with a username or the account email, verifying the same native media identity.

- Username editing updates the media login and queues verified Seerr display-name synchronization, with retries on failure.
- Application counts cap each row, preserve older selections across rows, and keep configured applications visible in the builder preview.
- Content reset retains legacy public application URLs; save confirmations use a contrasting green badge.

- Review fixes: clean group layouts, request quotas per user/group, optional Seerr counters and readable activity messages.
- Dedicated Access guide tab, easier page selection, pixel-sized spacing blocks and save feedback.
- Bundled application PNGs, complete desktop/mobile/TV starter guides, Seerr direct-link defaults and an explicit content reset preserving server connections.

- Access guides and safe editing of saved portal blocks without opening application links.
- One Applications & API card per application, refreshed administration navigation and live theme previews.
- Compact user tabs, single-group permission ownership, Seerr permissions and request summaries.
- Account deactivation rotates remote passwords, blocks Gatearr recovery and preserves the disabled state during imports. Reactivation allows password recovery.
- Choose the default language during setup. English can be disabled; at least one language must remain active.

# Gatearr 0.3.1

- Applications & API combines application links and server connections in one administration page.
- Application rows have selectable applications, column counts and drag ordering; My account is an explicit application.
- Portal builder owns How to editing; native tools require explicit per-user access.
- Compact Translations / Labels, clearer administration navigation and configurable password complexity.
- Taller tool frames, cleaner account settings, GitHub feedback links and installation guidance.

Existing data is preserved. Review your application rows in Portal builder after upgrading. See UPGRADING.md for migration behavior.

# 0.3.0 — 2026-10-20

- One visual studio for the public sign-in page, member home and shared footer, with pointer/touch drag-and-drop, real live previews, responsive widths, nested columns, rich text and image uploads.
- Edit page and block colors, gradients, buttons and hover states directly in the studio. Move the sign-in form without removing it, use starter templates, undo/redo, autosaved drafts and explicit publication with conflict detection.
- Replace How to forms with a visual choice tree, breadcrumbs and drag-and-drop cards. Choose direct links, more choices or a guide; write and reorder rich guide steps with uploaded images, download buttons and reusable server variables.
- Keep My account after applications and enabled admin tools. Bundle original PNG logos for Emby, Jellyfin, Seerr, Radarr, Sonarr and Bazarr while preserving custom icon choices.
- Include twenty additional editable language packs, with interface, default email and starter-guide translations; English alone is enabled on a fresh installation. Existing enabled languages and overrides are preserved.
- Place authenticated connection summaries for configured services above the forms, align Emby/Jellyfin and Seerr side by side and remove translation settings from API connections.
- Preserve existing layouts, guide IDs, published snapshots, accounts, uploaded assets, encrypted connections and the compressed-response proxy fix from 0.2.3.

# 0.2.3 — 2026-10-20

- Fix unreadable Radarr, Sonarr and Bazarr pages caused by compressed upstream responses: preserve wire bytes and Content-Encoding together.
- Replace the browser Accept-Encoding header instead of combining it with identity; preserve streamed HTML, scripts and images without optional server-side decompressors.

# 0.2.2 — 2026-10-19

- Increase button and navigation contrast and align service fields and user invitation controls.
- Replace text-only icon lists with a searchable visual picker for all 2,060 bundled Font Awesome Free 6.7.2 icons, including Solid, Regular and Brands.
- Remove external icon URL input from services and How to choices; keep PNG/SVG uploads and validated Font Awesome selections.
- Fix tool connection diagnostics, accept private root or prefixed URLs and ignore incomplete disabled optional tools. Preserve safe form fields on error without exposing API keys.
- Show every enabled Radarr, Sonarr and Bazarr application to Gatearr administrators automatically, including custom portals without service blocks. Member tool grants remain independent.

# 0.2.1 — 2026-10-19

- Dark-only appearance with a darker, subtle background gradient and editable colors.
- Clear active parent/child administration navigation and consistent button spacing.
- Radarr, Sonarr and Bazarr embedded under /tools on the portal hostname, with per-request permissions.
- Footer editor shows only the selected columns, with rich text and inline PNG/SVG uploads; hidden drafts are retained.
- Hide the language selector when only one language is enabled.
- Readable audit actions, username snapshots and redacted change details.

# Changes

## 0.2.0 — 2026-10-19

- Grouped administration, intuitive service creation and How to editing.
- Retired Tracearr integration and removed its saved credentials/jobs/preferences.
- Audited, expiring user assistance using live member sessions.
- Optional Radarr/Sonarr/Bazarr origin-isolated proxies and individual user grants.
- Direct administrative account changes and encrypted localized notifications.
- Editable light/dark themes, gradients and appearance policy.
- Centered rich footer columns, sanitized SVG and bundled Font Awesome.
- Consistent controls, account service card and preserved setup fields.
- Storage preflight and explicit installation prerequisites.


## 0.1.0 — 2026-10-19

- First public multiarchitecture Docker release, refreshed once at the owner's request.
- Installed version/build, admin changelog and GitHub update indicator.
- Global footer builder with text, links, PNG logos and draft previews.
- Editable Windows/Mac/Android/iPhone guides and default Seerr journey.
- Transparent logo styling and matching blue/cyan default theme.
- Complete media policy editor, per-field readback indicators and shared user groups/libraries.
- Optional Seerr automatic session handoff through the existing reverse proxy, with expiring single-use tickets.


## 2026-10-16 — Unified Gatearr portal

- English is the only bundled language. Additional languages and all text are managed on one translation page per language.
- Media API keys are required in the setup wizard and stored encrypted; removed environment-based API configuration and installation tokens.
- Gatearr naming throughout the source, containers, database and cookies. Upgrade instructions preserve existing data volumes and encryption keys.
- Numbered setup breadcrumbs. Completed installations use API connections instead of a persistent wizard entry.
- Separate Branding, Emails, Services and Users pages, plus consistent prominent back buttons throughout administration.
- Cached authenticated connection health, green/red indicators, keyboard-accessible hover details and manual refresh.
- Customizable button hover color, including draft and published themes.
- Per-user Seerr/Tracearr status indicators only when the relevant connector is configured and enabled.
- One account language for the interface, email delivery and Seerr settings, with retry/verification. Tracearr's client-only language limitation is stated explicitly.
- Emby library permissions use virtual-folder GUIDs rather than numeric navigation IDs, preserve unrelated policy and verify the write.
- Existing features retained: PNG uploads, WYSIWYG mail, nested device guides, portal blocks, secure email verification/reset, roles and media user cloning.
