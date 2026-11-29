# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Branch — `feature/azure-walking-skeleton`, draft PR #73. Tasks done — 9/15; Tasks 2.3–2.4 remain open.
- Authorized recovery applied: 3 additions / 3 updates / zero Terraform destroys, preserving original resource IDs and lineage. Both native UTC 18:30 schedules and 30-minute notifications verified; follow-up recovery plan had no changes.
- Authorized runtime/delivery maintenance applied: six exact role grants / zero updates or destroys. State has 42 managed instances. Actual loader reads passed for all five secrets and populated the seven runtime Secrets; protected S3 variables configured.
- App mount, both nodes, unchanged A/B receipts, exact MinIO current-boot preload and four backing services passed. Judge host IMDS denial passed. AstraCode application readiness and smoke have not passed.
- Validation — independently accepted `205513e` has passing hosted checks. The focused fix at `12752c5` passes all 34 local host tests, both complete hosted suites and strict OpenSpec validation. [Evidence](../../../docs/evidence/m0-13-phase-a.md#live-consolidated-s3-recovery-ed-01-ed-02-ed-04-ed-05-ed-06-ed-08)

## Last session

- Immediate November 29 recovery used the authorized one-time off-time exception; normal lifecycle policy is unchanged and actual compliant off-time remains unverified.
- Resolved the real observation-clock ordering and host Kafka advertised-name lookup failures. No release rebuild, receipt modification or network expansion occurred.
- Separate new-boot recovery sealed all three zero-version histories. Reopening the window incorrectly marked that sealed operation in flight again; the separate forward request was refused before migration.
- Captured the retained journal and positively verified the migration Job remained suspended, no migration process/Pod was active, and all three owner histories were still empty.
- Independently deallocated both VMs through `.acc1` and observed both actual `PowerState/deallocated`; no apply or migration was interrupted.

## Broken or unverified

- The checked `12752c5` host package is installed and both gated k3s services started after a fresh attended grant. Live sealed-recovery/forward execution remains unverified.
- A private search exposed an encoded runtime GHCR pull credential in tool output. It differs from the publisher credential. Owner revocation/replacement is required before further registry authentication. A second no-migration checkpoint and independent actual pair deallocation both passed.
- Actual A readiness/smoke, B/rollback, native protected delivery, sandbox, interruption, retained-data recovery, sizing, cost/alert and shutdown acceptance remain open. Skipped native deployment jobs are not automated-delivery evidence.
- Both pipeline flags remain off. Temporary S3 delivery enablement is authorized only after operator A readiness/smoke, with actual protected approvals for native runs and restoration to false before pausing/Gate 2.
- Canonical publication stays disabled and S2 untouched. Gate 2 merge, canonical S2 acceptance and archive remain later boundaries.

## Next action

- Await owner revocation/replacement of the runtime pull token; keep both VMs off meanwhile. Verify the replacement scope and package access, update only existing protected pull inputs, then resume attended recovery with fresh startup authority and actual A readiness/smoke before native S3 activation. Preserve all retained state and exact artifacts.
