# progress.md — add-learning-roadmaps

## Verified state
- Branch/worktree: feature/learning-http-runtime, codex4-learning-runtime; follows merged125/134/137/148 on develop4995517b (accepted platform-only helper sync after e49323c2); content source057ed486/PR150 retained. Issue135.
- Baseline standalone module PASS; integrated make test PASS:748website tests/33files/build, existing Go/vet/race/Compose and29strict OpenSpec items; /tmp/codex4-learning-runtime-full.log. Root CI still does not enroll Learning.
- Actual module PostgreSQL runner PASS with race detector/zero skips: seven scenarios, including bytewise cursor/track/publication and persisted HTTP authoring→publish→follow→reading→Continue/premium expiry. /tmp/codex4-learning-runtime-postgres-final.log.
- Final container race tests PASS: actual mTLS handshake, spoof/revocation/expiry rejection, positive bounded construction and wrong schema/configuration rejection; startup driver probes are unit-only. /tmp/codex4-learning-runtime-container-final.log.
- Vet, gofmt and diffcheck PASS. Formal OpenAPI0.7.2 validates all13operations; own-change strict validation PASS. Seven original readings pass validation/detached-draft tests.
- Official Goose3.30 candidate PASS: repeat up, three retained-data Down refusals with unchanged rows/ledger, then empty Down/reapply; /tmp/codex4-learning-runtime-goose.log. Synthetic fixture version is not allocation.
- Tasks1.1–1.7 complete;3.1 catalog application/real PG tests;3.2 nine HTTP tests plus real PG journey;3.3 TLS/construction tests;3.4 content validation/copy tests;3.5 three real guarded Down cases.12/15 complete; original2.1–2.3 remain unchecked.

## Last session
- Progressive merges completed:125→614feae4;134→e49323c2;137→fb06d625;148→22b6231c. Supplied ChatGPT verdicts recorded exactly on their PRs; original reviewed Membership source unchanged through integration.
- Added safe paged catalog/staff definition reads, actual PostgreSQL paging,13 HTTP operations with explicit Guest/personal/staff boundaries, strict JSON/DTOs and bounded context.
- Added NewServer composing real persistence/application/router only after learning_db/version/columns verification; requires verified gateway client TLS URI and existing session revocation. It never listens, migrates or seeds.
- Seven original unpublished DSA/OS basics readings remain independent authoring drafts. No invented practice references, solved inputs or public template bodies.
- Candidate remains unnumbered; Down now refuses retained data. Shared workspace, CI, gateway, Auth/email, producer and deployment files untouched.
- Independent Codex source audit reports no concrete findings for content, catalog, HTTP and runtime boundaries. This is not designated ChatGPT PASS for this new increment.

## Broken or unverified
- No allocated Learning migration/expected version, deployed gateway certificates/routes, registered process, live metadata/event/backfill/correction/dedup/outbox or client UI. Full F15/pilot acceptance remains incomplete.
- Actual allocated-schema service startup remains pending Codex1/platform integration. Unit startup probes are not production database evidence; real HTTP PG tests inject claims only as fixtures, with TLS security tested separately.

## Next action
- Publish HTTP/runtime source PR stacked after content PR150; obtain focused exact-head ChatGPT review and required CI before merge.
- Codex3 implements client from formal contract; Codex1 retains migration number/module enrollment, Codex2 routes/certificates/Auth schema2, Codex7 Quiz facts/backfill, Codex8 metadata/history/Outbox. Dependencies recorded directly in135/124; no paused-owner takeover.

## Notes for reviewer
- Only Learning module and its own change folder differ from develop; no new runtime env vars/flags or production action.
- Runtime configuration requirements are address, allocated schema version, own pool, existing revocation store, server certificate/key, client CA and pinned gateway URI. All are constructor inputs; no production defaults or activation implied.
