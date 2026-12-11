# progress.md — integrate-notifications-core

## Verified state
- Isolated worktree /tmp/codex1-minimum-notification-runtime; branch codex1/minimum-notification-runtime; base PR11251f4da9e. Parent baseline accepted per explicit user handoff.
- Go1.25.8 Notification module unit, vet, race and server build PASS; standalone GOWORK=off module unit PASS. SQL tests compiled/skipped without owning enrollment.
- Strict integrate-notifications-core OpenSpec, permanent contract/lifecycle validators and git diff --check PASS. Contract validator used existing /tmp/astracode-notification-checks venv after system Python lacked jsonschema. No task checkbox changed; I01/I03/I04 acceptance remains incomplete.

## Last session
- Source-only adoption dc421b26: Inbox19a5ad50, Realtime97b1ae91; original authors/provenance retained. No inherited ledgers/fixtures/infra/migrations imported.
- Joint SQL/TLS testcase retained byte-identically, SHA25698087fcb6221a2aa19aea888b2644c07eb7f162a423cc44026d3a05d4ff70d61; two seed helpers extracted verbatim into companion file.
- Bound existing Inbox use cases/store, Realtime reader/hub/ticket/stream and trusted gateway verifier into owning runtime. All five methods/paths match existing frontend51f4da9e; frontend untouched, default-off build flag preserved.
- Added existing Auth Redis store adapter, dedicated key-file ticket signing and mandatory client-verified TLS configuration. Explicit inbox,realtime selector; default disabled Foundation preserved. Missing trust/configuration fails startup.
- Added source regression tests TestMinimumRuntimeRejectsMissingTrustBeforeStorageAccess and TestRedisCutoffUsesExistingAuthStoreAndFailsClosed; no new framework.
- Posted immutable source closure and secure gateway/probe requirements directly in issue94 comments7624075933/7624133813.

## Broken or unverified
- Actual joint SQL/TLS test execution belongs to parent shared preparation; not run here. Parent reports Foundation00003 promotion52b1250e; this branch intentionally does not duplicate schema changes.
- Envoy inventory/generator/configuration still lacks Notification TLS upstream/activation. Existing50-route assertions and plaintext generator require coordinated Codex2 changes; adding inventory alone would break generation.
- Gateway certificate/client identity, server certificate mounts, TLS health probe and deployment registration remain Codex2 dependencies. Existing plaintext healthcheck is disabled-Foundation-only.
- Real Envoy/browser/SQL/session/replica acceptance and hosted exact-head CI/review remain pending. Existing frontend accepted tests/reviews preserved; no repeated frontend campaign.
- Digest/Moderation producers/Email/Reminder are unregistered. No full Notification completion, protected merge, staging, activation or deployment claimed.

## Next action
- Parent selectively adopts source increments, Foundation promotion and enrolls existing joint SQL/TLS selector. Keep original testcase hash unchanged.
- Codex2 coordinates secure upstream/probe/route registration using existing issue94 handoff; Codex3 retains feature implementation ownership.
- Do not touch parent checkout, Platform/CI/CD/infra/Dockerfiles, official specs, other worktrees or migration allocations00003/00004/00005.

## Notes for the reviewer
- Runtime source is an independently reviewable increment, not I01/I03/I04 completion. Existing lifecycle and accepted source verdicts remain unchanged.
