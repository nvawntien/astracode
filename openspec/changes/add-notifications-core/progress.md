# progress.md — add-notifications-core

## Verified state
- PR95 reviewed head `49c510288c2febb0ce2744d32c7ace3dd31f5ef2`; accepted Foundation/V3 source and prior exact-head CI/reviews remain historical evidence.
- F02 reopened by the actual independent ChatGPT REQUEST_CHANGES, recorded in [PR95](https://github.com/nvawntien/astracode/pull/95#issuecomment-7594037192). Current task accounting8/9; all other checkboxes/receipts preserved.
- Frozen00001/00002 remain byte-identical; active schema2, catalogs, managed profile and release pins are unchanged. No canonical spec edit.

## Focused correction
- Candidate source `e9e6dab68e4d5a3c5c5ea495aa815de2e0ab5dba`; [candidate/enrollment note](contracts/effect-target-insert-guard.md).
- Unpromoted SQL SHA256 `13cdd52ee4df55e3a561dfd5c5a3f33d29303bef9b230f43f3f0f4cfc018dabd`: deferred reverse INSERT checks, private per-target MVCC write fence, pinned helpers and historical validation under write locks.
- Three repaired source-only regression groups cover both later-insertion orders, alias-only insertion, valid deferred orders, benign UUID reuse,12 concurrent histories and runtime guard permissions.
- Actual Orchestrator allocates repair00003 and shifts ONLY unpromoted Coordination→00004/Delivery→00005 ([decision](https://github.com/nvawntien/astracode/pull/95#issuecomment-7594474350)). Active schema2/pins unchanged; focused review precedes promotion preparation.

## Actual verification
- Permanent contracts/lifecycle and strict child OpenSpec baseline PASS before metadata correction; gofmt parsing, whitespace, protected-scope and frozen SQL hashes inspected.
- Corrective9b433730 [CI48603792375](https://github.com/nvawntien/astracode/actions/runs/48603792375)/[strict48603793119](https://github.com/nvawntien/astracode/actions/runs/48603793119) SUCCESS22checks/3conditional skips; tested merge db227a390984e693f8216a45ba93934d488b06c8 into9b3c1f7c. Actual hosted quick/full,108validator tests,668frontend/build and Notification unit/race/vet PASS; candidate SQL remains UNEXECUTED.
- Baseline reproduction source9a45d3bf adds BOTH actual-runtime insertion histories, schema2/role/guard-absence preconditions and explicit BUG_REPRODUCTION result. UNCOMPILED/unexecuted; owner migration-rejection23514/atomic rollback before fresh repaired stage is required.
- Default-skipped candidate tests provide no SQL acceptance. No local build, database, Docker, fixture or controlled operation executed; shared-host restriction preserved.

## Remaining gates
- Focused independent source review, then allocated additive version/catalog/pin preparation and guard ACL/startup verification before promotion. Source-only exact schema3 release/smoke compatibility preparation preserves historical schema2 inputs; forward-recovery/fixture treatment is explicit and unaccepted.
- Codex9 owns the SINGLE shared preparation mechanism; actual reviewed preflight and new exact-source isolated SQL authority precede execution. No consumed-grant reuse or automatic retry.
- Actual SQL negative-control/repaired behavior, concurrency, role and complete independent cleanup evidence required before F02 reacceptance and focused ChatGPT re-review.
- Required cross-tool/eligible formal last-push approval, protected merge and separately authorized disabled staging/archive/postmerge remain pending; F-READY/ready_commit null.
- Necessary M0-14 recovery retains operation55da224d-4e09-405c-953d-ffecd3a407b3 and actual Platform gates. No cloud, deployment, tagging, production or activation performed.
