# Upgrading to 0.8.8 Public Beta

Upgrade from the corrected 0.8.7 Public Beta using the complete 0.8.8 patch. Migration 0041 standardises editable placeholders to `{variable_name}` across email templates, newsletter templates and portal text. It converts supported dollar-style placeholders in saved content and translations automatically, preserving current translation source associations. `/admin/variables` and editor hints use the same syntax. Variables remain specific to the contexts documented there.

The earlier variable-name changes still apply: use `{series_title}`, `{maintenance_title}` and `{maintenance_reason}` for their respective notifications. This migration changes syntax, not unsupported old names such as `title` or `details`.

Back up the persistent volume before upgrading. If rolling back to an earlier image, restore the matching pre-upgrade database backup as well; older email renderers expect dollar-style placeholders.

Newsletter configurations are retained as reusable templates. Previously completed verification restoration and newsletter-test cleanup are not repeated by this release.

See [0.8.8 review checklist](docs/review-0.8.8.md) and [deployment steps](docs/deploy-0.8.8.md).

---

# Upgrading to 0.8.7

Upgrade from the deployed 0.8.6 source using the matching patch. Back up the complete persistent data volume before starting the new image. Migration 0040 preserves existing email verification flags and adds portal-use tracking plus per-token link lifetimes. Keep your current secret key, volume, public URL, trusted proxies and deployment configuration.

Saved email templates must replace `${title}` with `${series_title}` for series emails or `${maintenance_title}` for maintenance. Replace `${details}` with `${maintenance_reason}`; this is the Reason / Description field only. There are no legacy aliases. The editor remains accessible for correcting old placeholders, but sends/tests require the new names.

Forced verification still applies to administrators in production. An unverified administrator lands on verification; the directly accessible `/admin/emails` route allows SMTP/policy repair. The isolated demo now defaults to verification off through `PORTELLO_DEMO=true`; an explicitly saved policy is preserved. Do not set the demo flag on production.

Existing confirmed 0.8.6 flags remain confirmed. Pre-0.8.6 confirmation cannot be safely recovered from a stored address or a used token, since used includes revoked tokens. Such accounts still need confirmation if they have not already reverified. This upgrade does not silently trust them or repeat migration 0039.

See [review checklist](docs/review-0.8.7.md) and [deployment steps](docs/deploy-0.8.7.md). Restore the old image together with the pre-upgrade data backup if rollback is necessary.

---

# Upgrading Portello

## Upgrading to 0.8.6

This release runs migration 0039 to track confirmed mailbox ownership. Force email verification defaults to On. Existing accounts without recorded proof need to confirm once; the email address itself is retained. Administrators can still open Email settings to configure SMTP or disable enforcement. The switch takes effect on the next request and does not mark addresses as verified.

Stop Portello and back up the complete data volume before its first 0.8.6 start. Keep the existing `.env`, volume name, secret key, public URL and proxy settings. For rollback, restore the pre-upgrade volume together with the old image; do not point an older image at the migrated production data.

## Migrating from Gatearr to Portello

Back up the entire existing data volume and keep your current Compose file, environment file and image digest. Never use `docker compose down -v` on the existing installation.

Stop Gatearr before starting Portello against its data. Never run both applications against one SQLite database. Preserve the existing `SECRET_KEY` and `/data/bootstrap.json`; do not generate a replacement key for an existing database.

For an existing deployment set `PORTELLO_DATA_VOLUME` to the actual existing Docker volume name and `DATABASE_URL=sqlite:////data/gatearr.db`. The old database filename is intentionally retained for this explicit migration. New installations use portello.db. Preserve any bind mounts instead if your installation uses those.

Set `PORTELLO_IMAGE=ghcr.io/brendon-mb/portello:0.8.6`, `PUBLIC_URL=https://portal.example.com` and the correct trusted proxy addresses. Check the stored public URL in administration after starting; saved configuration may override environment defaults. Custom network branding, uploaded logos, accounts, groups and page designs should remain intact.

Pull the new image before stopping the old container. Start Portello, verify health, sign-in, administration, uploads, integrations, email links and saved pages, then retire the old stopped container. Keep the backup and old image until verification is complete. A hostname or cookie-name change requires users to sign in again.

For rollback stop Portello and restore the pre-upgrade volume backup before restarting the previous image. Database migrations may make the live database incompatible with older versions.

Update DNS, reverse-proxy hostnames, bookmarks, callback URLs and saved email links for your own deployment. Review and validate your reverse-proxy configuration before reloading it.
