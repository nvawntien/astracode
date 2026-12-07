# progress.md — add-moderation-notifications

## Verified state
- Bounded DEV-READY Apply authorized. B01 complete (1/7) for GitHub Issue #97 at tested source `436c7336c513a33432c47fa333359365f10f5700`.
- Approved DEV-READY base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; implementation ancestor b058120.
- Independent technical Gate 1 PASS and bounded Apply are recorded. F-READY remains unpublished.
- On Windows with Go 1.25.8 in `services/notification`, `go test -count=1 ./...` passed before and after B05. `go vet ./...` and `go test -race -count=1 ./...` also passed.
- `go test -count=1 -v -run '^TestDigestFanout' ./internal/application/usecase/digest/...` passed all ten B05 tests. `go test -race -count=20 ./internal/application/usecase/digest/...` passed for the digest package, including B03.
- Strict OpenSpec validation passed for the change and all 21 items. `validate-contracts.py`, `validate-lifecycle.py` and `git diff --check` passed.

## Last session
- Reused the B03 window for digest fanout and read-only recovery. The use case freezes the first valid count, closes on both zero, and requires a complete valid directory before proposing any recipient effect.
- `TestDigestFanoutFreezesEvidenceAndResumes` and `TestDigestFanoutConcurrentControllers` verified stable daily targets, duplicate recipient handling and one version increment per recipient in the storage double, including restart between recipients.
- `TestDigestFanoutDistinguishesUnavailableZeroAndEmpty`, `TestDigestFanoutRejectsInvalidCountEvidence`, `TestDigestFanoutRejectsIncompleteOrInvalidDirectory` and `TestDigestFanoutDoesNotReplaceExpiredFrozenDirectory` covered source outages, empty populations, overflow, mixed pages and expiry.
- `TestDigestFanoutLockLossStopsNewEffects`, `TestDigestFanoutCutoffDuringWriteLeavesEarlierCommit`, `TestDigestFanoutRecoversOnlyExistingCommitsAfterCutoff` and `TestDigestFanoutRetryKeepsTargetAfterProvedRollback` covered simulated fencing, cutoff, unresolved commits and primary recovery.

## Broken or unverified
- B03 still needs the dedicated PostgreSQL session adapter and proof of lock lifetime, durable fencing and commit before cutoff. B03/B05 need the reviewed persistent run/request/expiry mapping and strict commit helper. The simulated lock tests cover in-process behavior only, and runtime composition is disabled.
- B05 still needs the owning PostgreSQL adapter and evidence for unique recipient/inbox/version atomicity, real commit uncertainty resolution, fencing and durable pre-cutoff commit. B04 source owner approvals and real directory/count adapters remain pending.
- B02 known-field conflict has no approved disposition classification. The adapter returns the error, leaves the record unresolved and does not acknowledge it or any later record in that partition.
- B02 still needs owning PostgreSQL evidence for atomicity, rollback and version replay, plus real Kafka evidence for offset commit and rebalance. SQL and broker doubles are the only B02 test evidence so far. Runtime composition remains disabled.
- `TestFoundationInvariantBindings`, `TestFoundationEffectOrigins`, `TestFoundationSchemaInvariants` and `TestFoundationVersionMismatch` were skipped under the fixture gate. No SQL or Kafka resource run was performed.
- Prior B01 repository-wide quick and full checks stopped at the Linux-specific launch guard and logger file cleanup on Windows. Standalone contract suites also had Windows symlink, `fcntl` and executable discovery failures. Full repository verification and Gate 2 remain open.
- External, resource and lifecycle gates below remain open; the approved PR review boundary retains the Foundation disclosure.
- B04: ADR0015/Auth/Problem native, eligibility/queue/security approval and approved generation pending.
- B06: feature SQL selector registration and a new explicit resource window required.
- M0-14 exclusivity applies to the shared host only; independent contributor machines may run ordinary unit tests after child Apply authorization. Resource-sensitive fixtures still require their own approval.
- No feature, real remote/resource/staging/managed acceptance is supplied by documentation or baseline probes.

## Next action
- Leave B05 unchecked pending reviewed PostgreSQL implementation and evidence. B02 and B03 also remain unchecked.
- No merge, staging, archive, deployment or activation authorized.

## Notes for reviewer
- Corrective exact-head hosted checks are recorded in PR95.
- B01 receipt is `44fd2d2`. The existing `record-task.py` ran with a Windows file lock for its POSIX lock call in that session.
- Local B02 checkpoint `1ce1488` records nine passing adapter/writer unit tests and ten passing race repetitions. Foundation fix `93f5c7f` was applied as local `94bd1b1` for the flaky `TestDisabledProbe` baseline.
- Local B03 checkpoint `1e54838` records seven passing clock/lock tests and twenty passing race repetitions.
- User assignments preserved in Issue; accepted contracts, schema2, Foundation/R10 evidence and DEV scope untouched.
