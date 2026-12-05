# progress.md — observability-baseline

## Verified state
- Branch/worktree — feature/observability-baseline; PR #84 draft; reviewed start db9703626f5f8645adbfb7b624e0ea2fa61dc7cc.
- Reviewed start: hosted 19 success/3 intentional skips; five previously completed tasks preserved.
- Tasks done — 1.1, 2.1, 2.2 (T2-02 resolved), 3.1, 4.1; overall 5/8.
- Session baseline `make test-quick` and full `GOTOOLCHAIN=go1.25.8 make test` PASS.
- Four readiness regressions PASS; strict OpenSpec change/all 12/12 and diff checks PASS.
- Attempt 2: private cgroup roots/inodes/namespaces/delegation and API/both nodes Ready verified.
- Ordinary rollout: initial Ready in 9.095s; update generation 2/observedGeneration 2 in 33.943s.
- New ReplicaSet/Pod and actual loaded configuration `second` verified; no monitoring workload started.
- Evidence — docs/evidence/m0-14-task-5-1-resume.md and folder; all original failure/review evidence retained.

## Last session
- Explicit bounded Apply; initial two native attempts plus exactly one additional owner-approved corrected attempt used.
- Added runtime/root diagnostics and intended-generation/template/owned-ReplicaSet/Pod readiness checks.
- Attempt 1 exposed an overly strict diagnostic assertion; K3s legitimately moved PID 1 into private /init.
- Attempt 2 proved ordinary reconciliation but its sleep PID 1 exhausted the full 30s deletion grace/deadline.
- Corrected test-only TERM-handling probe exited 0 in 0.093s in the same pinned standalone image, without OOM.
- Attempt 3 failed before API readiness: kubelet ContainerManager could not initialize kubepods controllers.

## Broken or unverified
- BLOCKED: intermittent native startup delegation; available controllers but early empty subtree_control and root processes.
- Diagnostic timing/early exec is a hypothesis; neither this failure nor the earlier Alloy root cause is established.
- One changed startup attempt now authorized after independent work and readiness regression coverage; not yet run.
- Read-only discovery confirmed no active local guest; libvirt read-only socket absent; no suitable existing runner confirmed.
- Corrected native clean deletion, full monitoring/security/browser and 30-minute resource acceptance remain unverified.
- Task 5.1 installer/retirement/compatible rollback and exact main maintenance candidate implemented with offline evidence.
- Full native Task 5.1 acceptance and all Task 6.1/6.2 criteria remain incomplete.
- New exact-head hosted CI needs separate readback; green CI cannot close the missing native criteria.

## Next action
- Complete the bounded read-only outer startup barrier, then use exactly the newly authorized diagnostic attempt.
- Prove stable private delegation plus ordinary rollout/clean deletion before protected monitoring and remaining Task 5.1.
- Then complete 6.1; keep 6.2 open. No Azure/live ingress/flags/publication/host install/protected merge is authorized.

## Notes for the reviewer
- Production semantics, stack locks, budgets and all M0-13 failed/deferred obligations remain unchanged.
- Native diagnostic opt-in and independent Gate 2/protected operational gates remain mandatory.
