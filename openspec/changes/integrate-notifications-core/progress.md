# progress.md — integrate-notifications-core

## Verified state
- Existing204 native follow-up only. Owning Auth D01f3c13290 is already present in parent204efff8113; no duplicate eligibility implementation. No new PR, public Auth/Membership/router/gateway/migration/CI/AI/production change.
- Native mapping0d371b80 and private registration314f714b are implemented on isolated codex1/community-native-auth. Parent compatibility correction preserves original explicit Email+Directory constructor behavior; runtime Directory selection remains unsupported/off.
- Source requires genuine focused review on final204 adoption; no designated PASS, merged, staged or demo claim. Prior shared200/ADR201/LearningTask2.1 acceptance stays closed. Existing207 scopedPASS is unrelated to this source.

## Last session
- Added NON-BREAKING proto/generated ReviewAccountService ObserveAccount, thin existing-usecase Auth handler and verified-mTLS Problem authority client. Exact four canonical UUIDs/Purpose/original binding preserved; protobuf seconds+nanos time, negative observations distinct from errors,2s/earlier deadline. Caller identity checked before payload/source; no TLS/incorrect verified caller fail closed.
- Existing private Auth listener/lifecycle/admission reused. Default-off reads no credentials; review-account works independently of Email, email-recipient remains, explicit combined selection supported. Dedicated Review read-only pool2 does not share public/Email/history capacity. Optional typed handler avoids a second listener/framework.
- New exact env names AUTH_PRIVATE_REVIEW_DATABASE_URL/AUTH_PRIVATE_PROBLEM_URI plus existing common AUTH_PRIVATE_LISTEN_ADDRESS/TLS_CERT_FILE/TLS_KEY_FILE/CLIENT_CA_FILE. Review-only does not read Email credentials. Startup verifies current Auth schema2, effective narrow column/Goose grants and non-owning/non-elevated/no-mailbox/no-write role; default PUBLIC TEMP must be revoked by authorized operator, no runtime DDL.
- Actual Go1.25.8 focused handler/client tests and pinned regeneration PASS in delegated0d source. Registration focused tests/race/vet PASS in314. Parent follow-up actual Auth private server/handler/container race PASS6.155s/5.108s/1.080s and Problem client race PASS3.039s. Tests cover generated real mTLS calls, identity-before-payload, bound requests/time precision, fail-closed config, service selection, cancellation/lifecycle and SQLMock startup checks.
- New role/grant queries and real runtime pool isolation have NOT been verified on actual PostgreSQL. No database campaign, infrastructure or deployment was executed. SQLMock is not actual SQL acceptance. Owning D01 provider PG proof remains scoped to Code9's prior source, not these new runtime checks.

## Broken or unverified
- Actual restricted-role SQL/transport operational acceptance, final owning source review/CI and approved native cutover remain. Public-facing Problem provider/Wire uses this client only after actual Auth private readiness and Submission solve authority are ready; no permissive fallback.
- Exact constructor NewAuthReviewAccount(target,*tls.Config) validates verified Auth roots/name/client credentials and exposes existing outbound.ReviewAccountAuthority. Parent source must Close it through existing lifecycle. No role/user data is logged or published.

## Next action
- Hand off isolated commits to Codex7 for existing204 selective adoption and focused source review; Codex1 retains final native/Wire/schema integration. Codex2 gets exact configuration/grant requirements before activation. No new PR or broad verification campaign.
- Existing177 has genuine production PASS11451d31; fixture-onlyf88ceb5e23CI green, final narrow review pending. Keep accepted SQL/Kafka and separate207 scope intact. Owner3/4 browser and actual producer-to-Inbox/Learning credit acceptance remain separate.
