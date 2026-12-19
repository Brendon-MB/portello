# Portello 0.8.7 validation — 2026-12-19

- Release-specific checks cover email table rendering, demo policy defaults, immutable per-token expiry/outbox lifetime, invitation versus confirmation pending states, legacy-variable editing and explicit variable validation.
- Newsletter/music coverage includes saved drafts, stale saves, personal/server scope, Tracearr identity mapping, compilation filtering, recently added albums, artwork privacy, MIME CID embedding, builder persistence and statistics opt-out.
- Isolated real HTTP/SMTP smoke passed: setup, native photos, cloning/library access, settings, builder preview/publication, application journeys, email proof, password change/recovery and automatic Seerr propagation. This used temporary databases, local mock services and a local SMTP sink.
- JavaScript syntax, Python compilation, Jinja template parsing, English heading/button case and tracked-release safety checks pass.
- Migration 0039 → 0040 was exercised against a copy of existing 0.8.6 test data: all four users retained their verification flags and old tokens received the 30-minute lifetime default.
- Final full regression suite: **976 passed, 1 skipped**, in 149.34 seconds. Executed with eight isolated pytest workers; pytest-xdist is a validation-only tool, not a new application dependency. The existing CI workflow also runs the suite before publishing.
- Docker and PowerShell are unavailable in this workspace. Their actual build/deployment checks run on the user's machine and the existing GitHub Actions pipeline.
- Browser executable installation was attempted but its download was blocked (HTTP 403). Browser visual checks, classic Outlook, mobile email rendering and live third-party integration parity remain manual testing items. HTTP builder tests are not browser rendering tests.

## 0.8.7 Public Beta CI follow-up

GitHub's original verification job passed the full Python suite and Docker build, then failed its container smoke. The smoke still assumed verification was enabled even though the isolated demo now defaults it off. Reproduced with `PORTELLO_DEMO=true`: `KeyError: location` at the unverified-user home redirect assertion.

The smoke now explicitly enables verification through the administrator setting before testing account flows. Normal demo defaults, application behaviour and version remain unchanged. After the fix, the full isolated HTTP/SMTP smoke passed with `PORTELLO_DEMO=true`, and all 18 targeted policy/account tests passed. Docker itself remains unavailable locally; GitHub Actions reruns that container check on the replacement commit.
