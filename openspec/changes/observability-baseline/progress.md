# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84. R05 independently ACCEPTED at ffdbc419eeee9699fab0def1c7c5132c8e99e776; one maintained-driver Phase C retry authorized and executed directly.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 PENDING; 6.2 separately gated. Accepted resource seconds/samples **0/0**.
- Actual executed source ffdbc419…; driver SHA256 2868c45dbc707a78c75f6aa6927f6cc5c81931192e5e7e147af78fed0d2cc511. Accepted source CI merge da377638…. Source stayed clean/frozen until evidence edits.

## Last session
- Current host/reservations/source/35 bindings/plan/cached Prometheus pin/resources passed. Driver acquired original measurement lock 2026-12-06 14:49:34.286015 UTC; owner 4433d31fba95/PID 1534102, output /var/tmp/m014-phase-c-856d9a31c914.
- Fresh static Go1.25.8/CGO=0/Linux-amd64 build, ELF/no-interpreter, scratch build/save, seven-blob OCI/executable verification, actual archive load and Docker immutable identity verification PASS.
- Actual binary ee60ad10…; archive f021d00325c0db944e9cbb40b48bbd46c2e63b0f2676263a9779df2f709a6ee8; root/loaded Docker index 8d2f3a29…. Separate manifest/config/layer/attestation/binary receipt retained.
- All five actual archived modes PASS: Auth, Problem, Submission, Judge Worker and synthetic Envoy. Health/metrics 200, complete parsed exposition, exact 0→3100→0/3100 unique slots, required identities/families, safe logs, zero observed restarts/OOM, clean exit 0 and verified removal. Each 100m CPU/128 MiB RAM; synthetic Envoy metrics identity unknown.
- One private Auth/Prometheus pair created. Actual Prometheus 3.16.0/e2e28ade… at locked image e0498764…; configuration SHA 69c973d8…. Actual source100m/128MiB and Prometheus500m/512MiB; private bridge, no public ports/volumes; observed restarts 0/OOM false.
- Readiness HTTP 200; Auth zero-sample probe PASS. First actual targets API HTTP 200 at 14:50:08.876959 UTC returned activeTargets=[]; strict target selection raised Exact single original Auth target required at 14:50:08.878714 UTC. No further poll, oversized pair control, rejection or recovery ran.
- Owner exit 1/FAILED. Total 35.84687603700149s; cleanup 1.2326198859955184s; finished 14:50:10.132865 UTC. Approved 600/560/30-second bounds unchanged. No runtime repair, replacement, source edit, timeout expansion or firewall/public-port workaround.
- Independent read-only cleanup at 14:51:16.542772 UTC confirms owner absent; every planned container name/returned ID/owner-label inventory absent; network name/ID absent; no owned volumes/ports; unrelated container/network name sets unchanged; lock independently reacquired/released.
- Cleanup INCOMPLETE_TAG_NOT_RESTORED: previous image 8676a2b6… ABSENT; restore command exit 1/No such image. Shared workload tag still PRESENT at new root 8d2f3a29…. No manual tag/load/cache repair; no overall cleanup success claim.
- 143 process and three HTTP receipts, original driver/plan/bindings/config, mode/container/log/identity/timing/failure and independent inspection preserved in docs/evidence/m0-14-phase-c-maintained-attempt/. Raw binaries/archive retained locally; public copies sanitized/hash-indexed.

- Evidence-only strict OpenSpec 14/14, JSON/JSONL/AST/hash/source/50 reader inputs/original failed-package index and diff checks PASS; command outputs retained. No application/shared-source tests or runtime rerun needed for this evidence-only commit.

## Broken or unverified
- This one maintained-driver retry is consumed and FAILED. Real Prometheus fresh baseline, target lastError/lastScrape/up samples, oversized rejection and recovery remain unobserved. First empty target list is not rejection evidence; why it was empty at that query is not established.
- Shared pre-existing workload tag is not restored. Exact point at which old image identity disappeared was not observed; no explicit old-image deletion command occurred. Reconciliation requires separate review/authorization.
- Previous failed Phase C source51a53b8…, R05, earlier native collector/retirement/restart/resource failures and all M0-13/S2-FU-01–09 obligations remain intact. Short mode observations do not close native/resource/S2 acceptance.
- M1-13 Task 2.6 remains REQUEST CHANGES pending its corrected exact committed delta and separate dashboard/docs amendment. M0-14 dashboard and final integrated gate unchanged.

## Next action
- Independent review of baseline selection and incomplete tag restoration. No correction/reconciliation/new attempt without separate authority; no full native/Phase D/resource window/Azure/merge/publication/install/deployment/live enablement/flags/archive authorized.

## Notes for the reviewer
- docs/evidence/m0-14-phase-c-maintained-attempt.md distinguishes five actual mode passes from failed Phase C, actual configuration from resource acceptance, and verified fixture removal from unrestored shared tag. Evidence-only checks and final exact head/hosted CI are recorded separately; executable/production/reader/release inputs remain unchanged.
