# progress.md — add-auth-account-visibility

## Verified state
- Original165 source independently accepted/merged69cbbe56;constructor/private handoff1297646860744 and full/hostedCI evidence preserved. Tasks1.4/1.5 reflect that accepted completion,not new native activation.
- Continuation implements missing Auth D01 requested1277650547795 against544521e8. Baseline make test-quick PASS39/39. Existing Visible/current reader method and history179 bytes unchanged.
- New ReviewRequest/ReviewObservation exactly mirror accepted Problem binding;NewReviewAccountObservation uses existing Current.Visible and adds one own-primary statement timestamp/state read on existing CurrentAccountStateReader.2s/earlier deadline,no cache,no roles/private fields;negative and unavailable remain distinct.

## Last session
- Focused Auth accountstate/usecase/PostgreSQL race tests PASS. Invalid/zero/noncanonical binding and purpose avoid SQL;exact request/nanosecond UTC time retained;current changes,cancel-after-source,earlier deadline,missing/NULL states and sanitized failures covered.
- New duplicate-row regression initially failed because GORM struct Scan counted only one scanned row;fixed new reader to scan rows and reject non-single results. Failure preserved auth-observation-row-guard-failure.log;success auth-observation-focused.log.
- ACTUAL TestReviewAccountObservationPostgres PASS0.023s/no skips on existing disposable Auth fixture/Goose00001/00002. Active Moderator/premium marker remains eligible;suspension,inactivity,NULL flags and missing deny;DB time bounded by primary clocks;cancel/closed-DB failure safe. Existing migration preservation/repeat-up/downgradeguard PASS;fixture removed/label absence verified. Log auth-observation-real-postgres.log,fixtureQwUI5mdq.
- Added explicit rejection of enclosing SQL transactions:an older MVCC snapshot must not acquire a new statement timestamp and appear current. Focused race and ACTUAL PostgreSQL transaction-guard tests PASS0.025s;fixture1gOdsJtw removed/label absence verified,log auth-observation-real-postgres-tx-guard.log. Full repository failure remains the preserved font-network failure;no repeated full run.
- Only shared tooling change:one coordinated opt-in Auth selector alternative,no default/supervisor/guard changes;coordination1277650720410. No runtime pool/listener/proto/migration/Membership/platform edits.
- Full make test executed:Go/unit/vet/race/tooling/915frontend tests48files PASS;website BUILD FAILED next/font ETIMEDOUT fetching Instrument Sans and JetBrains Mono. Original auth-observation-full.log preserved;no rerun-until-green/source workaround/full PASS claimed. Direct strict OpenSpec39/39 and git diff --check PASS.
- Actual staging synthetic User/Moderator login→me→refresh→me PASS;each public profile200 exact owning canonical UUID/approved fields;anonymousme401/nonexistentprofile404. Shared secure procedure94/7650606993;no credential values stored in source/issues. Initial duplicate-cookie+Bearer401 diagnostic preserved;correct single-credential sessions PASS.

## Broken or unverified
- New provider needs focused review and integration CI through existing204/native owning work;owner prohibits new PRs without explicit exception. No new PR opened. Local full build remains blocked by external font fetch,not claimed green.
- Codex1 owns Problem-only verified private method/ACL,primary readonly pool outside Email reserve and5s original-evidence policy. Account history Directory00003→History00004 and dedicated snapshot writer remain separate/unactivated.
- Dedicated inactive/suspended staging profile fixtures unavailable;never mutate shared active tester/moderator or human accounts. External Email disabled;SMTP packaging Codex2-owned. No AI work started.

## Next action
- Publish concrete tested provider commit for Codex1/Codex7 adoption into existing integration PR,with focused source review and required CI on actual candidate. Native/staging acceptance follows real owner activation;do not claim account-only evidence as full rating eligibility.
