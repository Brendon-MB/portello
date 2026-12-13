# Gatearr 0.7.1

## Interface improvements

- Show Online / Offline on monitored application tiles, with editable translated labels.
- Distinguish built-in applications and custom links in Page builder, preserving published tile names.
- Add Show service warning ribbons under Page colours and layout. This per-page setting is independent of tile warnings and defaults to enabled.
- Center warning ribbon text and use service brand colours, with a neutral fallback for unrecognised custom applications.
- Collapse each accordion question editor under its question heading. New questions open automatically; expanded items stay open during editing and reordering.
- Rename the Access guide block to Device Tutorials. Hide its Add block option when already present, and restore the option when the block is deleted.
- Remove the duplicate Administration tools shortcut, retaining its empty slot so Manage access stays the same size beside Personalize.

## Upgrade

Continue using ghcr.io/brendon-mb/gatearr:personal. No new database migration is required for this release.
