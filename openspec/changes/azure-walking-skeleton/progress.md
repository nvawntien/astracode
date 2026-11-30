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

- Independent ChatGPT **APPROVE — Technical Review** at `3898bec` resolved P1-01/P1-02. This was risk-focused static review and targeted re-review, not an exhaustive audit. PR #73 is ready for human review; the owner-authorized MinIO correction requires targeted review of its new SHA before merge.
- Published only the original linux/amd64 MinIO manifest `sha256:a1a8bd4ac40ad7881a245bab97323e18f971e4d4cba2c2007ec1bedd21cbaba2` to the approved GHCR dependency package. All 11 manifest/config/layer blobs verified, registry readback and separate read-only runtime pull passed; exact MinIO/mc source archives retained. No rebuild or canonical preload exception.
- Changed only the MinIO workload image and matching admission template; A/B artifacts, historical evidence and production Compose remain unchanged. The corrected first implementation merge stays included in `M013_FIRST_MERGE`; no source evidence is rewritten.
- Full `make test`, strict OpenSpec, 17 release-policy tests and both pinned Kustomize renders passed. Both environments' complete MinIO workload/admission Pod specs match. New-head hosted results are recorded in PR #73.
- Main transition PR #78 at `abcf546` has owner-provided ChatGPT technical approval; human review requested. Hosted CI passed; main's OpenSpec job correctly skips absent specs. It includes the protected read-only develop probe and promotion registration; develop caller synchronization still needs the protected process.
- Confirmed S2 inputs staged privately; isolated fixture credentials and smoke TLS verified, live source/release/database bindings unset. S2 preparation plan: 31 additions, 0 changes/destroys, compute/tester ingress/delivery closed; **not applied**. No IAM, DNS, VM power or pipeline activation changes. Progress remains 11/15.

## Failed and deferred acceptance

- Recreation **FAILED: 27.812 hours** against two hours. Forced mid-DDL interruption and destructive App replacement remain **DEFERRED, NOT PASSED**; Task 2.3 is not reopened.
- Seven Task 2.4 items are **DEFERRED, NOT PASSED**: guest metrics; actual native cutoff; native notification receipt; active-work clean drain at cutoff; controlled partial cleanup; additional retained-data startup; actual budget notification delivery. [Risks and required future checks](design.md#deferred-acceptance-follow-ups)
- These seven no longer block bounded S3 closure. Corresponding S2 and final M0-13 acceptance remain required. Provisional S2 sizes/concurrency 1 are not production-capacity or benchmark acceptance; standing resources still estimate USD 29.30/month while off.

## Gate 2 and next action

- Owner's one-time independent ChatGPT substitution is recorded transparently. P1 findings are accepted at `3898bec`; obtain targeted review of the approved MinIO-only correction, plus required GitHub human review/protected checks before merging PR #73. PR #78 separately awaits required human review. No Claude review is claimed.
- Continue Task 3.1 only within authorization: register both protected workflow definitions before the authorized non-publishing develop probe, preserve different reviewers for promotion-eligible runs, and present the concrete S2 plans for approval. No infrastructure/IAM apply, DNS mutation, startup or pipeline activation is authorized. Tasks 3.1–3.4 remain unchecked.
