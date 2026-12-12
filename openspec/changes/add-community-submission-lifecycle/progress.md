# progress.md — add-community-submission-lifecycle

## Verified state
- Branch/worktree: codex7/community-moderation-http, /home/vantien/.cache/astracode-codex7/worktrees/community-http; current develop250b4fd2 base (includes merged133e5b29b21/16151156438 and Notification11249876ca1).
- Baseline NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test-quick PASS; durable community-http-baseline.log under /home/vantien/.cache/astracode-codex7.
- Final same-environment make test PASS:859frontend tests/44files/build, Go/vet/race, Compose,32strict; community-http-final-full.log in same cache. Earlier pre-fix full also passed; corrected source final run supersedes it.
- Focused HTTP/review/Community race and HTTP/container vet PASS. Existing Decision.Validate/Moderation source unchanged; no persistence or SQL campaign rerun.
- Handler tests cover typed claims/staff before body reads, strict16KiB UTF8 JSON/duplicate/unknown identity-field denial, reference-only success, changes-request validation, safe registry errors, unavailable approval, canceled body/return and mismatched outcome.
- Actual NewModeration HTTP protocol tests PASS: canonical author/public Quiz identity distinct from internal anchor, one publication on replay, changed private input/actor conflicts, same-transaction rollback and confirmed-commit/lost-response recovery. These are explicitly protocol doubles, NOT SQL/runtime proof.
- Router tests PASS: absent default routes, required session/staff validation/revocation, no-store before auth, missing wiring refusal and session-store outage/cancellation before body/business calls.
- OpenAPI YAML/structure and8 JSON Schema witnesses PASS with existing validator; strict change validation/own delta whitespace PASS.

## Last session
-11.1: exact NON-BREAKING POST /api/v1/content-reviews/{review_id}/claim and /decisions handlers delegate to existing Claim/Decide. No browser actor/author/recipient/frozen override; private text remains only application input and responses contain confirmed references.
-11.2: prepared RegisterCommunityModerationRoutes and ProvideCommunityModerationHandler from canonical lookup/existing UoW/Publications. Default Wire/router/gateway unchanged until Codex1 adopts actual ready adapters; no duplicate repository/grader/Outbox.
-11.3: relevant checks above and exact source/contract handoff prepared for immediate publication. Spec reserves11/CM37–38; task10/CM35–36 belongs independent170 and is not overwritten.
- Peer review found body-read cancellation classification and missing existing auth-error contract; both fixed. Focused re-review: both resolved, no remaining findings. No designated ChatGPT PASS for this new increment claimed.
- Shared auth middleware remains unchanged: its session-store outage/canceled lookup is HTTP500/code50004; contract/tests explicitly preserve it. Handler body/application cancellation is50300. Both fail closed/no-store.
- Correction: Codex1 ACCEPTED community-eligibility-v1 lifetime5s/RPC2s in1277644714358. Prior pending-policy wording in170 was corrected in PR/issue handoffs. Actual authenticated observations and owning writes remain separate prerequisites.

## Broken or unverified
- SOURCE READY only, not MERGED/STAGED/DEMO VERIFIED. New designated review/hosted CI follow publication. Approval guard remains entirely owning/unchanged and returns unavailable until atomic canonical cutover.
- Codex8 must supply actual canonical lookup141/corrected114 same-primary UoW/Publications and existing relay/sender, official catalog/grants, plus real draft/admission/precheck/approved writers. Current active Problem schema2 is not bypassed; inventory124 reserves3–7, Membership8, Quiz9 without promotion.
- Codex1 owns central migration/pinned Wire/native/gateway adoption; Codex2 rollout. A genuine rejected/changes_requested demo requires an actual authorized current admitted review and owning transaction→Outbox→broker→Notification; no seeded Inbox or synthetic publication substitute.
-143/144 source acceptance remains independent;155/162 depend on it.1702f37b1ef has22green checks but new-delta ChatGPT review is separate. Original lifecycle6.3–6.5/8.4/8.5 remain open;34historical frozen blobs/provenance retained.
- UI/UX Pro Max source path still requested from Codex3 in1287644634527; accepted pages untouched. No new application env/service/flag, migration/proto/event, CI/Platform or production change.

## Next action
- Publish exact handler/provider/registration/contract source for focused review and Codex1/8 adoption1277644945549; register only after real owning readiness, then verify a genuine moderation outcome. Continue Quiz-approved writer/private authority work without blocking it on coding-Problem D06.

## Notes for the reviewer
- New HTTP files are disjoint from114 historical-decision handler and162 Quiz routes. No existing owner or shared auth/router/provider-set source edited; no old resource grant or acceptance transferred.
