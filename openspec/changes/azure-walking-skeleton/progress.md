# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Task 2.4 closes only under the explicit November 30 bounded S3 acceptance; Task 2.3 is unchanged. PR #73 merged into `develop`; continuation branch `feature/m013-s2-acceptance`. [Acceptance matrix](../../../docs/evidence/m0-13-phase-a.md#november-30-task-24-read-only-acceptance)
- Exact A `55b6170`, B `d3bf44a`, six functional smoke paths, native runs `46368643456` / `46372139907` / `46372924994`, **110.8-second rollback**, sandbox/IMDS/admission/RBAC and stale-authorization results remain accepted. No artifact rebuilt.
- Independent `.acc1` readback **2026-11-30 10:35 UTC**: both VMs deallocated, native 18:30 schedules enabled, original VM/NIC/App disk retained. Remote state **42 instances**, original lineage/IDs/serial; Blob lease available; existing no-drift evidence reused.
- Both flags false, deliveries terminal, prior grants expired, no new grants or Task 2.4 guest execution. Retained 08:02:42 guest proof confirms tester closed, normal 07:00–18:30 policy and no active migration/in-flight mutation. Journal remains `draining`, not clean-drain proof.
- Both December 1 17:00–18:45 UTC and December 2 07:00–07:45 UTC sessions **CANCELLED**, unused authority **REVOKED**, USD 1 allowance **WITHDRAWN**. Existing private approval record against digest `261c1451e86c7f9d8b64f2d2391fb453707d384d3073ea46140e8c26d4aec22f` records cancellation. No extra compute, Terraform apply, IAM change, deletion or S2/production mutation.
- Reused actual 13 h 18 min off-time; Azure platform sizing, cost USD 1.649103, ledger USD 100 / estimated after pending USD 98.35, credit expiry 2027-11-26T11:33:57Z and correct USD 20 budget at 50/80/100%. Observations and billing delays are retained in evidence.

## Last session

- Owner merged PRs #73/#78/#79 using explicit bounded exceptions after ChatGPT technical review. No independent GitHub human approval is claimed. Original first merge is `a72fb5b`; no source was skipped.
- First canonical push `46426095499` attempt 3 passed after attempt 2's upstream Go download failure. Exact receipt bundle `7c6b2602…`, executor `203df472…`, and protected source/digest variables received explicit owner platform approval. Both pipeline flags remain false; no successor or delivery activation authorized.
- Exact S4 reader + five S2 loader plans applied without changes/destroys; private runtime secrets provisioned. Initial S2 preparation and IAM state remained intact. [Canonical evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-controlled-first-canonical-publication)
- Owner separately authorized November 30 **15:00–18:30 UTC** compute. Fresh guarded plan `139c3d52…` applied **5 additions / 1 admission update / 0 destroys**, with independent `.acc1` emergency profile. Both 18:30 native schedules and notifications verified; state **41 instances**, original lineage/IDs, retained disk attached, follow-up no-change.
- App bootstrap hit HTTP Ubuntu mirrors blocked by existing HTTPS-only egress. Converting existing mirrors to HTTPS and rerunning the installer succeeded without network changes. Minimal source fix and regression reproduce that preinstalled curl/nftables must not skip conversion for PostgreSQL client installation; **10 host fixtures**, full `make test`, strict OpenSpec and diff checks pass.
- Verified the new App LUN blank before approved UUID initialization. Both k3s nodes observed **Ready**, Judge taint retained; mount correct, zero application Pods, activation/poller inactive. Actual loader reads of all five private secrets and exact canonical receipt readback passed. Host package prepared, not installed; application migration/readiness/smoke remain unverified.
- Both VMs independently observed **deallocated 15:17:09 UTC**; startup authority consumed/closed, flags false. Guarded restoration applied 0 additions/2 schedule updates/0 destroys. Final 15:19:43 UTC readback verifies both normal 11:00 schedules/notifications, both deallocated, 41 retained instances/lineage and no drift. [Temporary-window evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-temporary-s2-compute-window)

## Failed and deferred acceptance

- Recreation **FAILED: 27.812 hours** against two hours. Forced mid-DDL interruption and destructive App replacement remain **DEFERRED, NOT PASSED**; Task 2.3 is not reopened.
- Seven Task 2.4 items are **DEFERRED, NOT PASSED**: guest metrics; actual native cutoff; native notification receipt; active-work clean drain at cutoff; controlled partial cleanup; additional retained-data startup; actual budget notification delivery. [Risks and required future checks](design.md#deferred-acceptance-follow-ups)
- These seven no longer block bounded S3 closure. Corresponding S2 and final M0-13 acceptance remain required. Provisional S2 sizes/concurrency 1 are not production-capacity or benchmark acceptance; standing resources still estimate USD 29.30/month while off.

## Gate 2 and next action

- Progress remains **11/15**. Complete the scoped protected host/runtime bootstrap and obtain the existing S2 delivery/activation approval before application admission. No successor publication, public DNS or ingress change authorized.
- Preserve at least 12 actual hours off from independently observed deallocation. After normal schedule restoration, next eligible normal window is December 1 **07:00–11:00 UTC** with fresh bounded startup authority; do not reuse the temporary grant.
