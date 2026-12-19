# Portello 0.8.6 Public Beta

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

# Portello 0.8.5 Public Beta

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
