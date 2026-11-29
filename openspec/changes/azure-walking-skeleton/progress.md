# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Scope — Task 2.3 only on `feature/azure-walking-skeleton`, draft PR #73. Overall tasks remain 9/15; Task 2.3 is not complete. Do not start Task 2.4, S2, production or M0-14.
- S3 has 42 managed Terraform instances. Accepted recovery preserved App, retained data, NICs and IPs; both native UTC 18:30 schedules and 30-minute notifications were verified. Runtime IAM and all five secret reads passed.
- Exact A/B artifacts and receipts are unchanged. The exposed pull token is invalidated and its replacement verified. Private credentials and secret-bearing bootstrap scripts are excluded from broad searches and output.
- Independently accepted `58f1464` passed CI, rehearsal and strict OpenSpec checks with 40 lifecycle tests. Its checked host package is installed; new-boot recovery, separate forward admission, backing readiness and retained PostgreSQL identity passed.
- Current checkpoint — both VMs independently observed deallocated; admission closed, no migration Pod or start time, all three histories zero. Both pipeline flags disabled; PR #73 draft. [Evidence](../../../docs/evidence/m0-13-phase-a.md#live-consolidated-s3-recovery-ed-01-ed-02-ed-04-ed-05-ed-06-ed-08)

## Last session

- Fixed Job-reference ordering allowed normal garbage collection without policy or finalizer bypass. The subsequent A attempt created a suspended Job but failed to unsuspend it before any migration started.
- Live server dry runs reject stale resource versions, accept the exact Job UID and reject a wrong UID. The code retained the creation-time version across secret delivery, allowing controller status updates to conflict.
- Changed only unsuspend identity binding and its RPC forwarding to use the immutable created Job UID. Existing fencing, admission, release verification and shutdown controls remain intact.
- Focused regression reproduces status-update conflict and denies replacement Jobs. All 42 lifecycle tests and strict OpenSpec validation pass. CI, rehearsal verification and OpenSpec all passed at `2eef6d6`.

## Broken or unverified

- Actual A migration completion, application readiness, sign-in/catalogue/Submission/Rejudge/SSE/Run Code smoke, native protected delivery, B/rollback and mandatory Task 2.3 security/recovery drills are pending.
- The last startup grant expired at 2026-11-29 16:38 UTC. Another startup needs explicit owner authorization under the current Task 2.3 instructions; prior one-time exceptions are not being reused.
- Recreation timing must include the actual elapsed interval and missed two-hour target; no readiness or timing success is claimed.
- Temporary native S3 delivery activation remains authorized only after operator A readiness/smoke, with real protected approvals and restoration to false before finishing. Canonical publication remains disabled and S2 untouched.

## Next action

- Finish hosted verification of the small UID-binding fix while compute stays off. Obtain one bounded startup authorization, then resume exact recovery/A migration/readiness/smoke and the remaining Task 2.3 scenarios using unchanged releases. Keep PR #73 draft, restore safe flags, independently deallocate when finished, and stop after Task 2.3.
