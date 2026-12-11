# progress.md — integrate-notifications-core

## Verified state
- Authoritative PR112 frontend51f4da9e preserved; current owning SQL/runtime continuation codex1/notification-first-slice-sql at96d9e958. I01–I07 remain0/7: minimum slice is not all-feature acceptance.
- Reviewed18Inbox/Realtime runtime files adopted by dc421b26 with provenance from19a5ad50/97b1ae91; no whole child merge/schema overwrite. Existing joint test plus seed helpers adopted.
- Verified Foundation schema3/startup/migration00003/fixture grants reused unchanged from52b1250e in ea2cb3f2;00001/00002 frozen, Coordination00004/Delivery00005 reserved. Foundation F02 owning correction9/9 at PR95; F-READY remains null.

## Last session
- Actual local SQL/TLS TestInboxRealtimeCommittedFlow PASS at8f1f1d8f:6.06s test/12.867462s fixture, container removed/absence verified. Tests real SQL/list/count/read/ticket/SSE/reconnect/foreign-owner/revocation with synthetic gateway claims and revocation double, not Envoy/browser/live Redis acceptance.
- Earlier SQL/TLS failures traced to fixture requiring no-store for successful SSE, contrary to accepted RESTr1 no-cache,no-transform. Changed only that assertion and safe header diagnostics; accepted runtime policy unchanged.
- One separate invocation stopped at foreign-fixture preflight before container request; no uncertainty/cleanup obligation. All prior failures remain recorded; no old hosted grant replay.
- Runtime3b72a7e0 adopted as96d9e958: existing five handlers/stores/hub, real Auth Redis cutoff adapter, dedicated ticket signing, mandatory verified-client TLS, startup/schema gate and shutdown. No duplicate business implementation.
- Active independent focused runtime source3b72a7e0 PASS, no findings; Go1.25.8 Notification unit/vet/race/build and validators PASS. Combined source96d9e958 GOTOOLCHAIN=go1.25.8 NODE_OPTIONS=--no-experimental-webstorage make test PASS (151contract/tooling tests,757frontend/build,strict23/23).
- Existing frontend flag NEXT_PUBLIC_NOTIFICATIONS_ENABLED must be set before build; defaults off. Codex3 frontend51f4da9e hosted20success/1conditional skip and strict PASS preserved.

## Broken or unverified
- Public gateway/upstream/certificate and enabled TLS health-probe provisioning remain Codex2-owned (Issue94 comment7624212143); no gateway registration/Envoy acceptance yet.
- Mandatory runtime variables and exact NON-BREAKING RESTr1 route/TLS handoff updated in existing Issue94 comment7623657074. Other capabilities remain unregistered; no full Notification completion/activation claim.
- Managed grantdb6e41d0 actual13SQLcases PASS and independently reviewed; release/smoke/profile adoption adf3700f remains Codex2-owned.
- Email private native/security/SMTP/physical delivery, Digest count/directory/Coordination and Contest dependencies remain separately blocked. Digest eb97e4f6 accepted for selective adoption, not whole PR126; Codex7 continues Community/Quiz.
- Required eligible formal/cross-tool/last-push review, exact-head CI, protected merge/staging/archive and F-READY remain separate. No deployment/tag/production action.

## Next action
- Publish verified source increments on existing PR112 for focused review/CI, preserving latest remote head without force push.
- Codex2 adopts verified managed grant and secure gateway/probe/configuration; then actual owning Envoy/browser smoke can establish activation readiness.
- Continue remaining capabilities independently using existing implementations/contracts; do not import member ledgers or repeat accepted unchanged tests/reviews.

## Notes for reviewer
- Actual SQL/TLS receipt: /tmp/codex1-inbox-realtime-available-zfltc6nn. Scoped synthetic claims/revocations do not establish real gateway/browser/capacity or full lifecycle acceptance.
