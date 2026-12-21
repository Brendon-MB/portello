# Portello 0.2.3 Public Beta

Newsletter authoring now uses three fixed templates—**Administrator**, **Viewing Roundup** and **Recently Added**—with one Newsletters menu entry. Arbitrary create/delete options and submenu links are removed, and fixed identities are enforced server-side. Existing ad-hoc template data is retained but no longer listed in the active editor.

- Repair block selection and drag insertion/reordering using parent-document controls over the script-free email canvas. Add insertion markers, cancellation/outside-drop safety, keyboard selection, resize alignment and post-drag click suppression.
- Add Viewing Roundup and Recently Added account email opt-ins, both Off by default. Migration 0042 preserves previous email/statistics preferences and verification flags. A confirmed address is needed to opt in; toggling a preference sends no newsletter.
- Replace the redundant text-block colour field with **Block Colour** for background fill, keep transparent backgrounds, and leave selected-text colour in the WYSIWYG toolbar. Preserve existing text formatting.
- Filter system-email variable insertion buttons and Available Variables hints per template. Move insertion buttons below Alignment in both email editors, and place Block Colour to the right of its selector.
- Left-align user names and their heading, centre the other users-table columns/API badges, and match the widths of email-verification and Active/Disabled badge pairs.
- Shorten both General Email Settings guidance lines and record meaningful notification preference details. Queue Seerr synchronisation only after committing the combined preference version.

**Scope:** newsletters still save/preview only. Newsletter test sending, manual Administrator sends, recurring media delivery, unsubscribe links, frequency/duplicate controls and delivery logs are not implemented. Recently Added currently has album-addition data; movie/TV addition blocks remain to be added. The account toggles store consent for future delivery and do not activate a schedule.

See [review checklist and PowerShell commands](docs/review-0.2.3.md), [newsletter status matrix](docs/newsletters-preview.md) and [upgrade guidance](UPGRADING.md). Back up persistent data before upgrading. Preserve the existing image and matching backup for rollback.
