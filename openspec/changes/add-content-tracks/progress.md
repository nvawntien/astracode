# progress.md — add-content-tracks

## Verified state
- Base a395294d89933c96354ab38512609b1d08178a39; approved proposal cc6b7858038268dcf0e8ee9497e82e8d33c94c56, independent Gate 1 Round 3 PASS accepted by Orchestrator. G1-01–07 resolved; implementation authorized.
- Task 1.1 complete: clean baseline `GOTOOLCHAIN=go1.25.8 make test-quick` and strict change validation passed; dependencies/handoff reconciled; reproducible protobuf versions/output verified (review-gate1-round3.md).

- Task 1.2 complete: `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./contenttrack ./schema)` PASS; `GOTOOLCHAIN=go1.25.8 make test-db` PASS all three required suites without skips; `scripts/test-content-tracks-migration.sh` PASS fresh/existing preservation, CHECKs, repeat/failure rollback, guarded down and old-writer omission. Initial fixture readiness race corrected from init socket to TCP; rerun passed.

- Task 2.1 complete: Problem admin use-case/DTO/HTTP suites PASS, including TestUpdateAuthorizationBeforeTrackConflict, TestPremiumCreateAndMutationsDeniedAllRoles, TestPremiumPackageMutationsNeverStageOrDelete and TestTrackJSONPresenceAndExactValidation; `make test-db` PASS all three suites without skips after authoring guards. Logs /tmp/m103-track-authoring.log, /tmp/m103-authoring-http.log, /tmp/m103-task21-db.log.

- Task 2.2 complete: Problem `go test ./...` PASS; TestTrackQueryExactAndSingle validates omitted/exact/repeated/empty/unsupported inputs at HTTP; dedicated TestContentTrackPostgresAccessMatrix PASS without skip for combined pre-pagination predicates, timestamp ties, inactive tags, premium public/User/staff visibility, invalid classifications and atomic authorization-before-conflict. Runner isolates premium/corrupt rows to an enrolled disposable schema. Initial fixture Published state corrected explicitly after GORM creation.

- Task 2.3 complete: `go test -race ./internal/application/usecase/problem ./internal/adapter/outbound/cache` PASS, including TestMetadataTrackCacheMatrix, TestMissingCacheTrackReloadsCanonicalDSA, TestCacheOutageCannotAuthorizePremium, TestCacheV2TrackIsMandatory and existing timeout/singleflight/cancellation/role matrices; strict Track projection added.

- Task 3.1 complete: established protoc generation adds response field 6; Problem gRPC and Submission module suites PASS. Submission targeted `go test -race` user/adapter/result/admin PASS, including TestPremiumAdmissionHasNoExecutionOrDurableEffects and TestMetadataMixedVersionClassification (empty/unknown→503, premium→404, DSA success), existing deadlines/outbox/AttemptID/rejudge. Logs /tmp/m103-admission-final.log, /tmp/m103-submission-tests.log, /tmp/m103-grpc-tests.log.

- Task 3.2 complete: website typecheck and all 626 tests/25 files PASS (new rendered premium Hidden/Published list/detail restrictions, preserved DSA controls and track selection/page reset). Formal draft+implemented OpenAPI validation and 26 schema fixtures PASS via scripts/check-content-track-contracts.py; gateway generation/route parity PASS. Initial JSX/type and inconsistent pagination fixture issues corrected before successful rerun; no failed run claimed as passing.

## Last session
- PR #84 draft 491862d; #88 draft 692b939; #89 draft b96d7e6 inspected. Preserve Problem-only schema advance and Submission/outbox boundaries; no unapproved integration.

## Broken or unverified
- Tasks 4.1–4.3 pending implementation and named access-matrix evidence. No feature completion claimed.

## Next action
- Task 4.1 integrated acceptance and cutover evidence. No merge/deploy/archive; independent Gate 2 required.
