# progress.md — observability-baseline

## Verified state

- Branch / worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Base — develop and fetched origin/develop both 8c377b0492ccf9b50d42ae322aea54d886661eaa.
- December 4, 2026 session baseline — QUICK=1 scripts/verify.sh PASS.
- Final verification — make test PASS, including Go tests/vet/race, benchmark module, JWK tests, website typecheck/tests/build, Compose and strict OpenSpec.
- openspec validate observability-baseline --strict PASS.
- openspec validate --all --strict --no-interactive PASS, 12 items, 0 failures.
- openspec status — 4/4 planning artifacts complete, none skipped.
- Contract JSON parses, delta contains 14 requirements and 38 scenarios.
- git diff --check and scoped staged diff check PASS.
- Implementation completion — 0/8 checkbox entries across six work packages.

## Last session

- Goal — Gate 1 proposal from the owner-approved M0-14 brief.
- Changed — this change folder only, including proposal/design/delta/tasks/progress and two contract drafts.
- Source findings and selected technical decisions are recorded in design.md.

## Broken or unverified

- Existing config artifact rules use scalar strings and trigger CLI warnings. Written rules applied manually.
- Existing CodeInternalError 50001 maps to HTTP 400. Response semantics require separate behavior approval to change.
- Monitoring pinned integration, resource adequacy, actual free space, API overhead and S2 behavior await implementation evidence.
- Pipeline publication/delivery, operational startup and Gate 1/Gate 2 approvals remain separate gates.
- M0-13 failed drain and S2-FU-01–09 preserve their archived dispositions.

## Next action

- Independent Gate 1 review of the draft planning PR, then an explicit Apply request after approval.
- Implementation sequence — foundation, synchronous logs, durable correlation, metrics, deployment, integration/authorized S2 acceptance.

## Notes for the reviewer

- Review scoped namespace log access, telemetry filesystem containment, versioned release-reader rollout and private management access.
- Budgets are provisional. Exact digest/plugin lock and compatibility tests precede deployment work.
