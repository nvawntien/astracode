# progress.md — add-learning-roadmaps

## Verified state
- feature/learning-transitions based on 32db1e88 after accepted #175.
- make test-quick passed. Standalone Learning race suite and vet passed (opt-in process and persistence tests skipped). Strict OpenSpec passed.
- TestCompletionTransitions covers reading last, practice last, mixed kinds, indirect prerequisites, shared facts, publication, history isolation and replay.
- TestRevisionIdentity covers cosmetic changes, fresh requirements, removed IDs and roadmap-scoped retirement.
- Disposable PostgreSQL 15.6 smoke applied unnumbered completion-storage.sql over the frozen candidate shape. Verified active and retired key import, one-way retirement, retired key uniqueness, completion replay preserving event ID and duplicate receipt refusal. No official migration or broker traffic.
- Full make test passed (Go 1.25.8, NODE_OPTIONS=--no-experimental-webstorage), including 859 frontend tests, production build, contracts, Compose and strict OpenSpec.

## Last session
- Prepared pure transition and revision checks and unnumbered storage proposal under task 2.2. No runtime wiring, reads, 00001 or permanent events changed.
- Issue #135 records monotonic achievement and internal UUID decisions. Codex8 supplied Submission delivery and recovery semantics.

## Broken or unverified
- Tasks 2.1–2.3 remain open. S2 catalog GET returned 404. Official enrollment, image, gateway sanitization, TLS and staff frontend integration pending.
- Earlier removed IDs without retained marks cannot be recovered from 00001. No retroactive publication inferred.
- Quiz evidence, owner recovery transport, shared Outbox, authenticated Kafka and additive migration agreement pending.

## Next action
- Reconcile draft and grants with Codex1. Integrate both write paths under the owning lock after schema and owner contracts are available.
- Run deployed reading journey independently when S2 bindings and staff UI are live.

## Notes for reviewer
- Requirement changes include reading text except CRLF and outer newlines. Display order, title and supplementary resources are cosmetic.
