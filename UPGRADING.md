# Upgrading to Portello 0.2.2 Public Beta

This release follows the private betas formerly labelled 0.8.7 and 0.8.8. They are recorded as 0.2.0 and 0.2.1 in Portello's corrected history. The lower release number is an intentional version reset, not a database downgrade. See [version mapping](docs/history/version-reset.md).

Back up the **complete existing data volume**, Compose/environment files and running image digest before replacing the container. Preserve the existing secret key, `/data/bootstrap.json`, database filename, volume/bind mount, public URL and trusted proxies. Never run `docker compose down -v` on an existing deployment.

The provided patch targets the former **0.8.8** source tree and includes the complete final 0.2.2 source changes. This final build contains every change since 0.8.7. Do not reapply the 0.8.8 patch. Review the patch in the development checkout before committing and pushing.

- From former **0.8.8 / corrected 0.2.1**: migration head remains **0041**; no new migration is needed for this build.
- From former **0.8.7 / corrected 0.2.0**: migration **0041** converts supported saved `${variable_name}` placeholders to `{variable_name}`, including associated translations. Use a source checkout at 0.8.8 before applying this patch, or install the published 0.2.2 image directly after backing up. Migrations apply automatically at container start.
- Earlier saved `title` / `details` variables still need explicit names: `{series_title}`, `{maintenance_title}` and `{maintenance_reason}`. Migration 0041 changes supported syntax; it does not guess old variable meanings.

Newsletter templates, users, verification flags and existing issued token lifetimes are retained. Completed one-time verification restoration and test-template deletion are not repeated. Production verification policy still applies to administrators; the isolated demo default does not change a saved production policy.

The old running 0.8.8 updater uses the former numeric sequence and may not advertise the lower-numbered replacement. Use the explicit image upgrade below; the 0.2.2 updater handles retired beta cache values.

After the workflow succeeds, pull **ghcr.io/brendon-mb/portello:0.2.2** and recreate only the Portello service using the existing deployment configuration. Do not replace the live Compose file with a fresh example. Verify health, the displayed version, sign-in, saved pages, email templates and newsletter previews before cleaning historical GitHub releases/runs.

Rollback requires restoring the previous image **and** its matching pre-upgrade data backup; do not assume an older image can interpret migrated content. Retain old image digests for rollback even after removing obsolete GitHub release labels.

## Existing Gatearr Data

If explicitly migrating a Gatearr installation, preserve its database path (for example `sqlite:////data/gatearr.db`), volume, secret key and bootstrap file. Stop the old application first; do not run two applications against the same SQLite database. Identity/content migrations remain available and their revision identifiers have not been renamed. New Portello installations use `portello.db`.

See [review and deployment commands](docs/review-0.2.2.md).
