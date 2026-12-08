# progress.md — add-notification-inbox

## Verified state
- Branch/worktree: feature/add-notification-inbox / astracode-add-notification-inbox; Member2 HEAD5e830784 and DEV-READY baseba3a36e preserved. Latest executable source:c176d5591967aa07251095506c12d282228a9342.
- Standing assigned A01–A06 local scope: PR95 comment7519537848. A02 complete (1/6), acceptance receipt inbox.A02.c176d5591967 and matching checkbox; all other tasks incomplete.
- Round2 independent focused PASS at979cfd14 retained: INBOX-01–03 source/test design accepted subject to PostgreSQL; INBOX-04 resolved. No full Gate2 approval.
- Actual focused Go1.25.8/GOMAXPROCS=2/go test -p=1 -count=1 -timeout=60s: application/usecase/inbox PASS0.006s; HTTP handler/inbox PASS0.009s; relevant Inbox repository/worker-cleanup functions PASS0.003s. No SQL selector invoked.
- python3 -m unittest -q test_fixture_safety →19/19 PASS0.141s; synthetic runner/clock only, no Docker/SQL. Scoped baseline12/12 also passed before adoption. git diff --check PASS.

## Last session
- Adopted exactly scripts/notification/postgres_fixture.py and existing test_fixture_safety.py from authorized central5ec244fce0ca00526204c8eb19a9a33a2aa7a99f; no whole Foundation/R10/ledger/runtime import.
- INBOX-05 registration resolved: resolve_plan(inbox) returns exactly TestInboxSnapshotConsistency and TestReadRetryAfterMutation with actual source files. TCP readiness/no-SKIP/caps/source guard/cleanup retained; no Foundation fallback/down/version probes in Inbox, Foundation/managed behavior preserved.
- A02 three isolated REST operations reuse Actor policy and frozen r1, strict request/error/visibility/no-store/exact decimal behavior; all specified handler/usecase acceptance cases pass. Evidence: PR99 comment7521026365. Production wiring is outside A02 and remains central.
- Existing INBOX-01–04 source/assertions unchanged: atomic locked writer fixtures, list/count snapshots, genuine pg_blocking_pids contention, original read_at/current version/count retries, deterministic cancellation/uncertain commit and bounded cleanup.

## Broken or unverified
- Actual Inbox PostgreSQL acceptance NOT RUN; A01/A03 SQL and A05/A06 remain open. Synthetic/Foundation/skipped tests are not feature SQL evidence; no invocation/resource measurement/cleanup receipt exists.
- Machine eligibility is the active resource dependency: standing permission covers independent contributor machines, not a held shared host. Codex1 current confirmation requested in PR84 comment7520968046; latest committed M0-14 progress reports14:14:38UTC cleanup/window release, but no current response/eligible alternate machine is supplied.
- A04 remains exclusive Member4; fetched UI ref stille2631dc4, no implementation/evidence handoff. Issue96 comment7519583363 requests exact source/results. Live Auth/browser/Problem detail/public integration gates remain; no UI takeover.
- Reviewed979cfd14 CI/OpenSpec passed. New exact-head checks are ABSENT: PR99 is CONFLICTING/DIRTY after develop55d86739; read-only merge-tree finds only shared .github/workflows/ci.yml. Central reconciliation requested in PR95 comment7521126833; no CI edit/merge performed. Local broad/race/resource checks remain held; F-READY/Gate2 open.

## Next action
- On established machine eligibility, run registered SLICE=inbox under policy7519537848: committed exact source/pins,1CPU/512MiB/tmpfs/loopback,300s including independent cleanup, capacity/lock/opt-in; diagnose corrections and covered manual reruns without redundant ordinary approval.
- Preserve actual failed/successful output, source/image/resource/elapsed and independently verified container/lock cleanup; tick A01/A03 only on full real SQL acceptance. Finish backend A05/A06 evidence and coordinate Member4 before complete Gate2 review.
- M1-03/PR92 suspended and untouched; no merge/force-push/staging/deployment/activation/archive/Azure work.

## Notes for reviewer
- SHA256 stores: inbox.go7dd01e8a0bef9f8fcb27288832368f1a3770399613e6345cd0e0e6f089f24192; inbox_read.go b3fc7840577ae228491ab13f4ee153fd04de9922b4a28233ecb92be951336f83.
- SHA256 SQL test files: inbox_live_test.go cff2ca108ede50d6dc790462b4eabeb0b9de33b2f17ed94f485a367b692d806e; inbox_read_live_test.go658031192cb4ab3d282304e2c5ed28b4bea3aab6831056e9a85ddda484cb5030.
- Adopted supervisor SHA256 d7dbb009ab0a5ddd4b388ffaacd1503355f8c8ef2d2ed0c31cd8d2d4727ee06d; safety tests61b51530ef8edb4bd5498ea14daae79b73f865cb90f064134e9169634e6e9609. Exact c176 pins published in PR99 comment7521026365.
- Frozen Goose00001:e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a;00002:c724c3e7ef0a3df34e23d6f3a5c6ce37cc4b23ba3c7dbf8f062eedbac49d534e; fixture roles056b22b66c834e9a50f0fcbf612ab099750c862d316c3acd2b3f0835b7071304. InboxStore/Actor/schema2/REST exact decimal contracts unchanged.
