# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Task 2.4 closes only under the explicit November 30 bounded S3 acceptance; Task 2.3 is unchanged. Branch `feature/azure-walking-skeleton`, PR #73. [Acceptance matrix](../../../docs/evidence/m0-13-phase-a.md#november-30-task-24-read-only-acceptance)
- Exact A `55b6170`, B `d3bf44a`, six functional smoke paths, native runs `46368643456` / `46372139907` / `46372924994`, **110.8-second rollback**, sandbox/IMDS/admission/RBAC and stale-authorization results remain accepted. No artifact rebuilt.
- Independent `.acc1` readback **2026-11-30 10:35 UTC**: both VMs deallocated, native 18:30 schedules enabled, original VM/NIC/App disk retained. Remote state **42 instances**, original lineage/IDs/serial; Blob lease available; existing no-drift evidence reused.
- Both flags false, deliveries terminal, prior grants expired, no new grants or Task 2.4 guest execution. Retained 08:02:42 guest proof confirms tester closed, normal 07:00–18:30 policy and no active migration/in-flight mutation. Journal remains `draining`, not clean-drain proof.
- Both December 1 17:00–18:45 UTC and December 2 07:00–07:45 UTC sessions **CANCELLED**, unused authority **REVOKED**, USD 1 allowance **WITHDRAWN**. Existing private approval record against digest `261c1451e86c7f9d8b64f2d2391fb453707d384d3073ea46140e8c26d4aec22f` records cancellation. No extra compute, Terraform apply, IAM change, deletion or S2/production mutation.
- Reused actual 13 h 18 min off-time; Azure platform sizing, cost USD 1.649103, ledger USD 100 / estimated after pending USD 98.35, credit expiry 2027-11-26T11:33:57Z and correct USD 20 budget at 50/80/100%. Observations and billing delays are retained in evidence.

## Last session

- Independent ChatGPT Gate 2 review of `acb7d43` returned **REQUEST CHANGES** under the owner's one-time substitution; bounded S3 acceptance remains accepted. Corrected checkpoint requires independent re-review and normal human merge approval.
- P1-01: extended exact executor reuse to canonical receipts with protected reviewed source/digest, identical inputs and registry verification; single-pin host checks unchanged. Offline A→B→A and negative regressions pass.
- P1-02: existing operator-only fixture helper and rollout checkpoint now support the installed S2 slot and private origin. Exact operation, provenance, schema/API identity, TLS and closed admission remain required. Original-checkpoint S2 regressions fail; corrected tests pass.
- P2-01/P2-02 tracked in Task 3.1: verify canonical MinIO before compute; use different designated approvers for promotion-eligible S2 and eligibility runs while retaining allowed self-approved staging.
- Baseline `make test-quick`, full `make test` (620 website tests/build, 11 OpenSpec items), strict change validation, pinned actionlint, 17 publication, 3 delivery and 50 lifecycle tests passed. Existing hosted deployment-script jobs run the focused suites; exact-head hosted results are recorded in the PR, not inferred as live acceptance.
- No Azure operations, S3 restart, deferred drill, release rebuild, settings mutation or S2 provisioning. Both flags remain unchanged; PR #73 stays draft.

## Failed and deferred acceptance

- Recreation **FAILED: 27.812 hours** against two hours. Forced mid-DDL interruption and destructive App replacement remain **DEFERRED, NOT PASSED**; Task 2.3 is not reopened.
- Seven Task 2.4 items are **DEFERRED, NOT PASSED**: guest metrics; actual native cutoff; native notification receipt; active-work clean drain at cutoff; controlled partial cleanup; additional retained-data startup; actual budget notification delivery. [Risks and required future checks](design.md#deferred-acceptance-follow-ups)
- These seven no longer block bounded S3 closure. Corresponding S2 and final M0-13 acceptance remain required. Provisional S2 sizes/concurrency 1 are not production-capacity or benchmark acceptance; standing resources still estimate USD 29.30/month while off.

## Gate 2 and next action

- Owner approved a **one-time independent ChatGPT technical review instead of Claude Code** for M0-13 Gate 2. The received independent ChatGPT review requests changes; P1 corrections are ready for re-review after validation. No Claude review or approval is claimed. Required human review, last-push approval, required CI and merge authorization are unchanged.
- Gate 2 preparation continues under the approved two-stage sequence; Tasks 3.1–3.4 remain unchecked. Obtain the independent technical result, then normal human Gate 2/merge approval. No merge, default-branch maintenance, S2 provisioning/startup, canonical activation, production deployment or archive is authorized yet.
