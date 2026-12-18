# Portello

**0.8.5 Public Beta** — a self-hosted portal for your media network.

Portello brings service links, device tutorials, announcements, account preferences and viewing activity together in a customisable portal. It is based on Gatearr 0.6.0 and retains its MIT licence and attribution.

<img width="1881" height="912" alt="2026-12-14_14-02-22" src="https://github.com/user-attachments/assets/bc233b4c-20f8-438e-9418-3265b3143a64" />

## Features

- Emby sign-in, optional persistent sessions and offline sign-in for previously authenticated accounts when Emby is unavailable.
- Emby, Seerr and Tracearr integrations, with permission-aware application access.
- Custom application links with optional server-side availability monitoring.
- Visual page builder with text, rich text cards, images, columns, accordions, device tutorials and video embeds.
- Custom branding, themes, identity favicon and configurable service outage ribbons.
- Viewing activity with optional series artwork and selectable date formats.
- User and group management, permission rules and email preferences.
- Editable multilingual email templates with test feedback and cooldown countdowns.

See [release notes](RELEASE_NOTES.md) for the consolidated changes since Gatearr 0.6.0. Screenshots will be refreshed after the Portello deployment.

## Maintenance and service notices

Administrators can publish scheduled maintenance or incidents, update their status, and optionally queue email notices. Page builder offers a dynamic Maintenance block linking to the dedicated maintenance page. Existing embedded schedule blocks remain supported. See [the maintenance guide](docs/maintenance.md).

New installations include an empty maintenance tile. Notices start as unpublished drafts; publishing does not send email automatically. Existing customised pages remain intact.

Choose a display timezone and Date Format under Appearance, beneath Portal Name. The shared format controls activity widgets and maintenance dates; activity and email delivery logs keep their standardized server timestamps. Docker may use UTC even when the host computer uses a different timezone.

Guide Builder can publish an entire device menu and its linked saved guides using **Publish All**. Individual **Publish Guide** remains available. See [the guide-builder instructions](docs/guide-builder.md).

Applications settings are split into **API Apps** and **Custom Apps**. **Activity Logs** includes activity categories, 7–90-day display filters and text search.

## Docker installation

Download or clone this repository, copy `.env.example` to `.env`, and review its settings. Set `PUBLIC_URL` to your portal address, use a strong persistent `SECRET_KEY`, and set `COOKIE_SECURE=true` behind HTTPS. The default port binds to localhost; configure `BIND_ADDRESS` only if your reverse proxy is on another host.

```sh
docker compose pull
docker compose up -d
```

Open the configured address and complete setup. Keep `/data` persistent and backed up. Do not publish secret keys or integration API keys. LAN video URLs must be reachable by the viewer's browser; HTTPS portals require compatible secure media URLs.

## Updates

`ghcr.io/brendon-mb/portello:latest` follows releases; a version tag such as `:0.8.5` pins a release. `:edge` follows main. Existing Gatearr users must read [UPGRADING.md](UPGRADING.md) first. A container image update does not replace your persistent database.

## Development

```sh
python -m venv .venv
# Activate the virtual environment for your operating system.
pip install -r requirements-dev.txt
python -m pytest -q
docker compose -f compose.yaml -f compose.build.yaml up -d --build
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [PUBLISHING.md](PUBLISHING.md).

## Credits and licence

Portello is derived from HeklaLab/Gatearr. Original history and copyright are retained. Portello code is MIT licensed; bundled dependencies and service artwork retain their respective licences. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
