# progress.md — add-notification-realtime

## Verified state

- Branch `feature/add-notification-realtime` in `D:/Cloud/astracode-realtime`. DEV-READY `ba3a36e` and ancestor `b058120` are preserved. The lead's bounded extension was supplied in the current implementation request and permits C05 source and independent checks. The original Issue #98 and Draft PR #101 decisions remain historical. F-READY remains unpublished.
- C01 is complete (`0377656`, evidence `509ed21`). C02 (`fb82c8a`) has snapshot/polling implementation. C03 (`e363af2`, admission timeout `9696315`) has SSE implementation and depends on C02 acceptance. C04 has deterministic fixtures (`6cc65eb`) and opt-in source (`cb18de8`). C02–C06 remain unchecked with pending receipts.

## C05 source and verification

- `postgres/revision_acceptance_live_test.go` adds `TestRevisionLiveSnapshotIsolation`, `TestRevisionLiveCommittedPolling`, `TestRevisionLiveVisibilityAndAuthorization` and `TestRevisionLiveCanceledSnapshotReleasesConnection`. These use real owning pgx readers/writers when enrolled, with distinct connections, genuine MVCC, an atomic read/version change, rollback silence, latest-only polling and cleanup. They also check missing-owner 0/0 without writes, exact max int64, User/Moderator and foreign-owner visibility, original-iat cutoff and revocation outage.
- `handler/realtime/stream_test.go` adds `TestStreamChecksAuthorizationAgainBeforeChangedFrame` for logout and outage after a revision is dequeued. It verifies no changed frame is written and the slot is reusable.
- Go 1.25.8 in isolated Ubuntu WSL. PostgreSQL package `go test -c` passed. All four `^TestRevisionLive` cases skipped with no central enrollment. Foundation probe, ticket/snapshot use cases, handler, hub and stub revision tests passed in focused runs/race. New SSE regression passed in both cases, including `go test -race -count=20`. Focused go vet passed. The Foundation Go command was run directly because make is absent in WSL.
- Notification contract and lifecycle checks passed (75 Python, 206 event checks, 1 archive test). OpenSpec strict and Git diff checks passed. No PostgreSQL, two-instance or performance fixture ran.

## Central handoff

- `SLICE=realtime` still selects Foundation SQL only. Register the four actual C05 test names in the PostgreSQL package and reject missing/SKIP. Enroll the committed source SHA with the existing supervisor, approved authorization and separate resource window on the personal host. Tests reuse the runtime role and verify the disposable SHA marker; keep the supervisor's lock, limits and independent absence check.
- C04 uses `runC04OwningReplicaFixture` in the Realtime HTTP package. It still needs a registered wrapper, seeded owning DB, two dedicated loopback pools/listeners, and separate approval for a real run. The helper defines commit/rollback, reconnect/scope and cleanup assertions.
- C02 needs non-skipped owning SQL evidence. Recheck C03 after C02 acceptance. C04 and C05 require their applicable acceptance prerequisites and actual fixture evidence. C06 is deferred for review.
