# Gatearr 0.6.2

## Interface adjustments

- Center the keep-me-logged-in toggle and its label as a single row.
- Display the most-watched series cover using user-scoped Emby/Jellyfin artwork.
- Show the full series title when artwork cannot be loaded.

## Improvements

- Restore Tracearr in the Applications picker with Direct link and Access guide options.
- Allow portal members to open Tracearr and published tutorials with their own native sign-in.
- Preserve the card's selected row through draft saves, reloads and publication.
- Display cached online/offline status and connection warnings for Tracearr.
- Probe its public interface when no Tracearr API connection is configured.
- Synchronize published Tracearr browser addresses with card links and health checks.

## Upgrade

Back up the existing /data volume and retain the current secret key.
No database migration is required. The personal Docker tag remains the update target.
The independent portal login and outage handling introduced in 0.6.1 are included.
