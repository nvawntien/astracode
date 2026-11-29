# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Branch — `feature/azure-walking-skeleton`, draft PR #73. Tasks done — 9/15; Tasks 2.3–2.4 remain open.
- Authorized recovery applied: 3 additions / 3 updates / zero Terraform destroys, preserving original resource IDs and lineage. Both native UTC 18:30 schedules and 30-minute notifications verified; follow-up recovery plan had no changes.
- Authorized runtime/delivery maintenance applied: six exact role grants / zero updates or destroys. State has 42 managed instances. Actual loader reads passed for all five secrets and populated the seven runtime Secrets; protected S3 variables configured.
- App mount, both nodes, unchanged A/B receipts, exact MinIO current-boot preload and four backing services passed. Judge host IMDS denial passed. AstraCode application readiness and smoke have not passed.
- Validation — independently accepted `205513e` has passing hosted checks. The next focused recovery-window fix passes all 34 local host tests and strict OpenSpec validation. [Evidence](../../../docs/evidence/m0-13-phase-a.md#live-consolidated-s3-recovery-ed-01-ed-02-ed-04-ed-05-ed-06-ed-08)

## Last session

- Immediate November 29 recovery used the authorized one-time off-time exception; normal lifecycle policy is unchanged and actual compliant off-time remains unverified.
- Resolved the real observation-clock ordering and host Kafka advertised-name lookup failures. No release rebuild, receipt modification or network expansion occurred.
- Separate new-boot recovery sealed all three zero-version histories. Reopening the window incorrectly marked that sealed operation in flight again; the separate forward request was refused before migration.
- Captured the retained journal and positively verified the migration Job remained suspended, no migration process/Pod was active, and all three owner histories were still empty.
- Independently deallocated both VMs through `.acc1` and observed both actual `PowerState/deallocated`; no apply or migration was interrupted.

## Broken or unverified

- The focused fix preserves a sealed forward step only for the exact recovery, release, versions and current epochs; changed bindings/epochs still demand explicit recovery. Hosted verification and live recovery/forward execution are pending.
- Actual A readiness/smoke, B/rollback, native protected delivery, sandbox, interruption, retained-data recovery, sizing, cost/alert and shutdown acceptance remain open. Skipped native deployment jobs are not automated-delivery evidence.
- Both pipeline flags remain off. Temporary S3 delivery enablement is authorized only after operator A readiness/smoke, with actual protected approvals for native runs and restoration to false before pausing/Gate 2.
- Canonical publication stays disabled and S2 untouched. Gate 2 merge, canonical S2 acceptance and archive remain later boundaries.

## Next action

- Finish hosted verification of the focused fix while both VMs are off; resume the authorized, attended recovery within its eligible window and fresh startup grant, then complete actual A readiness/smoke before native S3 activation. Preserve all retained state and exact artifacts.
