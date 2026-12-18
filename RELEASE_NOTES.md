# Portello 0.8.3 Public Beta

- Refine maintenance headings and explanatory text, including a clearer Add new maintenance notice section.
- Remove the per-notice timezone selector; use the timezone selected under Logo and Identity, preserving saved instants when editing.
- Improve maintenance-page spacing, italicize the reason, and bold the Start, Expected End and Affected Services labels.
- Use matching status badges: green for scheduled or completed, red for in progress, and orange for cancelled.
- Add a shared Date Format selector beside Timezone under Logo and Identity.
- Apply the shared date format to Your Activity, maintenance tiles and schedules, the maintenance page, synchronization dates and maintenance advisory emails.
- Remove the widget-specific date-format selector; preserve a consistent published legacy preference when migrating.
- Keep activity and email delivery logs in their standardized server timestamp format.

This update adds migration 0038 for the shared date-format preference. A consistent published widget preference is retained; new installations or conflicting preferences use YYYY-MM-DD until an administrator chooses a format. Dates and timestamps remain stored in their existing machine-readable forms.

Existing branding, layouts, notices and accounts are preserved. Maintenance notices remain drafts until published, and emails remain a separate administrator action.

Back up the data volume before upgrading. See docs/review-0.8.3.md for the review checklist.
