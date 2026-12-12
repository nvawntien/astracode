# progress.md — add-community-submission-lifecycle

## Verified state
- Existing204 continues on owning199c1071f75. Original198/199/194/181 writers remain unchanged;13 admission source74c084fb and original SMTP failure evidence retained.
- Problem baseline and relevant Community/HTTP/container/postgres tests/race/vet PASS. New authoring groups cover immutable draft/verified owner, precheck-after-admission, uncertain precheck retry without new admission/RPC, cancellation, strict JSON/reference-only output, spoofed header denial before body read, session retirement/no-store/default-off, canonical owner/revision denial and explicit provider dependencies/policy.
- Change/all-strict validation PASS39items; quiz-authoring-strict.log; own whitespace PASS.
- Full repository check remains RED: TestSMTPAdapter/paused_child/data_deadline smtp_test.go:530 child never reached relay. Original quiz-submission-final-full.log preserved; owner1077650473386. No unchanged full rerun while awaiting Codex9 correction.

## Last session
-14.1: actual198 draft Save plus199 submission and194 post-commit structural precheck now have contributor HTTP handlers and one-primary provider. Submit returns review reference only after both commands confirm; all retry IDs remain stable. No SQL copied or publication bypass.
- NON-BREAKING PUT /quizzes/{quiz_id}/draft and POST /quizzes/{quiz_id}/reviews documented in contracts/quiz-authoring.md. Typed verified actor only, strict128KiB JSON, immutable validator, no-store, no private feedback; configured policy5s with existing2s owner RPC bounds.
- Default Wire/gateway unchanged; Codex1 selects registration only after real authority/schema/grants/relay readiness. Existing162 same-primary moderation boundary and Quiz evaluation preserved.
- Normal synthetic User/Moderator sessions are approved/verified94/7650606993. Secure procedure consumed; no account setup/reverification requested or credential values read/output. Staging business demo awaits owning route deployment.
- Shared core200/ADR201 are now merged per1277650689011; adopt current accepted main without re-auditing core. Remaining shared README compatibility is coordinated with Codex1, not silently overwritten.

## Broken or unverified
- SOURCE READY runtime consumer, not MERGED/STAGED/DEMO VERIFIED. Existing204/162 new deltas need focused exact-head review/current CI; parent source acceptance remains independent.
- Codex9 D01 implementation is in progress1277650720410; Codex1 owns real account/Submission native mapping, official124 schema/grants/registration/relay. No runtime test authority or session forging.
-8.4/8.5 and Quiz7.2 remain OPEN; browser acceptance belongs Codex3 after actual rollout.195 recovery constructor/cutover instructions remain1357650510601. External Email disabled; no AI work.

## Next action
- Resolve accepted-main shared README adoption with Codex1, publish existing204 successor and focused review; integrate actual Auth/SMTP owning corrections when provided, then run full verification and real supported-API staging journey.

## Notes for the reviewer
- New runtime source reuses owning stores/transactions. Focused doubles/SQLmock are software evidence only; no new live-PG or staging result claimed. No new PR, schema/event/env/CI/Platform change.
