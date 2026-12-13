# Gatearr 0.7.2

## Fixes

- Redirect signed-out visits to /home to /login, including expired sessions.
- Use shorter API / Custom labels for application choices in Page builder.
- Remove excess space above collapsed accordion question headings.
- Disable frosted-glass blur on transparent page blocks, including text blocks on My Account.
- Clearly state that rate-limited email template tests send no email, with the actual remaining wait in seconds.
- Add coverage confirming that season template tests send independently of personal notification preferences. The existing five-tests-per-15-minutes limit remains unchanged.

## Upgrade

Continue using ghcr.io/brendon-mb/gatearr:personal. No new database migration is required.
