# progress.md — add-notification-email-delivery

## Verified state
- Codex9 resumed on `codex9/email-final-sprint` from authoritative PR108 `50af1bfaa533c9bcc5608987e0cac25923503b5b`; prior source/review/resource evidence remains in that commit and PR108. D01–D06 remain 0/6; no full feature acceptance.
- Baseline `GOTOOLCHAIN=go1.25.8 make test-quick` PASS (23 strict OpenSpec items).
- Focused Notification Email tests, race and vet PASS; strict child validation and `git diff --check` PASS.
- `GOTOOLCHAIN=go1.25.8 make test` PASS: Go unit/vet/race, benchmark-module software tests, 627 website tests/typecheck/build, permanent contracts/lifecycle, Compose and strict OpenSpec (23/23). Actual Email SQL/SMTP acceptance remains unexecuted.

## Last session
- Implemented the D04 bounded-retry increment in only Email controller/test files: one operation deadline caps primary recovery, current-recipient refresh and retry scheduling at the earlier caller/configured/5-second/next-eligible limit; recipient lookup additionally caps at 2 seconds.
- Recheck cancellation/expiry after recovery and lookup; a dependency returning success after cancellation cannot schedule retry. Expired previous grants remain valid outcome evidence without authorizing a new launch.
- `TestRetryOperationAndRecipientDeadlines` PASS (four limits); `TestRetryCancellationAndExpiryCannotSchedule` PASS (six cancellation/expiry/blocking cases); `TestRetryUsesFreshBudgetAfterPreviousGrantExpires` PASS. Existing accepted/indeterminate/no-resend tests remain passing.
- Go overlay against original controller makes the new deadline/cancellation regressions FAIL as expected, without changing repository source. Focused independent static peer review found no blocking issue; it is not full feature/native/security acceptance.
- Coordinated Codex1/Codex4/Codex5 ownership in Issue94 comments7623577669/7623672155. Codex1 confirmed the two Email files are disjoint in Issue94 comment7623700329; shared native/contract/preparation ownership stays with Codex1.

## Broken or unverified
- Auth-email native set is still draft; exact contract/security disposition and disjoint client/server allocation remain with Codex1 pending Codex4 overlap inspection. No generated contract or private listener is invented.
- Shared SMTP PR102 `3a6e8aed114f02707684fa0aef06a24ccd486a20` implementation/reviews/CI are retained; actual integration/lifecycle and physical SMTP fencing remain incomplete. No live email adapter/composition or external send is claimed.
- Codex1 owns shared image/prefetch/fixture correction and migration allocation. Prior consumed SQL failures48587580523/48596951705 are preserved; no replay, new supervisor, image-pin weakening or SQL acceptance.
- Active Foundation schema2 is unchanged. Repair00003 → Coordination00004 → Delivery00005 are reservations only, not promoted by this increment. No migration or registration/configuration changes.

## Next action
- Publish the bounded correction through existing develop-targeting PR108, observe exact-head CI and request focused review/integration by Codex1.
- Continue D01 and physical transport integration when actual shared native/source/ownership prerequisites arrive; coordinate Reminder with Codex5. KPI work remains behind Email/essential Auth readiness.
- Keep real external delivery disabled until approved private identity, separate SMTP credentials/egress/quota, physical fencing and actual acceptance are ready.

## Notes for the reviewer
- Logs: `/tmp/codex9-email-baseline.log`, `/tmp/codex9-email-full.log`. No task checkbox/receipt is advanced by a partial correction.
- No new env variables, secrets, public APIs/events, routes or deployment changes. Shared CI/platform files, Auth session/JWT behavior and other contributor work are untouched.
