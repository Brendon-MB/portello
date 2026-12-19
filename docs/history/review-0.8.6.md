> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.6 Public Beta Review

Based on the revised 0.8.5 source (`fe8bf9f`). Apply this patch after the revised 0.8.5 changes.

- Page Builder uses 1200px desktop, 768px tablet and 390px phone viewports, scaled to fit the canvas. Check repeated switching with columns, images, application cards and accordions. Selection and dragging use the same scale. Preview height follows content rather than retaining the previous viewport's height.
- Header matches Page Settings button sizing. The preview's draft reminder is removed.
- Device-menu publication text reads “Publish all device menus and linked guides.”
- Save Application, Add Application and Delete Application use matching button sizing.
- Save Notice sits at the right of its existing row. Cancel the maintenance delete prompt and verify the notice remains; confirm to delete an eligible draft. Published or previously advised notices retain their existing deletion protection.
- Activity Logs places “Logs are retained for 90 days. Secrets are never recorded.” above the tabs and removes the redundant show-all link.
- Dashboard personalisation entries use Title Case and the requested descriptions. Footer is removed from this panel. Maintenance offers Schedule and Add Notice shortcuts.
- Guide editors show the guide title after Administration · Guide Builder; renaming a guide updates it.
- Group settings and language share a row when space permits and stack on narrow screens. The membership/security brief sits below the breadcrumbs; the large group-name heading is removed. The permissions brief stays above the permission tabs.
- Permanent content-reset acknowledgement includes “and this cannot be undone.”
- ROADMAP.md removes memberships, Aurora and integrated setup/reverse-proxy plans, renames invitations and shortens music support as requested.

The combined release also includes the README replacement, account password panel wording/requirements placement, email editor badges and centred palette heading, maintenance badge weight, detailed audit metadata, explicit email verification state and the General email settings policy switch. See RELEASE_NOTES.md and UPGRADING.md.

Migration 0039 is required. Existing addresses are retained; verification must be completed once when the policy is On. Administrators retain SMTP and policy controls. This replaces the earlier draft's statement that no migration was required.

Release validation results and environment limits are recorded in VALIDATION.md.
