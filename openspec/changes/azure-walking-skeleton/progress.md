# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Branch `feature/m013-s2-acceptance`, draft PR #80. S3 acceptance and its explicit failures/deferred items are unchanged.
- Canonical source `a72fb5b`, bundle `7c6b2602…`, executor `203df472…` are unchanged. No successor publication or image rebuild.
- S2 retained disk and **Auth=1, Problem=1, Submission=1** histories verified before and after the App recovery reboot. No migration replay.
- Actual boot logs exposed a multi-user/cloud-final dependency cycle. Removed only cyclic unit edges; actual unit verification passed. Both nodes and all four backing stores became Ready.
- Public-CA HTTPS for `staging.astracode.app` verified with operator mTLS: admission-closed HTTP 403, valid server trust; missing client certificate rejected. This is **not application readiness**.
- Both VMs independently observed **deallocated** after the expired session. Azure records both deallocation successes at **2026-12-02T13:00:34Z**. Both pipeline flags read back **false**.

## December 2 evening recovery

- WARP was the backend connectivity blocker. After owner disabled it, verified the changed public egress, replaced only the existing S4 state operator rule, preserved backup/default-deny/RBAC, and confirmed the S2 Blob exists.
- Completed outstanding guarded cleanup: App temporary HTTPS removed, both schedules restored to 11:00 UTC, independently verified both VMs off with unchanged identities, remote state still **42 managed instances**.
- Owner then authorized one bounded fixture-only session: 14:30–17:00 UTC policy, cleanup by 16:30, USD 0.60 additional compute, explicit off-time exception. Exact schedule-only and App operator `/32` plans applied; both VM agents became Ready. mTLS retained.
- Native `46908052058` failed at `activation.py:49`: retained Submission candidate prevented termination proof with no previously verified UID. Quiesced that candidate, verified no active migration, and used the existing new-App-boot recovery requirement. No histories replayed.
- Native `46910976580` and `46914241822` reached fixture login: transient HTTP 503 followed by **HTTP 401**. Safe guest diagnostics proved the fixture identifier matched a username containing `@`, while Auth selects email lookup for such identifiers. Actual stored password, role and active flags were correct.
- Corrected only protected tester/moderator login identifiers to their actual stored email fields in fixture and matching poller inputs; private local inputs reconciled. Actual follow-up lookup/password/role/account checks passed. Account IDs, passwords, SQL provenance, release and executor unchanged.
- Fresh native `46917430387` is queued at GitHub; no runner assigned or pending Environment approval yet. **Deployment and six smoke tests remain unverified.** Preserve that run rather than creating duplicates.

## Validation and safety

- **55 lifecycle tests and full `make test` passed.** Hosted CI, rehearsal and OpenSpec for `b092a00` passed. The final public-error classification assertion has local coverage; no authentication policy changed.
- The earlier **12:30 cleanup deadline was missed**; Azure recorded deallocation at 13:00:34. Do not claim the earlier incremental cap or normal off-time acceptance passed.
- Tonight both existing VMs are running under the owner exception, automatic shutdown 17:00. Guest admission is closed. Publication stays false; delivery is enabled only around the authorized native handoff and restored false afterward.
- Finish actual native smoke and authorized HTTPS verification, then close admission/operator HTTPS, restore both flags false, independently deallocate, restore normal 07:00–11:00 policy, preserve state/resources and enforce 12 hours off.
- Keep **11/15**, draft PR #80, S3 and production untouched. [Evidence](../../../docs/evidence/m0-13-phase-a.md#december-2-fixture-recovery-correction).
