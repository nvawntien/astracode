# progress.md — integrate-notifications-core

## Verified state
- Branch codex1/pr112-foundation-sync, /var/tmp/codex1-pr112-foundation-sync-20261211; preserved edba4f59 and prior accepted Foundation/native/runtime source. Merged actual develop388e9c12 asaba1e110 without conflicts, preserving Learning/Notification frontend controls and Codex2 GitOps work.
- Final source3427265e: GOTOOLCHAIN=go1.25.8 NODE_OPTIONS=--no-experimental-webstorage make test PASS — Go unit/vet/race,196contract/tooling,853frontend tests/43files+production build,Compose,strict30/30. Log /tmp/codex1-runtime-shutdown-final.log. No unchanged F02/PostgreSQL campaign repeated.
- Auth2/Membership and Notification3/F02 unchanged; frozen00001/00002 and Coordination00004→Delivery00005 preserved. Broad I01–I07 remain unchecked while remaining capabilities/managed criteria are incomplete.

## Last session
- Private Auth recipient runtime92b5166c composes existing handler/use case/reader on a separate verified-mTLS listener with exact caller SPIFFE, dedicated read-only pool2, schema/grant/role validation and bounded admission/deadlines/lifecycle. Public Auth/Membership/JWT/Wire remain unchanged; default-off reads no private credentials.
- Fixed actual schema-resolution review finding: private pgx connections pin pg_catalog,public and remove DSN options overrides. Conflicting/excluded-path tests PASS; independent technical finding closure, not designated ChatGPT approval.
- Code2 explicitly allocated generator/routes+builder source in Issue94comment7644311386. Implementedb90ccb0f default-off mTLS Notification cluster/fourJWT/ticketSSE routes and default-false Next.js builder ARG/ENV. No independently modified GitOps/publication/CI file.
- Focused2profile tests,50legacy route parity and14exact-expiry Lua cases PASS; actual pinned Envoy dev/prod config validation PASS network-none with synthetic credentials removed, not live forwarding. Canonical50-route bootstraps unchanged.
- Both pinned-grpc shutdown defects actually reproduced: pending TLS and disconnected ignoring-context handler tests FAIL3s before correction.3427265e bounds handshakes1s, rejects new admissions during stop, drains owned calls2s then directly stops transports; both regressions and focused race PASS. Independent technical closure, not formal review.
- Focused Auth/private/config/role/registration/deadline/lifecycle and Inbox/Realtime regression/race tests PASS; reduced pkg+Auth image-workspace tests/build PASS. Initial standalone GOWORK=off Auth probe failed on existing standalone manifest; no standalone PASS or unrelated module rewrite claimed.
- Existing Inbox/Realtime composition reused; fail-closed command startup regressions cover missing/bad TLS/CA/signing/Redis config. No new framework, supervisor or fixture runner.

## Broken or unverified
- Exact integrated-head ChatGPT PASS and applicable new hostedCI pending. Prior edba hosted checks green are not new-head acceptance. No merged/staged/demo claim.
- Directory remains unregistered until owning Auth00003 promotion/startup/grants; Email/Digest/Reminder workers disabled. Code9 PR102a2e7c080→1089d5fb87f review/order remain separate; accepted SQL0597691a retained unchanged.
- Code2 must provision actual Secret references/certificates/probe/private Service/profile/publication opt-in; source names/mounts are in the existing consolidated Issue94comment7623657074. Runtime-only frontend env cannot enable the compiled bundle.
- Codex7/8 must supply the existing real business-event consumer path; Codex3 owns actual staging Inbox/read/count/pagination/SSE/reconnect/account-switch smoke after Code2 activation. Fixtures/config validation are not this product demonstration.

## Next action
- Publish current head on PR112 and request focused designated ChatGPT review of new source plus outstanding edba probe/adoption review; preserve unchanged accepted verdicts. Merge only after genuine exact-head PASS/current CI/compatible integration under owner authorization.
- Code2 consumes single deployment handoff; continue independent Directory/SMTP/remaining capability adoption with their active owners. No full Notification completion inferred from minimum runtime source.

## Notes for reviewer
- No new migration, independent Platform/CI/CD/GitOps edit, Azure operation, S3 activation, infrastructure benchmark or credential disclosure. Source ready for review, merged, staged and demo verified remain separate states.

## Practice composition successor
- Isolated Codex1 successor of authoritative182/53a58cb2, merged accepted develop544521e8 through917b7bec, preserving closed LearningTask2.1 and original owner recovery notes. Baseline make test-quick PASS40/40 strict; no old source acceptance reopened.
- Added only services/submission/internal/container/practice.go and practice_test.go: existing owning Practice/normal Judge/result/Outbox composition without live Contest authorities or lane. No business writer, event, SQL schema, public endpoint or startup flag changed. Existing normal relay remains installed; existing result consumer/handler replacement is boot-only and mutually exclusive with Contest.
- Focused TestPracticeCredit/TestContestBoot PASS; full container race PASS2.661s; container vet PASS. Tests use denying metadata and existing SQL-driver doubles, prove no boot storage/broker I/O, preserve components on rejected configuration, reject Contest requests before Practice dependencies, and fail closed on unavailable owning metadata. They do not establish real Practice effects or staged acceptance. Initial test-only error-symbol typo corrected before passing compilation; original compile log retained.
- Secure fixture blocker resolved by actual owner9 Auth API proof94/7650606993; Code1 distributed existing secure procedure, never read or exposed credential values. No additional fixture mechanism.
- Parent182/195 designated source acceptance, official migrations/grants/version/registry cutover and authenticated native bindings remain pending; no production activation or Learning credit claimed.
