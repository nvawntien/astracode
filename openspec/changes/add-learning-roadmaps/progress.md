# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/add-learning-roadmaps, /home/vantien/Projects/go/astracode-worktrees/codex4-learning; base develop e0cca3ab after clean merge fa7144ad; source acfab5d3 is byte-identical to reviewed7d08b9b; issue #135.
- Baseline: GOTOOLCHAIN=go1.25.8 make test-quick PASS; /tmp/codex4-learning-baseline.log (16 OpenSpec items).
- Current-develop root: GOTOOLCHAIN=go1.25.8 make test PASS; /tmp/codex4-learning-foundation-full.log (698 website tests/28files, build, existing Go/vet/race, Compose,26OpenSpec items).
- Module (services/learning, GOTOOLCHAIN=go1.25.8 GOWORK=off): go test -count=1 -cover ./... PASS; /tmp/codex4-learning-module.log; application 99.3%, domain 93.7% statement coverage.
- Module: go test -race -count=1 ./... PASS; go vet ./... PASS; /tmp/codex4-learning-{race,vet}.log.
- OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive PASS (26/26); /tmp/codex4-learning-foundation-full.log; git diff --cached --check PASS.
- 1.1: strict change validation PASS; 1.2: TestValidateRoadmap, TestCloneDetachesDefinition PASS.
- 1.3: TestCompletionAllPracticeKindsAndReading, TestRecommendationAllPrerequisitesStableOrder PASS.
- 1.4: TestStaffAuthoringOwnershipAndPublication, TestAuthoringInvalidCandidateIsAtomic, TestAuthoringStorageFailureRollsBack PASS.
- 1.5: TestLearningReadAccessMatrix, TestExactExpiryRechecksAllReadAndMutationPaths, TestUnpublishedNeverAppearsForAnyRoleOrTrack, TestCorruptStoredDefinitionNeverLeaksPartialContent, TestIneligibleNodeCannotBypassPrerequisites PASS.
- 1.6: TestTrustedPracticeReadingAndPerUserIsolation, TestFollowContinuePersonalDeterministicAndHidden, TestProgressFailuresRollbackAndReturnNoPartialRead, TestConcurrentIdempotentFactsAndFollows PASS.
- 1.7: module README and own change docs delivered; verification above. 7/10 tasks complete; remaining runtime tasks unchecked.

## Last session
- Implemented flat validated DAG, mixed trusted practice completion, deterministic recommendation, staff authoring, safe reads, reading marks, follows and personal Continue Learning.
- Only new services/learning/** and openspec/changes/add-learning-roadmaps/** added. No shared workspace, canonical specs, existing services, migrations, routes or frontend changes.

## Broken or unverified
- No production Store/Tx adapter or process; fake rollback/concurrency evidence is unit-only, not PostgreSQL proof.
- learning_db migrations/persistence, real events/backfill/corrections/deduplication/outbox, metadata/access integration, runtime authentication/routes and UI remain incomplete.
- Quiz e9c75187 is handoff only; no runtime readiness claimed. Membership branches not imported.

## Next action
- Parent source/scope review and independent Codex source audit found no concrete defects; not a designated ChatGPT PASS or formal approval. Runtime/client integration coordinates through Codex3 and owning service/contracts.
- Concrete paused-owner dependencies recorded in issue135 comment7626776856.
- Full Learning feature is already user-authorized; runtime work requires normal ownership/contracts/integration, not another approval gate.
- Preserve existing shared tooling and paused-owner responsibilities; separate persistence follow-up stays in Learning-owned paths.

## Notes for the reviewer
- Root runner does not enroll Learning; separate GOWORK=off module checks/race/vet reran PASS after develop sync (fresh after e0cca3ab sync; tests/race/vet PASS). Codex1/2 must coordinate workspace/CI enrollment.
- First concurrent baseline saw an empty newly created change folder; moved aside and clean-base rerun passed. No genuine baseline failure.
- Existing frontend lint/OpenSpec informational notices remain; no new runtime acceptance or deployment is claimed.
