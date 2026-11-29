# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [draft PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. S3 preparation is accepted. Task 2.3 remains open.
- Verification — At `1b8eee3`, all 30 host tests, both hosted deployment-check jobs, reproducible host packaging and strict OpenSpec passed. Prior Terraform, guarded-apply, bootstrap, release and repository checks are retained. [Evidence](../../../docs/evidence/m0-13-phase-a.md#authorized-s3-recovery-bootstrap-checks-ed-01-ed-04-ed-06)

## Last session

- Recorded consolidated recovery authorization: manifest `0966e2c7f96a2fad786f38931c1f322f9b5c05bad037e3745a8abd014a3f1e8a`, preview `1dc2e54f055d9b45a71488708abbcf7ac91dd5685ff32988487b814e0ea8e8ac`, scope `848197f06ebd8882f39f20fee335a0c1b59f1fded0e4e8ed51b9b9fe17073e6f`. Local hashes match.
- Approved scope: exact orphan Judge/OS-disk cleanup, same-scope grant refresh, 3 additions / 3 updates / zero Terraform destroys, protected bootstrap and operator A/B/rollback. All 33 tracked resources and App retention boundaries remain protected.
- Prepared the initial S3 fixture checkpoint and root-only helper. It binds the real API result after owning migrations without adding poller database authority; ordinary contract and smoke verification still run.
- Staged protected runtime inputs, exact-name Key Vault secret deployment template, issuer keys and bounded operator one-shot requests outside Git. Actual run IDs and database/cluster observations remain deliberately unbound.
- Reused approved A `55b6170258ce92450d1ee4330bb24145a1382b10`, B `d3bf44ad5143f8486d1b7de460804e521faee3e1`, verified receipts, executor and MinIO archive. No release rebuild or new Azure operation occurred in this session.

## Broken or unverified

- Execution is authorized only from 2026-11-30 07:00 UTC (14:00 Vietnam), subject to actual off-time and intervening activity verification. The current preview has no startup grant and is not apply-ready. No unattended startup is scheduled.
- The S3 operator exception is authorized. Native GitHub delivery workflow and Environment approval acceptance remain outstanding while both enable flags stay disabled.
- Actual App preload, protected bootstrap, observed fixture IDs, deployment/rollback, sandbox and shutdown acceptance remain pending.
- The canonical `develop` exchange, budget notification delivery and the S2 App receipt grant remain later-stage work.

## Next action

- At the eligible window, audit actual power/activity and 12-hour off-time, refresh only the bounded startup grant, require identical scope and use the attended `.acc3` guard with independent `.acc1` cleanup. Continue protected bootstrap and exact A/B/rollback under the recorded authorization. Stop on changed scope or failed safety gates. Keep both flags disabled, PR #73 draft and S2 untouched.
