# progress.md — observability-baseline

## Verified state

- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Gate 1 accepted at reviewed head 867d5fe504265eb5292e1c76bb23b61c3face94e, independent Round 2 PASS supplied by owner.
- Actual exact-head hosted CI/OpenSpec completed, 19 successful checks/3 intentional skips. PR #84 remains draft.
- Owner approved operator-only Traefik HTTPS design and offline implementation, with live enablement separately gated.
- Baseline make test-quick PASS. Final make test PASS.
- Strict change/all validation PASS, 12 items/0 failures. Artifact status 4/4 complete. Diff checks PASS.
- Task 1.1 complete with evidence in docs/evidence/m0-14-task-1-1.md and its linked artifacts.
- Python contract suite 9 tests PASS. Go historical wire/producer-consumer/fallback fixture groups PASS.
- Locked four-component fixture PASS, including valid plugin signature, backend query, anonymous denial and authenticated browser Explore.
- Implementation completion — 1/8 tasks. Remaining 2.1–6.2 require subsequent authorization.

## Last session

- Recorded final Gate 1 acceptance in review-gate1-round2.md, preserving Round 1.
- Explicitly invoked Apply for Task 1.1 only under spec-driven workflow.
- Added frozen logging/correlation/event/metrics/release/resource/storage contract, exact image/plugin lock, historical wire fixtures and executable local compatibility/integration checks.
- Recorded short local resource/storage samples and the actual derived local Grafana image configuration digest.

## Broken or unverified

- Existing OpenSpec scalar-rule warnings remain. Written artifact rules applied manually.
- Wire/v2 checks model the frozen candidate contracts. Production propagation/readers remain Tasks 3.1/5.1.
- Local brief measurements provide no sustained or S2 capacity claim. Longer workload/resource fixture remains Task 5.1.
- Kubernetes collection/security, static telemetry filesystem, operator ingress/expiry and actual S2 browser acceptance remain later tasks.
- Exact canonical derived-image manifest, protected-main maintenance and host installation retain their approval gates.
- No Azure operation, startup, live ingress enablement, canonical publication or enable-flag change was performed.
- All M0-13 failed/deferred obligations retain their existing dispositions.

## Next action
- Review the pushed Task 1.1 checkpoint. Task 2.1 awaits a new request.
- Preserve draft PR and independent Gate 2 policy, with intended 7/8 offline checkpoint before actual Task 6.2 S2 acceptance.

## Notes for the reviewer
- Gate 1 approval applies to the reviewed design. New checkpoint CI/review is a separate observation.
- Provisional CPU/RAM limits retained. Grafana sampled memory exceeded its request while remaining below its limit.
