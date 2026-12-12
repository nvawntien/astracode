# progress.md — integrate-notifications-core

## Verified state
- Active branch codex1/pr112-foundation-sync, worktree /var/tmp/codex1-pr112-foundation-sync-20261211; preserved published edba4f59 and prior Foundation/native/runtime acceptance. All hosted checks for edba4f59 SUCCESS; no newer ChatGPT merge PASS inferred.
- Auth schema2/Membership and Notification schema3/F02 unchanged; frozen00001/00002 and Coordination00004/Delivery00005 allocations preserved. Broad I01–I07 remain unchecked while dependencies/managed acceptance remain incomplete.

## Last session
- Implemented default-off private Auth recipient listener composition using existing generated handler/use case/reader; no public API/Wire/JWT/Membership change. Dedicated mTLS listener, bounded admission/deadline/shutdown, separate read-only pool2, owning schema/grant checks and separate non-super/non-BYPASSRLS/non-public-member role.
- Fixed actual peer finding: unqualified accepted reader could resolve a different schema. Every private connection now pins pg_catalog,public and removes DSN options overrides; conflicting/excluded search-path regressions PASS. Focused independent technical delta closure, not designated ChatGPT/formal merge approval.
- Auth main attaches private lifecycle, readiness and failure shutdown. Recipient opt-in is independent of unpromoted Directory00003 and all Notification workers. Directory remains unregistered, not falsely complete.
- Existing enabled Inbox/Realtime composition reused unchanged. Added fail-closed command-startup regressions for missing/bad TLS/CA/signing/Redis config; no new framework/runner or repeated F02 SQL campaign.
- Focused workspace Auth/container/server, existing Inbox/Realtime HTTP/use-case/trust tests and race checks PASS; actual loopback mTLS authorized/wrong-identity/missing/untrusted-client, private-only registration, pre-start/idempotent shutdown, admission/deadline regressions PASS. Vet and make test-quick PASS; final integrated full verification follows current-develop sync.
- Auth standalone GOWORK=off probe failed on pre-existing incomplete standalone dependency manifest; owning image uses pkg+Auth workspace. Reduced pkg+Auth image-workspace tests/build PASS; no standalone PASS claimed or unrelated module rewrite.

## Broken or unverified
- New exact-head ChatGPT review/hosted CI and final integrated full verification pending. No merge/staging/demo claim.
- Auth Directory00003 promotion/startup/grants remain separate; Email/Digest/Reminder disabled. Code9 now hands off PR102a2e7c080 /1089d5fb87f, independent review/order remain theirs; prior accepted SQL0597691a retained unchanged.
- Envoy inventory/generator has no Notification upstream. Codex2 coordinated TLS cluster/routes request Issue94comment7644171541; no overlapping GitOps/cloud edit by Codex1.
- website/Dockerfile lacks builder ARG/ENV for NEXT_PUBLIC_NOTIFICATIONS_ENABLED; exact two-line correction requested from Codex2/3 in94comment7644215937. Runtime injection cannot enable browser bundle.
- Actual Secret names/mounts and gateway/probe activation remain Codex2-owned. Real business-event consumer handoff requested from Codex7/8; SQL seeds/mocks are not final browser acceptance.

## Next action
- Synchronize current develop, run required full make test/strict validation and publish exact-source review request on PR112.
- Maintain the single consolidated deployment handoff94comment7623657074 with actual listener/config/activation requirements; source-ready, merged, staged and demo-verified remain distinct.

## Notes for reviewer
- No new migration, platform/CI/CD/GitOps modification, Azure operation, S3 activation, infrastructure benchmark, credential disclosure or repeated unchanged accepted review/SQL campaign.
