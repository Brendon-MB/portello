$ErrorActionPreference = 'Stop'
# Run in your existing checkout AFTER applying and committing the Portello patch.
git rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { throw 'Run this in the project checkout.' }
$dirty = git status --porcelain
if ($dirty) { throw 'Commit or stash changes before creating the new repository.' }
$version = git show HEAD:app/release.py
if ($version -notmatch "VERSION = '0.8.0'") { throw 'The Portello 0.8.0 commit is required.' }
gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Run gh auth login, then rerun this script.' }
# Preserve old origin and work branch; publish the current commit as new main.
gh repo create BRENDON-MB/portello --public --description 'Portello: a self-hosted media network portal' --source . --remote portello
if ($LASTEXITCODE -ne 0) { throw 'Repository creation failed; inspect the error before retrying.' }
git push portello HEAD:main
if ($LASTEXITCODE -ne 0) { throw 'Push failed; inspect the error.' }
Write-Host 'Repository pushed. Wait for Actions to publish Portello 0.8.0 before updating Docker.'
