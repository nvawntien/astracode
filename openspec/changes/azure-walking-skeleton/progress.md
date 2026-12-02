# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Branch `feature/m013-s2-acceptance`, draft PR #80; PR #73 merged. S3 Tasks 2.3/2.4 retain their explicitly bounded acceptance and historical evidence.
- S3 A/B, six smoke paths and **110.8-second rollback** remain accepted. Recreation remains **FAILED: 27.812 hours**; forced mid-DDL interruption, destructive App replacement and seven bounded Task 2.4 follow-ups remain **DEFERRED, NOT PASSED**.
- Canonical source `a72fb5b`, bundle `7c6b2602…`, executor `203df472…` are unchanged and owner-approved. No successor publication or release rebuild occurred.
- S2 native run `46462026603` completed actual migrations: **Auth=1, Problem=1, Submission=1**. Backing services and the corrected on-VM Judge guard hash passed. Complete native readiness and six-path smoke **have not passed**.
- December 2 independent `.acc1` readbacks: both S2 VMs **deallocated**. Azure records November 30 deallocation successes at **17:09:35 UTC App / 17:09:49 UTC Judge**, with no later startup in the bounded activity query. Do not attribute these to the native cutoff or a verified clean drain.
- Both flags are now **false**; pending native run `46468191914` is cancelled. Normal Azure schedules are **11:00 UTC**, notifications configured at 30 minutes. State has **42 managed instances**, original lineage/all prior resource IDs, and a no-change normal-input plan.

## Last session

- Owner manifest `3c81422e…` authorized November 30 only, including the off-time exception and native `nvawntien` self-review. This is not independent promotion approval or normal off-time acceptance.
- The unchanged guard required schedule-before-delivery ordering. Exact approved changes applied as two schedule updates then one App-only delivery assignment; no extra IAM, network scope or destroys.
- Hosted CI `46451530945`, rehearsal `46451530906` and OpenSpec `46451532108` passed at `03befbd`; logs confirm 17 release-policy, 3 delivery, 50 lifecycle and 10 host fixtures executed.
- Fixed actual private bootstrap inputs: server-CA trust, private GHCR runtime pull configuration, Kafka Secret/topic initialization and advertised-host resolution. PostgreSQL identity and verified pre-migration dumps were retained.
- The initial Judge transfer's empty response was incorrectly treated as installation evidence. The smaller transfer subsequently verified the actual executable and exact approved hash; no publisher credential went to a VM.
- Native `46460662296` sealed version-0 recovery; `46466102327` reconciled version 1 but failed fixture binding. The helper correctly rejected an older in-flight operation before its new run owned the journal. The helper now offers an explicit bounded read-only wait for that exact run before unchanged authorization checks; 54 lifecycle tests pass. Live validation remains pending.
- December 2 found delivery still enabled after the paused approval. The run was cancelled and the flag corrected; **timely November 30 flag cleanup was missed**. Expired authority was not reused.
- State access recovered by replacing only the changed operator IPv4 entry under existing owner authorization. Backup/default-deny/authentication preserved; current authorized S4 inputs plan zero changes. A stale preview proposing reader deletion was not applied.
- Guarded normal-schedule restoration `88d26e55…` applied 0 additions/2 updates/0 destroys. Both deallocated, original retained inventory and no-drift follow-up verified. [Commands, outcomes and failed runs](../../../docs/evidence/m0-13-phase-a.md#november-30-s2-delivery-and-december-2-safe-checkpoint)

- Boot logs identified the multi-user/cloud-final dependency cycle that skipped K3s. Removed only cyclic edges; resumed the retained cluster. Actual unit verification, four backing stores and version-1 histories pass. Native run `46866288223` failed fixture binding: the new run was approved but did not yet own in-flight recovery. The wait now requires exact running ownership; actual retry remains pending.

## Broken or unverified

- No successful S2 six-path smoke, independent promotion eligibility, canonical rollback or complete S2 operational/cost/alert acceptance. Task 3.1 remains open; no additional task is claimed complete.
- Guest daily-window inputs still require normal-policy restoration before the next owner window opens. Same-scope Kubernetes client certificates need renewal; no VM was started merely to edit them.
- Last guest tester admission was closed; the retained failed operation still requires reconciliation. No clean-drain result, public HTTPS/TLS activation or normal off-time acceptance is claimed.

## Next action

- Owner subsequently authorized December 2 **10:30–13:00 UTC**, cleanup by **12:30**, USD **0.60** compute cap, App-only operator `/32` HTTPS with mTLS, exact canonical recovery and native self-review. The owner-approved split applied exactly three updates. Both nodes are now Ready under the explicitly approved single restart exception after premature CLI-timeout cleanup; no normal off-time acceptance is claimed.
- Execute only within the newly authorized window; verify activity/off-time, renew existing scoped certificates, align guest policy, preserve version-1 histories and use `--wait-for-run` for the explicit protected fixture helper.
- Preserve both flags false, draft PR #80, S3 outcomes, immutable artifacts and production boundaries. No new resources, broader IAM or successor publication. Only approved operator HTTPS and staging ACME TXT verification are authorized.
