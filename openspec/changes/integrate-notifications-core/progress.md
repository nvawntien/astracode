# progress.md — integrate-notifications-core

## Verified state
- PR112 reviewed4ca18082: actual owner ChatGPT PASS +17required/all applicableCI green +conflict-free tested e5b29b21 integration. Authorized merge49876ca199293d728899a9fbc5cb52cfa7aac667 has exact tested treecbb2654b. MERGED, not staged/demo/full lifecycle complete.
- Current branch codex1/notification-moderation-runtime, /var/tmp/codex1-notification-moderation-runtime-20261212; sourceee5ff9d9 incorporates accepted develop3e783804/172 probe correction without conflicts. Full GOTOOLCHAIN=go1.25.8 NODE_OPTIONS=--no-experimental-webstorage make test PASS:196tooling,859frontend/44files+build,Go/vet/race,Compose,strict32/32 (/tmp/codex1-consumer-full.log).
- Foundation3/frozen00001/00002/Coordination4→Delivery5 unchanged. Broad I01–I07 remain unchecked; no synthetic runtime or full Notification acceptance claimed.

## Last session
-39937507 selectively adopts actual PR10063143596 author mapping/owning SQL writer/serial claim processor/tests; mapper/writer byte-identical, correction owner Codex7. Only claim delta is persistence context2s. No inherited Digest/ledger/supervisor wholesale copy.
- Implemented real default-off Sarama→existing decoder/mapper→Foundation atomic receipt/effects/disposition/Inbox/version→Frontier→durable-only marking. Existing topic astracode.problem.events/group notification-moderation-v1; no new envelope/table/broker/SSE or Email/Directory/Digest/Reminder worker.
- App owns readiness/cancellation/join and worker failure stops listener. Construction/readiness share5s, running lifetime independent.3unavailable attempts/backoff; terminal conflict dominates racing error/cancel and holds failed position. Failed join terminates main before dependent DB/Redis cleanup; unused pre-start clients close outside startup deadline.
- Focused mapping/effect/claim/privacy/config/lifecycle/race PASS. Peer findings corrected; tests cover committed replay, no premature marks, unavailable3/conflict1, canceled-session conflict, unresponsive broker deadline, lifetime separation and blocked unused-client cleanup. Initial Clock API/blocked-close fake setup failures corrected and retained, not relabeled PASS.
- Actual registered moderation SQL3groups PASS39937507,44.485825s/no skips: atomicity/replay-conflict/privacy. Receipt /tmp/astracode-notification-pg.156rkerm/receipt.json; one1CPU/512MiB/tmpfs PG15.6 removed+absence verified. No unchanged F02 campaign repeated.
- Initial registered Kafka run failedcd9ccb03 before tests: CLI JVM native-thread EAGAIN under existing128PID limit; cleanup verified. Minimalcd8e5196 JAVA_TOOL_OPTIONS ActiveProcessorCount1 aligns JVMs to authorized1CPU, no resource increase/new runner. Added production group binding subtest to existing registered case.
- Corrected actual Kafka replay/rebalance/conflict/production-runtime binding PASScd8e5196,24.377879s/no skips. Receipt /tmp/astracode-notification-pg.gg5ug9to/receipt.json; same1CPU/512MiB/tmpfs/128PID limits, container removed+absence verified. Broker uses transaction double; real owning SQL verified separately, not a product demo.
- Code2 allocated one image hunk94/7645076146; committedcd9ccb03 COPY of accepted single-source docs/architecture/contracts/events into /app/contracts/events. Existing pinned Sarama1.46.2 declared in owning module. No independent CI/GitOps/cloud edit.
- Code2 actual publication deadline/HTTP200 bug fixed in accepted1727db9abce, merged3e783804; consumed unchanged before final full verification. No duplicate health repair/rerun-until-green.

## Broken or unverified
- New consumer exact-head designated review/current hostedCI and authorized deployment/browser acceptance pending. No merged/staged/demo claim for consumer.
- Code8 handoff94/7644765964 confirms114 producer source but missing canonical lookup/authorized moderation endpoint/Problem relay; owner7/8 action127/7644945549. No fake event/direct Inbox row/permissive authority.
- Code2 owns broker/group readiness, actual manifests/Secrets/profile/build opt-in/rollout; prepared bindings7644504510 and single handoff7623657074 retained. Private Auth recipient does not gate Inbox. Directory/Auth3/Email/Digest/Reminder remain off.
- Shared allocation inventory124/7644945119; independent Learning branch prepares00001/module enrollment with actual officialGoose/version/guard SQL PASS, not staging. Practice product policy question is pending separately; reading DemoA unaffected.

## Next action
- Publish small consumer PR to develop with exact-source review request; preserve accepted unchanged verdicts/SQL evidence. Merge only after genuine exact-head PASS/currentCI/compatible develop.
- Continue Learning enrollment169/official1 and Contest129 native/priority contract; Quiz127 freshness/writer work remains owner-bound. Code2/3 demonstrate actual producer→consumer→SSE/read/reconnect/replay/account isolation after readiness.

## Notes for reviewer
- No S3, Azure/production action, infrastructure benchmark, new test framework/supervisor, fabricated approval, immutable contract/migration edit or restored legacy deployment machinery.
