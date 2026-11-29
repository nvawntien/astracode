# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- Branch — `feature/azure-walking-skeleton`, draft PR #73. Tasks done — 9/15; Tasks 2.3–2.4 remain open.
- Authorized recovery applied: 3 additions / 3 updates / zero Terraform destroys, preserving original resource IDs and lineage. Both native UTC 18:30 schedules and 30-minute notifications verified; follow-up recovery plan had no changes.
- Authorized runtime/delivery maintenance applied: six exact role grants / zero updates or destroys. State has 42 managed instances. Actual loader reads passed for all five secrets and populated the seven runtime Secrets; protected S3 variables configured.
- App mount, both nodes, unchanged A/B receipts, exact MinIO current-boot preload and four backing services passed. Judge host IMDS denial passed. AstraCode application readiness and smoke have not passed.
- Validation — independently accepted `205513e` has passing hosted checks. The focused fix at `12752c5` passes all 34 local host tests and both complete hosted suites. The new-boot follow-up at `858c31a` also passed both hosted suites. The next Job-ordering/failed-forward follow-up passes all 40 local tests and strict OpenSpec validation; hosted verification is pending. [Evidence](../../../docs/evidence/m0-13-phase-a.md#live-consolidated-s3-recovery-ed-01-ed-02-ed-04-ed-05-ed-06-ed-08)

## Last session

- Immediate November 29 recovery used the authorized one-time off-time exception; normal lifecycle policy is unchanged and actual compliant off-time remains unverified.
- Resolved the real observation-clock ordering and host Kafka advertised-name lookup failures. No release rebuild, receipt modification or network expansion occurred.
- Separate new-boot recovery sealed all three zero-version histories. Reopening the window incorrectly marked that sealed operation in flight again; the separate forward request was refused before migration.
- Captured the retained journal and positively verified the migration Job remained suspended, no migration process/Pod was active, and all three owner histories were still empty.
- Independently deallocated both VMs through `.acc1` and observed both actual `PowerState/deallocated`; no apply or migration was interrupted.

## Broken or unverified

- The checked `858c31a` package passed actual new-boot recovery and separate A forward admission. Forward stopped at old-Job foreground deletion before creating a migration Pod. Premature image-reference advancement caused the existing strict policy to deny garbage collection.
- Restored only A’s exact closed bootstrap reference; normal controller deletion finished. Job absence, no migration processes and all three empty histories were verified. Admission is closed; independent pair deallocation was initiated while the 40-test focused follow-up runs through CI.
- The exposed pull credential now returns GitHub HTTP 401. Its replacement matches the approved identity, has only read:packages, reads both exact releases and cannot upload to any of the eight packages. A temporary native protected-parameter command staged the credential without script/argument values, then was removed. Both existing pull Secrets were updated and verified; broad searches exclude private inputs.
- Actual A readiness/smoke, B/rollback, native protected delivery, sandbox, interruption, retained-data recovery, sizing, cost/alert and shutdown acceptance remain open. Skipped native deployment jobs are not automated-delivery evidence.
- Both pipeline flags remain off. Temporary S3 delivery enablement is authorized only after operator A readiness/smoke, with actual protected approvals for native runs and restoration to false before pausing/Gate 2.
- Canonical publication stays disabled and S2 untouched. Gate 2 merge, canonical S2 acceptance and archive remain later boundaries.

## Next action

- Confirm independent deallocation and hosted results; resume under a fresh attended grant with the fixed Job-reference ordering and failed-forward recovery path. Preserve the journal and perform exact recovery then a separate A forward/readiness/smoke. Activate native S3 only under the existing approval after operator A passes.
