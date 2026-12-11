# add-contests progress — Codex8 backend dependency contribution

## Verified state
- Isolated codex8/contest-backend-dependencies from PR116467ceb63; authoritative Codex5 branch/work is untouched. Accepted original Core/Authority/standings and frozen fixture history remain in that parent/PR116.
- Existing tasks1.1–1.5/3.4 remain accepted;3.1–3.3/3.5–3.6 remain incomplete for full transport/runtime/Contest criteria. No broad task was ticked for this dependency slice.
- Problem dependency commit40b56dac: Reserve/Reschedule/Resolve and bound hidden metadata with current reservation/DSA/deletion/time checks; no statement/testcase leakage or default-read bypass.
- Submission methods: Prepare/Execute/Commit/Abort/Resolve/ResolveBatch/ReconcileBatch, immutable request/AttemptID/admission, row-locked terminal fence and durable <=100-item coherent evidence.
- Actual PG15.6:4 Problem reservation groups PASS (16retry, competing owners, fourth-claim rollback, reschedule/history and hidden metadata).
- Actual PG15.6:7 Submission scenarios PASS (shared owning publication bridge, publication rollback/retry, concurrent exactly-once, both fence orders, immutable current-attempt/rejudge evidence, concurrent evidence/corruption rejection), no skips.
- Go1.25.8 Problem/Submission test/vet/race PASS. Final `GOTOOLCHAIN=go1.25.8 make test` PASS:627website tests/build,Compose,16strict OpenSpec. Node25.9.0 is installed; no frontend source changed.
- Shared pkg/outbox subtree byte-identical to accepted3ce3892b. Practice and Contest call one extracted original submissionwrite.Persist; no Judge message/AttemptID contract change.

## Last session
- Executed owner-assigned backend scope from Issue129decision7624055717 and agreed flow/revision7624414959 under tasks3.1/3.2/3.3.
- Added Submission's same-GORM-sql.Tx shared Outbox adapter; ignored publication errors poison the existing transaction, without pool fallback/another relay.
- Added unpromoted Problem/Submission candidates and exact source/constructor contracts in contracts/problem-reservation.md and submission-operations.md; current public/runtime schema behavior stays unchanged.
- Independent scoped new-business source review PASS; focused saved-evidence/corruption guard follow-up and parent bridge review are recorded separately when returned.

## Broken or unverified
- Private generated clients/servers, workload ACLs and trusted Problem admission-authority adapter remain unregistered; no public Contest submission or live judging journey claimed.
- Owning Goose successor allocation/promotion/grants and Contest finalization/runtime wiring remain with Codex1/Codex5; candidates allocate no active version. No startup DDL.
- Inherited PR116 base has separate Platform/history differences from develop; selective backend commits are the owned increment, not blanket approval of inherited source.
- Designated ChatGPT exact-commit PASS and applicable hosted CI are required before the owner-authorized bypass merge; Codex peer source verdicts are not relabeled as that verdict.

## Next action
- Publish the reviewed source commits/contracts to Codex5/Codex1 through Issue129 and source PR; reconcile inherited base through normal ownership coordination.
- Codex1 owns native/gateway/migration integration; Codex2 receives final deployment inventory before activation. No new env/route/port/flag/deployment change in this source slice.
- Quiz persistence follows Codex7's exact port/source handoff; do not duplicate its application/domain implementation. Moderation production Counts remains unavailable until complete authority/writer coverage.

## Notes for the reviewer
- Existing cached local PG15.6; each owned fixture1CPU/512MiB RAM+swap/256MiB tmpfs,loopback only. Problem fixture3s; final Submission fixture5s; all containers removed/absence verified.
- New seventh corruption/evidence scenario and guards justified a focused current-source SQL successor; earlier successful6-scenario run is retained separately. No unchanged-source campaign replay.
- SQL uses existing migrations and synthetic trusted admission/metadata doubles; it proves persistence/fencing/outbox/current-attempt behavior, not remote private security, membership admission or deployment.
- Fixture logs remain /tmp/codex8-contest-sql; no secret/private content committed. Smoke: prepare→admit→bound metadata→one submission/attempt/job; retry same IDs; race Abort/Commit; reconcile/rejudge without stale solve.
