> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.4 Public Beta review

## Appearance and navigation

- Timezone and Date Format sit beneath Application Name, with help text close to the selectors.
- Duplicate translation and header-editor links are absent from Appearance.
- Language is under Appearance in the sidebar, with its page and email-editor link labelled Language.
- Create User appears in the Users submenu and breadcrumb; the description explains cloning an existing user.
- The account page label reads MY ACCOUNT.
- The requested large headings are absent from the administration overview, Appearance, pages directory, Themes, Users, Groups, Create User, Security, Applications & API, Emails, Maintenance, activity logs and Updates.
- The pages-directory brief appears above its tabs, using normal paragraph text; editing instructions remain inside the builder.
- The Themes introduction explains presets, light and dark palettes and user appearance policy, without a separate Appearance policy heading.
- Bundled English labels use British spelling, including customise, colour, centre and synchronisation. Saved custom translations remain authoritative.

## Maintenance

- The tile uses badges, including No Scheduled Maintenance.
- Green means no scheduled maintenance or completed/resolved; orange means scheduled; red means in progress or Service Issue Under Investigation; yellow means cancelled.
- The maintenance page uses the same colours and has no Back to home button.
- View schedule is beneath Maintenance in the admin sidebar, with no duplicate top-right button.
- Save notice is beside Publish to users, wrapping on narrow screens.
- A red Delete button appears at the top right only for saved drafts without any queued or sent advisory history.
- Published notices, drafts with advisory history and notices changed since loading cannot be deleted.
- Maintenance appears immediately above Library Updates in the builder. Maintenance Schedule is absent from the add-block menu; existing embedded schedule blocks and the dedicated maintenance page still render.

## Retained behaviour

- Date format and timezone preferences continue to work; activity and email logs retain their standard server timestamps.
- Drafts remain hidden until published. Publishing does not send an email.
- Existing layouts and account data are preserved.

Test in the demo before changing production notices or sending real emails.
