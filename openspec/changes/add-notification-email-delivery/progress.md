# progress.md — add-notification-email-delivery

## Verified state
- Codex9 PR108 starts from016e6bc2. Actual ChatGPT PASS for focused SMTP4139c3e1..016e6bc2 recorded in PR1087625023499; whole-PR merge HOLD remains. Prior SMTP/process/schema2 SQL evidence preserved.
- Auth baseline quick/full PASS preserved. Current-develop integrated make test PASS:748 website tests/33files,typecheck/build,Go unit/vet/race,contracts/lifecycle,Compose,strict29/29. Source/fixture scope is not managed activation.
- Coordinated exact native092663dc proto/generated files adopted unchanged; scoped --set auth-email --check PASS. Existing Auth recipient domain/usecase/reader/tests reused byte-identically, not reimplemented.

## Last session
- Implemented allocated NEW Notification AuthEmailRecipient client: existing pkg/grpc factory, explicit verified Auth CA/name + Notification client cert, TLS>=1.2, configured retry disabled,2s/earlier deadline, single application RPC, bounded messages and strict oneof/mailbox checks. No cache/raw errors/PII logging.
- Implemented isolated Auth EmailRecipientHandler using the existing usecase. Verified-chain LEAF SPIFFE identity precedes payload; unverified/wrong workload denied, current eligibility reused, context/error/capacity statuses sanitized. No public server/listener registration.
- Focused client/server unit/race/vet and actual synthetic mutual-TLS generated-client calls PASS: current address/ineligible, unknown/typednil/malformed responses, invalid UUID/mailbox, deadline/cancellation, untrusted/wrong identity, capacity and privacy. Internal static review found no blocking issues; this is not a new ChatGPT verdict.
- Adopted only auth-email manifest/evidence entries from092663dc, preserving other owners. Membership/User/JWT/refresh/public router/container files untouched. New Email SQL test requires strict SchemaVersion and actual VerifySchema(runtime), preparing truthful schema3 verification.
- Foundation95 now merged e0cca3ab. Separate PR102 integration candidate8eb6f117 merges actual schema3 develop; accepted transport/Auth bytes unchanged,CI identical to develop,full checks PASS. Focused integration review requested before authorized merge.
- Allocated shared fixture successor0597691a returned in Issue1077625968102:56 offline tests and BOTH real schema3 Email SQL groups PASS/no skips in17.81s; private guard/catalog/runtime checks and cleanup verified. Canonical successor adopted here, preserving all51 applicable safety tests from both merged branches; unmerged Directory/joint source tests remain with central owner. No new supervisor or promoted migration edit.

## Broken or unverified
- Whole PR108 remains HOLD for PR95→PR102→PR108 reconciliation and focused integrated-candidate ChatGPT review/green CI. Do not interpret prior focused SMTP PASS as approval of this new Auth delta.
- Schema3 Foundation/runtime and latest developfc5aa179 are reconciled without overwriting Membership/GitOps. Preserve00003→Coordination00004→Delivery00005; no candidate migration promoted. Private registration/helper packaging/external recipient remain pending.
- Central private registration, actual certificates/bounded pool/isolation/quota, helper image packaging and authorized external SMTP recipient/configuration remain unprovided. External delivery stays disabled.

## Next action
- Publish this current-develop candidate, run exact-head CI and request focused ChatGPT integration review. Whole-PR HOLD remains; PR102 still needs its exact integration PASS before owner-authorized merge.
- Coordinate central constructors/registration with Codex1 and helper/NOTIFICATION_SMTP_* secret references with Codex2 via Issue107. Membership remains Codex4-owned.

## Notes for reviewer
- Current full log /home/vantien/.cache/astracode-codex9/logs/email-current-develop-full.log; prior Auth full log auth-email-full.log. /tmp quota was resolved by disk-backed task temporary directories, not test changes; receipts/failures preserved.
- No shared port signatures, public routes, session/JWT rules, active migrations, event contracts or platform workflows changed in this Auth increment. D01–D06 remain open pending complete specified readiness; no lifecycle receipt fabricated.
