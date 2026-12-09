# progress.md — add-community-submission-lifecycle

## Verified state
- Branch / worktree: `feature/add-community-submission-lifecycle` / `/home/vantien/Projects/go/astracode-problem-review-digest`.
- Base: `93dd209ebc9eef85680711887c3d43d8b678e8b8`; refreshed PR99 `89d202af`, PR100 `d624e577`, PR104 `ad125958`, PR112 `aae00850` match supplied refs.
- Last verify: strict OpenSpec 16/16 PASS; whitespace PASS; permanent event contract `npm test` 206/206 PASS (0 skips, 1.028s).
- Baseline hosted CI48279863163/OpenSpec48279863146 completed successfully at c9768061 before implementation.
- Tasks done: 1.1 exact native adoption/authority; other source written, hosted new-source verification pending.

## Last session
- Goal: implement actual dormant P0 source under Orchestrator approval of c9768061, independent coordinator Gate1 PASS.
- Changed: namespaced domain/application/ports, PostgreSQL snapshot persistence, dormant private adapter, frozen native adoption, tests/candidate/evidence only.
- R01: no digest-time current-author eligibility filter. R02: statement-start plus observation boundaries, database/application clock and cutoff race tests.
- Disjoint subagents wrote domain/application, private adapter, actual SQL test source and concrete lifecycle/Quiz prerequisite scope; no local builds/resources.
- Native provenance and consumer instructions: handoff.md; candidate/all source hashes: source-sha256.txt.

## Broken or unverified
- P0-COUNTS-01 source Apply approved; no implementation self-approval or independent source-review PASS claimed.
- Authoritative Pending/claim/precheck/decision/current-cycle and Quiz persistence do not exist on this base. Baseline counts must remain unavailable.
- Hosted new-source checks pending. Fifteen real PostgreSQL groups and one private-TLS fixture are prepared/unexecuted; ordinary CI compiles but skips them.
- Local `make test-quick`/`make test`, Go builds/tests and all resource fixtures intentionally skipped under Codex1's exclusive shared-host priority.
- OpenSpec CLI warns existing config rules use strings instead of arrays; config left unchanged; strict validation succeeds.

## Next action
- Commit/push integrated source, obtain hosted module test/race/vet evidence, then immutable handoff and focused independent source review.
- Do not touch: PR99/Inbox, member evidence, shared ledgers, released migrations/schema pins, existing listener/gateway, runtime config or Codex1 resources.

## Notes for the reviewer
- Dormant source is implemented; functioning counts remain unavailable. Proposed next business slice is lifecycle-quiz-scope.md.
- Contract approval already exists; do not request duplicate counts-r2 wire approval. No self-approval or B04/B05 completion.
- P1 producers require the existing M1-13 same-transaction enqueue bridge; historical detail remains proposed and needs explicit owning acceptance.
