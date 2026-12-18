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

No database migration is added. Existing branding, accounts, layouts, notices, guides and saved language overrides are preserved. New untranslated labels use English fallback text. Activity retention remains 90 days; the date selector filters the display without shortening retention. Older audit categories use available actor information and action paths.

Publish All publishes only saved drafts linked from the current device menu. Empty, invalid or stale linked guides block publication without a partial update. Publish Guide remains available for individual updates. Maintenance publication and advisory emails remain separate actions.

Back up the data volume before upgrading. Review the demo first using docs/review-0.8.5.md.
