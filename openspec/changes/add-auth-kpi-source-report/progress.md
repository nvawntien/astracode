# progress.md — add-auth-kpi-source-report

## Verified state
- Branch codex9/auth-kpi-source-report,isolated worktree from develop79062a97. Current develop f847f8e1 adds Learning source; empty Auth path diff from baseline. No other owner's files edited.
- Baseline completed make test-quick PASS. Initial run's only failure was the concurrently created empty OpenSpec scaffold; all software checks passed. Artifacts completed before implementation; second baseline all30 PASS.
- Tasks1.1–1.5 implemented/source-verified; PR160 published and exact source review requested in comment7644331214. Focused domain/usecase/persistence/command tests and -race/go vet PASS. Command --help smoke PASS without connecting to persistence.
- Full Go1.25.8 make test PASS: Go unit/vet/race,748 website tests/33files,typecheck/build,contracts/lifecycle,Compose,strict OpenSpec30/30. Log /home/vantien/.cache/astracode-codex9/logs/kpi-full.log.

## Last session
- Implemented retained Auth source report with strict UTC month/current cutoff,first qualifying mock checkout across full retained history,aggregate-only output and unavailable values for missing activity-dependent metrics.
- Existing config/schema connector and two-second/earlier aggregate call. One SELECT snapshot; errors sanitized/no failed report; connection cleanup tested. No migration,public endpoint,event,proto,env,platform or Membership file changes.
- Product UTC/account-created/exact-day7/first-confirmed-checkout conventions recorded in Issue158; narrow file ownership communicated to Codex4 in Issue1247644275937.

## Broken or unverified
- New aggregate SQL is covered by SQL-mock adapter tests,NOT actual PostgreSQL semantic acceptance. No live DB/S2/external SMTP operation executed. Retained history is not complete historical cohort/backfill coverage.
- This is an Auth source increment,not full KPI Dashboard. Verified registrations,D7 retention,MAU-intersected premium conversion remain explicitly unavailable; no missing source converted to zero.
- Exact-head hosted CI/independent review and source selector enrollment in the existing Auth SQL fixture remain pending. Task completion covers the specified source/test/publication work,not live SQL or full Dashboard acceptance.

## Next action
- PR160 code8183da10 published; pending exact-head hosted CI and focused review. Coordinate only a narrow existing Auth fixture selector with Codex1; do not add another runner or touch Membership implementation.
- Email#1089d5fb87f and SMTP#102a2e7c080 exact-head hosted checks PASS; independent integration verdicts/private registration/helper/configuration remain separate.
