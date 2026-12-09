# progress.md — add-notification-email-delivery

## Verified state
- 0/6 D tasks accepted; all existing task boxes remain unchecked.
- Independent proposal Gate1 PASS at638d746e remains valid. Orchestrator explicitly authorizes early source-only D02–D04 and deterministic D05 tests; full Apply/lifecycle remains gated.
- Historical runtime candidate e9194bca implements one winning durable launch transition, sanitized local outcomes, same-primary recovery and fresh-eligibility safe retry against frozen ports.
- Inherited Foundation/maintenance history unchanged; no R10/member source, active migration, native client or SMTP runtime imported.

## Last session
- Added dormant `usecase/email` controller and deterministic concurrent-launch, cancellation, deadline, outcome, eligibility, uncertainty and stale-fence regressions.
- Added candidate-only `postgres/email_delivery_candidate*` and proposal SQL: owning row locks, monotonic fences, bounded allocation budget, exact typed JSONB evidence, immutable outcomes and atomic state/evidence writes.
- Candidate tests script SQL boundaries and exact native nanosecond/int64 round trips; they are not actual PostgreSQL acceptance.
- Actual checks: gofmt; `git diff --cached --check`; `openspec validate add-notification-email-delivery --strict --no-interactive`: PASS.
- No local Go compilation/tests/race/vet, database, SMTP, container or resource execution; M0-14 host priority preserved. Hosted Notification checks passed as recorded below.

- Hosted source checkpoint f542eeab44366c871bde4c91184eab92907d1788: Notification Go1.25.8 `go test ./...`, `go test -race ./...`, `go vet ./...` PASS (CI48284322619); strict OpenSpec PASS (run48284322587). Overall exact-head results are retained in the PR; no SQL/physical/runtime acceptance is inferred.

## Broken or unverified
- Candidate migration/catalog/roles and actual SQL concurrency/COMMIT recovery remain unpromoted and unverified.
- Frozen RecoverPrimary has no launch/physical closure proof: missing outcome stays recovering, never permission to resend or take over.
- Claim cannot discover an unknown committed fence after process loss through the frozen port; it refuses duplicate allocation instead.
- Schema2 lacks lossless original delivery-start nanoseconds before decision storage; candidate rejects unequal starts rather than rounding. UNKNOWN decisions are not persisted as fabricated schema2 grant/no-grant evidence.
- Schema2 lacks a NOT_STARTED channel-state projection: exact NOT_STARTED evidence is retained with recovering projection; no automatic retry is exposed for it.
- Physical sender fencing/cleanup, real remote eligibility, absolute-time authority and capacity isolation remain actual acceptance gates, not proven by doubles.

## Next action
- Obtain corrected-source hosted unit/race/vet, exact-head CI and focused EMAIL-R01/R02 re-review; previous passing evidence remains historical for its exact source.
- Resolve candidate schema/privilege/start-precision and physical-fence boundaries before promotion or execution.
- Actual Foundation lifecycle/F-READY, SMTP Archived, D01 native/security decisions and full Email Apply remain required. No email, merge, staging/archive or activation authorized here.

## Focused EMAIL-R01/R02 correction
- After a successful intent CAS, controller rechecks cancellation and the effective exclusive deadline before transport dispatch; non-admission retains recovering intent and cannot authorize replay/replacement.
- Claim/common CAS acquire owning row locks before a separate database-clock query. New claim/renew/decision/launch/retry admission uses post-lock time; identical decision/outcome replay and primary recovery remain expiry-independent.
- Prepared deterministic regressions: `TestIntentCommitConsumesAdmissionWithoutTransport`, `TestEmailCandidateAdmissionUsesPostLockDatabaseTime`, `TestEmailCandidateClaimExpiryUsesPostLockClock`, `TestEmailCandidateTerminalEvidenceSurvivesPostLockExpiry`.
- Prepared `TestEmailCandidateSQLPostLockDeadline`: owning PostgreSQL lock wait across real expiry, compiled normally but guarded by explicit email-candidate/source/loopback enrollment; fixture registration/authorization/execution are pending. No DDL or runner added.
- Actual correction checks: gofmt, whitespace and strict OpenSpec PASS. Corrected Go/unit/race/vet, actual SQL and independent re-review remain pending; no local build or fixture ran.
