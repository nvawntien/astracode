# progress.md — add-content-tracks

## Verified state
- Base a395294d89933c96354ab38512609b1d08178a39 (unchanged at final fetch); approved proposal cc6b7858038268dcf0e8ee9497e82e8d33c94c56, independent Gate 1 Round 3 PASS accepted by Orchestrator. G1-01–07 resolved; implementation authorized.
- **10/10 tasks complete locally**, named evidence in acceptance.md (A01–A24 and all 70 exact delta scenarios). Independent Gate 2/hosted exact-head review remains separate.
- 1.1: baseline Go1.25.8 test-quick + strict PASS; dependencies/handoff and deterministic protoc 36.1, go plugin 1.36.11, grpc plugin 1.6.2 established; review-gate1-round3.md.
- 1.2: shared parser tests PASS; scripts/test-content-tracks-migration.sh PASS fresh/existing/soft-deleted fingerprints, both CHECKs, repeat/failure rollback, guarded down and old-writer omission; ProblemVersion only advances to 2.
- 2.1: DTO/admin/HTTP matrices and PostgreSQL mutation concurrency PASS; authorization/visibility and premium denial precede conflict; invalid input target-independent. No package staging/deletion on premium denial.
- 2.2: TestContentTrackPostgresAccessMatrix + HTTP query tests PASS filters/count/page/ties, private fields, own/staff/inactive tags, deleted/invalid and premium owner/non-owner visibility.
- 2.3: metadata/cache race tests PASS real/fake cache warm/cold/corrupt/missing/null/unsupported/v1, cancellation, outage, singleflight and per-request role/visibility; v2 strict track.
- 3.1: generated field 6 reproducible; all-role zero execution/durable-effects tests PASS. Real RPC old/new refusal/success and legacy descriptor compatibility PASS; deadlines/outbox/AttemptID/rejudge regressions PASS.
- 3.2: website typecheck/tests PASS; 7 rendered track tests cover both premium states, no actions, DSA controls and page reset. Formal 15-operation OpenAPI + 26 schema assertions PASS; gateway parity PASS.
- 4.1: make test-db PASS four required suites without skips, real PostgreSQL15.6/Redis7.2/HTTP/gRPC/session cutoff and real Submission zero rows/history/detail/tickets/stats; schema/cutover and rollback tests PASS.
- 4.2: codebase/Problem/website/contract docs, integration.md and M1-04 no-gap handoff updated; links/anchors and generation checks PASS.
- 4.3: GOTOOLCHAIN=go1.25.8 make test PASS Go/vet/race/benchmark, 627 website tests/25 files, typecheck/build, Compose, strict OpenSpec 12/12. Formal checks, scope/scenario audit and whitespace against base PASS.
- Extra CI gates: website lint PASS (six existing unrelated warnings), tooling-format PASS; Envoy integration PASS 12 tests with one optional old-gateway comparison skipped; generated bootstrap/route parity PASS.

- Final decoder follow-up: JSON field aliases/duplicate track members and noncanonical/duplicate Redis members now fail closed. TestTrackJSONCannotEraseClassificationThroughAliasesOrDuplicates and cache/DTO/metadata race suites PASS. Full make test and all four no-skip PostgreSQL suites rerun after the correction: PASS; 10/10 restored.

## Last session
- Scoped migration/domain/authoring/catalog/cache/proto/admission/UI implemented and committed incrementally. No shared entitlement, producer, gateway route, Submission migration/wiring/relay or canonical/product spec change.
- Corrected fixture readiness/Hidden/sequence setup and a test import typo; none waived. Earlier failed attempts preserved in acceptance notes; subsequent required runs passed.
- Final parallel inspection: #84 draft 8af49e2406530d5522af4c500427d20924126884 (5/8), #88 draft 692b939829afabf0bf9dc53f8c6893378d4b3e6c, #89 draft planning-only 3df0fbf4fc809284aaa8418d450339b0fce67c05. No imports/other worktree edits. Preserve independent versions and future correlation/outbox integration.

## Broken or unverified
- No known local implementation blocker. Exact-head hosted CI results are recorded separately in PR/final response; no self-approval.
- No managed ingress/drain/deployment executed: local tests prove component/database compatibility, not production fleet readiness. Mandatory closed-ingress/drain/stop cutover remains a release gate; CHECK guards classification, not ignored author intent.
- M1-04 must verify TrackAccess on all primary/secondary/derived paths before removing any guard/CHECK; imported incompatible history blocks release and requires Orchestrator scope. No entitlement readiness claimed.

## Next action
- Independent cross-agent/Gate 2 technical review of PR #87 at final pushed head. STOP before merge/deploy/archive; separate authorization after Gate 2 PASS and exact-head checks.

## Notes for reviewer
- Local logs: /tmp/m103-final-full.log, /tmp/m103-final-db.log, /tmp/m103-migration-evidence.log, /tmp/m103-envoy.log, /tmp/m103-website-ci-extras.log. Required database suites had zero skips.
