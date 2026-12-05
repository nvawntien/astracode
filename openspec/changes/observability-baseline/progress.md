# progress.md — observability-baseline

## Verified state
- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Reviewed original 2b46d57a6224a213b404ed760b83425825aa4f26 and T2-02 db6dce9: hosted 19 success/3 skips.
- Task 3.1 implementation 96b979cc0ece68769ef349922638fedead047a1d; evidence e8807f6: hosted 19 success/3 skips.
- Gate 1 and T1-01/T2-01/T2-02 dispositions preserved; PR #84 remains draft.
- Task 4.1: full make test, shared/owning race, actual HTTP/gRPC/SSE/executor/commit assertions PASS.
- Actual owning PostgreSQL/Kafka backlog/lag/verdict/read-only/scrape-outage and DLT suites PASS, no required skips.
- Existing owning PostgreSQL detail suite PASS; frozen models 9/9; strict OpenSpec 12/12; diff PASS.
- Tasks complete — 1.1, 2.1, 2.2, 3.1, 4.1; overall 5/8.
- Evidence — docs/evidence/m0-14-task-4-1.md and result folder; all prior evidence retained.

## Last session
- Explicit Apply under consolidated owner authority; T2-02 corrected before Tasks 3.1 and 4.1.
- Added explicit per-process Prometheus registries, private listeners and existing DI/Wire instrumentation.
- Balanced HTTP/SSE/unary/stream/executor accounting, including panic/cancellation and actual committed verdicts.
- Added owning read-only backlog/lag observations with bounded time/no overlap, invalid omission and freshness.
- Corrected histogram estimate to 5860 within unchanged 6000 ceiling; observed 84 native fixture series.

## Broken or unverified
- New Task 4.1 checkpoint needs hosted CI observation and independent implementation review.
- Native integration uses synthetic Problem/executor peers; single process scrape is not stack/Pod/VM capacity.
- Deployment, dashboard freshness, native controls, storage/resource acceptance and central full-chain query remain Task 5.1.
- Existing OpenSpec warnings and M0-13 failed/deferred obligations remain unchanged.

## Next action
- Authorized Task 5.1, then 6.1, sequentially; prepare Task 6.2 runbook and keep 6.2 open.
- Preserve independent Gate 2, protected-main maintenance, merge/publication and operational authorizations.

## Notes for the reviewer
- Core readiness/drain authority does not depend on telemetry listener availability or observation success.
- No Azure, publication, live ingress, enable-flag change, maintenance merge or canonical spec edit.
