# Upgrading to Portello 0.2.3 Public Beta

Apply the complete 0.2.3 patch to the current **0.2.2 Public Beta** source checkout. Use the commands in [review-0.2.3.md](docs/review-0.2.3.md). The release commit must be named **Release Portello 0.2.3 Public Beta**.

Before replacing the running container, back up its complete persistent data, Compose/environment files and image digest. Preserve the existing secret key, `/data/bootstrap.json`, database filename, volumes/bind mounts, public URL and trusted proxy configuration. Never use `docker compose down -v` on the live installation.

## Migration and Templates

Startup applies **0042**, adding two newsletter preference fields. Both start Off; existing email/statistics preferences, users, verification flags, issued tokens and saved content remain intact. Historical migration identifiers are unchanged. Fresh installations also reach 0042 without duplicate-column errors.

Newsletters now has exactly three fixed template slots. Old arbitrary-template configuration rows remain stored but are not listed or editable through these fixed routes. Each fixed slot starts with its supplied default until explicitly saved. No old custom template is automatically chosen, overwritten or deleted; any later import/recovery should be a separate explicit operation.

Background colours and existing inline/block text colours are retained. No completed one-time verification restoration or template-cleanup utility is repeated. Newsletter delivery remains disabled; the new opt-ins do not start any mail job or schedule.

## Deploy and Review

After the full workflow and **v0.2.3** release succeed, pull `ghcr.io/brendon-mb/portello:0.2.3` and recreate only the existing Portello service using the existing deployment configuration. Confirm version, health, sign-in, account preferences, templates and live previews before retiring the backup.

The repaired selection/dragging and all live newsletter data blocks still need owner review on desktop/touch devices. Browser preview is not proof of email-client rendering. The current newsletter status and remaining work are in [newsletters-preview.md](docs/newsletters-preview.md).

Rollback restores **the previous image and its matching pre-upgrade data backup together**. Do not assume an older image can interpret the new fixed-template keys or migrated preferences.

## Earlier Version History

Portello's former 0.8.x private-beta labels were corrected in 0.2.2; see [version-reset.md](docs/history/version-reset.md). Old running versions may need a manual explicit image upgrade. Retired cached labels are handled by the current update checker.

For an explicitly retained Gatearr database, keep its old path (for example `sqlite:////data/gatearr.db`), volume, secret key and bootstrap file. Stop the old application before using the same SQLite data in Portello. New Portello installations use `portello.db`. Required original attribution and migration compatibility remain.
