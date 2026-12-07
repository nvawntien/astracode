# progress.md — add-moderation-notifications

## Verified state
- Bounded DEV-READY Apply authorized. B01 complete (1/7) for GitHub Issue #97 at tested source `436c7336c513a33432c47fa333359365f10f5700`.
- Approved DEV-READY base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; implementation ancestor b058120.
- Independent technical Gate 1 PASS and bounded Apply are recorded. F-READY remains unpublished.
- On Windows with Go 1.25.8 in `services/notification`, `go test -count=1 ./...` passed before and after B02. `go vet ./...` and `go test -race -count=1 ./...` passed after B02, including `TestFoundationModerationProbe` and `TestPartitionFrontier`.
- `go test -count=1 -v -run '^TestModeration' ./internal/adapter/inbound/kafka ./internal/adapter/outbound/persistence/postgres` passed all nine B02 tests. The same packages passed `go test -race -count=10 -run '^TestModeration'` after final code changes.
- Strict OpenSpec validation passed for the change and all 21 items. `validate-contracts.py`, `validate-lifecycle.py` and `git diff --check` passed.

## Last session
- Added the serial moderation Kafka claim adapter using the B01 planner, Foundation decoder, `EffectUnitOfWork` and `Frontier`. It marks the next offset only after a successful transaction. Failed or cancelled claims stop without advancing past the unresolved record.
- Added the PostgreSQL writer bound per fact. It inserts the in-app notice with the exact receipt origin and increments the recipient version in the same Foundation transaction.
- `TestModerationClaim*` covered numeric gaps, a blocked prefix, empty-effect facts, sanitized dispositions, twenty concurrent duplicates, cancellation and redelivery after a lost commit response. `TestModerationEffectWriter*` checked exact SQL arguments, version update order and propagation of write failures using a transaction double.
- Earlier baseline note retained. `TestDisabledProbe` failed in 2 of 5 focused runs before Foundation fix `93f5c7f` was applied as local `94bd1b1`. The test now uses a past deadline and checks `context.DeadlineExceeded`.

## Broken or unverified
- B02 known-field conflict has no approved disposition classification. The adapter returns the error, leaves the record unresolved and does not acknowledge it or any later record in that partition.
- B02 still needs owning PostgreSQL evidence for atomicity, rollback and version replay, plus real Kafka evidence for offset commit and rebalance. SQL and broker doubles are the only B02 test evidence so far. Runtime composition remains disabled.
- `TestFoundationInvariantBindings`, `TestFoundationEffectOrigins`, `TestFoundationSchemaInvariants` and `TestFoundationVersionMismatch` were skipped under the fixture gate. No SQL or Kafka resource run was performed.
- Prior B01 repository-wide quick and full checks stopped at the Linux-specific launch guard and logger file cleanup on Windows. Standalone contract suites also had Windows symlink, `fcntl` and executable discovery failures. Full repository verification and Gate 2 remain open.
- External, resource and lifecycle gates below remain open; the approved PR review boundary retains the Foundation disclosure.
- B04: ADR0015/Auth/Problem native, eligibility/queue/security approval and approved generation pending.
- B03/B05: reviewed persistent run/request/expiry mapping and strict commit-cutoff/fencing proof pending.
- B06: feature SQL selector registration and a new explicit resource window required.
- M0-14 exclusivity applies to the shared host only; independent contributor machines may run ordinary unit tests after child Apply authorization. Resource-sensitive fixtures still require their own approval.
- No feature, real remote/resource/staging/managed acceptance is supplied by documentation or baseline probes.

## Next action
- Leave B02 unchecked pending the reviewed conflict disposition and real PostgreSQL/Kafka evidence.
- No merge, staging, archive, deployment or activation authorized.

## Notes for reviewer
- Corrective exact-head hosted checks are recorded in PR95.
- B01 receipt is `44fd2d2`. The existing `record-task.py` ran with a Windows file lock for its POSIX lock call in that session.
- User assignments preserved in Issue; accepted contracts, schema2, Foundation/R10 evidence and DEV scope untouched.
