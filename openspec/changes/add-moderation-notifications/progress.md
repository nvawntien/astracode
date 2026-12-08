# progress.md — add-moderation-notifications

## Verified checkpoint

- Issue #97. Clean worktree fast-forwarded from `8b31426` to PR100 `2747c29` with `git pull --ff-only`. B01 alone is accepted (1/7), tested at `436c733` and recorded by `44fd2d2`. Existing task receipt, Gate 1, Apply and implementation base are intact.
- Test source `fc540e7472a41fc3d0559e9e5343b731eb6f593c`. Go 1.25.8 Notification `go test -count=1 ./...`, `go test -race -count=1 ./...`, `go vet ./...` and the moderation Foundation unit slice under race passed. The two new unit tests also passed five focused race runs.
- Strict OpenSpec passed 21/21. Permanent contract/lifecycle validators (61 Markdown files, 266 links) and whitespace passed. Repository quick/full stopped at the existing Windows launch-guard compile and logger-file cleanup errors.

## B06 privacy and fixture evidence

- `TestModerationClaimTelemetryPrivacy` captures process stdout/stderr and feeds actual disposition labels and the returned conflict error into a test-only logger and counter. Two controlled labels were emitted; the synthetic raw details and private identifiers were absent. Runtime exporter privacy remains unverified.
- `TestModerationSQLAtomicity`, `TestModerationSQLReplayAndConflict`, `TestModerationSQLPrivacy` (Postgres `moderation_live_test.go`) and `TestModerationKafkaRebalanceReplayAndHold` (Kafka `moderation_broker_live_test.go`) compiled and each reported SKIP without enrollment. The SQL atomicity group now also checks rollback and unchanged fingerprint at an occupied broker position.
- The four names were handed off from `bb7b2c9` in [PR100](https://github.com/nvawntien/astracode/pull/100#issuecomment-7520555486). Reviewed member and central heads (`2747c29`, `43fe1c38`, `ad275bfd`) contain no matching runner registration. WSL lists only Docker Desktop's internal distro. No fixture was started.

## B07 scenario and prerequisite evidence

| Scenario | Current evidence | Acceptance still needed |
| --- | --- | --- |
| NC-03 author decisions / failed precheck | B01 accepted. `TestPlanAuthorOutcome` and decision-history test pass. | Owning producer readiness and B02/B06 delivery proof. |
| NC-03 passed / system-error precheck | B01 mapping and local empty-plan claim checks pass. | Owning SQL empty-plan transaction proof. |
| NC-03 details denied / unavailable | `TestPlanAuthorOutcomeIgnoresUnknownPrivateFields` and B06 boundary probes pass. | Actual Problem historical-details authorization and UI unavailable state. |
| NC-04 nonzero due batch | Clock boundaries, `TestDigestFanoutFreezesEvidenceAndResumes` and source wire probes pass locally. | Dedicated PostgreSQL lease, durable evidence and one committed effect/version per recipient. |
| NC-04 zero / unavailable | `TestDigestFanoutDistinguishesUnavailableZeroAndEmpty` passes. | Owning Problem/Quiz queue conformance and durable zero/empty closure. |
| NC-04 partial replay / cutoff | Retry/rollback/recovery doubles and `TestDigestSnapshotObservedAtRoundTripAndReplay` pass. | Timestamp precision decision, promoted storage and primary recovery/uniqueness proof. |
| NC-04 advisory loss / cutoff | `TestDigestAdvisoryLock`, `TestDigestSourceLockLossCancelsRPC` and admitted-late-commit doubles pass. | Actual session fencing and pre-cutoff SQL admission after blocking locks. |

- B02 still needs live broker/SQL results and promoted durable incident/controlled recovery. B03/B05 tests now cover read-back, identical replay and a one-nanosecond change in the same microsecond on the private store double. Actual SQL remains blocked by the `FreezeEvidence`/`LoadEvidence` precision decision and persistence promotion/wiring.
- B04 has pinned r2 generation and local pagination/deadline/loopback mTLS tests. Auth must show active Moderator/Admin eligibility, stable complete pages and expiry. Problem/Quiz must show consistent counts of both queues and outage versus zero. Both need actual private listener identity/ACL, wrong-caller denial, retry/expiry and capacity evidence.
- B07 still needs B02–B06 acceptance, independent cross-tool/human review and exact-head CI after the local checkpoint. Lifecycle receipts remain pending. Hosted PR100 `2747c29` passed Notification Go checks, permanent contracts/events 206/206 and OpenSpec. General hosted PostgreSQL is not B06 evidence.

## Separate CI / Observability dependency

- Hosted job `147576499724` failed at the collector/preflight step on actual merge checkout `ee54d7d` with `Approved source binding differs`. Rehashed all 46 files. Only `go.work` differs because the workspace adds `./services/notification`. Full hashes and the job link were sent to [Observability and shared CI](https://github.com/nvawntien/astracode/pull/84#issuecomment-7522240009).
