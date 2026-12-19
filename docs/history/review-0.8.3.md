> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.3 Public Beta review

This release refines the 0.8.2 maintenance feature and centralizes date formatting. It retains existing pages, branding, user accounts and notices.

## Administrator maintenance editor

- Heading reads Maintenance and Incidents.
- Introductory text explains drafts, publication and the separate advisory-email action.
- New section reads Add new maintenance notice.
- No separate timezone selector appears on a notice.
- New and existing notice dates use the timezone selected under Logo and Identity.
- Editing a saved notice without changing its date/time retains the same instant, including after changing the portal timezone.

## Maintenance page and blocks

- The first notice has clear separation from the page introduction.
- Reason text is italic.
- Affected Services, Start and Expected End labels are capitalized and bold; timestamps use normal weight.
- Scheduled and completed badges are green; in-progress badges are red; cancelled badges are orange.
- The built-in maintenance page and embedded Maintenance schedule block show the same information.

## Shared date format

- Logo and Identity places Date Format beside Timezone, stacking the fields on narrow screens.
- All five choices are available: YYYY-MM-DD, DD-MM-YYYY, MM-DD-YYYY, DD/MM/YYYY and MM/DD/YYYY.
- Saving a choice updates Your Activity date ranges, maintenance tiles and schedules, the maintenance page, synchronization dates and new maintenance advisory emails.
- Page builder no longer offers a separate date-format selector for Your Activity.
- Activity and email delivery logs retain their standardized server timestamps.
- HTML date/time input controls and stored timestamps keep their machine-readable representations.

## Existing behaviour to retain

- Draft notices remain hidden from members.
- Publishing a notice does not send email.
- The notification action queues the saved published revision once per recipient.
- Completion requires administrator confirmation; passing the expected end time does not mark a service restored.
- Administrator invitation and test-mail quotas introduced in 0.8.2 remain unchanged.

Use the separate demo instance for review before changing production notices or sending real notifications.
