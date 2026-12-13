# Gatearr 0.7.3

## Features

- Simplify Emby group switches to Leave unchanged / Enabled / Disabled. Other values use Leave unchanged / Set for group, with their controls shown only when managed.
- Collapse large group selections such as excluded subfolders, allowed devices, text lists and schedules. Existing saved policies and permission application remain compatible.
- Add Text card blocks with editable headings and text, icon or image watermarks, application-card effects, and optional portal-page or web links.
- Show email test feedback as centered ribbons at the top of the editor. Success fades after six seconds; rate-limit failures count down and temporarily disable the test button. Other sending failures remain visible.

## Fixes

- Keep unsaved subject and template content in the editor after a failed or rate-limited test.
- Hide the redundant header Sign in link on the login page and its preview.
- Keep the API suffix on built-in application choices, and show custom link names without a suffix.

## Upgrade

Continue using ghcr.io/brendon-mb/gatearr:personal. No database migration is required.
Existing group policies are retained; installing the update does not apply new permission rules.
