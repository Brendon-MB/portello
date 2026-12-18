# Maintenance and incidents

Administrators can manage notices under Administration → Maintenance. A notice contains a title, reason, affected services, start time, optional expected end, status and latest update. Leave Publish to users unchecked to keep a draft. Saving never sends emails automatically.

Planned maintenance requires a start time. Unexpected issues can start immediately. Published scheduled notices show as in progress once their start time arrives. Expected end times are estimates: an administrator must confirm completion or cancellation. This avoids reporting services restored simply because an estimated window ended.

The authenticated `/maintenance` page displays published entries and their updates. Completed and cancelled notices stay in its history. Existing custom pages are preserved.

In Page builder, add Maintenance to a member page to display current status. It shows the no-maintenance message by default, then scheduled maintenance, maintenance in progress or an incident. It links to `/maintenance` by default; its Schedule page setting can point to an existing `/pages/...` page instead. Existing Maintenance Schedule blocks on custom pages continue to populate automatically; new blocks are no longer offered in the menu. The tile title and icon can be customised. Published state is refreshed when the page is loaded; the current version does not poll an already open page.

For optional email notifications, first publish and save a notice. Expand it in the administrator area, check the confirmation and choose Queue notification emails. Emails are queued for active portal users with confirmed email addresses, separately from invitation and template-test request quotas. Each saved revision is queued once per recipient. Repeatedly clicking the same action does not duplicate messages. Updating the notice creates a new revision; outdated messages still waiting in the queue are discarded. Messages already sent cannot be recalled.

The Maintenance and service updates email template is editable in Administration → Emails. It supports the usual template variables plus `${details}` for the status, reason, affected services, dates and latest update. Template tests send only to the administrator, not the user list. Actual bulk notifications use the background delivery queue and existing SMTP retry behaviour.

Dates use the timezone selected under Portal Appearance and are stored as UTC instants. The notice editor has no separate timezone selector. Previously saved times are converted to the current portal timezone when editing, preserving the same instant. Public dates and notification dates use the portal timezone selected under Portal Appearance. Invalid daylight-saving gaps and repeated ambiguous local times are rejected. Docker's local timezone can be UTC, so select the desired portal timezone before scheduling work.

This feature reports planned work and incidents; it does not stop services or block access to the portal.

The Date Format setting beside Timezone under Portal Appearance controls maintenance tiles, schedules, public maintenance pages and notice emails, as well as the Your Activity date range. Activity and email delivery logs keep their standardized server timestamp format. Date/time input controls and stored timestamps keep their machine-readable formats. Existing widget-specific date choices no longer override the portal setting.

## Draft deletion and builder menu

Saved drafts can be deleted only before any advisory emails have been queued or sent. Published notices and stale revisions are protected. The Maintenance block links to the dedicated schedule page. Maintenance Schedule is no longer offered in the add-block menu; existing schedule blocks remain supported.

Status badges use green for no scheduled maintenance or completed/resolved work, orange for scheduled work, red for active work or service issues, and yellow for cancelled work.
