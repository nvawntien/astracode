# progress.md — add-contest-live-results

## Verified state
- Branch feature/contest-live-results-frontend from develop1b3e6793; paused Codex1/7/9 ownership/source preserved.
- Baseline make test-quick PASS26/26; final Go1.25.8/Node22.24.0 make test PASS: Go/contract checks, 735 frontend tests/31 files, production build, Compose and strict OpenSpec27/27. Logs: /home/vantien/.cache/astracode/codex3-live-full-final.log.
- Tasks1.1–1.4: 67 Contest tests/5 files PASS, including12 new live/final cases; standalone typecheck PASS. Final lint0 errors/6 existing warnings, tooling format PASS, gateway client3/3 PASS and git diff --check PASS.

## Last session
- Applied Codex5 DECISION issue1297626585070 / backendc3f3bd5f: nondecreasing watermark, equal-counter nonfinal roster accepted, strictly newer finalization, immutable finals.
- Added visible4second existing-GET refresh, request/timer retirement, manual/visibility recovery, retained error snapshots and current Auth highlighting. Empty finals no longer promise future results.
- PR138 exact5eb6c236 PASS recorded7626330924 and merged1b3e6793 with green required CI and unchanged source under owner authorization.

## Broken or unverified
- PR147 publishes implementation00abefc1; independent review/hosted CI are pending. Local response-double tests do not prove deployed runtime or finalization closure.
- Participation needs the owning public at-start statement DTO and accepted Submission request/reply; private-only bridges do not define the browser journey. Backend finalization cutoff/fence remains owner decision1297626412479.
- Runtime/gateway registration and live smoke await owners; Notification remains unchanged/default-off. No replacement for paused agents.

## Next action
- PR147 opened to develop; record exact final head/CI and issue129 handoff, request independent source review. Do not merge without exact ChatGPT PASS and green required CI.

## Notes for reviewer
- Frontend-only existing endpoint consumption; no API/event/migration/environment/flag/service/transport or deployment change. No S3 activation.
- Smoke when registered: view pending standings, observe authoritative update after4s, hide/resume, change account/round, simulate outage/retry, then server-finalized (including empty final) stops automatic updates and survives failed refresh.
