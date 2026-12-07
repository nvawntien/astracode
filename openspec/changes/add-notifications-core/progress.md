# progress.md — add-notifications-core

## Verified state
- Foundation7/9; F01–F07 accepted, F08/F09 pending remaining R10 verification. All43 other tasks unchecked.
- origin/develop0855e6b unchanged; original approval a354bac. R09/R11 PASS and R10 scope/source authorization retained.
- Frozen schema2, RESTr1, shared interfaces,14 events/six cohorts and Accepted ADRs unchanged.
- DEV-READY approved: b058120 implementation, ba3a36e approval-containing branch base with21-success/3-skip CI.
- All A/B/C probes passed; member child Gate1 and bounded Apply recorded in PR99–101; F-READY remains unpublished.
- F-READY unpublished; Gate2/merge/staging/archive/publication remain mandatory.

## Last session
- Member work remains independent; central scope F08/F09. Shared SMTP proposal PR102 is separate, no Apply.
- R10 v1/v2 inventories preserve historical six/three receipts; v2 seven/four, S2-only inactive guarded workload.
- Managed schema2 grants/TLS/role verification, migration/catalog and no-effects/shutdown/rollback source wiring implemented.
- Corrected managed SQL at4492385: valid+11 negative cases PASS;11.395983s, observed caps and cleanup verified.
- First failed run preserved. New one-run managed SQL and migration-image authorizations are conditional on explicit host release; R09 evidence unchanged.
- At4492385 quick/full, Go race, A/B/C,206 events+archive,76 validators, strict OpenSpec21/21 PASS.
- Release38/host76/platform-host11 and strict renders PASS; actual OCI exports identical, builder removed.
- Normal HTTPS push succeeded after CLI scope refresh;4492385 hosted CI22-success/3-skip, including Notification image.
- Receipts and exact source coverage: docs/architecture/notification/evidence/add-notifications-core/focused-corrections.md.

## Broken or unverified
- ADMIN OPTION guard/negative SQL case needs fresh source-pinned managed SQL acceptance. Orchestrator authorized exactly one run after M0-14 releases the host and coordinated lock is available; no retry. Prior receipts remain unchanged.
- Migration-image prefix/catalog build starts embedded PostgreSQL. One bounded build is authorized after explicit host release; cap/cleanup enforceability remains unverified and it has not run.
- Protected-main executor/package promotion, registry publication, certificates/secrets and actual staging not authorized.
- No live API-server/CEL, managed TLS/fencing or physical shutdown acceptance from offline simulations.

## Next action
- Honor M0-14 exclusive host window: no new local build/test/fixture/measurement lock until explicit release.
- After explicit host release/lock availability: commit clean source, hash artifacts and coordinate; `NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=<actual-approval-reference> GOTOOLCHAIN=go1.25.8 make test-notification-db SLICE=managed` once. Limits: one container,1 CPU,512MiB,300s including independently verified cleanup,tmpfs only; no remote/Azure/retry. The reference must identify the actual Orchestrator instruction/PR evidence.
- Independent focused Foundation Gate2 re-review after F08/F09 acceptance; keep draftPR95, no merge/archive/activation.

## Notes for reviewer
- DEV-READY member child Gate1/Apply was recorded; downstream tasks and resource gates remain independently owned.
- Shared files coordinated through PR84/89/92 committed refs/comments; no other worktree or reviewed checkpoint changed.
