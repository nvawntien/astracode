# progress.md — add-notification-event-contract

## Verified state
- Branch/worktree: feature/m1-06-add-notification-event-contract / astracode-m1-06.
- Gate 1: explicit Orchestrator approval after independent finalized-head PASS at 81ad219f71c0172b84f4e35ca94c4b14ccb2ce2d.
- Tasks: 14/14 complete with task-by-task actual evidence in apply-evidence.md; contract-only Apply executed.
- Verify: Go 1.25.8 quick/full PASS; locked isolated suite 206 PASS; isolated before/after archive PASS; strict change/all OpenSpec PASS (12 items).

## Last session
- Reverified schemas, routing/raw bytes/int64/revision compatibility, privacy, replay/version identity, all 14 types/six cohorts and D01–D06 handoffs.
- Updated permanent approval/catalog/index and planning status; archive-independent suite preserved unchanged.
- Checked each task after actual mapped evidence; task 3.2 checked only after full repository verification passed.

## Broken or unverified
- No failed local verification; existing CLI config-rule warnings, long-requirement notices and website lint warnings remain.
- ADR-0014 remains Proposed for focused review; protocol acceptance/downstream runtime are separate and do not block M1-06 contract completion.
- Managed email remains disabled; synthetic fixtures are not durable runtime acceptance.

## Next action
- Independent review of completion heads on the existing draft PRs; no merge/archive or production runtime Apply.
- Do not alter accepted ADRs, schemas/registry/business policy for focused ADR protocol findings, other owners' worktrees or production infrastructure.

## Notes for reviewer
- Accepted ADR-0009 and its historical M1-06 review pin remain untouched; final Apply checkpoint is recorded separately on PR #90 evidence.
- All downstream durable behavior stays with M1-13/M1-10/M2-01/M2-03/M1-07/Auth/M3-04.
- Exact-head hosted CI/evidence and final review requests are posted after push. Both PRs remain draft.
