# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Scope — Task 2.3 only, draft PR #73. Overall 9/15; no Task 2.4, S2, production or M0-14.
- S3 retains 42 managed instances, App data, NICs and IPs. Existing runtime IAM, secrets and exact A/B artifacts are reused.
- November 30 startup independently verified both VMs deallocated for 13.3 hours, unchanged identities and no intervening power changes. Both native 18:30 UTC schedules and notifications passed.
- The owner then authorized immediate early startup and fresh short grants as needed. Both VMs are running. The temporary host workload window is 06:00–17:30 UTC; normal 07:00–18:30 policy is backed up for restoration. Native shutdown is unchanged. This exception is not normal daily lifecycle acceptance.
- Checked `2eef6d6` host package installed; both k3s nodes Ready, retained PostgreSQL identity and current-boot MinIO proof passed. The existing Judge observer was enabled and its fresh actual report verified.
- Exact new-boot recovery sealed zero histories. A migration completed with exit 0; actual Goose versions are now Auth 1, Problem 1 and Submission 1. [Evidence](../../../docs/evidence/m0-13-phase-a.md#live-consolidated-s3-recovery-ed-01-ed-02-ed-04-ed-05-ed-06-ed-08)

## Last session

- The CRI timestamp correction passed all hosted checks at `98f111f`; its checked package is installed. Exact operator A run `46368064640` passed all six functional smoke paths at UTC 06:42:27.853267.
- Native A `46368643456` passed real Environment approval, UAMI federation, deployment, smoke, artifact and tester handoff. All artifact image/configuration/version bindings and rendered A HTML passed. Real executor OCI/cgroup isolation and ordinary Judge Pod IMDS-connect denial passed.
- Native B stopped during Worker drain: Kafka removed the old member six seconds after the recorded failure. Keep the existing 45-second bound while waiting for actual Kafka emptiness. All 46 lifecycle regressions pass; hosted verification of this focused correction is pending.

## Broken or unverified

- B readiness/HTML, compatible rollback and remaining submitted-code, activation and retained-data recovery acceptance are pending. Task 2.3 remains unchecked.
- Preserve failed B run `46369303228` and actual histories 1/1/1 for exact recovery. No schema downgrade, journal clearing or release rebuild.
- Recreation timing includes the missed two-hour target; no timing success is claimed.
- Both pipeline flags remain disabled. Native S3 activation is authorized only after operator A readiness/smoke, with actual protected approvals and restoration to false before finishing.

## Next action

- Install the checked Worker-drain correction, recover exact B and continue protected B/rollback and remaining Task 2.3 acceptance. Restore normal policy and safe flags, independently deallocate at finish, and stop after Task 2.3.
