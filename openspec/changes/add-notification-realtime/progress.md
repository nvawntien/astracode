# progress.md — add-notification-realtime

## Verified state

- Branch `feature/add-notification-realtime` in `D:/Cloud/astracode-realtime`. Issue #98 and draft PR #101 authorize bounded C01–C04 Apply on DEV-READY `ba3a36e`, ancestor `b058120`. F-READY remains unpublished.
- C01 remains complete (`0377656`, evidence `509ed21`). C02 (`fb82c8a`) implements the revision reader, coherent snapshot use case and bounded polling. Its PostgreSQL evidence is outstanding.
- C03 (`e363af2`) implements bounded SSE with deterministic admission, expiry, revocation and cleanup tests. Its acceptance still depends on C02.
- C04 deterministic fixtures are verified locally. C02, C03 and C04 remain unchecked with pending receipts.

## Last session

- Added independent in-process hubs/handlers over a committed-state fixture. Each replica polls separately. The durable model publishes no wakeup.
- `TestReplicaFixtureCommitRollbackAndCleanup` verifies a commit from the other instance, old state during an uncommitted write, rollback, foreign-owner isolation, removal from poll batches and reuse of global/per-owner slots.
- `TestReplicaFixtureReconnectUsesCurrentScope/{old,future,missing}` verifies missed-version repair through the current role-filtered snapshot, metadata-only changes, and no replay or new effects. `TestReplicaFixtureCanceledScopeDropsDelayedSnapshot` verifies a canceled older scope emits no late snapshot.
- Go 1.25.8 on isolated Ubuntu WSL: baseline handler/hub race checks passed. Focused `go test -v -count=1 -run '^TestReplicaFixture'`, `go test -race -count=10 -run '^TestReplicaFixture'` and `go vet` for the Realtime handler passed; no named C04 scenario skipped.
- Notification contract/lifecycle checks passed (75 Python, 206 event checks, 1 archive test). OpenSpec strict for this change and `git diff --check` passed.

## Broken or unverified

- C02 PostgreSQL: pin A's read-only REPEATABLE READ snapshot with its first read; commit B's inbox/read transition and version atomically. Verify coherent old A and fresh current reads, committed-only polling, no rollback version/frame, missing-owner 0/0, and same-UUID User/Moderator visibility plus foreign-owner exclusion.
- C04 proposed opt-in fixture for central review: two independent loopback listeners, pools and hubs with one owning PostgreSQL fixture; repeat cross-instance commit/rollback, reconnect/scope, no added effects, and verify listener, subscriber and pool cleanup after cancellation. Record non-skipped case names, exact source, approval, bounds and verified resource absence. Real p95 measurement is C06.
- The central `SLICE=realtime` supervisor currently selects only Foundation SQL cases. Feature-selector registration and explicit resource authorization for the source/environment/limits are required. PostgreSQL, two-instance resource, physical cleanup and latency runs were skipped.

## Next action

- Keep C02/C03/C04 pending until applicable real evidence and prerequisites are recorded. Coordinate enrollment with the central owner. C05 remains untouched.
