# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Task 2.3 complete under the explicit November 30 owner-approved acceptance reduction; overall **10/15**. PR #73 remains draft. Task 2.4, S2, production and M0-14 were not started.
- S3 remote state retains 42 managed instances, original lineage and initial resource IDs. App disk, PostgreSQL identity and persisted data survived the observed recovery/reboots. All owning Goose versions are 1.
- Exact unchanged A `55b6170` and B `d3bf44a` passed real protected native delivery and six-path functional smoke. Native runs: A `46368643456`, B recovery `46372139907`, rollback A `46372924994`. Their artifacts match every approved image/configuration/version; actual HTML changed to B and returned to A.
- Compatible rollback readiness/smoke took **110.8 seconds** from protected approval. Actual executor OCI/cgroup checks, both official and interactive sandbox limits, network/IMDS/credential denial, admission/RBAC/replay and missing/stale authorization checks passed.
- The exact approved HTTPS plan applied 0 additions, 1 App NSG update, 0 destroys. External operator /32 HTTPS, verified TLS/mTLS, sign-in/catalogue and public management-port denials passed; follow-up plan showed no drift.
- Normal UTC 07:00–18:30 host policy restored; native 18:30 schedules unchanged. Both pipeline flags explicitly false. Tester access closed, no in-flight mutation or active migration; journal retained in draining state.
- Independent `.acc1` cleanup exited 0: **both VMs PowerState/deallocated at 2026-11-30 08:11:38 UTC**. No retained resource deleted. [Actual acceptance evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-task-23-acceptance)

## Last session

- Installed verified `2eef6d6`, enabled the existing Judge observer, completed real migration and fixture provisioning, then passed actual A readiness/smoke.
- Fixed two observed compatibility blockers only: RFC3339 CRI exit timestamps (`98f111f`) and Kafka membership expiry after Worker exit (`fba4373`). Current checked host package SHA-256: 19bd7902a6956ecc015159b9bbfb113f552dcf59a0c23c555f38e8b6d6762cf7.
- `make test` passed, including 620 website tests and production build. All 46 lifecycle tests, strict OpenSpec and diff checks passed. CI, rehearsal and OpenSpec passed at `fba4373`; final documentation uses the existing PR checks.
- The authorized state-only operator IP correction restored S3 backend access; current S4 source/private inputs plan no changes, with backup ranges, default-deny, Entra/HTTPS and RBAC preserved.

## Failed or deferred acceptance

- **FAILED:** recreation took **27.812 hours**, including failures/pauses, against the two-hour target. It is not marked passed or silently waived.
- **DEFERRED, NOT PASSED:** forced mid-DDL interruption and destructive App VM replacement. Owner accepted actual post-migration recovery, recovered Judge identities and App reboot persistence for this checkpoint. [Tracked follow-ups](design.md#deferred-acceptance-follow-ups)
- No S2/canonical publication, full lifecycle/cost/budget acceptance or clean-drain completion is claimed by Task 2.3.

## Next action

- Stop after Task 2.3; final hosted check results remain visible on PR #73. Do not merge, archive, restart compute or begin Task 2.4/S2 without separate authorization.
