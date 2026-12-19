# Newsletter and music activity preview for 0.8.8 Public Beta

Included in 0.8.8 Public Beta. Newsletter delivery and scheduling are outside this preview.

## Newsletter editor

Newsletters is between Email and Maintenance in the admin sidebar. The landing page groups saved template buttons into Admin News Templates and Media News Templates. The Admin News and Media News submenu links show their matching panel. Choose a saved template button to open its editor, or create a reusable template. The edit view is a white, rendered email canvas with selectable message blocks, using the same renderer as Message Preview. Text and headings use the email editor’s shared rich-text toolbar, with variable insertion, colours and alignment. Data blocks display labelled sample content while editing; live statistics load only on an explicit Message Preview request. The builder supports drag-and-drop ordering, move buttons in Block Settings, duplication, deletion, undo/redo and saving. Concurrent stale saves are rejected.

Admin News supports headings, sanitised HTML text, separate uploaded Image and automatic site Logo blocks, link buttons, dividers and spacing. Media News adds viewing summaries, movies, series, Recently Added Albums and Most Played Artists. Data blocks offer personal/overall scope, last 7/30 days and top/latest 5/10 entries.

Choose Sample data to try the layout without Tracearr. Samples and their illustrative cover cards are explicitly marked. Choose Live Tracearr data and a recipient to check configured integrations. Movie/show covers are portrait; album/artist artwork is square. Missing or inaccessible artwork shows a placeholder while retaining the title and ranking. Live failures never substitute sample data.

Subjects, headings, labels and text support `{app_name}` and `{username}`. These are documented at `/admin/variables`.

## Data and ranking

- Overall movie/show rankings use the selected server's public `/api/v2/public/top-media` aggregates: counted plays, then unique viewers, then watch time. Cutoff ties are collected before choosing the top 5/10. Tracearr's Library page additionally handles current copies and canonical-title filtering, so displayed lists may differ for removed/merged items or different library filters.
- Personal movie lists count matching history plays; personal series lists rank watched minutes. Summaries show viewing duration, history plays and active UTC dates. Personal statistics use strict native-account/server mapping and respect statistics opt-out.
- Recently Added Albums uses `/api/v2/public/recently-added?media_type=album`, limited to active copies on the selected server and filtered to the chosen added-date window. It is a library additions list, not a listening ranking. Personal lists additionally verify native access to each album before including it. This catalogue list is independent of the listening statistics opt-out.
- Most Played Artists explicitly groups track-history plays by the active album-artist catalogue entry referenced by `grandparent_rating_key`. It does not group the free-text track-artist field. Counts derive from public track history, not the dashboard's precomputed aggregate; exact dashboard count parity is not claimed. Missing active artist mappings are omitted with feedback. Ties use viewers, listening duration, then deterministic title/ID order.
- Exclude Compilation Artists defaults on, with `Various Artists` as the initial exclusion. Administrators can toggle it and edit the exclusion names. Matching ignores case and extra whitespace, but uses whole names; no fuzzy guesses or track-artist substitutions. Filtering happens before choosing the top 5/10 so excluded artists do not leave gaps.
- Public track history and library support depend on the installed Tracearr version. Unsupported responses show an unavailable notice; they do not fall back to all-time native play counts or another user's activity.

The history windows use elapsed 7/30-day periods. Tracearr's top-media aggregate uses its documented UTC-day window.

Verified public API contracts and dashboard ordering:

- https://github.com/connorgallopo/Tracearr/blob/main/apps/server/src/routes/publicV2/topMedia.ts
- https://github.com/connorgallopo/Tracearr/blob/main/apps/server/src/routes/publicV2/libraries.ts
- https://github.com/connorgallopo/Tracearr/blob/main/apps/server/src/routes/publicV2/history.ts
- https://github.com/connorgallopo/Tracearr/blob/main/apps/server/src/routes/publicV2/shared.ts
- https://github.com/connorgallopo/Tracearr/blob/main/apps/server/src/routes/library/shelves.ts

## Your Activity

The page builder's Statistics / Your Activity block now offers Most Played Artist and a separate Show Artist Image switch. The result uses the same album-artist grouping and compilation exclusions as the newsletter. Its period follows the block's existing week/month/last-30-days selection. Compilation exclusions are editable in its block settings.

Artist images use a private, native-user-scoped endpoint and square layout. Inaccessible/missing artwork leaves the artist name visible. Statistics opt-out prevents both the metric data and artist-image retrieval. Existing series-poster settings remain independent.

## Artwork and limits

The native primary-image fetcher is shared with Your Activity. Overall movie/show ranks resolve Tracearr IDs to active copies on the matching media server. Personal artwork uses native user access checks. Raw upstream URLs and API credentials are never included in client HTML.

Newsletter cover snapshots are private raster data in preview HTML. The MIME preparation helper converts them to deduplicated inline CID attachments for future delivery. There is a 256 KiB per-cover limit, a 4 MiB overall image budget and a bounded loading time. Native artwork supports movies, series, albums and artists.

This preview saves drafts and renders previews only: no campaign recipients, scheduling, bulk delivery or sending controls. Drafts use existing configuration storage; no database migration is needed. Maximum 30 blocks, including six data blocks. Desktop/phone previews are not Outlook rendering tests. New labels have English fallbacks; full localisation and real email-client rendering remain to be reviewed.

## Review checklist

1. Confirm Newsletter Templates is below Email Templates. Create, save and reopen both newsletter types.
2. Add/reorder/duplicate/remove blocks; check undo/redo and desktop/phone preview widths.
3. Upload a logo and check alignment, safe HTML, button links and variable substitution.
4. Check sample and live movie/show covers, rankings and missing-artwork placeholders.
5. Add Recently Added Albums. Compare latest 5/10 and last 7/30 days; confirm personal recipients only see albums accessible through their native accounts.
6. Add Most Played Artists. Check square artwork and album-artist labels. Toggle compilation exclusion and edit its names; confirm filtering precedes the top-5/10 selection.
7. In the page builder, enable Most Played Artist in Your Activity. Check the selected period, image on/off, exclusions and persistence after save/publish. Existing series artwork must still work independently.
8. Check different recipients, statistics opt-out, unmapped accounts, unavailable upstreams and missing artist mappings.
9. Verify ordinary users cannot open/edit newsletter drafts and that previewing queues/sends no mail.

## Validation

The final 0.8.7 suite passed: **976 passed, 1 skipped**. Isolated HTTP/SMTP smoke, migration preservation, source syntax, template parsing and release safety checks passed. See `VALIDATION.md` for details. Browser and Outlook rendering checks remain outstanding.

## Live-preview resilience

Successful live block aggregates are cached for 60 seconds, scoped to the current connections, selected user, native permissions and statistics preference. During a brief transport outage, a successful result less than ten minutes old can be shown with an explicit timestamped warning. Authentication, identity, consent and unsupported-response failures do not use that fallback; live failures never turn into sample data. Covers load in a bounded four-worker pool with independent database sessions and per-item limits. A failed cover retains its title/ranking and does not discard other blocks. Canonical overall artwork resolves active copies only on the selected server, and uses the supported Emby `/Items?Ids=...` lookup.
