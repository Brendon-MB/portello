# Upgrading to Portello 0.2.4 Public Beta

Apply the complete patch to the reviewed **0.2.3 Public Beta** source checkout, using [the review notes and PowerShell commands](docs/review-0.2.4.md). Commit as **Release Portello 0.2.4 Public Beta**.

Back up the full persistent data, Compose/environment files and current image digest. Preserve SECRET_KEY, bootstrap.json, database/volume names, public URL and the working trusted-proxy setting. Never use `down -v` on the live installation.

Startup applies migrations **0043–0044**, keeping this feature’s initial media controls Off, adding the two 30-day switches and creating publication/schedule/run/delivery storage. No template is published and no schedule is enabled by upgrading. Other notification/statistics choices, verification, accounts, tokens and authored templates are retained. Later user newsletter choices are saved normally.

Existing Viewing Roundup and Recently Added identities become the 7-day editions. New 30-day editions start as independent copies, including available language versions. Review copied/default content before publishing. Old ad-hoc template rows remain retained but inactive; no earlier cleanup/restoration script is repeated.

**Save Draft does not send. Send a Test to My Email sends only to the initiating administrator’s confirmed address. Administrator Publish queues a real confirmed-audience broadcast. Media publication additionally needs an explicitly enabled schedule and recipient opt-ins.**

Wait for the full Actions workflow and **v0.2.4** release to succeed before deploying `ghcr.io/brendon-mb/portello:0.2.4`. Verify health/version, accounts, previews, test email and defaults first. See [newsletter operation details](docs/newsletters-preview.md) and [logging review](docs/logging-review.md).

Rollback restores the previous image **and its matching pre-upgrade data backup together**. Do not assume 0.2.3 can safely operate a database containing queued 0.2.4 delivery work. The earlier version-history correction and Gatearr attribution remain unchanged.
