# Newsletter Preview — Portello 0.2.3 Public Beta

Newsletters currently **edit, save and preview templates only**. This build does not send newsletters or start a delivery schedule. The last 7/30 days settings are data windows, not delivery frequencies.

## What Exists and What Remains

| Area | Available in 0.2.3 | Still to do |
| --- | --- | --- |
| Template organisation | Three fixed slots: Administrator, Viewing Roundup and Recently Added; one Newsletters sidebar link | No further template types are planned for this build |
| Authoring | White email canvas, separate Image/Logo blocks, rich text, buttons, spacing, selection, dragging, undo/redo and version-checked saves | Owner confirmation of the repaired interactions on real desktop/touch browsers |
| System-email consistency | Contextual variable buttons below Alignment; Block Colour changes background fill; transparent backgrounds and selected-text colour remain independent | Visual polish and email-client review |
| Viewing data | Personal/overall viewing summaries, popular movies, watched series and album-artist rankings, with available artwork | Live-instance comparison and feedback on each block/filter |
| Recent additions | Recently Added Albums with square covers | Recently added movie and TV blocks; popularity data must not be labelled as recent additions |
| Recipient preferences | Independent Viewing Roundup and Recently Added account opt-ins, both Off by default | Enforce preferences, verified email, account status and access at actual send time |
| Newsletter tests | Sample and explicit live browser previews | A newsletter-specific Send a Test to My Email action |
| Administrator delivery | Editable fixed Administrator template | Manual recipient selection, confirmed queueing and logged sends |
| Media delivery | Editable Viewing Roundup and Recently Added templates | Cadence settings, scheduler, recipient eligibility and delivery jobs |
| Delivery controls | Fixed identities and admin/CSRF validation; no newsletter send path exists | Frequency/recipient limits, duplicate prevention, retry/idempotency and send logs |
| Unsubscribe | Account opt-in controls are stored | Email unsubscribe links and their delivery-time integration |
| Images | Preview artwork and a MIME inline-image preparation helper | Wire CID preparation into actual delivery and verify Outlook/mobile output |
| Languages | Bundled interface labels, with English fallbacks for new text | Newsletter template language variants and real reviewed translations |

## Fixed Templates

Newsletters sits between Email and Maintenance. Its single Newsletter Templates panel opens **Administrator**, **Viewing Roundup** and **Recently Added**. The slots cannot be created, deleted or renamed through the UI or old create/delete endpoints. Subjects and content remain editable.

The defaults are read-only until Save creates a fixed configuration row. Old arbitrary-template rows remain intact in storage but are not listed or editable through the new fixed routes; this release does not guess which old content to import, and does not rerun earlier cleanup utilities.

Administrator offers standard email blocks. The media editors additionally offer Tracearr data blocks. Recently Added starts with the existing album-addition block; this does not imply movie/TV additions are already implemented.

## Editor Interaction

The white email document remains in a script-free iframe. Transparent, keyboard-accessible controls in the parent editor align with each block and handle selection/dragging. Palette insertion, canvas reordering, insertion markers, click suppression after a drag and cancelled/outside drops have executable regression coverage. Hit targets refresh when images, canvas dimensions or layout change, and gesture listeners are removed on navigation. Move Up/Down remains available.

Text and heading blocks use the shared email rich-text toolbar. **Block Colour** sets background fill and offers **Transparent Background**; its label is to the right of the selector. The toolbar changes selected text colour. Previously saved block/inline text colours are preserved. Variable buttons sit below Alignment. Newsletters offer only `{app_name}` and `{username}`; system-email buttons and their Available Variables hints are filtered by purpose.

## Data and Artwork

- Overall movie/show lists use Tracearr counted plays, then viewers/watch time for ties. Personal movie lists count plays; personal series lists rank watched minutes. Current-copy filtering, periods and library filters can explain differences from dashboard screens.
- Recently Added Albums uses the public album catalogue addition date, not listening history. Personal scope verifies native library access. This catalogue list is independent of listening-statistics opt-out.
- Artist rankings group track history by the active **album artist** entry, not free-text track artists. Compilation exclusion defaults On with `Various Artists`; names match exactly, ignoring case/extra spaces. Filtering happens before the top 5/10 selection. Dashboard aggregate parity is not claimed.
- Personal activity respects strict native-user/server mapping and statistics consent. Missing artwork keeps the title and a placeholder; raw upstream credentials/URLs are not exposed in preview HTML.
- Covers use portrait dimensions for movies/series and square dimensions for albums/artists. Independent cover work uses four workers and separate database sessions, with a 256 KiB per-image limit and 4 MiB total image budget.
- Successful live aggregates cache for 60 seconds, scoped to connections, recipient, native policy and consent. A temporary transport/rate failure can use a labelled, timestamped successful result under ten minutes old. Authentication, identity, consent and API-contract failures cannot use that fallback. Failed blocks retain useful warnings while healthy blocks remain visible. Live mode never silently substitutes samples.

The API contract sources remain recorded in the code/tests and earlier history. Actual-instance Tracearr and email-client review is still required; browser previews are not an Outlook delivery test.

## Account Preferences and Upgrade

Migration **0042** adds two independent opt-ins to `library_preferences`. Both default Off, preserving existing mail/statistics flags and email verification. SMTP and a confirmed email are required for opting in. A save affects only the signed-in user and does not queue newsletter mail. Combined Seerr/newsletter saves commit the final preference version before native notification synchronisation.

Review instructions, deployment commands and remaining-work checks are in [review-0.2.3.md](review-0.2.3.md). Sending, scheduling and additional data blocks are future work, not hidden switches to enable in this build.
