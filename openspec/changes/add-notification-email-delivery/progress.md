# progress.md — add-notification-email-delivery

## Verified state
- Codex9 branch `codex9/email-final-sprint`, PR108; accepted prior source/reviews retained. D01–D06 remain open: implemented increments are not full managed Email readiness.
- Baseline `GOTOOLCHAIN=go1.25.8 make test-quick` PASS; SMTP-source `make test` PASS (Go unit/vet/race,627 website tests/typecheck/build,contracts/lifecycle,Compose,strict OpenSpec23/23).
- Focused standalone `GOWORK=off` Notification mail/controller/container race+vet with `-mod=readonly` PASS. Accepted PR102 `pkg/mailtransport` source/tests adopted byte-identically from3a6e8aed; Auth mail policy/files unchanged.

## Last session
- Added the real `cmd/smtp-attempt` helper, MailTransport adapter, separately scoped validated SMTP config loader and NEW `container.NewEmailController` composition factory; no scheduler/listener/feature activation.
- One helper/exchange, stdin-only credentials/message, bounded outcome-only stdout, suppressed raw errors/stderr. Earliest caller/configured cutoff reserves cleanup budget; process-group cancellation, kernel parent-death SIGKILL and pre-I/O parent identity validation contain paused/orphan senders. Accepted DATA survives QUIT failure; lost/abnormal results remain indeterminate.
- Actual subprocess/loopback SMTP tests PASS: acceptance, transient/permanent rejection, lost DATA/QUIT, cancellation/deadlines/socket closure/kill/reap, SIGSTOP sender at greeting/DATA, parent SIGKILL while sender stopped, strict admission/config/privacy. Concurrent16-caller controller composition/restart replay sends exactly one DATA and retains accepted evidence in the store double; not SQL or mailbox acceptance.
- Focused review found parent-crash containment gap; corrected with Pdeathsig/identity validation and real regression. Final focused static review reports no blocking finding; operational security approval is not inferred.
- Actual existing PostgreSQL supervisor PASS at isolated source43282c32 (two-line seed fix adopted ascd0da224): TestEmailCandidateSQLPostLockDeadline and TestEmailCandidateSQLDurableInvariants, zero skips. Timestamp casts fix the real seed failure; candidate DDL/runtime/schema unchanged. Claim/launch lock expiry, privileges, concurrency/stale fence, accepted/indeterminate recovery and safe fresh retry pass.
- SQL runtime26.94s: unchanged immutable image graph/9layers verified, official Goose3.30.0 checksum verified,1CPU/512MiB/tmpfs-only container removed+absence verified. Prior toolchain-bootstrap/seed failure/active-fixture rejection receipts preserved separately; no consumed hosted campaign replay.
- Repeated the same two owning SQL groups on exact published SMTP sourcecd6be472: PASS/no skips in16.47s; cleanup removed+absence verified. Added SendReminder with a static, safe UTC-start template retaining the existing durable launch gate.
- Issue1077624421885 requests Auth-owner disposition; exact existing proto/source policy accepted by Codex9 in7624503332. Codex1 alone promotes/generates private native source; new client/isolated handler allocation confirmed. Codex4 retains Membership/User/JWT/public router/container wiring.

## Broken or unverified
- Auth-email generated source handoff remains pending; operational private certificates/pool/identity/isolation/quota and authorized external test recipient are not supplied. No external message or managed activation occurred.
- Store remains candidate-only and dormant; active schema2 on this Email branch is unchanged. Shared schema3/Coordination00004/Delivery00005 adoption stays with Codex1; no migration promoted here.
- Helper packaging into the existing service image is handed to the shared packaging owner; no platform/CI/deployment file edited. All NOTIFICATION_SMTP_* configuration/secret/smoke requirements are in Issue1077624218834.

## Next action
- Publish SMTP source through PR108, observe exact-head CI, then implement allocated Auth-email client/handler immediately on central generated-source handoff. Continue independent runtime verification.
- Reuse existing owning SQL supervisor; preserve failed receipts and resource/cleanup guards. Keep Membership independent and real external sending disabled pending actual recipient/configuration authorization.

## Notes for reviewer
- Logs `/tmp/codex9-email-transport-baseline.log`, `/tmp/codex9-email-smtp-full.log`; SQL `/tmp/codex9-email-sql-state-43282c32-clear/receipt.json`. Initial4139c3e1 failed seed remains in its separate native-state directory.
- Final template `make test` PASS in `/tmp/codex9-email-reminder-full.log`; safe-template offset/current-recipient race regression PASS. Hosted CI48808835447 and strict48808835483 PASS on SMTP sourcecd6be472; later template-head CI must be observed separately.
- Local pkg dependency/replace and required module sums align standalone builds with existing shared pkg versions. No new provider/framework, public API/event, Auth credential behavior, gateway route or active migration.
