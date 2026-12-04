# progress.md — observability-baseline

## Verified state

- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Reviewed predecessor d3aa57d105d7a64620a9a1a96de915d9f4052664: hosted 19 successful/3 intentional skips, no pending/failing checks.
- Gate 1 approval, T1-01 resolution and all previous review dispositions remain recorded. PR #84 stays draft.
- T2-01 resolved through actual-core before-failing/after-passing tests; Task 2.1 completion retained.
- Session make test-quick PASS. Final GOTOOLCHAIN=go1.25.8 make test PASS.
- Shared and Auth/Problem/Submission/Worker race checks PASS; paired real Submission/Worker custom-run fixture PASS.
- Generated Envoy parity/check, pinned direct/Traefik ingress/auth fixtures and deployment rollback/key-reload checks PASS.
- Frozen contract models PASS (nine tests). Strict change/all PASS (12/12); artifacts 4/4. Diff checks PASS.
- Tasks complete — 1.1, 2.1, 2.2; overall 3/8.
- Evidence — docs/evidence/m0-14-task-2-2.md, its result folder and review-task2-1.md; prior evidence preserved.

## Last session

- Explicitly invoked openspec-apply-change for observability-baseline after scoped correction verification.
- Separated diagnostic failure quotas, bounded state, preserved lifecycle/fatal visibility and exact suppression summaries.
- Audited static-message safety; short error/status/source/stdin/output sentinels excluded from actual log paths.
- Added trusted gateway ID normalization, typed HTTP context and shared chained unary/stream RPC observations.
- Composed existing server/client providers, executor context diagnostics and regenerated all four Wire graphs.
- Verified real pinned Traefik mTLS/session hop and actual custom-run adapters without official attempt creation.

## Broken or unverified

- New-head hosted CI and independent implementation review require their own observation.
- Unknown environment/build identity remains explicit until protected deployment input binding.
- Local fixtures establish no live Kubernetes/CRD, Azure/S2, or sustained resource-capacity acceptance.
- Existing OpenSpec warnings and M0-13 failed/deferred obligations remain unchanged.

## Next action

- Review Task 2.2 checkpoint. Task 3.1 onward requires a new authorized scope; do not start it here.
- Preserve independent Gate 2, protected-main transition and separately authorized publication/live acceptance.

## Notes for the reviewer
- Static reviewed messages and validated fields are the safety boundary; length checks do not detect arbitrary short secrets.
- No Azure operation, canonical publication, live ingress, enable-flag change or maintenance merge occurred.
