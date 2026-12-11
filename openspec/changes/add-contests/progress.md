# add-contests progress

## Verified state
- Authoritative PR116 preserves historical Core/Authority a474532d and a6f7bc36 PostgreSQL evidence48590628041; consumed historical campaigns remain unchanged.
- Tasks1.1–1.5 and3.4 remain complete. Standings scoring/revision helpers are reused; public wire contract7e03f02a matches frontend PR132 (now in develop).
- Contest00001 is allocated by Codex1 (Issue1297624055717); integrated owning migration/startup schema1, durable projection/finalization and public HTTP/runtime source implemented in this session.
- Completed isolated PostgreSQL15.6/Goose3.30 run on preceding local source: all named Authority/Scheduler/Lifecycle/Runtime suites PASS without executed skips; repeated Up is no-op, Down refuses atomically. Actual non-root Docker health/list and graceful shutdown exit0; container/socket absence verified. Current final validated-actor adaptation awaits synchronized-head rerun.

## Last session
- Synchronized develope0cca3ab atc997bce5 without conflicts; integrated quick verification PASS (26 strict items) and current Contest unit/race/vet PASS. Public UI#132 is included; Admin UI#138 remains separate.
- Added fail-closed FinalizationID boundary requirement: ordinary current-attempt snapshots refresh live scores but cannot freeze results. Same authoritative boundary must cover every batch. Actual owning native protocol is coordinated in Issue1297626152217; admitted finalization remains unavailable until supplied. No new human gate or runtime override.
- Implemented metadata/draft/confirmed scheduling/rescheduling, own registration, public list/detail/standings, exact decimal-string IDs and start-gated problem visibility. Admin authorization is checked in application and HTTP; verified actor context is forwarded to the authenticated Problem port.
- Durable event receipt/projection and post-finalization correction share owning transactions. Finalization batches <=100, retains each owning snapshot, blocks unknown/in-flight/pending work, refreshes pending rejudges, fences concurrent projection changes and commits immutable results/reconciliation/outbox atomically.
- Added Sarama judged consumer; permanent contract/key/admission validation, known-field fingerprints, durable hash-only quarantine and acknowledgement only after committed effect/disposition. No second judging/event/ranking framework.
- Added standalone server composition, bounded lifecycle ticker, shared supervised Outbox, peer-bound gateway/session checks, read-only schema startup/health, graceful shutdown, service/migration Dockerfiles. Missing private clients and Reminder remain explicitly unavailable.
- Session baseline quick and repository full verification PASS on original base. Contest unit/race/vet/tagged compilation and both Docker image builds PASS before the final actor-context adjustment; final synchronized verification follows.
- First local Goose attempt failed fixture public-schema permission; corrected only disposable role grant. One combined run ended with incomplete output and is retained as failed. Host /tmp usrquota error confirmed; own compiler/log scratch moved to home cache. No other agent files deleted (Issue1297625536705).
- Coordination: Issue129 is official; Codex8 owns Problem/Submission bridges, Codex3 frontend, Codex1 native/gateway/migrations, Codex2 platform/CD. Read current contract/bridge/statement-visibility handoffs before wiring. Source reviews stay in PR116.

## Broken or unverified
- Actual private Problem/Submission client registration, statement visibility and Contest-aware commit/metadata integration are pending their owners. Standalone binary supplies no permissive substitute; schedule returns503 and admitted finalization remains pending without real reconciliation.
- Broker delivery/real private RPC, live gateway/browser journey, production deployment and rating completion are not claimed. No S3/benchmark/deployment/tag/production operation.
- Full3.1–3.3/3.5–3.6 and M2-02/M2-03 remain open until their actual integration criteria pass. New owning code/SQL evidence is not transferred to old frozen campaign inputs.
- Merge requires explicit independent ChatGPT PASS on exact reviewed head, applicable CI green and no unresolved findings, under the owner-authorized bypass policy. No self-approval is recorded.

## Next action
- Synchronize develop, rerun current-head quick/full, Contest unit/race/vet, owning Goose/SQL and image/runtime checks, then publish exact deployment/API handoff and request focused ChatGPT source review. Preserve shared owner files and unavailable feature flags.
