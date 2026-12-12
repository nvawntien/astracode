# progress.md — add-auth-kpi-source-report

## Verified state
- PR160 originally source-reviewed PASS at exactefe3988e;implementation8183da10 retained unchanged. New candidate integrates actual developa118f50a/accepted private112;no KPI query/domain/command change.
- Source baseline quick and previous full PASS preserved. Current integrated make test PASS: Go unit/vet/race,859website tests/44files,typecheck/build,contracts/lifecycle,Compose,strict33/33. Log kpi-integrated-full.log. Host Node25 webstorage flag only;CI Node22 unchanged.
- ACTUAL PostgreSQL TestKPISourcePostgresCounts PASS/no skips:12subtests in0.04s,real query/asserted counts,owning Goose00001/00002 and exact Auth fixture marker. Existing-account preservation/repeat up/retained-data down guard PASS;fixture stopped/removed and label absence verified.

## Last session
- Added only owning kpi_live_test.go and ONE Auth suite alternative in existing test-postgres-integration.sh;no new supervisor/framework/default suite/CI/limits change. Scope communicated in Issue1587644972489 under explicit user testing authorization,not inferred peer approval.
- Real cases: empty source,account creation before/inside/inclusive start/exclusive end,previous-month first checkout/current repurchase,first current checkout/repeated purchase,checkout boundaries,admin grant/revoke,active extension,expired/equal expiry,invalid nonpositive entitlement,cancellation,sanitized closed-DB failure.
- Query remains byte-identical to original reviewed source;actual test never substitutes mocked counts. Existing observed_retained_records and unavailable verified-registration/D7/MAU-filtered conversion fields preserved.
- Logs kpi-real-postgres.log and tmp-email/astracode-postgres.BQtDSFxA;no external/live/production DB used. No own active migration/version/config/route/flag/platform/Membership source edit.

## Broken or unverified
- New test/one-line selector/current-develop compatibility requires focused delta review and exact-head hosted CI. Original source PASS remains scoped;no formal GitHub approval fabricated.
- Full KPI Dashboard and activity/historical source coverage remain incomplete;no missing source inferred as zero. No managed deployment claimed.

## Next action
- Publish this actual SQL/integration successor and request focused test/selector-only review,retaining accepted query review. Merge only under current authorized review/CI/compatibility policy.
