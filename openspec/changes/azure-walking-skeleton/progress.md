# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [draft PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. S3 preparation is accepted. Task 2.3 remains open.
- Verification — `make test`, strict OpenSpec, 15 release-policy tests and 22 host tests passed. [Evidence](../../../docs/evidence/m0-13-phase-a.md#s3-initial-compute-outcome-and-protected-bootstrap-preparation-ed-01-ed-05-ed-06-ed-08)

## Last session

- The exact approved compute apply created App and its retained LUN 0 attachment; Judge returned `OSProvisioningInternalError`. The guard independently deallocated both VMs, and a later emergency observation confirmed both still off.
- Remote state retains all 31 original IDs and now tracks 33 managed instances. Judge exists outside state. Both native schedules are absent. No retry, import, taint, destruction or further apply occurred.
- Approved A `55b6170258ce92450d1ee4330bb24145a1382b10` and B `d3bf44ad5143f8486d1b7de460804e521faee3e1` each passed all 19 hosted rehearsal jobs and protected publication. Both verified receipts are staged privately, with identical executor and migration bytes; the runtime reader verified their registry content and exact published HTML difference.
- The approved MinIO cache exception verifies the original pin and every required amd64 blob. Rehearsal receipts require protected, current-boot App preload proof. Canonical registry checks remain strict; the updated host package is reproducible.
- Private SMTP, verified TLS, synthetic fixture and read-only registry inputs are staged. Operator Gmail STARTTLS authentication passed without sending mail. The App-only SMTP network proposal is ready for review and remains unapplied.

## Broken or unverified

- Judge guest provisioning, state reconciliation and both native schedules require recovery review and fresh authorization; the original startup grant has expired.
- S3 SMTP egress needs explicit network approval. Actual App preload, protected bootstrap, observed fixture IDs, deployment/rollback, sandbox and shutdown acceptance remain pending.
- The canonical `develop` exchange, budget notification delivery and the S2 App receipt grant remain later-stage work.

## Next action

- Review the retained failed Judge resource and the minimal SMTP network proposal. Keep both VMs deallocated pending a separately approved recovery plan and fresh operating grant. Keep admission closed, both enable flags disabled, PR #73 draft and S2 untouched. Task 2.3 stays open.
