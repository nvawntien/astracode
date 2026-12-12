# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-persistence, codex4-learning-persistence; follows PR137 eadc0e69 on develop e0cca3ab; issue #135.
- Baseline/current root make test PASS on unchanged parent eadc0e69:698website tests/28files/build, existing Go/vet/race/Compose/OpenSpec26; /tmp/codex4-learning-foundation-full.log. Shared root CI does not enroll this module.
- Final module runner python3 services/learning/scripts/test-postgres.py PASS with race detector and zero skips; /tmp/codex4-learning-persistence-final.log. Five actual PG15.6 scenarios cover all ports, isolation, rollback, concurrent missing-ID Create/progress/facts, snapshot visibility and cancelled lock wait.
- GOTOOLCHAIN=go1.25.8 GOWORK=off go vet ./... PASS; strict own-change OpenSpec PASS; git diff --check PASS. Driver fault tests cover begin/lock/callback/commit propagation without callback replay.
- Official Goose v3.30.0 exact candidate up/repeat/down/reapply PASS in disposable PG15.6; /tmp/codex4-learning-schema-smoke.log. Synthetic fixture version is not a migration allocation.
- Tasks1.1–1.7 remain complete with existing domain/application tests. Task2.1 remains unchecked until numbered migration integration;2.2/2.3 remain unchecked.

## Last session
- Added actual database/sql + existing pgx5.6 Store/Tx implementation, ordered JSONB definitions, per-user reading/follow state and kind-sensitive solved facts.
- A DB transaction-scoped advisory lock serializes all cooperating callbacks, including missing rows/shared facts; callbacks run once, errors roll back. No runtime DDL, process-local lock or production in-memory fallback.
- Candidate SQL, safe disposable fixture runner and five real PG tests added within Learning-owned paths; existing domain/application behavior unchanged.
- Independent Codex review found invalid test graph slices and fixture volume cleanup; root-node retention and docker rm -fv fix both, focused re-review has no remaining findings. Source audit is not designated ChatGPT PASS.
- First parent fixture probe saw PostgreSQL's bootstrap socket readiness; waiting for real TCP readiness fixed the probe, followed by successful runs. All owned fixture containers/volumes removed; earlier volumes identified through Docker event linkage.

## Broken or unverified
- Candidate SQL is not installed/numbered; no expected schema version, shared workspace/CI enrollment or process exists yet. No production durability/runtime readiness is claimed.
- Owner event/backfill/correction/deduplication/outbox, verified transport/metadata/auth/routes and client UI remain incomplete. Quiz e9c75187 is a handoff only.

## Next action
- Publish this independently reviewable persistence increment after PR137; request exact-commit ChatGPT review and normal CI.
- Codex1 on resume allocates first learning_db migration (proposed00001) and coordinates shared module enrollment with Codex2; dependencies recorded in issue135 comment7626776856.
- Preserve paused Codex1/7/9 responsibilities and all existing ownership; Codex7 retains Quiz, Codex3 client, Codex8 metadata/history/Outbox. No replacement implementations.

## Notes for reviewer
- Only services/learning/** and its own change folder differ from PR137. No shared tooling, applied migrations, API/event/gateway/deployment changes, env vars or feature flags.
- The test runner applies only candidate Up SQL to its own fixed-name DB under a restricted runtime role; numeric loopback port, exact version/role/database/candidate fingerprint and empty-state guards precede writes.
