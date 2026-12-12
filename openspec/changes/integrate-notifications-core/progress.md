# progress.md — integrate-notifications-core

## Verified state
- PR112 reviewed4ca18082 received actual owner-supplied ChatGPT PASS, all17required/all applicableCI green, no blocking threads. Merged49876ca199293d728899a9fbc5cb52cfa7aac667 via authorized develop bypass; exact tree matches tested current-develope5b29b21 integrationcbb2654b.
- Compatibility: pkg/Auth/Notification/Submission Go tests and strict31/31 PASS; incoming Problem/Quiz Go tests/frontend typecheck859tests/44files PASS. Prior full853frontend/build/196tooling/Go-vet-race/Compose/strict30 and Foundation SQL preserved. MERGED source, not staged/demo/full lifecycle acceptance.
- Current separate branch codex1/notification-moderation-runtime in /var/tmp/codex1-notification-moderation-runtime-20261212, from49876ca1. Schema/migrations unchanged; Foundation3 and frozen00001/00002/Coordination4→Delivery5 preserved; I01–I07 remain unchecked.

## Last session
- Selectively adopted actual PR100/63143596 mapper/SQL writer/claim processor/tests; mapper and writer byte-identical, Codex7 correction ownership retained. No full inherited branch/ledger/supervisor/testkit copy.
- Implemented actual default-off Sarama group binding, existing decoder→mapper→Foundation atomic receipt/effects/disposition/version→Frontier→confirmed offsets. Existing topic astracode.problem.events/group notification-moderation-v1. Only claim delta is per-record persistence2s; no Email/Directory/Digest/Reminder dependency.
- App composes and owns readiness/cancellation/join; worker failure stops listener. Kafka constructor/readiness share5s, lifetime context remains independent.3unavailable attempts/backoff; terminal conflict takes precedence over racing error/cancel and never advances failed position. Main fails before dependent cleanup if worker cannot join.
- Focused Go1.25.8 mapping/effect/claim/privacy tests and runtime/config/lifecycle/race PASS. Tests cover replay counts, durable-only marking, unavailable3/conflict1, canceled-session conflict, startup socket deadline, startup-vs-lifetime separation and blocked unused-client cleanup.
- Peer production findings corrected. Initial test compile used wrong existing Clock API, corrected to NewClock; later blocked-close fake lacked its channel hooks, corrected and actual focused race PASS. No failed setup relabeled as acceptance.
- Added only existing pinned Sarama1.46.2 dependency to owning Notification manifest via tidy; no framework/service/envelope/SQL table introduced. Existing fixture selectors already enroll moderation SQL3groups/Kafka rebalance group; actual execution follows committed source.

## Broken or unverified
- Actual new SQL/Kafka source-bound runs and final full/currentCI/designated review pending. Fixtures are not the product demo.
- Code2 reports actual merged publication48933453478 failure in accepted healthcheck ctx-cancel/HTTP200 race; isolated Code2 two-file correction underway, acknowledged94/7645047522. No duplicate health edit or rerun-until-green; integrate accepted fix before final full verification/publication.
- Event assets need existing image packaging; exact one-hunk Dockerfile allocation requested94/7644812101. Code2 retains deployment/Secrets/gateway/build publication; prepared bindings7644504510, full handoff7623657074.
- Code8 actual producer handoff94/7644765964 confirms1149eb664ed source but missing canonical lookup/authorized moderation endpoint/Problem relay. Owner7/8 concrete source request127/7644945549; no synthetic operation, direct Inbox row or permissive authority.
- Directory/Auth3, Email, Digest, Reminder remain off. Shared allocation/registration inventory is existing124comment7644945119; Learning1, Auth-history4, Quiz9 reservations do not imply promotion.

## Next action
- Execute existing focused registered moderation SQL and broker tests on this committed source; preserve actual failures/cleanup. Integrate accepted Code2 probe fix/asset hunk, run full checks, publish small PR to develop for exact-head ChatGPT review.
- Continue Learning135 executable/allocation/enrollment, Contest129 approved native/priority routing contract and Quiz127 actual writer/freshness coordination independently; no full Notification dependency.

## Notes for reviewer
- No Azure/S3/production action, new testing framework/supervisor, independent GitOps/CI edit, fabricated formal approval or repeated unchanged F02 SQL campaign. Staging/browser replay/account-isolation acceptance remains Code2/3 after actual producer/consumer readiness.
