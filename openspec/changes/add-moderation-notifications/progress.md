# progress.md — add-moderation-notifications

## Verified state
- Bounded DEV-READY Apply authorized. B01 complete (1/7) for GitHub Issue #97 at tested source `436c7336c513a33432c47fa333359365f10f5700`.
- Approved DEV-READY base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; implementation ancestor b058120.
- Independent technical Gate 1 PASS and bounded Apply are recorded. F-READY remains unpublished.
- On Windows with Go 1.25.8 in `services/notification`, `go test -count=1 ./...` passed before and after B01. `go vet ./...` and `go test -race -count=1 ./...` also passed, including the focused race run for moderation, Kafka base and `TestFoundationModerationProbe`.
- PASS for `TestPlanAuthorOutcome`, `TestPlanAuthorOutcomeKeepsDecisionHistory`, `TestPlanAuthorOutcomeIgnoresUnknownPrivateFields` and `TestPlanAuthorOutcomeUsesFoundationSelection`. All B01 cases ran. Foundation SQL fixture tests were skipped under the resource gate.
- PASS for strict OpenSpec validation of the change and all 21 items, `validate-contracts.py`, `validate-lifecycle.py` and `git diff --check`.

## Last session
- Applied Foundation fix `93f5c7f` as local commit `94bd1b1`. `TestDisabledProbe` now uses `context.WithDeadline` with `time.Unix(1, 0)` and checks `errors.Is(err, context.DeadlineExceeded)`.
- Previous baseline blocker kept for history. `TestDisabledProbe` failed with `expired probe succeeded` in 2 of 5 focused runs, while `TestFoundationModerationProbe` passed.
- Added the pure outcome planner and decoder-backed unit tests in `services/notification/internal/application/usecase/moderation/`.

## Broken or unverified
- The repository-wide quick and full `scripts/verify.sh` runs stopped in `pkg` on Windows at the Linux-specific launch guard and logger file cleanup.
- The standalone contract suites also had Windows/tooling failures in the archive symlink, `fcntl` import and `openspec` executable discovery. Full repository verification and Gate 2 remain open.
- External, resource and lifecycle gates below remain open; the approved PR review boundary retains the Foundation disclosure.
- B04: ADR0015/Auth/Problem native, eligibility/queue/security approval and approved generation pending.
- B03/B05: reviewed persistent run/request/expiry mapping and strict commit-cutoff/fencing proof pending.
- B02: known-field conflict disposition mapping unresolved; no new enum or success ack may be invented.
- B06: feature SQL selector registration and a new explicit resource window required.
- M0-14 exclusivity applies to the shared host only; independent contributor machines may run ordinary unit tests after child Apply authorization. Resource-sensitive fixtures still require their own approval.
- No feature, real remote/resource/staging/managed acceptance is supplied by documentation or baseline probes.

## Next action
- Session ends at B01. B02 remains pending.
- No merge, staging, archive, deployment or activation authorized.

## Notes for reviewer
- Corrective exact-head hosted checks are recorded in PR95.
- The existing `record-task.py` ran with a Windows file lock for its POSIX lock call.
- User assignments preserved in Issue; accepted contracts, schema2, Foundation/R10 evidence and DEV scope untouched.
