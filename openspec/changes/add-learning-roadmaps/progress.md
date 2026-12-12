# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-transaction-projection, codex4-learning-projection; synchronized with develop3e783804; accepted decoder171 and shared correction172 preserved.
- Baseline GOTOOLCHAIN=go1.25.8 make test-quick PASS32; /tmp/codex4-learning-projection-baseline.log. Standalone Learning baseline PASS.
- Focused application race PASS; /tmp/codex4-learning-projection-focused.log.
- Full actual PostgreSQL15.6 module race PASS, zero skips; /tmp/codex4-learning-projection-pg.log.
- TestLearningPostgres/SolvedHelperSharesOwningSQLCommitAndRollback verifies rollback of both facts/progress, cross-pool durable visibility, same-ID/different-kind dedup and account isolation.
- TestSolvedHelperSharesCallerTransactionAndRollback verifies one caller transaction, atomic rollback/commit and duplicate facts. TestSolvedHelperFailureAndInvalidInputCannotCommit covers invalid/no-write and storage/commit failures. TestSolvedWrapperRetainsSingleTransactionAndPrevalidation preserves existing wrapper behavior.
- Standalone vet, strict own OpenSpec, gofmt and diffcheck PASS. Full root NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS859frontend/44files/build/Go/contracts/Compose/OpenSpec32; /tmp/codex4-learning-projection-full.log.
- Original2.1/2.2/2.3 remain unchecked; this is only the requested transaction-scoped extraction.

## Last session
- Added ApplySolvedInTx using the existing Tx.MarkSolved inside the caller-owned transaction; opens no transaction and introduces no new port/framework.
- Existing ApplySolved prevalidates before its single Store.Transact callback, then calls the same helper. Owning advisory lock and PostgreSQL implementation unchanged.
- Added actual PG and application regression coverage; no qualification policy, receipt/completion schema, consumer or runtime activation is inferred.
- Independent accepted171 decoder merged324192ff;169 supplied PASS recorded and accepted shared correction172 adopted without changing reviewed process source. Those increments remain independently reviewable.

## Broken or unverified
- Practice qualification/rejudge/correction/history coverage and stable persisted node-UUID/completion identity policy proposed explicitly in1357645153700; explicit owner acceptance still required.
- No consumer/effect receipts/backfill/completion Outbox implementation exists here. Shared Outbox and actual owner facts/history/real published references remain dependencies.
- Codex1 retains official allocated00001 migration promotion and module/CI enrollment; Codex2 deployment; Codex3 frontend; Codex7/8 owner producers/history.
- No actual allocated-chain, gateway/browser/staging DemoA or mixed DemoB acceptance. Tasks2.x remain open; new source needs focused review and hosted checks.

## Next action
- Complete full verification and publish the small transaction-helper increment for focused new-delta review.
- Integrate approved qualification/receipt/completion contracts using this same owning transaction after owner agreement; never nest ApplySolved.
- Merge169 only after new required checks are green, then execute deployed DemoA with owners' actual migration/gateway/TLS/frontend bindings.

## Notes for reviewer
- No new environment variable, migration candidate, shared source edit, event schema, service, broker/relay or deployment change.
- No auto-seed/publication, client solved toggle, external-table access or synthetic acceptance.
