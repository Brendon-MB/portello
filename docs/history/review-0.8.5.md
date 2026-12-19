> Archived development/release notes. These describe the original build and are not current deployment instructions. See [UPGRADING.md](../../UPGRADING.md).

# Portello 0.8.5 Public Beta Review

## Administration and Identity

- Branding shows Portal Settings, Portal Name, Portal Logo and Save Identity. Timezone and Date Format help text sits close to the selectors.
- The pages directory uses the shorter brief. System pages, header and footer directories/editors use the relevant updated wording.
- Language has no large title and uses a normal-sized brief: Set your default language and edit language labels.
- Page Builder is last beneath Appearance, below Language. Applications is above Users. Email is singular.
- Users offers Create User and the shorter email-verification note. Built-in English buttons and headings use Title Case; briefs and body text remain sentence case.
- Dashboard utility blocks read Email Settings, Activity Logs, Maintenance and Portal Updates, with Maintenance opening its admin page.
- Restore Previous Colours sits beside the appearance controls. Security tabs sit below the breadcrumb; Captcha has no large heading or brief.

## Applications

- API Apps and Custom Apps are separate tabs. Custom links and Add an Application appear only on Custom Apps.
- A configured Emby accordion starts closed. Connection overview links can still open the appropriate accordion.
- Add, edit, reorder and delete custom links, including links named after built-in services. Saved links keep their existing identity and monitoring settings.
- Custom saves/deletions return to the Custom Apps page; existing access-guide creation links still work.

## Maintenance

- The public maintenance page has no large headline. Notice and draft/publication help text use the revised wording.
- View Schedule opens inside the admin area at /admin/maintenance/schedule, showing the same published entries as the frontend.
- Drafts stay private. Advisory emails remain separate from publishing, and notices with advisory history remain protected from deletion.

## Activity Logs

- Sidebar shows Activity Logs without submenus. Log tabs read General, User, Admin, Email and Maintenance.
- Admin includes administrator actions, including maintenance; Maintenance narrows to notice-related activity. User excludes administrator actions.
- The Actor column reads Admin as requested. New entries retain their category if an account role later changes; older entries use available actor information and action paths.
- Select 7, 30, 60 or 90 days; search names, raw actions or recorded details, and email recipients, subjects or delivery status.
- Date/search selections carry across log tabs, all-activity toggles and older-entry links. Filtering does not delete records or shorten activity retention.
- Email Settings includes an Email Log tab and no duplicate bottom shortcut.

## Page and Guide Builders

- Page editors show the new click/drag brief and draft-only note without a large generic heading or redundant back links.
- The home template dropdown precedes Undo. Page Settings replaces the colours/layout label; sidebar help paragraphs are removed.
- System, header and footer editors use the applicable shared changes without adding an unsupported template selector.
- Guide Builder has a breadcrumb without a large heading or brief. Add a Choice (or Add a Step) precedes Undo.
- Publish All publishes the device menu and its linked saved guide drafts together. No separate publication of each submenu is required.
- Unlinked guides remain drafts. Empty/invalid linked guides or stale guide versions prevent the whole publication, without partial updates.
- Publish Guide still updates one guide independently. Confirm member pages show only published snapshots.

## Existing Data and Languages

- Existing identity, users, layouts, guide IDs, notices and custom translations remain intact.
- Recent labels are registered in all bundled catalogs; labels awaiting translation fall back to English.
- Timezone and date preferences continue to work. Activity/email log timestamps retain their standard server format.

Use the demo first. Avoid real notification emails during layout review.

## Revised Build Review Adjustments

- Page Settings matches the block-palette button width/height. Add a Block is centred. Palette labels use conventional Title Case (Text Card, Page Menu, Library Updates).
- Internal small words stay lowercase: Create a Page, Add a Block, Report an Issue and View Portal as User. Leading articles, product names, acronyms and placeholders remain intact.
- Page editors show the current page title in Administration · Page Builder · Page Title, without a duplicate heading under the tabs. System Pages has the Administration · Page Builder breadcrumb.
- The small draft reminder is removed. The toolbar shows Page Published (green), Unpublished Draft (orange), or Publishing Error (red), with details for errors. Saved unpublished changes remain orange after reload.
- Guide preview controls are centred desktop/mobile icons. The guide banner is right aligned with Guide Published, Unpublished Draft or Publishing Error badges.
- The device-menu banner reads Publishes all device menus and linked guides. Its matching badges show Menus Published, Unpublished Draft or Publishing Error.
- Editing and publishing footer rich text containing {app_name} resolves the current portal name. The saved placeholder remains reusable after renaming the portal; HTML in names is escaped.
- API tiles and accordions follow Emby, Seerr, Tracearr, Radarr, Sonarr, Bazarr, Tdarr.
- Custom links use Open in New Tab. Create/Edit Access Guides sits beside Name and URL; Save aligns with the toggles, and Delete Application sits beneath Save on the right with a confirmation prompt. Cancel must leave the application intact.
- The existing custom-link list remains hidden when the demo has no custom applications; adding one shows the list as before.
- Users action buttons have equal gaps. The Email log introduction is removed. Maintenance date/time help text sits close below its fields; unrelated breadcrumb spacing is unchanged.
- The CI propagation smoke checks the remote simulator email itself, independently of interface spelling.

The complete isolated native HTTP/SMTP smoke test passed, including email proof, password changes/resets and Seerr propagation. GitHub must still run the container workflow after the revised source is pushed.
