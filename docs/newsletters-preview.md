# Newsletter Templates and Delivery

Available in Portello 0.2.4 Public Beta. **All four media account switches and every delivery schedule start Off.** Installation, upgrade, opening an editor, saving a draft and previewing a message do not send newsletters.

## Fixed Templates

| Template | Data Window | Delivery |
| --- | --- | --- |
| Administrator | Authored announcement | Explicitly confirmed Publish queues an immediate broadcast to active users with confirmed email |
| Viewing Roundup (7 days) | Last 7 days | Optional weekly schedule |
| Viewing Roundup (30 days) | Last 30 days | Optional monthly schedule |
| Recently Added (7 days) | Last 7 days | Optional weekly schedule |
| Recently Added (30 days) | Last 30 days | Optional monthly schedule |
| New Season Notification | Existing season event | Existing event-driven notification mechanism; not a scheduled roundup |

Administrator means news **from** the administrator to users. It is not restricted to administrator recipients. Its name remains unchanged pending the owner's decision.

The existing Viewing Roundup and Recently Added storage keys become the 7-day editions. New 30-day editions begin as independent copies of existing layouts, including available language variants; opening a copy does not overwrite the original or create a saved row. Data blocks are locked to the edition's 7/30-day window. There are no arbitrary create/delete/rename controls.

Viewing editions offer Viewing Summary, Most Watched Shows, Most Popular Movies and Most Played Artists. Recently Added editions offer Recently Added Albums, Recently Added Movies and Recently Added Shows. Existing saved out-of-palette blocks can be edited or removed; new cross-family blocks are rejected. Shows means newly added show catalogue entries, not episodes added to an existing show.

## Editing and Languages

All newsletter editors use Template / Language / Open. New Season Notification retains its existing rich-email editor and localised template storage. It can be prepared before configuring Tracearr; actual season delivery/preferences still require that integration. Other editions have separately saved subjects, blocks and revision checks per enabled language. Missing versions start from copied content; they are not automatically translated.

Save Draft does not publish or send. Published content is stored separately, so later draft changes cannot leak into scheduled or already queued mail. The status badge distinguishes unsaved changes, saved drafts and published content. Template/language navigation prompts before discarding unsaved newsletter changes.

The Administrator editor has no Tracearr Sample/Live selector or viewing sample banner. It retains recipient selection for username personalisation. Media editors retain Sample/Live previews and recipient selection. The script-free preview frame verifies content before reporting success.

## Test Email

Send a Test to My Email uses the current unsaved draft and selected language. It sends only to the initiating administrator's confirmed profile address. Personal Tracearr data comes from that administrator's own account, regardless of a different preview recipient. Tests can use sample or live data for media editions, do not publish/save a template, and ignore the administrator's newsletter opt-in switches for this explicitly requested test.

Tests share the existing administrator email-test rate limit, show a retry countdown when limited and use the regular SMTP transport and email history. Covers are embedded as CID images for mail clients. SMTP acceptance does not establish inbox arrival. A live-data error prevents sending an error-only newsletter; unavailable artwork can retain the title and placeholder.

## Publishing

Administrator Publish displays the selected template/language and the current confirmed active recipient count, then requires confirmation. It queues the published message for individual delivery by the background worker, rather than holding the browser request open while sending. Each recipient receives their own message; recipient addresses are not shared. The selected publication language is explicit for that announcement's entire confirmed audience.

A stale draft, changed audience count, concurrent publication or repeated publication of unchanged content is rejected. Publish requests are bounded to five per initiating administrator per hour. A later announcement requires editing and publishing new content. The four media switches do not control Administrator announcements.

Media Publish saves the selected language's published snapshot and its schedule settings. It does not send immediately. **Enable Schedule is unchecked initially.** Saving/enabling a schedule requires an existing published template. The separate Save Schedule control can pause or adjust delivery without changing the published message. An enabled schedule always sends published content, never drafts.

## Weekly and Monthly Schedules

Weekly editions choose a weekday and time. Monthly editions choose a day of month and time; dates absent from a shorter month use that month's final day. A monthly newsletter still covers the last 30 days, rather than the previous calendar month.

Times use Portello's configured timezone. A spring clock gap moves the occurrence forward by the gap; an autumn repeated time uses its first occurrence once. Enabling a schedule chooses its next future occurrence, with no initial backlog. A configured timezone change recalculates future occurrences.

A persistent run identity and one recipient record per run/address prevent duplicate queueing. After a short outage, at most the stored due occurrence is caught up within 24 hours; older occurrences are skipped, and the next future date is stored. The worker does not replay weeks of missed messages.

## Recipient and Data Checks

Each media edition has an independent account switch, initially Off. Media messages include a link to manage newsletter preferences in My Account; opening that link does not change a preference by itself. Viewing roundups also require activity statistics to be enabled. Recently Added catalogue mail is independent of listening-statistics consent. Disabling SMTP, pausing a schedule, opting out, changing address, losing confirmation or deactivating an account prevents pending media delivery.

Recipients must be active, not disabled/missing, and have a confirmed valid email. Eligibility and address identity are checked again before SMTP, not only when a run is queued. Native account status is checked for media mail. Personal statistics and artwork retain native mapping/access checks; production overall-title lists are also filtered through the recipient's accessible library before rendering. A resulting list may contain fewer than 5/10 entries.

Scheduled messages use the recipient's enabled language when published, then the enabled default/English fallback. If no suitable published language is available, delivery is skipped. Administrator announcements use the explicitly confirmed publication language. Disabling a language prevents pending use of that language.

## Delivery Status and Logging

The Newsletters page shows recent runs and counts for queued/in-progress, accepted by SMTP, failed, skipped and uncertain deliveries. Email logs distinguish each edition and newsletter tests. Activity logs identify publication, schedule changes and delivery; scheduled work is attributed to System rather than Anonymous.

A definite SMTP rejection or preparation/data error is marked failed. An interrupted or ambiguous SMTP attempt is marked uncertain and is **not automatically resent**, avoiding duplicate messages if SMTP accepted mail before the process lost its response. Failed and uncertain entries remain visible for review; there is no automatic bulk retry button. Already accepted/in-flight mail cannot be recalled by pausing a schedule.

Queued jobs expire after 24 hours. Claims made during rendering can be recovered after an interrupted worker; a compare-and-set ownership check prevents an old rendering claim from sending after replacement. Each actual message has a stable delivery Message-ID.

## Upgrade and Owner Review

The pending migrations preserve existing system-email choices, email verification, users and template content while introducing the new delivery tables and 30-day preferences. During this feature's initial rollout, the media defaults are Off; no publication or enabled schedule is created automatically.

Before a live broadcast, use Send a Test to My Email to review Outlook/mobile output. Administrator Publish is a real send to the confirmed audience shown in its prompt. For a media delivery check, opt a test account into one edition, publish the intended language, enable its schedule and verify the next-run time in Portello's timezone. Confirm the delivered body uses published content, the correct period and accessible artwork, then exercise opt-out and pause behaviour.

Actual Tracearr-instance, email-client and browser layout review remains necessary in the next build. Automated SMTP/proxy/data mocks do not establish real inbox delivery or API availability.
