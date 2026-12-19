# Portello 0.8.8 Public Beta

- Organise reusable newsletters under a dedicated Newsletters menu with Admin News Templates and Media News Templates, saved template buttons and confirmed deletion.
- Match the newsletter editor to the existing builders: one toolbar/frame, palette icons, right-hand block controls and clear saved/unsaved state.
- Standardise authored variables to {variable_name} across editors and the administrator reference; migrate saved supported placeholders and their translations with migration 0041.
- Simplify the user list to USER, ROLE, STATUS, EMAIL, VERIFIED and API SYNCH, sharing email-confirmation badges with Edit User and keeping email actions on the individual account.
- Keep artist names visible when artwork loads and separate artist caption/play-count lines; match account email/password panel heights and compact General Email Settings.
- Polish group guidance, remove the group back button, start group permission accordions closed and left-align Action headings in General, User and Admin logs.

Newsletter templates remain save/preview only. Media News is intended for routine delivery and Admin News for manual logged sends; those sending controls are not part of this beta. Newsletter block functions are awaiting user review following the editor changes.

Migration 0041 automatically converts supported saved dollar-style placeholders to `{variable_name}` in email templates, newsletter content, browser titles and authored portal content, including associated translations. Variable names remain specific to their context. Unsupported old `title`/`details` names are not renamed or aliased.

Back up persistent data before upgrading. Rollback requires the matching previous image and database backup. This release does not repeat the completed email-verification or test-newsletter cleanup utilities.

See [review checklist](docs/review-0.8.8.md) and [PowerShell deployment instructions](docs/deploy-0.8.8.md).
