# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84; reviewed start 2fe37476b67d982da542c49501cd9bfd4929c43d.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: 5/8. Task 5.1 open, 6.1 not begun, 6.2 unchecked.
- Baseline test-quick and full GOTOOLCHAIN=go1.25.8 make test PASS; strict OpenSpec 12/12.
- Fixture 32 PASS including actual nine CLI parsers and full controlled orchestration success/failure/repair.
- Lifecycle 87 (six root-only skips separately PASS), release 40, protected root installer 6 PASS.
- Strict S3/S2 175 resources/17 pins each. Component/plugin/resource locks unchanged.

## Last session
- T5-04: actual launcher entrypoint tests cover one owner, phase ordering/artifacts, restoration, environment and cleanup/reaping.
- Fresh output, current fixture identities and hashed actual passing phase results are required; stale markers cannot confer PASS.
- Explicit bounded fixture-only repair retains failures on the same owned cluster; no replacement loop.
- T5-05: remaining monotonic request budgets; late responses/transport failures cannot satisfy transition deadlines.
- T5-06: non-admin Editor ready handshake; actual first-to-final sample duration; strict metrics/query coverage/refusal.
- Final-source manifest binds all invoked helpers/native_plan, tools, node image and actual OCI/plugin/browser inputs.
- Evidence: docs/evidence/m0-14-final-runner.md and adjacent folder; previous accepted/failed evidence preserved.

## Broken or unverified
- New single native fixture awaits committed-source preflight; no new native/runtime acceptance claimed.
- Resource window not started. Full native security/browser/collector/lifecycle timing remains required.
- Task 6.1 exact 43-scenario matrix, documentation/runbooks and Gate 2 handoff remain incomplete.

## Next action
- Seal committed preflight; run exactly one authorized fresh fixture, reusing the healthy cluster through all phases.
- Open resource gate only with actual passing prerequisites; retain at least 1800 sampled seconds with unchanged thresholds.
- Complete 5.1 only on genuine acceptance, then 6.1; 6.2 remains separately gated.
- If fixture cannot continue, capture complete diagnostics and push checkpoint without replacement.

## Notes for reviewer
- No Azure/global settings/live ingress/merge/publication/flags/live installation/archive; M0-13 obligations preserved.
