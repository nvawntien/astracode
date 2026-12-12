# progress.md — add-learning-roadmaps

## Verified state
- Content branch/worktree: feature/learning-content, codex4-learning-content; content source 057ed486, accepted develop e49323c2 merged as ae1a519a; issue #135.
- Prior root baseline: parent GOTOOLCHAIN=go1.25.8 make test PASS on eadc0e69 (698 website tests/28 files/build, existing Go/vet/race/Compose/OpenSpec26); /tmp/codex4-learning-foundation-full.log. This is historical baseline evidence, not a new content-head root run.
- Content baseline: GOTOOLCHAIN=go1.25.8 GOWORK=off go test -count=1 ./... PASS before content edits; /tmp/codex4-learning-content-baseline.log.
- After develop merge, services/learning with GOTOOLCHAIN=go1.25.8 GOWORK=off: go test -count=1 ./internal/content PASS; go test -race -count=1 ./... PASS; go vet ./... PASS. Logs /tmp/codex4-learning-content-publish-{tests,race,vet}.log.
- Strict OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive PASS (29/29); /tmp/codex4-learning-content-publish-openspec.log. git diff --check PASS.
- Task3.4: TestTemplatesValidateAsUnpublishedReadingOnly verifies ordered graphs, stable tracks/IDs, no practice references and reading-only completion; TestTemplatesReturnDetachedDrafts verifies independent edits. Both PASS.
- Editorial review: seven original readings contain explanations, worked examples and self-check reasoning; parent source audit of 057ed486 found no issues. This is not an exact-head ChatGPT PASS.
- Tasks1.1–1.7 remain complete;3.4 complete. Tasks2.1/2.2/2.3 remain unchecked. Numbered migration, events/backfill, runtime/client integration and full feature acceptance remain incomplete.

## Last session
- Added unpublished DSA foundations (arrays/hash maps/two pointers/binary search) and Beyond LeetCode OS basics (processes/threads, virtual memory, synchronization) templates for M2-05/M2-11.
- Content code is byte-identical to 057ed486 after develop merge. Added content-only proposal/delta requirement/task/progress documentation; no canonical specs edited.
- Fresh detached application.Definition drafts; no automatic seeds, owners, practice IDs or solved facts. Empty Practice honestly means reading-only completion.

## Broken or unverified
- M1-12 pilot problems/quizzes and real practice references remain a separately owned content dependency. This increment does not deliver that practice set, live UI or full pilot acceptance.
- HTTP/template selection and actual POST authoring are parent-owned follow-up work, absent from this PR; parent reports both templates exercised in a separate actual PG/HTTP journey, not a test of HTTP source in this PR.
- PostgreSQL fixture tests were not opted into for this content-only verification; previous persistence suite evidence remains in /tmp/codex4-learning-persistence-final.log. No migration/schema change is made here.

## Next action
- Publish the content PR to develop and request normal focused ChatGPT review of its exact head; no review verdict is inferred or self-issued.
- Parent stacks HTTP separately while preserving this content commit. Parent's final HTTP root make test is separate evidence and was still running at this checkpoint; no duplicate broad root build performed here.
- Preserve Codex1/2 shared tooling/migration ownership, Codex7 Quiz, Codex3 client, Codex8 metadata/Outbox; no env, gateway, deployment or producer changes.

## Notes for reviewer
- PR delta is only services/learning/internal/content/**, services/learning/CONTENT.md and content scope/progress inside this existing change folder.
- All templates remain unpublished; staff authorization and existing learner publication/TrackAccess projections must govern future exposure.
