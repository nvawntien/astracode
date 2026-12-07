# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84. Phase C functional verification **PASS, ready for independent acceptance**: accepted historical five modes + new actual pair + accepted reconciliation/independent cleanup. This does not complete Task 5.1.
- Executed approved clean source 0117fddb05f1fde2bb357d7fc60fc9146899cf45; unchanged driver SHA256 880997e0c6fc165061f68314d2fcb1a6b0ccf0d5afc86f3fdee6a54ce0dd7678. Prior successful source-tested merge 19a9953e0a8c8ecf551b0a5f9525d6c2eabc930b; final evidence head/tested merge reported in PR.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 PENDING; 6.2 separately gated. Accepted native resource seconds/samples **0/0**.

## Last session
- Accelerated continuation: minimal native reference propagation and explicit read-only accepted workload reuse implemented; retained restart now verifies the same historical log row/Prometheus sample. Offline baseline119, focused18, complete132 and actual CI composition79 PASS; strict OpenSpec14/14. Exact outputs/source hashes in docs/evidence/m0-14-native-completion/offline/. No additional runtime or image mutation. Existing loop module is installed but unloaded; consolidated native host window remains pending.
- Initial 600s coordination period expired with 53 passing availability checks and no pair invocation. Owner then explicitly withdrew the three-agent ACK prerequisite for this focused functional run. Other-agent ACKs remain UNVERIFIED; guaranteed exclusive occupancy/resource measurements are not claimed.
- Renewed pre-launch period began 2026-12-07 13:24:43.469992 UTC. Current clean source/driver/receipt/plan/46 bindings, retained evidence, 93 executable inputs, both references/immutable IDs, host activity/reservations/resources and lock checks passed. No conflict/reservation observed in sampled runtime context.
- Invoked unchanged execute-pair exactly once, owner b6e82575bd3e / PID 33470, /var/tmp/m014-pair-cdc2d31d43a2. Exit 0. 13:25:08.286225–13:28:07.654800 UTC, actual 179.368588928s including 1.061864423s cleanup, original 600/560/30s bounds preserved. No retry, replacement, repair, driver/guard change, image mutation, rebuild or five-mode rerun.
- Exactly one Auth and one locked Prometheus 3.16.0 on one internal bridge, no published ports or Docker volumes. Actual limits Auth 100m/128MiB, Prometheus 500m/512MiB; original nonroot/read-only/cap-drop/PID/log/tmpfs protections. Same container/image identities, zero observed restarts/OOM. These are configuration/identity snapshots, not resource acceptance.
- Actual baseline lastScrape 2026-12-07T13:26:06.130558824Z, up=1/empty error; valid zero-source/original identities before control. New measured startup states: 19 empty-target pending, 192 valid first-scrape pending, then ACCEPTED.
- Control verified 3100 at 13:26:06.838325 UTC; source health/metrics 200, valid exposition and exactly 3100 unique synthetic slots. Actual fresh rejection lastScrape 13:27:06.130558824Z, up=0, error exactly sample limit exceeded, no accepted synthetic samples.
- Reset verified zero at 13:27:06.437759 UTC; valid zero-source exposition. Actual fresh recovery lastScrape 13:28:06.130558824Z, up=1/empty error, original identities. All query timestamps correspond to exact target scrapes.
- Separate maintained inspect-cleanup exited 0 / VERIFIED at 13:28:17.211413 UTC: owner/resources absent, no owned volume/port, both references preserved and original measurement lock independently reacquired/released. Protection reference retained inactive; no local reservation remains.
- Shared tag remains original root 8676a2b6…; preserved current root 8d2f3a29…. Accepted reconciliation receipt def58f00d9515e7b25b5f7a3a9c3a4c172b52943584520977721b1f847b419de reused unchanged. Historical failed cleanup is not rewritten.
- All 758 original output files, 57 process/685 HTTP receipts, exact driver/plan/bindings/config, console, host context and independent cleanup retained in docs/evidence/m0-14-phase-c-pair-attempt/. Evidence-only validation and final hosted result recorded in checkpoint/PR; no Phase B repeat.
- Production/metrics/dashboard/security/pins/budgets, historical evidence, sealed reader/archive/maintenance and M1-13 semantics unchanged. Original five-mode evidence at ffdbc419eeee9699fab0def1c7c5132c8e99e776 is accepted reuse only, not fresh execution.

## Broken or unverified
- Independent Phase C acceptance remains a review decision. Task 5.1 native Kubernetes/security/browser/collector/lifecycle/storage criteria and required 30-minute resource window are not completed by this pair-only functional proof.
- Native unique-reference propagation remains a Phase D preparation requirement. Other-agent ACKs and guaranteed exclusive occupancy remain unverified; stricter exclusive coordination is required for native resource measurement.
- No new S2 evidence; M0-13/S2-FU-01–09 obligations and prior failures unchanged. M1-13 Task 2.6 remains withheld pending its corrected exact committed handoff.

## Next action
- Independent review of actual Phase C A+B+C evidence. Phase D/native/30-minute measurement/Azure/protected merge/publication/host install/deployment/flags/archive remain separately gated; no automatic continuation into them.

## Notes for the reviewer
- docs/evidence/m0-14-phase-c-pair-attempt.md distinguishes actual new Prometheus verification, accepted historical modes, prior verified reconciliation and current independent cleanup. Final exact evidence head/CI-tested merge are reported in draft PR #84.
