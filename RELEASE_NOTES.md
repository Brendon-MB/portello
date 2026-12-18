# Portello 0.8.4 Public Beta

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
