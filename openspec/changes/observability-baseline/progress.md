# progress.md — observability-baseline

## Verified state
- Branch feature/observability-baseline; draft PR #84. Owner accepted R06/R07 at d28263873e00cd6137db2768ddb83e7ff513209e and driver SHA256 880997e0c6fc165061f68314d2fcb1a6b0ccf0d5afc86f3fdee6a54ce0dd7678; successful tested merge 5fc83437a6e5ee41a8c956a0ef613188df1597e2. Authorized one <=120s reconciliation and conditional one <=600s pair-only operation, with mandatory stop on failure.
- Completed 1.1, 2.1, 2.2, 3.1, 4.1: **5/8**. Task 5.1 OPEN; 6.1 PENDING; 6.2 separately gated. Accepted native resource seconds/samples **0/0**.
- Original five actual modes at ffdbc419eeee9699fab0def1c7c5132c8e99e776 remain accepted for exact unchanged-artifact/input reuse; no rebuild or mode repetition this session. Historical Phase C remains FAILED and its cleanup INCOMPLETE_TAG_NOT_RESTORED, unchanged.

## Last session
- Verified clean approved HEAD, exact driver/plan hashes and all 46 bindings. No implementation, production, metrics, dashboard, security, pin, budget, executable or release/reader source changes.
- Reconciliation host/resource/reservation checks passed before and under the existing exclusive measurement lock. Reverified exact original archive 9587ae012a663056ab50a8c5ffcf9613236e5e2f94719e322fb2246feb944d07, complete graph and only approved loadable reference, current immutable image/shared reference and absent preservation reference.
- Executed exactly the two committed-plan mutations once: preserve current root under offline.invalid/astracode/observability-load:m014-reconcile-5c7fed30b601, then load exact original archive. Both exits 0. Shared fixture tag restored to original root 8676a2b6…; preservation reference resolves current 8d2f3a29…; both immutable IDs present. No image deletion/rebuild/rollback/retry.
- Mutation owner ran 2026-12-06 15:57:48.496385–15:57:49.863892 UTC, 1.3676982820034027s. Separate read-only process verified archive, both references/immutable IDs, original exits, owner absence and independent lock reacquisition/release by 15:57:59.855291 UTC; combined 11.359095118001278s, within 120s/80s work/10s headroom/>=30s reserve.
- New receipt VERIFIED_RECONCILIATION, independent_verification true, exact SHA256 def58f00d9515e7b25b5f7a3a9c3a4c172b52943584520977721b1f847b419de. Original /var/tmp/m014-tag-reconcile-21f02c4a26d3/verified-reconciliation.json; exact committed copy and original command outputs preserved in docs/evidence/m0-14-focused-phase-c/.
- Required external pre-pair host check FAILED: unchanged host guard reported make PID 1617608 and go PID 1617610, no reservations. No pair CLI invocation, output, container/network, runtime baseline/rejection/recovery, cleanup or resource observation. Did not interrupt workloads or alter verifier; stopped as authorized.
- Later diagnostic-only check at 15:58:59.501623 UTC found both PIDs absent and independently reacquired/released the measurement lock. No automatic retry. Preservation reference retained inactive under explicit approval.
- Evidence-only validation and final exact-head hosted result are recorded in this checkpoint/PR. Prior accepted 61-test hosted composition and 119-test local suite are reused within reviewed scope, not claimed rerun. No full Phase B application suite or fixture repetition.
- R03/R04/R05, prior R06/R07 failures and their transparent correction record, all original artifact indexes and sealed 50-file reader/archive/maintenance provenance remain unchanged. Independent M1-13 Task 2.6 acceptance remains withheld.

## Broken or unverified
- Phase C incomplete: A accepted prior actual five modes + C verified reconciliation are available; B new actual Prometheus pair and independent pair cleanup are missing. Pair duration, scrape errors/timestamps and restart/OOM observations do not exist for this session.
- Host conflict was transient; process owner/purpose/lifetime were not established. Later absence is not a successful prerequisite retry or authority to resume. Pair operation was never started.
- No new native/resource/S2 acceptance. All prior failures and M0-13/S2-FU-01–09 obligations preserved. Native unique-reference propagation remains a Phase D preparation prerequisite.

## Next action
- Return combined reconciliation/host-denial evidence checkpoint for owner instructions after the actual prerequisite failure. No automatic pair retry, Phase D, native fixture, resource window, Azure, merge, publication, host installation, deployment, flags or archive.

## Notes for the reviewer
- docs/evidence/m0-14-focused-phase-c.md and adjacent actual receipts distinguish successful reconciliation from a blocked pair. No historical failure is rewritten PASS. Final exact pushed head/hosted tested merge are reported in draft PR #84.
