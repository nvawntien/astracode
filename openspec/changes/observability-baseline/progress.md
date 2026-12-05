# progress.md — observability-baseline

## Verified state
- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Original reviewed implementation 2b46d57a6224a213b404ed760b83425825aa4f26: hosted 19 success/3 skips.
- T2-02 checkpoint db6dce9c3045bafec543d5cbf44426384dde3068: hosted 19 success/3 skips, no pending/failures.
- Gate 1 and T1-01/T2-01/T2-02 dispositions preserved. PR #84 remains draft.
- Task 3.1: full make test, affected race, production compatibility, event/lifecycle/sentinel checks PASS.
- Actual migrated owning-DB/Kafka durable/rejudge/rollback/fencing flow and broker DLT/redelivery PASS.
- Established PostgreSQL suites PASS without required skips. Contract models PASS; strict OpenSpec 12/12; diff PASS.
- Tasks complete — 1.1, 2.1, 2.2, 3.1; overall 4/8.
- Evidence — docs/evidence/m0-14-task-3-1.md and result folder; prior evidence remains intact.

## Last session
- Explicitly invoked Apply under consolidated owner authorization; corrected T2-02 before Task 3.1.
- Added tolerant optional correlation codecs and canonical legacy provenance across all durable attempt boundaries.
- Kept persisted relay bytes, keys/topics, transaction ownership, retries, offsets and fences unchanged.
- Added truthful commit/ack/execution/publication/verdict events through existing Zap/context/DI.
- Added actual listener/group readiness signals and honest owned shutdown observations.
- Regenerated Wire with isolated v0.7.0/x-tools v0.38.0 on Go 1.25.8; no runtime dependency/schema change.

## Broken or unverified
- New Task 3.1 head needs hosted CI observation and independent implementation review.
- Durable integration uses synthetic Problem/executor peers; it does not prove real sandbox or live S2.
- Central full-chain query, metrics, native deployment/storage/resource acceptance remain subsequent work.
- Existing OpenSpec warnings and M0-13 failed/deferred obligations remain unchanged.

## Next action
- Authorized Task 4.1, then 5.1 and 6.1, sequentially; prepare Task 6.2 runbook and keep 6.2 open.
- Preserve independent Gate 2, protected-main maintenance, merge/publication and operational authorizations.

## Notes for the reviewer
- Synthetic integration evidence distinguishes actual DB/broker/adapters from protocol peers and contract models.
- No Azure, canonical publication, live ingress, enable-flag change, maintenance merge or canonical spec edit.
