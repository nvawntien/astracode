# progress.md — add-contest-reminder-client

## Verified state
- Branch feature/add-contest-reminder-client; 0/6 tasks, all six checkboxes unchanged. Independent proposal Gate1 PASS at30a47883 and bounded early E02/E03/E04/E05 authority preserved; full Apply remains gated.
- Independent REM-R01 PASS and hosted unit/race/vet apply to the reviewed E02/E05 source at d07bf16d. The focused E02 follow-up below has separate local evidence.
- Bounded E03/E04/E05 source at f2437072 passed independent review in PR110 comment7548834793 and the hosted checks recorded below. That review remains scoped to its original source.
- E02 bounded follow-up: a lost explicit seal reply gets one same-binding OBSERVE within the existing 2s/call and 5s/operation budgets. It returns the unchanged winning grant/seal or leaves UNKNOWN/DEFERRED unresolved. Conflict, denied permission and stale fence stop recovery.
- E02 Go1.25.8 evidence: focused `go test -count=1 -run '^TestAttempt' ./internal/application/usecase/reminder` (20 tests, 146 test/subtest passes, zero skips), package race/vet, permanent contract/lifecycle (59 lifecycle tests), OpenSpec strict (23/23) and `git diff --check` PASS. Lost-seal regression failed on the unchanged source and passes after the fix.
- E02 remains pending: native mapping after E01, durable pre-RPC binding and primary fenced CAS, and actual Contest serialization evidence are still required. No shared port, lifecycle receipt or checkbox changed.

## E03/E04/E05 follow-ups and earlier evidence
- E03 projects the Foundation-decoded fact and producer reminder ID into the existing logical plan. Normal/catch-up share per-channel targets, distinct revisions keep independent identity, and expired replay commits receipt/disposition with zero obligations.
- E03 Go1.25.8: 11 focused tests (22 test/subtest passes, zero skips), Kafka/base/reminder unit/race/vet, permanent contracts and 59 lifecycle tests, event/archival checks (206/1), OpenSpec strict (23/23), gofmt and whitespace PASS. Offset overflow regression reproduced before the fix. Frontier tests cover cancelled/revoked claims and replay.
- E04 caps local admission by the earlier caller deadline or immutable grant cutoff, and keeps the 2s call bound. Equality is excluded. Read-only primary recovery can return the original evidence after expiry. Absence and lock-wait timeout stay RECOVERING.
- E04 Go1.25.8: 11 focused tests (26 test/subtest passes, zero skip), Notification unit/race/vet PASS (four Foundation SQL fixture tests skipped locally), permanent contract/lifecycle (59), event/archive (206/1), OpenSpec strict (23/23), gofmt and whitespace PASS. Both cutoff regressions reproduced before the fix. ExecuteInApp remains disabled.
- E05 rejects nonterminal success from SEAL_NO_GRANT. After a lost seal reply, OBSERVE can still return unresolved evidence. New deterministic tests cover exclusive retry hints, lost report binding conflicts, late replies after cancellation and idempotent reports for expired RELAY_ACCEPTED/INDETERMINATE attempts.
- E05 Go1.25.8: 36 focused Attempt/InApp tests (196 test/subtest passes, zero skips), Notification unit/race/vet (four SQL fixture tests skipped), permanent contract/lifecycle (59), OpenSpec strict (23/23), gofmt and whitespace PASS. The seal regression failed before the fix. r2 hashes, descriptor syntax and 64 static vectors checked without generation.
- Hosted source checkpoint 474e4aff07fe83363172978ee971bcc1d8cfa080: Notification Go1.25.8 `go test ./...`, `go test -race ./...`, `go vet ./...` PASS (CI48283980468); strict OpenSpec PASS (run48283980464). Overall exact-head results are retained in the PR; no SQL/physical/runtime acceptance is inferred.

## Broken or unverified
- E03 pending: Central must review an owning transaction path that passes ReminderID, source/event ID and exact schedule binding to the alias writer, rejects incompatible bindings, and commits fact, both channel obligations/aliases and disposition atomically. Verify precision: pgx timestamptz truncates to microseconds.
- E03 pending: Central must decide how the owning transaction validates the Kafka topic/partition/generation before commit. Frontier only fences offset acknowledgement; production claim cancellation/join and registered, authorized SQL/Kafka evidence remain required.
- Current Contest revision cannot be derived from event ordering; existing ReminderAuthority assessment owns obsolete-revision rejection. No event alone authorizes either channel.
- E04 pending: Central must review the owning transaction that locks delivery/attempt, verifies immutable binding and owner/generation CAS, and writes the unique inbox row and winning EFFECT_COMMITTED evidence atomically. DeadlineBarrier.Admit returns only a duration. Prove the commit-phase bound under DB clock/skew, lock wait and cancellation before enabling execution.
- E04 pending: RecoverPrimary must resolve the old writer on the owning primary under the same fence. Record EFFECT_NOT_COMMITTED only after proven rollback and fenced absence with the old execution unable to write. Register and authorize E04 PostgreSQL fixtures for lost COMMIT, stale fence, lock/commit cutoff and rollback before acceptance.
- E01 revised r2 candidate now represents distinct eligibility uncertainty/trigger-pending/retry-blocked assessments and immutable binding start. Historical native5c1cf02c and frozen runtime remain unchanged; exact-artifact owner/security review, typed adoption, promotion/generation remain pending.
- Foundation F-READY, full Apply, real SQL/clock/fencing, Contest/security and joint acceptance remain mandatory; email independently requires SMTP Archived. No task/lifecycle receipt marked complete.

## Next action
- Preserve accepted runtime f2437072 and actual independent PASS recorded in PR110 comment7548834793. Complete exact-artifact r2 owner/security review before typed adoption, promotion or generation; all six tasks remain unchecked.
- E05 pending: E01 native approval/pinned generation and adapter conformance, E02–E04 owning persistence and fence/cutoff acceptance, and registered/authorized PostgreSQL plus joint Contest serialization of same-attempt recovery. Deterministic tests cover the typed client and recovery boundary. Runtime delivery remains gated.
- E06 draft handoff: [handoff.md](handoff.md) records exact E01–E05 source/CI, the bounded Contest SQL evidence, the joint checklist and owner decisions. E06 and all prerequisites remain pending.

## Focused E01 candidate preparation
- Prepared one child-scoped r2 proto and64 explicit in-app/email conformance vectors; original enum/field numbers preserved, new category9/10/11 and binding starts_at field11 only.
- Strict-exclusive retry-hint disposition follows actual Orchestrator PR110 comment7550800517. Candidate semantics preserve immutable grant/terminal/outcome recovery and independent revisions; no generation/runtime/registry change.
- Historical candidate SHA2565c1cf02c806223102bd6d774dd823e2dfb3f2e5e50f8e6aa4523f3c40e1dc453 remains identical. Revised artifact SHA25608309cdfcc07e4959ccb30bda488a685155a23143a4a947029f096047c23a383 is bound in the conformance JSON and PR110 review request.
- Static append-only number/presence, exact timestamp/hint vectors, JSON syntax, strict OpenSpec and whitespace checks are recorded at this source; actual wire/client/server conformance is not claimed.
- Codex5 earlier semantic concurrence7548891763 is preserved; exact revised-artifact concurrence remains pending until an actual reply. Platform/security and promotion/generation decisions remain pending. All six task checkboxes remain unchanged.
