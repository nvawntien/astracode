# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84; reviewed start 4f1cef3edc245fea5453b6092407de61e260e8af accepted independently.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: 5/8. Task 5.1 open; 6.1 not begun; 6.2 separately gated.
- Baseline test-quick PASS; component/plugin/production contracts and resource thresholds unchanged.
- Static Go1.25.8/CGO=0/Linux/amd64 archived image passes all five actual workload modes and network probe.
- Each mode: actual health/metrics/log record, non-root isolated execution and clean SIGTERM exit; Envoy stub metrics explicitly unknown.
- Fixture/orchestration/parser/source/repair-bound regressions 39 PASS.

## Last session
- Archive OCI identity/blob verification selects immutable execution without trusting a mutable local tag.
- Added source-Pod image/CRI/node/running/health/metrics/log verification before production admission.
- Source startup proof is mandatory in current-fixture resource prerequisites; invalid sources cannot proceed.
- Two targeted phase repairs maximum enforced globally; no node restart/recreation or security relaxation.
- Previous dynamic-binary failure and all earlier accepted/failed/deferred evidence preserved.
- Evidence: docs/evidence/m0-14-native-acceptance.md; raw temporary artifacts outside the committed worktree.

## Broken or unverified
- New native acceptance pending after clean committed-source preflight; no new resource window yet.
- Full native operator/epoch/firewall/browser/collector/lifecycle criteria remain required.
- Task 6.1 43-scenario matrix/runbooks/Gate 2 handoff incomplete; no S2 acceptance claim.

## Next action
- Seal exact clean committed HEAD; run the one authorized fresh fixture and reuse its healthy nodes.
- Open resource gate only with actual passing prerequisites; measure at least 1800 seconds between accepted samples.
- On genuine completion push 6/8, then complete 6.1 and push 7/8; keep 6.2 open.
- If safe recovery fails, preserve evidence and stop without a replacement.

## Notes for reviewer
- No Azure/global host changes/live enablement/protected merge/publication/flags/live installation/archive.
- Preserve original budgets, strict inventories, independent review and all M0-13 obligations.
