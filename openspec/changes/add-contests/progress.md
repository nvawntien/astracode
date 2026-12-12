# add-contests progress — Codex8 backend and judged publications

## Verified state
- Current: codex8/contest-judged-publications, /home/vantien/.cache/astracode-codex8-tmp/worktrees/judged, base4f8a3e3c; PR136 worktree and Codex5 authority untouched.
- Prior P1: Problem40b56dac Reserve/Reschedule/Resolve and bound hidden DSA metadata; Submission Prepare/Execute/Commit/Abort/Resolve/ResolveBatch/ReconcileBatch retain request hash, numeric identity, AttemptID, immutable admission and bounded durable evidence.
- Prior actual PG15.6:4 Problem groups and7 Submission scenarios PASS, no skips; atomic outbox, concurrent retry, both fence orders, immutable reconciliation/rejudge and corrupt-association rejection.
- Prior Go1.25.8 Problem/Submission test/vet/race and root make test PASS (627 website tests/build, Compose,16 strict OpenSpec); historical evidence is not transferred to this increment.
- Current Go1.25.8 Submission baseline test/vet, module test/vet/race and final focused regressions PASS; git diff --check PASS.
- Parent actual TestContestOperationsPostgres/contest_judged_publication_transaction PASS0.02s; PG15.6 fixture3s, removed/cleanup confirmed.
- Hilbert independent scoped Codex peer source review PASS; root make test PASS (627website tests/build,16strict OpenSpec).
- Existing tasks1.1–1.5/3.4 remain accepted;3.1–3.3/3.5–3.6 remain incomplete for full runtime criteria. No broad task ticked.

## Last session
- Added explicit optional JudgedPublisher constructor/hook inside existing ApplyJudgeResult transaction after persisted attempt update; old constructors remain unregistered.
- Concrete Contest producer validates COMMITTED full admission/submission/original/current-attempt binding and persists existing astracode.submission.judged.v1 through exact managed sql.Tx/shared-outbox latch.
- Existing guards preserve duplicate event bytes/identity; publication failure rolls back verdict/results/attempt/event and suppresses SSE. Practice without association emits nothing.
- Fixed nil configured publisher before writes, zero/legacy/unknown correlation omission and datetime years1–9999. No Judge/schema/proto/CI/migration/registration changes.
- NON-BREAKING scope and actual evidence: contracts/submission-judged-publications.md; prior P1 contracts/candidates retained.

- Initial npm declaration/webpack build failures were shared/tmp EDQUOT; partial installs preserved, exact-lock verified dependencies reused and only owned worktree moved home; full unchanged gate then PASS.

## Broken or unverified
- Private clients/servers, workload ACLs and trusted Problem admission-authority adapter remain unregistered; no public Contest submission or deployed live journey claimed.
- Owning Goose promotion/grants, runtime producer/relay composition and Contest projection/finalization remain Codex1/Codex5 integration; no startup DDL.
- Designated ChatGPT exact-commit PASS and green applicable hosted CI remain separate from Codex peer source PASS; no merge authorization inferred.

## Next action
- Publish owned judged delta; exact-head ChatGPT review and hosted CI remain required before merge.
- Preserve accepted Core/Authority/standings/frozen history and PR136; coordinate native/gateway/migrations with Codex1 and deployment inventory with Codex2.

## Notes for the reviewer
- Shared pkg/outbox remains accepted core; practice/Contest use original shared submissionwrite.Persist. No second judge pipeline or relay.
- Static /tmp/contest-judged.test SHA256 1b1d8efbd7299b91cadb411fc3ab3b663f8343935f6238fb3b4ccc49dd23af92; CGO_ENABLED=0, Go1.25.8; symlink to identical cache artifact after EDQUOT recovery.
- New SQL verifies rollback after real enqueue, duplicate bytes/IDs, stale/rejudge revisions, privacy, zero correlation and practice no-op. Synthetic admission/metadata doubles prove persistence, not remote security/membership.
- Prior P1 fixtures: Problem3s, Submission5s, containers removed/absence verified; frozen evidence retained separately. No production/deployment/release/archive operations.
