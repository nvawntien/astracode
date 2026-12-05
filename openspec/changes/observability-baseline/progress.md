# progress.md — observability-baseline

## Verified state
- Branch/worktree — feature/observability-baseline; PR #84 draft; reviewed start db9703626f5f8645adbfb7b624e0ea2fa61dc7cc.
- Reviewed start: hosted 19 success/3 intentional skips; all five previously completed tasks preserved.
- Tasks done — 1.1, 2.1, 2.2 (T2-02 resolved), 3.1, 4.1; overall 5/8.
- Session baseline `GOTOOLCHAIN=go1.25.8 make test-quick` PASS; final full `make test` PASS.
- Four native readiness regressions PASS; strict OpenSpec change/all 12/12 and diff checks PASS.
- Attempt 2: actual distinct private cgroup roots/namespaces, delegation, API and both nodes Ready.
- Actual ordinary rollout: generation 1 initial Ready in 9.095s; update generation 2/observedGeneration 2 in 33.943s.
- Updated ReplicaSet and Pod identities verified; actual loaded probe configuration returned `second`.
- Evidence — docs/evidence/m0-14-task-5-1-resume.md and folder; all original failure/review evidence retained.

## Last session
- Explicit Apply under the bounded local resume authorization; no monitoring workload started.
- Added root/namespace/runtime diagnostics and exact intended-generation/ReplicaSet/Pod readiness checks.
- First attempt stopped on an overly strict assertion: K3s legitimately placed PID 1 in its private /init cgroup.
- Second verified the actual outer Docker scope/root inode and successful controller/scheduler reconciliation.
- Final deletion missed the test deadline: PID-1 sleep ignored TERM and used the full 30s grace/deadline.
- Corrected test-only probe handles TERM; same pinned standalone image exited 0 in 0.093s, without OOM.

## Broken or unverified
- Both authorized Kubernetes diagnostic attempts used; one additional corrected attempt requested, awaiting authorization.
- Native clean deletion with the corrected probe is unverified; no third Kubernetes attempt has run.
- Earlier Alloy failure's causal explanation remains unproven; new isolated ordinary reconciliation is positive evidence.
- No full native monitoring/security/browser acceptance or 30-minute resource measurement in this session.
- Task 5.1 installer/unmount/rollback/maintenance work and all Task 6.1/6.2 criteria remain incomplete.
- New exact-head hosted CI requires separate readback; successful CI never substitutes for missing native evidence.

## Next action
- With explicit extension to the two-attempt limit, rerun the corrected minimal fixture and prove clean deletion.
- Only after all Phase B checks pass, resume protected Task 5.1 monitoring and its remaining acceptance criteria, then 6.1.
- Keep Task 6.2 open; no Azure operation, live ingress, flags, canonical publication, host install or protected merge.

## Notes for the reviewer
- No production readiness/shutdown semantics, component locks or budgets changed; native diagnostic opt-in remains required.
- All M0-13 failed/deferred obligations and independent Gate 2/protected operational gates remain unchanged.
