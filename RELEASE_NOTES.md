# Gatearr 0.7.0

## Features

- Add a Show poster toggle to Statistics blocks. Disable it to display the series title instead.
- Add Monitor connection status to each custom application link. Monitoring is off by default; enable it per link and enable Show connection status on the Applications block.
- Check custom application URLs from Gatearr in the background about once a minute. Sign-in redirects and authentication prompts count as online. Custom status is visible to administrators.
- Use the Logo and Identity image as the browser favicon, updating it when the logo changes.
- Add Video blocks with optional titles and descriptions, YouTube embeds and direct MP4/WebM video URLs, playback controls and no autoplay.

## Fixes

- Align icons and text across application tiles by reserving the status row on tiles without monitoring.

## Upgrade

- Back up the existing /data volume and retain the current secret key.
- Database migration 0035 adds opt-in monitoring to custom links. Existing links start with monitoring disabled.
- Continue using ghcr.io/brendon-mb/gatearr:personal.
- Local application checks must be reachable from the Gatearr container.
- Direct video sources must be reachable from the viewer device. HTTPS portals need HTTPS video URLs.
