# add-contests progress — Submission whole-manifest cutoff

## Verified state
- Branch codex8/contest-finalization-snapshot; parent140233d98cb includes1364f8a3e3c; current developfc5aa179 integrated without conflicts indcadc7cc.
- Baseline Go1.25.8 make test-quick PASS30strict OpenSpec before implementation.
- Tasks5.1–5.3 source+candidate criteria PASS. Existing3.x full journey tasks stay incomplete; task5.4 fullroot/review/publication is in progress.
- Domain/application13focused groups/test/race/vet PASS; Submission module tests/race/vet PASS.
- Actual TestContestFinalizationPostgres5groups PASS0.37s: pending bound retry;101-item common cutoff across REAL Admin rejudge+job Outbox; unknown/empty/aborted; first-call concurrency/immutable SQL guards; result-write rollback with durable command binding.
- PG15.6/official Goose3.30.0, restricted existing nonowner fixture; final fixture5s, removal/absence verified. Source uses controlled admission/metadata authorities, not live native/gateway acceptance.

## Last session
- Approved Option1 from Issue1297627112329/7627339975, existing source1dc6b17d: implement owning snapshot only; no global writer fence.
- Normalize full admissions/UTC/canonical set digest; one durable request per Contest, pending command binding survives observation failure.
- All <=100-item resolver chunks share ONE REPEATABLE READ snapshot and database cutoff. Unknown/in-flight/current pending supplies no completed evidence.
- Whole result/ID/cutoff immutable after commit; exact replay after later rejudge, empty-set snapshot and durable original-operation abort fence supported.
- Candidate SQL outside active migration discovery guards request identity/result/deletion/truncation; no version self-allocated.
- Existing submission pipeline/AttemptID/Outbox/resolvers unchanged; no Auth/Contest/native owner implementation replaced.

## Broken or unverified
- Required fullroot final result/hosted CI/designated exact-head ChatGPT review pending at this checkpoint.
- Codex1 owns authenticated Contest workload ACL/native generation and candidate promotion/grants; Codex5 owns complete closed manifest/correction work.
- No actual private remote/browser participation or deployment/production acceptance claimed.

## Next action
- Finish task5.4, publish owned source/SQL evidence and exact constructor/DTO handoff in129.
- Preserve current develop Platform/GitOps bytes, shared ADR/checker source and all prior accepted core; no S3/benchmark/cloud operations.

## Notes for the reviewer
- Logs retained under home-cache/finalization-sql; SQL fixture installed released00001+existingoperation candidate+newfinalization candidate externally. No runtime DDL.
- One module command initially ran from workspace root and refused before tests; corrected to owning Submission module. This setup failure is not PASS.
