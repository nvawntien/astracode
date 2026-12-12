# progress.md — add-quizzes

## Verified state
- PR133 account/session correction MERGED e5b29b21; PR143 reviewed01457ee7 MERGED56ad46b1. Reviewed evaluator/client/HTTP provenance retained.
- PR155 has explicit focused integration PASS at05971bfd08664cd3c8f972d6fcbbf5a059ffb79a. Normal current develop integration resolves only this progress file; all reviewed page/sign-in/verified entitlement source/test blobs remain unchanged.
- Current full NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS: Go tests/vet/race, frontend tests/build, Compose and35strict. Evidence /home/vantien/.cache/astracode-codex7/quiz-page-current-full.log. Earlier757test/30strict full also passed; current result supersedes it.
- Focused Quiz HTTP/application race and vet PASS. Prior9 page/practice tests, typecheck/format/scoped lint PASS; current full run includes account-switch and page regressions.
- Parent143 current full PASS912frontend/47files/35strict; exact combined178+143 HTTP/Community/Quiz/container race/vet PASS. Newly merged Auth165/185 user/current-account/profile race/vet PASS.

## Last session
- Normal merge incorporates actual143/178 and Auth165/185 without source conflicts or changing reviewed155 implementation. Both accepted parent review dispositions remain independent.
- Page uses AppShell and existing sign-in return; typed Claims.PremiumUntil propagates through existing Quiz actor, never raw browser header authority. DSA containment remains enforced for staff and entitled users.
- Community170 admission observations/locked recheck and structural Quiz validator MERGED ddc6130f;178 moderation commands MERGED bda2743b. Eligibility policy community-eligibility-v1 accepted5s/RPC2s.

## Broken or unverified
- SOURCE READY page only until current hosted checks/compatibility integration. No active Quiz API/schema/relay or genuine publication/answer demo inferred from fetch fixtures.
-144 inspected Quiz evaluation seam PASS does not approve inherited shared Outbox/lifecycle. Current develop lacks pkg/outbox; central adoption request1277646712173 remains concrete prerequisite to144/162 native composition.
- Codex8 owns real draft/admission/precheck/approval writers and persistence. Codex1 owns official schema/grants/provider/pinned Wire/gateway, Codex2 deployment. Actual bound observations remain required, no permissive replacement.
- Original runtime acceptance stays open. No STAGED/DEMO VERIFIED claim; existing unrelated lint warnings unchanged.

## Next action
- Confirm current required CI and unchanged reviewed source, merge through authorized workflow; consume actual owning publication/native readiness and execute real moderator-to-learner Quiz journey. Recovery1919921b2b9 contract handed1357646891844; implementation remains owning dependency.

## Notes for the reviewer
- No new env/service/flag/migration/event, CI/Platform or production change. Source PASS is not runtime acceptance. All contributor ancestry retained by normal merges.
