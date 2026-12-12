# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-http-runtime, codex4-learning-runtime; PR151 correction delta from reviewed45873510, synchronized with develop79062a97. PR150 exact4e88845b PASS recorded and independently merged a7a3aecb; accepted content bytes unchanged.
- Recovered baseline make test-quick PASS; /tmp/codex4-learning-review-baseline-recovered.log. The prior daemon-interrupted run was rerun, not treated as success.
- Final Go1.25.8 make test PASS:748website tests/33files/build, existing Go/vet/race/Compose/OpenSpec29; /tmp/codex4-learning-review-root-final.log. Root runner still does not enroll Learning.
- Actual standalone PostgreSQL runner/full-module race PASS, zero skips: eight scenario groups including five expiry-lock subcases; /tmp/codex4-learning-review-postgres-final.log. Standalone vet, gofmt and diffcheck PASS.
- Formal OpenAPI0.7.2 and strict all OpenSpec PASS; /tmp/codex4-learning-review-openapi-final.log and /tmp/codex4-learning-review-openspec-final.log.
- R01: TestLearningPostgres/EntitlementSampledAfterAdvisoryLockAcrossExpiry PASS for Read/ReadNode/Continue/Catalog/MarkReading; confirms no clock sample before actual advisory lock, teaser-only access and no reading mutation at expiry.
- R01 red proof: temporary official Go overlay restoring pre-lock sampling fails the real PostgreSQL regression as expected; /tmp/codex4-learning-r01-red-proof.log. Tracked source was never replaced.
- R02: TestStrictJSONDefinitionsRejectBeforeTransaction, FollowRejectBeforeTransaction, UpdateAllowsOmittedOrMatchingID and ReadingRejectsBeforeTransaction PASS; zero transaction/write attempts and unchanged state for invalid shapes. Original-decoder red proof recorded by worker.
- R03: TestAuthoringRejectsInvalidIdentifiersBeforeWrites, TestAuthoringAcceptsBoundedURLSafeIdentifiers, TestIdentifierRuleDoesNotRestrictExternalIdentities and TestBoundedIdentifiersRoundTripThroughHTTPPaths PASS.
- Tasks1.1–1.7,3.1–3.5 and4.1–4.3 complete (15/18); original2.1–2.3 remain unchecked.

## Last session
- Recorded the supplied PR150 PASS and PR151 REQUEST CHANGES separately; no formal GitHub review or new PASS fabricated. PR150 merged without waiting for151.
- R01 passes a trusted clock function through HTTP/application; TrackAccess samples it only inside the owning transaction after its lock. Existing deterministic tests use fixed clock functions; locking/persistence design unchanged.
- R02 adds small DTO-specific exact-key/duplicate/null checks before typed decoding, including nested fields/elements, plus explicit update-id presence. Body budget, single value and safe envelope preserved; no new framework/dependency.
- R03 validates local roadmap/node IDs with1..64ASCII ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ before authoring writes. OpenAPI LocalIdentifier matches; external practice/owner IDs unchanged. Tests cover rejected writes and valid mixed-case/64character path round trips.
- Independent Codex focused delta audit found no material findings; this is not designated ChatGPT PASS. Accepted catalog/projection/ownership logic, TLS composition, PostgreSQL implementation and migration candidate remain unchanged except trusted clock sampling.

## Broken or unverified
- New correction head still requires focused exact-head ChatGPT review and hosted CI; original45873510 verdict is REQUEST CHANGES.
- No allocated Learning migration/module enrollment, actual gateway/runtime registration, live metadata/events/backfill/corrections/outbox or deployed acceptance. Candidate remains unnumbered. Client PR154 is Codex3-owned; its source is not taken over.

## Next action
- Publish correction head on151 and request review only of R01–R03 delta; do not repeat150reading review.
- Coordinate final DTO/identifier contract with Codex3 in135. Codex1 retains allocation/enrollment, Codex2 deployment/gateway, Codex7 Quiz/backfill, Codex8 metadata/history/Outbox. No activation or owner takeover.

## Notes for reviewer
- All actual changes stay within services/learning and its own change folder; regular develop sync imports already-accepted platform work without authoring shared configuration.
- Fixture containers/anonymous volumes are removed by existing runner. No new environment variables, migration allocation, service, validation/locking framework or infrastructure benchmark.
