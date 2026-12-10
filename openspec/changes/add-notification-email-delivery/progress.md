# progress.md — add-notification-email-delivery

## Verified state
- Authoritative branch: `feature/add-notification-email-delivery`; accepted runtime ff007b55d5138fbc3088170e7883acec406ccc8b and fixture4778618820f1cbfd9f14a2cdd4c07239e901b032 unchanged. D01–D06 remain0/6.
- EMAIL-C01/C02/C03 source0f43af14 accepted independently by Codex10 PR108#7592713182; exact CI48591813428/strict48591813439:21success/3intentional skips. Cleanup is unchanged and not reopened.
- R01/R02 runtime independent ChatGPT PASS remains PR108#7550799735. SMTP3a6e8aed remains5/5 implementation, separate lifecycle pending.
- Consumed grant PR108#7592064095 / metadata invocation263908a9 / FAILED48587580523 remain immutable. Failure preceded compilation/image pull/SQL/container/fixture; no retry.

## Last session
- Immediately alerted Codex2/Codex7 on PR112#7592894816, PR104#7592895574, Issue94#7592896274 before unconsumed campaigns; Codex2 HOLD/ownership ACK PR112#7592917386. No competing frozen-controller patch.
- HEAD-only investigation: current Goose asset endpoint returns302/0redirects without --location and200/1redirect with bounded HTTPS following;0body bytes downloaded, no SQL campaign consumed. This supports the likely historical cause but cannot prove unretained failed response contents.
- Official API still advertises Goose3.30.0 SHA256cce6e6371670f0654adc0ece407b81a22e53ba51e24e17a80ff7a0e25cda8548 /43765920bytes. Pin unchanged.
- Corrected only Email workflow download path: <=3 HTTPS-only redirects, connection10s/transfer25s/outer55s unchanged, retry0, hard43765920byte cap; require curl success/final200/complete exact size before checksum and chmod.
- Persist only final status, redirect count, transferred/observed byte counts, curl exit and SHA256; no signed redirect URLs/headers/body/binary upload. Any transfer/status/size/checksum failure rejects before binary admission.
- Added4 offline actual-shell regression groups covering valid redirected synthetic payload, original missing-location defect, wrong digest, partial transfer, HTTP failure, HTTPS downgrade, redirect limit and nonfinal302. No external network/binary execution in these tests.
- Baseline26 Email tests PASS. Corrected30 Email/105 permanent Python checks PASS; contracts/lifecycle/strict child OpenSpec, YAML/Bash/Python syntax and whitespace PASS. New-source independent review/hosted CI pending.
- SMTP/Foundation object-only compatibility handoff PR102#7592936924: reviewed Foundation5060de6c + accepted SMTP changes conflict only in CI/ledger; no Auth/transport differences. Actual sync awaits genuine Foundation protected merge.
- Email/Reminder representation concurrence Issue94#7592933370 / PR110#7592944233; Auth/Problem eligibility reuse boundary PR114#7592945223. No shared contract/table/native changes inferred.

## Broken or unverified
- No actual owning SQL lock-wait/durable/privilege acceptance or SMTP physical fencing/recovery proof. Failed artifact16424114607 archive SHA256a310d3c3007ef65eb577c990697ac272dbe4eb838298dd45562d11be443e9846 preserved.
- The existing campaign branch/grant is consumed. Corrected workflow hash needs focused incremental review, actual applicable hosted checks and fresh exact-source/environment-bound execution authority; never silently transfer old grant or retry.
- Shared binding port/DTO approval, table/cutover/disjoint allocation, native/security/server/pool readiness, original-start precision, quota/reserved Auth capacity and production evidence-DML hardening remain open.
- Foundation/SMTP independent protected merge, authorized Auth staging, official archive/postmerge remain required. SMTP actually Archived gates full Email Apply; no task completion inferred.

## Next action
- Codex10 focused download-only review, preserve accepted cleanup reviews; Codex2 owns equivalent Coordination/Directory patch and approval/hash reconciliation.
- Prepared new reserved trigger `campaign/notification-email-sql-47786188-https-once` (not created/pushed); old consumed branch/evidence unchanged. Obtain new execution authority only after exact corrected source is reviewed/verified; preserve failed invocation/no automatic retry.
- Codex1 shared binding-port acceptance and Codex2 evidence table/cutover/file allocation unlock scoped Email adaptation; eligible Auth/native work requires its actual security decision.
- No active migration/native generation/SMTP send/shared-host build or fixture/merge/staging/archive/deployment/tag/activation performed.
