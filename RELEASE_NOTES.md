# Portello 0.8.1 Public Beta

- Keep queued mail processing independent of integration and maintenance jobs; recover and log background failures.
- Roll back failed mail transactions before scheduling another delivery attempt.
- Add a worldwide timezone selector under Logo and Identity, with Server local time as the default.
- Display email logs, activity logs and last synchronization in the configured server timezone, including daylight saving.
- Display email action rate limits on two lines with an accurate retry countdown and disable retry until available.
- Retain the selected users-per-page option after sending invitations or refreshing the users list.

Choose your timezone under Administration → Appearance → Logo and Identity. Docker installations can use this setting without editing TZ manually.

Existing data, accounts and page designs are retained.
