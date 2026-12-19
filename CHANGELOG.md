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

Upgrade: migration 0040 preserves existing verification flags and adds first-use tracking and immutable link lifetimes. Update saved email templates to the explicit variable names; see docs/review-0.8.7.md.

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

This revised 0.8.5 includes the review adjustments and the CI smoke-test correction. No database migration is added. Existing branding, users, layouts, guides, notices and saved translations are preserved.

Publish All publishes saved drafts linked from the current device menu. Incomplete or stale linked guides prevent partial publication. Publishing maintenance notices and sending advisory emails remain separate actions. Activity retention remains 90 days; date/search filters only change the displayed results.

Back up the data volume before upgrading. Review the demo first using docs/review-0.8.5.md.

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

Back up the data volume before upgrading. Review the demo first using docs/review-0.8.4.md.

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

Back up the data volume before upgrading. See docs/review-0.8.3.md for the review checklist.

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

# Portello 0.1.0 Public Beta (Leaving the Gatearr fork to become an independant build)

Portello continues the Gatearr 0.6.0 codebase with the improvements developed through 0.7.6 and a new identity. Original copyright and third-party notices are retained.

## Changes since Gatearr 0.6.0

- Portello identity, original portal branding and standalone repository; application version 0.8.0 Public Beta.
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


# Gatearr 0.6.1 (Forked from Gatearr 0.6.0)

## Improvements

- Verify the last successfully used Emby or Jellyfin password locally during connection failures or upstream server errors.
- Keep valid portal sessions, portal settings, and locally authorized service proxies available during media-server outages.
- Show connection-problem notices for the configured services visible to each user, refreshed every minute.
