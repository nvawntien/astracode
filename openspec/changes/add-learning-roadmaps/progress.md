# progress.md — add-learning-roadmaps

## Verified state
- Architecture correction branch fix/learning-http-architecture, baseline develop cff795df792ef5da509bf35c2fad01ccd2144cb0. Accepted188/189 business logic, official00001, application/domain, event contracts and workspace enrollment preserved.
- Session baseline NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test-quick PASS. Final make test with the same environment PASS including915 website tests, production build and40 strict OpenSpec items. Logs /tmp/c4arch-baseline and /tmp/c4arch-full.
- Existing HTTP/container tests PASS. TestRouterConfiguredLoggerCompletion covers successful, rejected and recovered-panic responses, one configured shared completion, correlation/route/app-code metadata and secret exclusion. TestRouterThirteenContractRoutes preserves all13 operations. GOWORK=off Go1.25.8 focused run PASS.
- Final GOTOOLCHAIN=go1.25.8 python3 services/learning/scripts/test-postgres.py --credit PASS with real PostgreSQL15.6, Redis and full Learning race tests/no skips, including R01–R04, process mTLS, expiry/strict JSON, authoring/progress restart and credit rollback/replay/retirement. Log /tmp/c4arch-postgres-final. These remain disposable candidate fixtures, not staging acceptance.
- Go vet ./... in services/learning, strict own change validation and diffcheck PASS. Normalized comparison proves extracted DTO/handler/strict parser/identity logic unchanged except package/receiver naming. Final command-server compile passed after using the existing runtime log-error category.

## Last session
- Extracted typed DTOs, named learner/authoring handlers, transport helpers and claims consumption into inbound/http/handler. Router now registers13 routes and composes middleware only; deadline/no-store middleware is separate.
- Installed shared metadata → UnifiedLogger → Recovery in repository order. Container.Config.Logger supports explicit injection; executable uses shared release logger and existing optional LOGGER_ENVIRONMENT/LOGGER_LEVEL conventions. Nil embedded config uses shared release logging.
- Two bounded subagents audited conventions/semantic preservation and supplied actual router regression tests. No frontend, producer, schema, gateway or Platform edits.
- Root shared/website checks and production build passed. Independent source audit found shared learning-service identity exclusion and one unsupported error category; category corrected to runtime. No architecture verdict fabricated.

## Broken or unverified
- Shared pkg/logger serviceIdentity excludes learning-service. Owning enrollment requested from Codex2 in135/7651412463; runtime currently normalizes the service identity to unknown. Version remains unknown when no build metadata is supplied. Do not bypass shared privacy policy.
- Task6.1 remains unchecked pending configured-identity integration and genuine exact-head architecture review. Existing remaining runtime tasks and actual staging/browser acceptance remain open; historical source schema2.1 evidence is retained.
- Existing188/189/202 are merged. No compatible open Learning architecture PR exists. New correction PR requires owner authorization. No hosted checks or deployment for this correction claimed.

## Next action
- Authorize a focused Learning architecture correction PR; obtain exact-head independent review, hosted CI and compatible integration. Codex2 owns shared identity enrollment and deployment, Codex3 Notification/frontend, Codex1/8 authenticated producer/history dependencies.
- Keep Reading deployment independent of Practice. Do not alter permanent contracts, applied00001 or accepted business behavior.
