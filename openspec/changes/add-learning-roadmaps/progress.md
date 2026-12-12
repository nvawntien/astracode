# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-runtime-integration, codex4-learning-integration; PR169, synchronized with develop3e783804 (merged171 and172), preserving accepted150/151/154 source.
- Baseline make test-quick PASS (30 items); separate Learning baseline PASS. Logs /tmp/codex4-learning-integration-{baseline,module-baseline}.log.
- Final NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS:764 website tests/34files/build, Go/vet/race/contracts/Compose/OpenSpec30; /tmp/codex4-learning-process-root-final.log. Node25 local WebStorage flag only; no CI/frontend change.
- Full isolated PostgreSQL15.6 + Redis7.2 module race PASS, zero skipped tests; /tmp/codex4-learning-process-grants-final.log (post-integration). Standalone vet and diffcheck PASS.
- TestReadingProcessCandidateFixture PASS: real running mTLS process, staff template/draft/publish, unpublished denial, learner follow/read/Continue, restart persistence, account isolation and actual Redis revocation.
- TestLearningPostgres retains real R01 expiry-lock regressions and adds RuntimeRoleRejectsSchemaHistoryAndEscalatedGrants (schema CREATE, history table/column writes, column REFERENCES, TRUNCATE, owner membership, pg_execute_server_program).
- Accepted R02 strict JSON/no-write and R03 routable-ID regressions pass unchanged. Process configuration, remote verified TLS/fallback rejection, loopback probes and healthcheck tests pass.
- Docker image build PASS with actual process and healthcheck; /tmp/codex4-learning-image-final.log. Strict own OpenSpec PASS; /tmp/codex4-learning-process-openspec.log.
- Task5.1 complete; tasks2.1/2.2/2.3 and5.2/5.3 remain unchecked.

## Last session
- Recorded supplied exact-head169/171 PASS in their PRs;171 merged324192ff after22green/3conditional skips and current-base module race validation.
- Recorded supplied exact-head151 PASS and merged f847f8e1 after compatible integration/green CI;150 remains accepted/merged.
- Closed independent source-audit finding: reject effective column-level Goose history writes and Learning REFERENCES grants, verified with real PG grants/revokes.
- Added actual executable around existing NewServer, explicit configuration, DML-only role verification, bounded startup/shutdown, loopback health/readiness and non-root pinned service packaging.
- Extended existing disposable fixture with a separately guarded learning_db and Redis; candidate ledger is explicitly synthetic, not official migration activation.
- Single deployment/configuration handoff is services/learning/RUNTIME.md; no shared deployment, gateway, CI or migration files edited.

## Broken or unverified
- Codex1 allocated learning_db00001 (issue135 comment7644713847); official SQL promotion/workspace/root/CI enrollment and allocated-chain startup evidence still pending with its owner.
- No live practice consumer/effects/history/backfill/completion Outbox or actual published practice references. Completion UUID identity/definition policy and producer eligibility/history contracts requested in135.
- No staging/browser Demo A or full mixed-practice Demo B acceptance; readiness is reading-process readiness only. Supplied169 PASS applies to unchanged process source; integrated hosted checks must pass before merge.

## Next action
- Adopt accepted shared Notification correction172, verify integrated source equivalence/tests/CI, then merge169 through authorized develop procedure.
- Practice decoder171 is now merged; qualification/node-UUID policy is explicitly proposed in1357645153700, not accepted by silence.
- Verify actual allocated chain when Codex1 promotes it; continue trusted-event integration only through approved owner contracts.
- Codex3 retains frontend, Codex2 Platform, Codex1 migration/contracts/enrollment, Codex7 Quiz and Codex8 Submission/Problem/history/Outbox.

## Notes for reviewer
- No automatic seed/publication, runtime DDL, guessed IDs, synthetic solved facts, cross-database reads or plaintext trusted-header fallback.
- Fixture resources/anonymous volumes are removed by the existing runner. Process evidence is source-level, not deployment/full-feature acceptance.
