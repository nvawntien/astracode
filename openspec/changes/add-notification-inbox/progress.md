# progress.md — add-notification-inbox

## Verified state
- Branch/worktree: feature/add-notification-inbox / astracode-add-notification-inbox. Member2 HEAD5e830784 and approved DEV-READY baseba3a36e preserved; tested immutable source:d4c5c012e63f9db9aaed6d3b8885d6035270ba1c.
- A01/A02/A03 complete (3/6), matching child checkboxes and namespaced task receipts. A04/A05/A06 remain incomplete; no full Gate2 claim.
- Independent scoped PASS atd4c5c012 accepted INBOX-05 exact two-file adoption and A02 evidence; earlier INBOX-01–03 source/test-design PASS retained. Backend code/assertions unchanged after accepted source.
- Actual owning SQL: TestInboxSnapshotConsistency and TestReadRetryAfterMutation PASS, all16 subtests/no skips. Supervisor11.798272s including cleanup; preflight through independently verified cleanup69.863904s (<300).
- Original receipt/logs/pins/window/cleanup evidence: evidence/postgres-d4c5c012/README.md. Observed PG15.6/1CPU/512MiB/tmpfs/loopback, frozen schema2; no other SQL groups or migration down/reapply.

## Last session
- One explicit shared-host exception consumed, PR99 comment7521352537; exact d4c5c012 source/hashes/clean tree/capacity/no workloads/locks checked before execution. Actual make test-notification-db SLICE=inbox with Go1.25.8/GOMAXPROCS=2/GOFLAGS=-p=1; no retry.
- Independent post-run Docker inventory proves exact container absence/no running containers; PostgreSQL/M0-14 locks reacquired/released. Resource window closed; Codex1 notified via PR84 comment7521446680. No broader host release inferred.
- Real SQL proves snapshot/page/count/version during insert/read, owner/digest/int64/pagination; first/concurrent/read retries, genuine lock contention/latest committed state, cancellation/rollback and durable uncertain-commit recovery. Existing500ms role lock timeout unchanged.
- Prior focused Go usecase/handler/repository checks PASS;19/19 central safety regressions PASS. Recorded standing policy replaces stale per-run/F-READY operation gates in tasks.md without changing acceptance/dependency/lifecycle prerequisites.
- Shared CI file remains untouched. Minimal verbatim pkg-only observability-step proposal with Notification module/contracts preservation sent to Central, PR95 comment7521445823; git apply --check PASS, no branch update chosen without owner direction.

## Broken or unverified
- Current exact-head hosted checks ABSENT: PR99 CONFLICTING/DIRTY against develop55d86739; read-only merge-tree finds only .github/workflows/ci.yml. Central source-only reconciliation/branch-update direction still awaited. Historical979cfd14 CI/OpenSpec PASS is not current-head CI.
- A04 remains exclusive Member4; remote UI ref stille2631dc4, no contribution/evidence handoff. Issue96 updated with actual backend SQL readiness; live Auth/browser/Problem-detail/public integration and joint A05 criteria remain real gates.
- A05 backend SQL/HTTP evidence prepared, but UI/full API/least-privilege/remaining joint verification is not blanket-complete. A06 full quick/full/race/contracts/OpenSpec/current CI and independent complete Gate2 remain pending; current broad shared-host hold resumes after consumed one-shot exception.

## Next action
- Adopt only Central-authorized CI reconciliation and follow its branch-update direction, preserving all member commits and all three CI surfaces. Then inspect actual exact-head hosted checks.
- Coordinate Member4 actual source/tests/limits and complete remaining joint A05/A06 criteria before full Gate2. Standing permission covers eligible contributor-machine operations; any new shared-host fixture needs applicable authority, not reuse of the consumed exception.
- M1-03/PR92 suspended and untouched; no merge to protected branches/force-push/staging/deployment/activation/archive/Azure/self-approval.

## Notes for reviewer
- SHA256 stores: inbox.go7dd01e8a0bef9f8fcb27288832368f1a3770399613e6345cd0e0e6f089f24192; inbox_read.go b3fc7840577ae228491ab13f4ee153fd04de9922b4a28233ecb92be951336f83.
- SHA256 live tests: inbox_live_test.go cff2ca108ede50d6dc790462b4eabeb0b9de33b2f17ed94f485a367b692d806e; inbox_read_live_test.go658031192cb4ab3d282304e2c5ed28b4bea3aab6831056e9a85ddda484cb5030.
- Adopted supervisor d7dbb009ab0a5ddd4b388ffaacd1503355f8c8ef2d2ed0c31cd8d2d4727ee06d; safety61b51530ef8edb4bd5498ea14daae79b73f865cb90f064134e9169634e6e9609 match authorized5ec244fc. Frozen migration/grant hashes and exact image identity are in the preserved original receipt/preflight; no contracts or schema changed.
