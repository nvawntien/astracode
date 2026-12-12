# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-practice-codec, codex4-learning-practice-codec; decoder803e470f synchronized with developa118f50a.
- Accepted150 and151 source preserved;151 exact0bbc8a62 PASS mergedf847f8e1. Prior R01–R03 evidence remains in151; no verdict is reopened or inferred for this increment.
- Decoder module baseline, focused tests (97.9% coverage), full module race and vet PASS; /tmp/codex4-learning-practice-codec-{baseline,tests,race,vet}.log.
- Post-develop full standalone Learning module race and vet PASS; /tmp/codex4-learning-codec-integrated-module.log. PostgreSQL opt-in tests skip without fixture; decoder introduces no persistence changes.
- Tests cover full positive int64 including >2^53/MaxInt64, exact canonical Quiz UUID, all terminal/wrong outcomes, topic/source/key bindings, duplicate/null/missing fields, bounded payloads, compatibility and detached inputs.
- Strict own OpenSpec, gofmt and diffcheck PASS.
- Parent source baseline make test-quick PASS. Final integrated NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS:859frontend/44files/build, Go/vet/race/contracts/Compose/OpenSpec32; /tmp/codex4-learning-codec-integrated-root.log.
- No new full-runtime task is marked complete;2.1/2.2/2.3 remain unchecked.

## Last session
- Added only concrete Submission/Quiz event decoding and deterministic tests; no new dependency or generic event/validation framework.
- Fact.Success reports accepted/correct owner outcome only. It is explicitly not Learning eligibility or proof of authenticated producer delivery.
- Closed source-audit UUID compatibility finding: accept contract-valid UUID casing and normalize event/user/attempt/Quiz identity, preserving exact subject/key transport binding; focused race regression passes.
- Required envelope/type/source/topic/key identity is checked; numeric Problem identity never passes through float64; unknown optional fields remain opaque.
- Documented this bounded partial2.2 increment separately from reading executable PR169 and its own source review.

## Broken or unverified
- Codex8 confirms judged events currently cover Contest associations only, with no approved Learning eligibility or immutable solved-history cursor. Quiz eligibility/history/published refs still need owner confirmation.
- No subscriber, acknowledgement, durable projection effect/receipt, backfill, node-completion Outbox, correction or runtime activation exists in this increment.
- Codex1 retains completion UUID/definition policy, official learning00001 promotion/module enrollment; Codex2 deployment; Codex3 frontend; Codex7/8 owning producers/history/actual published references.
- Source tests do not establish official migration, staging/browser DemoA or full mixed DemoB acceptance. Hosted CI and focused new-head review remain required.

## Next action
- Publish bounded decoder PR and request focused exact-head review; use135 for the concrete owner contract blockers.
- Wire projection/owning transaction/shared Outbox only after approved owner contracts are available. Do not invent eligibility/history APIs, IDs, namespaces or a replacement owner implementation.

## Notes for reviewer
- Permanent event schemas are unchanged. Parser never writes, applies facts, authenticates a broker, acknowledges delivery, logs payloads or enables a process.
- Reviewed content, persistence, HTTP, entitlement clock, strict JSON, routable IDs and gateway composition are unchanged.
