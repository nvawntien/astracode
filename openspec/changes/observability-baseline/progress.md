# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84; reviewed start 8af49e2406530d5522af4c500427d20924126884 REQUEST CHANGES for R01/R02; retirement approach accepted only within offline scope.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 pending; 6.2 unchecked. Accepted resource seconds **0**.
- Go1.25.8 make test-quick baseline and full make test PASS; observability 64 PASS; lifecycle 82 passed/six protected-fixture skips; release 40 PASS.
- Contracts nine PASS; Go wire/control tests PASS; strict S3/S2 175 resources/17 pins each; strict OpenSpec 12/12; syntax/diff checks PASS.

## Last session
- R01: actual collector now checks localhost health AND metrics via management exec after oversized scrape refusal, preserving refusal/recovery and unsupported source-HTTP denial.
- Actual collector + Fixture + native_http regression restores old GET to reproduce BLOCKED; corrected six checks PASS; health/metrics failures remain BLOCKED.
- Prior 54 tests missed this cross-file call because the runner doubled collector execution and separately tested transport refusal without composing them.
- R02: require actual authoritative pre-grant exactly true and post-grant exactly false; mutation tests reject absent/missing/non-boolean grants even after cached HTTP 200.
- Caller audit finds no remaining incompatible source transport call; AST regression restricts direct source HTTP to fixed PUT /fixture control.
- Source Pod/image/node/container/restart identities now bind post-retirement, pre-gate and every resource sample to original source-startup evidence.
- Batched management probes share a 10s budget; startup remains 30s/source; node capture capped at 20s inside existing 30s transport/gap bounds; deadlines not increased.
- Actual sampler/browser-function regressions cover capture-aware cadence, first-sample replacement refusal and stopping between views within the existing 30s browser completion wait.
- Evidence: docs/evidence/m0-14-native-review-corrections.md; review-task5-native-corrections.md; original evidence/archive/reviews/proposal preserved.

## Broken or unverified
- No new native fixture, replacement, runtime repair, actual resource sampling or prerequisite publication ran; native timing remains unmeasured.
- Corrected closure, post-retirement source health, retained restart, real alternating-filter browser workload and ≥1800 actual accepted resource seconds remain open.
- Historical SIGTERM/143 cause, original Journal commit/router progression and missing original owner/collector exit statuses remain unknown.
- Source controls still require the disposable image rebuild/executable preflight described previously; no source/tool manifest can authorize execution.

## Next action
- Independent review, then separate explicit authorization for one fresh native fixture with zero replacements/runtime repairs; regenerate exact clean-head preflight.
- Keep resource gate closed on any failure or stale/missing proof; capture diagnostics and verify cleanup without changing thresholds.
- Only accepted native/resource evidence can complete 5.1 and start 6.1's 43-scenario matrix/runbooks/handoff; Task 6.2 remains separately gated.

## Notes for the reviewer
- Production reader/config/release/service bytes still match sealed 8967a88503a02024f7542b260008d4e4d37ca8d3; only fixture/tests/docs changed this session.
- Original reader archive/maintenance provenance and all component/plugin/resource/storage/security/scrape/retention settings preserved.
- No Azure/live ingress/global host changes, protected merge/publication/flags/live installation/archive or Gate 2 request; normal independent review and every M0-13 residual obligation remain intact.
