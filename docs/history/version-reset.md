# Portello Version History Reset

Portello originally inherited the fork's 0.8.x sequence. During private beta development the owner approved correcting Portello's own version history. Dates, changes, Git commits and database migration IDs are retained. Historical source/deployment notes retain their original filenames to identify the artifacts actually used.

| Original beta | Portello history |
| --- | --- |
| 0.8.0 | 0.1.0 |
| 0.8.1 | 0.1.1 |
| 0.8.2 | 0.1.2 |
| 0.8.3 | 0.1.3 |
| 0.8.4 | 0.1.4 |
| 0.8.5 | 0.1.5 |
| 0.8.6 | 0.1.6 |
| 0.8.7 | 0.2.0 |
| 0.8.8 | 0.2.1 |

The next build is **0.2.2 Public Beta**. The runtime release history contains only Portello entries. Earlier Gatearr/fork notes remain in CHANGELOG.md and gatearr-releases.json, separately labelled to avoid colliding version numbers. Historical Portello entries are not linked to nonexistent renumbered GitHub tags.

The update checker maps retired 0.8.0–0.8.8 remote/cache values to their corresponding Portello versions. Old fork 0.6/0.7 releases are excluded from update availability. New 0.2.3 and later Portello releases compare normally. No database migration is rolled back or renumbered.

Delete obsolete Actions runs/releases/tags only after the replacement release is verified. Keep the workflow definition and Git history. Run cleanup commands from the accompanying review notes: they capture the exact old objects and exclude the new release. Old container versions can remain for rollback; cleaning repository labels does not require deleting working rollback images.
