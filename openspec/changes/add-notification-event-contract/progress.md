# progress.md — add-notification-event-contract

## Verified state
- Branch / worktree: feature/m1-06-add-notification-event-contract; astracode-m1-06.
- Last verify: GOTOOLCHAIN=go1.25.8 make test → PASS; npm locked ci + contract tests → 133 PASS; strict change/all OpenSpec → PASS.
- Tasks done: none; 0/14. Original 8 plus 6 review-derived acceptance tasks remain unchecked.

## Last session
- Goal: remediate six independent Gate 1 findings; planning/contracts only.
- Changed: 14-type inventory, attempt applicability, reminder identity/window, Pending timing, KPI audit, raw bytes/routing/int64 checker and synthetic scenarios.
- Evidence: review-remediation.md; semantic handoff and analytics audit in contract directory.

## Broken or unverified
- Gate 1 OPEN. Reminder validity mechanism and late-registration/catch-up policy need Orchestrator review.
- Auth publication owner assignment, KPI source/classification/cohort decisions and moderation read API review remain pending.
- Synthetic fixtures are not durable runtime evidence; no implementation completed.

## Next action
- Independent re-review of existing draft PR #88; no runtime Apply authorized.
- Do not touch accepted specs/ADRs, runtime, other branches/worktrees, deployments or CI.

## Notes for the reviewer
- make test-quick passed baseline; make test passed after remediation (existing website lint warnings).
- Strict validation: 12 items passed; Markdown targets/whitespace/scope checked.
- Reviewed remote baseline a395294; local accepted-ADR snapshot predates acceptance and was not modified.
