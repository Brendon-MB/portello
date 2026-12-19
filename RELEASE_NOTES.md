# Portello 0.8.7 Public Beta — testing build

- Add draft newsletter builders for administrator news and viewing round-ups, with sample/live Tracearr previews, automatic movie/series/album/artist artwork and no bulk sending controls.
- Add recently added albums, album-artist rankings, configurable compilation exclusions and an optional artist image in Your Activity.
- Render email logos and buttons with presentation tables for classic Outlook; use explicit series and maintenance variables and centre the editor variable reference.
- Add configurable account-link expiry, persisted invitation/confirmation pending states, compact user rows with role and API SYNCH columns, and demo-only verification defaults.
- Tidy account verification, password and email panels; align group cards and permission sections; confirm custom-application/group deletion and warn about inherited permissions.
- Centre activity logs, capture user/admin IP addresses, restore email-log retention guidance and add an unlinked administrator variable reference.

Migration 0040 preserves current verification state and adds first-use/link lifetime metadata. Saved templates must use `${series_title}`, `${maintenance_title}` and `${maintenance_reason}`; no old-name aliases are provided. See [review checklist](docs/review-0.8.7.md) and [deployment commands](docs/deploy-0.8.7.md).

Newsletter sending and scheduling are intentionally outside this preview. Compare live Tracearr results using the documented ranking definitions. Verify classic Outlook and mobile formatting with real email tests.
