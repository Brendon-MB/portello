# Upgrading to Portello

Back up the entire existing data volume and keep your current Compose file, environment file and image digest. Never use `docker compose down -v` on the existing installation.

Stop Gatearr before starting Portello against its data. Never run both applications against one SQLite database. Preserve the existing `SECRET_KEY` and `/data/bootstrap.json`; do not generate a replacement key for an existing database.

For an existing deployment set `PORTELLO_DATA_VOLUME` to the actual existing Docker volume name and `DATABASE_URL=sqlite:////data/gatearr.db`. The old database filename is intentionally retained for this explicit migration. New installations use portello.db. Preserve any bind mounts instead if your installation uses those.

Set `PORTELLO_IMAGE=ghcr.io/brendon-mb/portello:0.8.0`, `PUBLIC_URL=https://portal.example.com` and the correct trusted proxy addresses. Check the stored public URL in administration after starting; saved configuration may override environment defaults. Custom network branding, uploaded logos, accounts, groups and page designs should remain intact.

Pull the new image before stopping the old container. Start Portello, verify health, sign-in, administration, uploads, integrations, email links and saved pages, then retire the old stopped container. Keep the backup and old image until verification is complete. A hostname or cookie-name change requires users to sign in again.

For rollback stop Portello and restore the pre-upgrade volume backup before restarting the previous image. Database migrations may make the live database incompatible with older versions.

The Example Network cutover replaces legacy-portal.example.com with portal.example.com. No old-hostname redirect is configured. The apex example.com redirects to the new portal. Update DNS, bookmarks, callback URLs and any email links; validate and reload Caddy after editing its configuration.
