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

- A rollout failed after migration because `crictl inspect` formats exit timestamps as RFC3339, while the observer expected integers. The captured completed migrator has exit 0 and a formatted timestamp; no application readiness is claimed.
- A focused regression reproduces that actual observer failure. Normalize exit timestamps at the CRI read boundary for existing observation and termination consumers, preserving identity and positive-exit checks.
- All 43 lifecycle tests, strict OpenSpec validation and the session `make test-quick` baseline pass. Hosted verification of the new fix is pending.

## Broken or unverified

- Actual A readiness and functional smoke, native protected delivery, B/rollback and remaining mandatory Task 2.3 security/recovery acceptance are pending.
- Retained failed A operation and fully applied histories need exact authorized recovery. No schema downgrade, journal clearing or release rebuild.
- Recreation timing includes the missed two-hour target; no timing success is claimed.
- Both pipeline flags remain disabled. Native S3 activation is authorized only after operator A readiness/smoke, with actual protected approvals and restoration to false before finishing.

## Next action

- Install the checked timestamp fix, reconcile the exact completed migration under fresh recovery authority, and finish A readiness/smoke. Continue the remaining Task 2.3 scenarios, restore normal policy and safe flags, independently deallocate at finish, and stop after Task 2.3.
