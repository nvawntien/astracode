# progress.md — add-notification-realtime

## Verified state

- Branch `feature/add-notification-realtime` in `D:/Cloud/astracode-realtime`. Issue #98 and draft PR #101 authorize bounded C01–C04 Apply on DEV-READY `ba3a36e`, ancestor `b058120`. F-READY remains unpublished.
- C01 is complete (`0377656`, evidence `509ed21`). C02 (`fb82c8a`) implements the revision reader, coherent snapshot and bounded polling. PostgreSQL evidence is outstanding.
- C03 (`e363af2`) implements bounded SSE and still depends on C02 acceptance. C04 (`6cc65eb`) has deterministic two-hub/reconnect fixtures. C02, C03 and C04 remain unchecked with pending receipts.

## Last session

- `Hub.Subscribe` gives the shared revocation check 5 seconds or the earlier parent deadline. It rejects late results before reserving a slot. Successful subscriptions retain the original session/lifetime context.
- `TestSubscribeRejectsTimedOutAuthorization`, `TestSubscribeAuthorizationDoesNotShortenSession` and `TestSubscribeRejectsCanceledAuthorization` cover deadline, late success, earlier parent deadline, lifetime independence and cancellation. `TestStreamSubscribeAuthorizationTimeoutReturns503` checks successful ticket verification followed by HTTP 503/50300 before SSE or snapshot, with slot reuse.
- Go 1.25.8 in isolated Ubuntu WSL: the new deadline assertions reproduced on the reviewed parent. Focused `go test -count=1`, `go test -race -count=1`, repeat `go test -race -count=20 -run '^Test(Subscribe|StreamSubscribeAuthorization)'` and `go vet` passed for the Realtime HTTP handler and stream hub. No focused regression case skipped.
- Notification contracts and lifecycle passed (75 Python, 206 event checks, 1 archive test). OpenSpec strict for this change and `git diff --check` passed.

## Prior C04 verification

- `TestReplicaFixtureCommitRollbackAndCleanup`, `TestReplicaFixtureReconnectUsesCurrentScope/{old,future,missing}` and `TestReplicaFixtureCanceledScopeDropsDelayedSnapshot` cover cross-instance committed reads with no wakeup, reconnect without replay or added effects, scope and slot cleanup. These in-process cases also passed in the HTTP package run above.

## Broken or unverified

- C02 needs actual owning PostgreSQL read-only REPEATABLE READ isolation, atomic inbox/version commit and rollback visibility, missing-owner 0/0, and User/Moderator and foreign-owner visibility evidence.
- C04 needs separately authorized two-instance loopback evidence on the owning PostgreSQL fixture: independent listeners/pools/hubs, commit/rollback, reconnect/scope, no additional effects, and verified listener, pool and subscriber cleanup. Real p95 measurement is C06.
- The central `SLICE=realtime` supervisor currently selects Foundation SQL cases only. Feature-selector registration and source/environment/resource-window approval are outstanding. PostgreSQL, real replica, performance and Docker Compose fixtures were skipped.

## Audit verification

- Rechecked `9696315` on isolated Ubuntu WSL with Go 1.25.8. Race runs passed for Realtime use cases, HTTP handler, stream hub, Foundation Realtime probe and the four `TestRevision*` tests. Focused Go vet, lifecycle and OpenSpec strict passed. Hosted PR checks attached to `9696315` reported 21 passed and 3 skipped.

## Next action

- Central handoff for C02: `services/notification/internal/adapter/outbound/persistence/postgres/revision.go` contains `(*RevisionReader).Snapshot` and `(*RevisionReader).Versions`. The four existing `TestRevision*` cases in `revision_test.go` use doubles. Realtime owning PostgreSQL test entry points still need to be authored under the applicable authorization and registered by central. Registration must require a named, non-skipped PASS for each feature group.
- Reassess C03 after C02 acceptance. Keep C04 pending until its prerequisites and real two-instance evidence are recorded. C05 requires F-READY, dependency satisfaction and separate resource approval. C06 requires acceptance of C01 through C05, an approved measurement window, exact-head CI and independent cross-tool/human Gate 2 review.
