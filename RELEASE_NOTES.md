# Portello 0.8.2 Public Beta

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
