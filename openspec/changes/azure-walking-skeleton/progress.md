# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Task 2.3 remains complete under the explicit November 30 acceptance boundary; overall **10/15**. Task 2.4 read-only reconciliation is in progress, unchecked. Branch `feature/azure-walking-skeleton`, draft PR #73; reviewed baseline `7ea7749`.
- Exact A `55b6170`, B `d3bf44a`, six smoke paths, protected native runs `46368643456` / `46372139907` / `46372924994`, **110.8-second rollback**, sandbox/IMDS/admission/RBAC and stale-authorization results are unchanged. [Task 2.3 evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-task-23-acceptance)
- Independent `.acc1` pair-off proof **2026-11-30T08:11:38.169498Z**, reconfirmed at 08:28 and 08:51 UTC. State has **42 managed instances**, same lineage and every resource ID; retained App disk unchanged. Read-only reviewed-source plan returned **0 / no changes**.
- Native schedules remain enabled at **18:30 UTC** with approved 30-minute notifications. Normal policy 07:00–18:30; tester closed; both flags false; recent deliveries terminal and all retained grants expired. Last guest journal was `draining`, with no active migration/in-flight mutation; not a clean-drain pass.
- Historical Azure Monitor CPU/RAM/credits/disk observations and versioned workload bounds are recorded. Actual S3 cost **USD 1.649103**; queried ledger **USD 100**, estimated after pending **USD 98.35**, credit expiry **2027-11-26T11:33:57Z**. Budget USD 20, actual-spend 50/80/100%, approved recipient; **zero** alert records.
- `.acc1` actual prior deallocation and read-only effective-permission negatives verified; separate subscription Reader disclosed. No startup, apply, IAM, guest mutation, pipeline activation or S2/production action in Task 2.4.

## Last session

- Added the [Task 2.4 acceptance matrix and actual observations](../../../docs/evidence/m0-13-phase-a.md#november-30-task-24-read-only-acceptance), existing runbook reproduction commands and task blocker note. No architecture or business logic change.
- `make test-quick` and full `make test` passed, including 620 website tests/build and all 11 OpenSpec items. Terraform format/validation and 11 mocked tests, 28 guarded-apply and 46 lifecycle regressions passed. Strict change validation, relative-link checks and `git diff --check` passed.
- Hosted `fbbf403`: CI `46385638397` (18 passed, exact-release recording skipped), rehearsal `46385638497` (19 passed, image classifier skipped), OpenSpec `46385638480` passed. Skipped jobs are not live delivery evidence; final-head results belong to the session summary.

## Failed, deferred or blocked

- **FAILED:** recreation **27.812 hours** against two hours; phase-only clocks incomplete. **DEFERRED, NOT PASSED:** forced mid-DDL interruption and destructive App replacement, unchanged [follow-ups](design.md#deferred-acceptance-follow-ups).
- **NOT RUN:** actual native pair shutdown/active-work closure, notification receipt, controlled partial cleanup and guest measurements await the approved December 1–2 sessions. **BLOCKED:** owner confirms no actual budget delivery record; no threshold changes or artificial spending authorized.
- Reused actual prior off-time **13 h 18 min**, November 29 16:39 → November 30 05:57 UTC, with both states/identities and no intervening power change verified. Current interval reaches 12 h at November 30 20:11 UTC, after cutoff; next normal eligible start **December 1 07:00 UTC**, subject to current history. No exception/grant reused.
- Estimated standing resources **USD 29.30/month** continue while off; S2 at 2–4 pair-hours/day estimates USD 44.90–60.50/month, full window daily USD 119. These are estimates, not spending or S2 authorization.

## Next action

- Owner **approved both bounded sessions**, ref `M013-S3-T24-OWNER-20261130`, request SHA-256 `261c1451e86c7f9d8b64f2d2391fb453707d384d3073ea46140e8c26d4aec22f`: December 1 17:00–18:45 UTC native cutoff/measurements; December 2 07:00–07:45 partial early shutdown/recovery. Fresh 25-minute grants only at execution, independent `.acc1` cleanup, incremental allowance USD 1. No startup authority issued early.
- Budget delivery remains explicitly **BLOCKED** by owner instruction; approval of the VM drills does not close it. Keep Task 2.4 unchecked and Gate 2 blocked; stop at Task 2.4. Do not merge, archive, apply Terraform, mutate IAM, start S2/production or begin M0-14.
