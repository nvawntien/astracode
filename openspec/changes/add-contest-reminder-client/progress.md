# progress.md — add-contest-reminder-client

## Verified state
- Branch feature/add-contest-reminder-client; 0/6 tasks, all six checkboxes unchanged. Independent proposal Gate1 PASS at30a47883 and bounded early E02/E03/E04/E05 authority preserved; full Apply remains gated.
- Accepted E02/E05 sourced07bf16d and independent REM-R01 PASS preserved byte-for-byte. Earlier exact-head hosted unit/race/vet PASS remains historical evidence for that accepted source, not new files.
- New bounded E03/E04/E05 runtime/test source: f2437072. Strict OpenSpec and git diff --check PASS; four new Go files gofmt-clean. No local Go compilation/test/vet or resource execution; hosted Notification checks passed as recorded below.

## Last session
- Added typed logical normal/catch-up plans with the same contest/revision/recipient/kind/channel identities, independent durable obligation targets, exclusive expiry and complete known-field validation.
- Commit helper delegates fact/effects/disposition atomically to existing EffectUnitOfWork; errors/cancellation never advertise durable success. Tests compose the actual base Frontier only after UOW success and hold unresolved observed offsets/revoked generations.
- Added fenced owning-primary in-app recovery and same-attempt reporting. Missing outcomes remain RECOVERING; exact committed/known-rollback evidence can be recovered read-only after expiry. Full binding, immutable grant and outcome conflicts fail closed.
- ExecuteInApp deliberately returns unapproved even after a positive DeadlineBarrier duration. No physical executor invocation, launch intent, fresh attempt allocation, SQL, native adapter, scheduler or network activation.
- Prepared deterministic concurrent aliases, identical/conflicting replay, lost COMMIT response, frontier gaps, channel outcome validation, stale fences, exact timestamps, report recovery, deadline/cancellation and defensive-copy regressions. These deterministic regressions passed in hosted module tests.

- Hosted source checkpoint 474e4aff07fe83363172978ee971bcc1d8cfa080: Notification Go1.25.8 `go test ./...`, `go test -race ./...`, `go vet ./...` PASS (CI48283980468); strict OpenSpec PASS (run48283980464). Overall exact-head results are retained in the PR; no SQL/physical/runtime acceptance is inferred.

## Broken or unverified
- E03 SQL alias mapping remains unwired: Effect lacks ReminderID and source/event identity; current EffectWriter receives only Effect. A reviewed per-fact owning adapter must retain that binding without repurposing unrelated fields or changing frozen ports.
- EffectUnitOfWork does not expose claim-generation fencing; inbound claim cancellation/join and existing frontier remain required. No real broker or SQL serialization proof is claimed.
- Current Contest revision cannot be derived from event ordering; existing ReminderAuthority assessment owns obsolete-revision rejection. No event alone authorizes either channel.
- DeadlineBarrier.Admit returns duration only: it cannot certify physical commit-before-cutoff or bounded transaction/fence recovery. Real execution stays disabled until a reviewed enforceable adapter/proof exists.
- RecoverPrimary must enforce current owner/fence and return atomic primary outcome evidence; absence is never rollback proof. Deterministic doubles do not establish actual SQL/physical guarantees.
- E01 frozen decision categories still lack the previously reported temporary-eligibility-unknown mapping. Native5c1cf02c remains unapproved/ungenerated; no shared interface was changed.
- Foundation F-READY, full Apply, real SQL/clock/fencing, Contest/security and joint acceptance remain mandatory; email independently requires SMTP Archived. No task/lifecycle receipt marked complete.

## Next action
- Complete remaining exact-head repository CI, then request one coherent independent implementation review. Preserve all accepted source and all six unchecked tasks.
- Resolve only the precise owning alias/deadline/native boundaries before runtime wiring; do not infer execution readiness from deterministic test results.
- No member branches/source, frozen migrations, registries, shared ports or conditional SQL candidates changed. Codex1 priority and shared-host hold preserved.
