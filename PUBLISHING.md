# Publishing

Use a standalone `BRENDON-MB/portello` repository with main as the default branch. Preserve the inherited Git history and licence notices. Do not copy .env, databases or secrets into Git.

A push to main runs verification and publishes edge. When the application version is new, the workflow publishes version/latest images and creates a release. Version tags must match app/release.py. Keep app/releases.json and RELEASE_NOTES.md in sync. Portello starts at 0.1.0 Public Beta; newsletters start at 0.2.0. The version reset was introduced in 0.2.2 Public Beta; normal patch increments continue from there. Earlier 0.8.x beta labels are retired; see docs/history/version-reset.md. GitHub Actions requires contents/packages write permissions for release jobs and the GHCR package must be public for anonymous pulls.

Inspect the completed workflow and image before updating production. Do not reuse or move a published version tag; use the next patch version for corrections.
