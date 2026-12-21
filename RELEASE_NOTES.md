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

Read [the review checklist and PowerShell commands](docs/review-0.2.4.md) before deployment. Back up persistent data and preserve deployment secrets, volumes and trusted-proxy configuration.
