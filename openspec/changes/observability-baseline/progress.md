# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84. Phase B COMPLETE; no Phase C/native runtime authorized or executed. Final exact head/hosted merge are recorded in the PR checkpoint.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 PENDING; 6.2 separately gated. Accepted resource seconds/samples **0/0**.
- Integrated code source 7b2cd5b0eedaa9201e11e3a8b54b62ce1d35e785; develop c7a56ee341887652702c9eeed287a7920b60ad08. Original failed native source/evidence remain unchanged.

## Last session
- Orchestrator confirmed M1-13 completion/cleanup/lock release at evidence head f0d191aeb74f118ba9f61dafdff358164c10d306; read exact committed verification and cleanup.
- Current host inspected; existing lock held 12:12:13–12:30:44 UTC on 2026-12-06. Owner released; independent reacquire/release verified. Zero containers/networks/volumes/loops created; unrelated workloads untouched.
- Quick baseline PASS before edits. R03 preflight timeout regression reproduced UnboundLocalError; shared import fix retains primary structured diagnostics and unknown timeout exit.
- Create/name-collision regression reproduced unsafe name cleanup. Returned owned IDs now govern cleanup; ID/image checked before probes; collisions preserved. Exact old-cleanup mutation fails; corrected suite passes.
- Focused plan adds optional predetermined executable names and explicit native-source 100m cap; defaults unchanged. No component version, production budget, security bound or scrape timeout changed.
- Local observability 73 PASS; focused collector/preflight 15 PASS; Go wire/control/metrics race+vet and old-composition mutation PASS; frozen contracts 9 PASS; legacy wire PASS.
- Fresh focused Submission tests PASS; full make test PASS on final integrated code, including module tests/race/vet, benchmark-module tests, website unit/build and Compose checks.
- Lifecycle 88 run: 82 PASS/six protected-root skips; release 40 PASS. Skips and local owning-database/Kafka guards are not runtime passes; no local database fixture ran.
- Develop advanced once with 48 documentation/contract paths only; normal merge preserves accepted notification/SMTP/reminder contracts. Added contract suite 206 PASS/zero skips; production bytes remain identical to prior reviewed b9b3ff3.
- Strict S3/S2: 175 resources/17 pins each; strict OpenSpec 14/14 PASS. Static Go1.25.8/CGO=0/Linux-amd64 ELF build, syntax/JSON/source/artifact/diff checks PASS; binary not executed.
- Phase C source/config plan passes exact production-config comparison, nine real parser contracts and four installed Docker-help flag contracts; no container/runtime validation substituted.
- All 50 sealed reader inputs and original 389120-byte archive reproduce unchanged; original maintenance patch applies to main b58ebf414dcf399957d6abd69062488ea418393b in a separate temporary index.

## Broken or unverified
- Actual archived executable, exact real Prometheus sample-limit behavior and focused runtime timing await independent review and explicit Phase C authorization.
- Prior native m014-native-cd3fc933 failed collector after thirteen receipts. Exact original endpoint/status/read error stays unknown; all original failed evidence retained.
- Authorization-first retirement, physical lifecycle, retained restart and ≥1800-second resource acceptance remain incomplete. No new accepted CPU/RAM/disk/query/series observations or S2 capacity claim.
- Task 6.1 awaits successful 5.1; Task 6.2 requires protected release and separate operational approvals. All M0-13/S2-FU-01–09 failed/deferred obligations remain intact.

## Next action
- Independent review of completed Phase B source/evidence and proposed Phase C package. Proposed scope: one 600-second exclusive window, five sequential archived modes then one isolated Auth/Prometheus pair; zero replacement/repair, no Kubernetes/public ports.
- Do not execute Phase C, full native, Azure, protected merge/publication/flags/host installation/live ingress/archive without their separate exact-source authorizations.

## Notes for the reviewer
- docs/evidence/m0-14-phase-b.md and adjacent command receipts retain actual commands, full lossless output, exits, original times, source scope, intentional failures/skips, provenance and inert runner sources.
- Original reader source 8967a885… / archive 796f1f6267799f88d7cc1cb09f89431a0f2253800a8fd72f00e270ebc767da24 preserved. Phase B success is not Task 5.1, Gate 2 or operational acceptance; normal independent review remains required.
