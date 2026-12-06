# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84. R05 OFFLINE correction ready for independent review. Historical failed-evidence head 067b049f78e031fbce4d076beec706958d3dd2aa remains the starting source.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 PENDING; 6.2 separately gated. Accepted resource seconds/samples **0/0**.
- Historical Phase C source 51a53b8… failed after 3.493608801996743s before workload execution; its single allowance remains consumed. R03/R04 and accepted Phase B evidence stay scoped to their original proof.

## Last session
- Owner accepted failed evidence and authorized targeted R05 offline correction, not execution. Original archive/binary hashes verified before read-only inspection and unchanged afterward.
- Actual historical archive-reading AST block reproduces KeyError layers / exit 1 on retained archive; maintained read-only resolver returns exit 0, seven verified blob identities, one Linux/amd64 manifest, separate attestation and exact embedded executable hash.
- native_archive.py is the single bounded OCI/Docker descriptor resolver; preflight projects its root identity. It validates digest/size/media/JSON, graph bounds, paths/members, actual config platform, scratch layer/diff identity and executable type/permissions/bytes without extraction or URLs.
- native_inspection.py distinguishes PRESENT/ABSENT/UNKNOWN. Unknown container/network/tag state fails cleanup; immutable ID/image/owner/creation evidence and returned IDs govern deletion. Historical successful cleanup receipt remains unchanged.
- Maintained phase_c.py has side-effect-free import/constructor and read-only CLI; exact-commit/driver-hash execution guards, injected process/HTTP/clock/host/lock boundaries and actual shared verifiers. No global subprocess mutation. Build entry, attempted/uncertain starts and confirmed execution are distinct.
- Existing 600s window and >=30s cleanup reserve preserved; work cap 560s adds 10s headroom. Full next-phase admission uses remaining budget; late commands/HTTP/check successes refuse. Worst-case phase ceilings cannot all be consumed; no window extension.
- Baseline 73 PASS; OCI regressions 11 PASS; owner composition/inspection 14 PASS; affected CI composition 40 PASS; complete observability 98 PASS. Strict OpenSpec 14/14; syntax/JSON/bindings/artifact/diff PASS. All command outputs/exits and source hashes retained.
- Complete suite initially rejected a placeholder archive in an existing test; replaced it with a valid small scratch OCI fixture and strengthened mutable-tag isolation. A local validation cwd error was corrected to match actual CI root/PYTHONPATH. Both failed receipts remain transparent.
- Added two test modules to existing CI verification step only; no flags, publisher, production configuration, application or metrics behavior changed. Full expensive Phase B application suite not repeated for this fixture-only scope.
- All 50 sealed reader inputs, original archive 796f1f6267799f88d7cc1cb09f89431a0f2253800a8fd72f00e270ebc767da24 and maintenance patch 9a437f4c… unchanged. No rebuild/relabel/install. Historical plans/bindings/evidence preserved; new successor fixture plan/bindings are explicit.
- Offline checks held original measurement lock, then released; independent nonblocking reacquisition/release verified in docs/evidence/m0-14-r05/validation.json. No Docker build/load/workload/network creation or Prometheus/native execution occurred.

## Broken or unverified
- New driver has deterministic offline composition evidence only; no successful actual archived 0→3100→0 or real Prometheus rejection/recovery is claimed. Next runtime must bind reviewed committed driver and exact approved source.
- Prior failed native collector, incomplete retirement/retained restart and >=1800-second acceptance remain unchanged. All M0-13/S2-FU-01–09 failed/deferred obligations remain intact.
- M1-13 Task 2.6 owner handoff remains REQUEST CHANGES at reviewed 14e5f7d9adf0c41b0a98b740fa3413aac351a370. Orchestrator accepted both P2 findings; Codex 2 owns corrections and a separate dashboard/docs amendment. M0-14 dashboard unchanged.

## Next action
- Independent review of R05 committed driver/source and evidence; obtain new explicit Phase C authorization before any runtime. No full native/Phase D/resource window/Azure/merge/publication/install/live enablement/flags/archive is authorized.
- Review corrected M1-13 exact committed delta when supplied; withhold Task 2.6 acceptance until findings and evidence resolve. Final integrated acceptance gate unchanged.

## Notes for the reviewer
- docs/evidence/m0-14-r05.md and adjacent hash-indexed receipts distinguish actual retained-archive verification, deterministic boundary doubles, historical runtime failure and pending runtime acceptance. Final exact head/driver hash/hosted CI are recorded separately in draft PR #84.
