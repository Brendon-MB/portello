# Portello 0.2.2 Public Beta

This build includes all improvements since former **0.8.7** (now **0.2.0**), including former **0.8.8** (now **0.2.1**) and the subsequent review fixes.

## Newsletter Editing and Tracearr Previews

- Use a white email canvas and the shared email rich-text controls instead of page-style summary cards. Separate Image uploads from Logo blocks that insert the configured site logo. Keep block movement, duplication and deletion in the right inspector.
- Align template metadata controls and provide desktop/phone edit and message previews. Preserve formatting, template variables and independent Admin News / Media News templates.
- Correct movie artwork lookup and active-server mapping. Load covers with bounded parallel requests and cache successful live aggregate data. Identify failed blocks, preserve healthy blocks, label recent cached fallback results and prevent stale preview responses from replacing newer edits.
- Newsletters remain **save and preview only**. Manual sends, scheduled sends and subscription controls are not included.

## Review Fixes Since 0.8.7

- Standardise supported authored variables to `{variable_name}` and keep `/admin/variables` aligned with the editors. Migration 0041 converts supported saved dollar-style placeholders and their translations.
- Simplify the user list to USER, ROLE, STATUS, EMAIL, VERIFIED and API SYNCH, with existing email-state badges. Email changes remain on Edit User.
- Preserve artist names under artwork, separate artist captions/counts, match account panel heights and compact General Email Settings.
- Refine group panels and guidance, start permission accordions closed, remove redundant back links and left-align Action headings.
- Reflect selected formatting, colour and size in shared text toolbars, including mixed selections. Label the lower default colour control Block Text Colour and remove the inner HEX focus outline.
- Keep delete feedback red and show Deleting… / Deleted rather than Saving… / Saved.

## Clean Build and Version History

- Adopt **0.2.2 Public Beta**. Preserve the dated Portello changelog under corrected numbers, archive Gatearr/fork history separately and handle retired beta values in update checks.
- Replace version-specific build scripts with one version-aware `Build.ps1`. Remove the completed repository-creation helper, archive superseded review/planning notes and correct leftover Gatearr names in browser-review tools.
- Docker images copy runtime files explicitly; source documentation, review tools, tests, host scripts and configuration examples are excluded. MIT attribution, dependency notices, migrations and required compatibility handling are retained.

Back up persistent data before upgrading. Database migration IDs remain unchanged. Existing verification restoration and test-template cleanup are **not** repeated. Restore the previous database backup with the previous image when rolling back.

See [review checklist and PowerShell commands](docs/review-0.2.2.md), [upgrade guidance](UPGRADING.md) and [version history mapping](docs/history/version-reset.md). Live Tracearr and email-client visual review remain required.
