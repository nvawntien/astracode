# progress.md — add-community-submission-lifecycle

## Verified state
- Consumer branch codex7/quiz-submission-integration starts at owning199c1071f75 with original contributor provenance. No owning draft/admission/precheck/approval/recovery source edited.
- Baseline owning Problem module Go1.25.8 go test ./... PASS; quiz-submission-baseline.log under /home/vantien/.cache/astracode-codex7. Earlier current-develop/integrated162 full PASS915frontend/48files/Go/race/vet/39strict remains separate evidence, not this new delta's full check.
- Focused TestQuizSubmission* and TestCommunityQuizAdmissionsUsesOwningRecoveryBeforeRPC PASS: original observation/expiry forwarding, uncertain commit then primary replay without owner RPC, denied/incomplete authorities, invalid actor/IDs, changed revision, missing policy, canceled/mismatched recovery and sanitized actual owning recovery failure.

## Last session
-13.1 adds QuizSubmission.Submit and a narrow CommunityQuizAdmissions adapter over actual199 FindQuizAdmission/NewQuizAdmissionLookup/AdmitQuiz. No new SQL, status/count logic, transaction, reservation or Outbox producer.
- Recover before new observations; original six IDs remain retry identity. New requests reuse existing authority orchestration and pass full original evidence to owning locked recheck. Canceled/ambiguous writes expose no success.
- This confirms admission only; actual194 precheck is separate and automatic caller integration/runtime remain open. No new HTTP route or source acceptance of parent199 inferred.

## Broken or unverified
- SOURCE READY consumer pending final race/vet/full/OpenSpec/current CI and designated focused review. Task8.4/8.5 and Quiz7.2 remain OPEN; no STAGED/DEMO VERIFIED claim.
- Codex9 real bound account observations and Codex1 authenticated account/Submission139 bindings, official schema/grants/registration/relay remain necessary. No test authority used in production composition.
- Provider162 new sourceb06360ec/head594f15fe is separately handed off1277650371861 and reviewed162source4b24e747 preserved. Recovery195 is now implemented source, awaiting its own review/native cutover; do not repeat historical missing-reader claims.

## Next action
- Complete focused/full verification, publish a small stacked consumer PR with exact dependencies/source, and connect actual authority/native callables when their owners provide them.

## Notes for the reviewer
- New source is bounded application orchestration plus owning API adapter; protocol doubles and SQLmock are not actual authority, database or demo acceptance. Parent owning PG evidence retained without duplicate campaign.
