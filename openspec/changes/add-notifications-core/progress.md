# progress.md — add-notifications-core

## Verified state
- PR95 reviewed head `49c510288c2febb0ce2744d32c7ace3dd31f5ef2`; accepted Foundation/V3 source and prior exact-head CI/reviews remain historical evidence.
- F02 reopened by the actual independent ChatGPT REQUEST_CHANGES, recorded in [PR95](https://github.com/nvawntien/astracode/pull/95#issuecomment-7594037192). Current task accounting8/9; all other checkboxes/receipts preserved.
- Frozen00001/00002 remain byte-identical; active schema2, catalogs, managed profile and release pins are unchanged. No canonical spec edit.

## Focused correction
- Candidate source `e9e6dab68e4d5a3c5c5ea495aa815de2e0ab5dba`; [candidate/enrollment note](contracts/effect-target-insert-guard.md).
- Unpromoted SQL SHA256 `13cdd52ee4df55e3a561dfd5c5a3f33d29303bef9b230f43f3f0f4cfc018dabd`: deferred reverse INSERT checks, private per-target MVCC write fence, pinned helpers and historical validation under write locks.
- Three source-only regression groups cover both later-insertion orders, alias-only insertion, valid deferred orders, benign UUID reuse,12 concurrent histories and runtime guard permissions.
- No version allocated; source-only00003 Coordination/00004 Delivery reservations are not silently changed. Candidate downgrade refuses pending owning recovery review.

## Actual verification
- Permanent contracts/lifecycle and strict child OpenSpec baseline PASS before metadata correction; gofmt parsing, whitespace, protected-scope and frozen SQL hashes inspected.
- Corrective permanent contracts/lifecycle,108 validator tests, strict child OpenSpec and whitespace PASS. Exact-head hosted checks are pending; Go compilation and ALL new PostgreSQL regression groups remain unexecuted locally.
- Default-skipped candidate tests provide no SQL acceptance. No local build, database, Docker, fixture or controlled operation executed; shared-host restriction preserved.

## Remaining gates
- Orchestrator-coordinated additive version/catalog/pin allocation and focused independent review before promotion.
- Codex9 owns the SINGLE shared preparation mechanism; actual reviewed preflight and new exact-source isolated SQL authority precede execution. No consumed-grant reuse or automatic retry.
- Actual SQL negative-control/repaired behavior, concurrency, role and complete independent cleanup evidence required before F02 reacceptance and focused ChatGPT re-review.
- Required cross-tool/eligible formal last-push approval, protected merge and separately authorized disabled staging/archive/postmerge remain pending; F-READY/ready_commit null.
- Necessary M0-14 recovery retains operation55da224d-4e09-405c-953d-ffecd3a407b3 and actual Platform gates. No cloud, deployment, tagging, production or activation performed.
