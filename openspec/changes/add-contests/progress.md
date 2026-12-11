# add-contests progress

## Verified state
- Authoritative PR116 retains accepted a474532d Core/Authority, a6f7bc36 PostgreSQL PASS48590628041 (5 suites/12 subtests), and Task2.1 source65d0f578. Historical evidence and consumed campaigns remain unchanged.
- Tasks1.1–1.5 remain complete. Task2.1 remains pending actual owning scheduler SQL; no new campaign executed. Exact source/recipe requirements remain in candidate/scheduler-campaign.md and postgres-followon-evidence.md.
- Preflight fix c69c624a pushed to PR116: all44 unique frozen cf0e3b3a input hashes match; corrected inactive controller7ddc0843. Full/quick repository verification PASS with Go1.25.8 (16 strict OpenSpec items); Contest test/vet PASS. Hosted follow-up is tracked independently.
- Task3.4 implemented: deterministic standings over numeric Problem/Submission IDs, trusted admission time, owner-confirmed penalty categories, shared competition ranks, duplicate recovery and conflicting-snapshot rejection. TestStandingsPenaltyVerdictsAndUnsolvedProblems, TestStandingsTieRanksReplayAndArrivalOrder, TestStandingsSolvedCountBeforePenaltyAndTrustedTime, TestStandingsRejectsInvalidOrConflictingEvidence PASS; Contest unit/race/vet PASS.

## Last session
- Added the Contest-owned admission use case and owning SQL source/candidate: same-binding recovery after closure, trusted post-lock [start,end) checks, selected numeric Problem and registration checks, 2-second/caller deadline, immutable evidence and per-submission uniqueness. Four admission test groups (membership/window; lost reply/binding; rollback/32 concurrent retries; caller/cancellation/validation) PASS with module unit/race/vet. Tagged SQL source compiles; new SQL bodies remain unexecuted.
- Corrected unpromoted schedule/reservation references to int64 under Codex1 concurrence. Existing frozen commit/controller pins/evidence are retained, not transferred; current SQL fixture helper uses numeric IDs and requires new execution evidence. Full-runtime fields/dependency/database coordination is in contracts/contest-lifecycle.md.
- Owner assigns full Competition stream M2-01/M2-02/M2-03; existing change artifacts updated within that assignment. User confirmed tied ranks and five penalized verdict categories; compilation/system errors excluded.
- Baseline GOTOOLCHAIN=go1.25.8 make test-quick PASS; GOTOOLCHAIN=go1.25.8 make test PASS. Subsequent new standings source checked separately by module unit/race/vet because Contest is not in root go.work.
- Codex1 confirms numeric-ID correction for the unpromoted runtime candidate in Issue94 comment7623700329; UUID operation/user/contest identities stay separate. Sole shared native generation remains Codex1-owned.
- Ownership/deployment/dependency handoffs posted to Issue94 comments7623570678,7623618100,7623636931. No Notification/shared CI/CD/deployment files edited.

## Broken or unverified
- No Contest listener, active Goose migration, gateway exposure, private admission/reservation/reconciliation integration, live judged consumer, finalization or UI is claimed. Standings calculation is business logic, not deployed/live functionality.
- Task2.1 actual SQL remains unexecuted for the changed scheduler graph. Both older one-shot grants remain consumed; reviewed exact-source campaign resolution belongs with Codex1/Orchestrator.
- Submission owner contract is needed for durable admission binding, current attempt revisions and fenced terminal commit/absence reconciliation before cross-service wiring/finalization.
- M2-02/M2-03 remain pending stable Contest contracts and exact rating algorithm/eligibility decisions. Existing initial1500/at-most-once requirements remain.
- PR110 Reminder native/security/persistence integration remains with Codex1/Codex9; physical execution stays disabled. No staging, deployment, merge, tag, production or archive operation.

## Next action
- Obtain Submission-owner admission/reconciliation and Problem reservation interface agreement; allocate owning migration/runtime work with Codex1, then continue management/participation/transport integration. Admission use case and SQL adapter are source only until actual fixture and private security integration.
- Preserve original fixture commits/hashes/evidence; do not transfer SQL acceptance to changed source. Keep unfinished reminders disabled and shared files with their owners.


## Codex8 owning Problem dependency increment
- Isolated codex8/contest-backend-dependencies from467ceb63, authorized Issue129decision7624055717; Codex5 authoritative branch/work remains untouched.
- Implemented Reserve/Reschedule/Resolve plus admission-bound hidden metadata. Contract/constructors/source inventory: contracts/problem-reservation.md; candidate/problem-reservations.sql is unpromoted.
- Go1.25.8 owning Problem test/vet/race PASS; all4 TestContestReservationSQL groups PASS on actual PG15.6 (16retries, competing owners, fourth-claim rollback, reschedule/history and hidden metadata). Successful fixture3s; container removed/absence verified.
- Independent scoped source review PASS; source-only private methods require trusted workload/admission authority integration, coordinated native generation and owning Goose promotion before runtime exposure.
- Tasks3.1/3.2 remain incomplete for the full Contest journey; this completes only the owning dependency methods. No new env/route/public behavior or activation.
