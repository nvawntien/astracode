# progress.md — allow-authenticated-state-access

## Verified state
- Owner explicitly approves permanent astras4state publicEnabled/defaultAllow, no IP restrictions; Shared Key/anonymous remain disabled, Entra/container RBAC/other accounts preserved.
- Dedicated feature/allow-authenticated-state-access fromf9770c78. Tasks1.1–1.4 verified below;1.5 remains open for complete CI/handoff/schedule-plan proof. No canonical spec edit/archive.

## Last session
- Existing Terraform1.13.5/provider4.59.0 baseline8mock tests PASS; changed8mock tests PASS, validate/fmt/strict change/whitespace PASS.
- Minimal owning state-network rule change, ignored legacy input compatibility, backup/authentication negatives retained. ADR0016 narrowly supersedes ADR0004 state-network provision; accepted historical ADR unchanged. Normal state IP maintenance removed from runbooks.
- Independent scoped Codex peer source+doc review PASS. This does not replace cross-tool/human approval.
- Isolated integrations Foundationd8d60130 and Notification632bfca7 each apply cleanly and pass all8bootstrap mock tests. Initial cross-device hardlink fixture setup failed; replaced with read-only provider-cache symlink and complete test closures pass. No member worktree edited.
- Exact single management PATCH SHA1ab6974763aaaa3c416543f7f9fa1ad98a05f2e9029eed18d973e8807d429af9 exit0. Actual readback publicEnabled/defaultAllow/emptyIPs/SharedKeyFalse/anonymousFalse; other ACL/security unchanged. No other account/RBAC/state content mutation.
- Entra.acc4 S2-state download and backend init now PASS. Current serial32 lineage matches preserved serial31/28 checkpoints; exact existing S2 VM resource IDs verified.
- Actual60s native S2 Blob lease blocks Terraform plan with lock error; lease released in finally. State bytes/lineage/serial identical after proof. No lock breaking or extra-container access.
- Separate0840 schedule-only plan generation started; no schedule apply or S2 startup.

## Broken or unverified
- New exact-head hosted CI and formal review pending. Local full repository make tests not repeated under retained shared-host hold; focused tests and isolated closures are not overall operational acceptance.
- S2 schedule plan still needs exact inventory/guard/review. Operating window07:00–09:00UTC unchanged; no early startup or off-time exception.
- Current guest/journal/epochs/certs/termination/M0-14 actual recovery/acceptance remain unverified. No F-READY/operational readiness claim.

## Next action
- Publish minimal source for independent review/required CI, inspect sealed schedule plan, obtain exact approval and use existing guard; final native schedules/off-time/emergency checks precede07:00 startup.
- NEVER restore Deny/temporary IP rules for state. Preserve backup/receipt policies, state locks/lineage and existing scoped RBAC. Codex2 shared preparation files untouched.
