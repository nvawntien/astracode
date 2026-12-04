# progress.md — observability-baseline

## Verified state

- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system.
- Base — develop 8c377b0492ccf9b50d42ae322aea54d886661eaa.
- Round 1 reviewed head — 5f6db5d0f461d984b4de64c92e1731ca5a27924b, REQUEST CHANGES.
- Prior-head evidence — make test passed, hosted checks read back as 19 success/3 intentional skips and strict OpenSpec 12/12.
- Revision checks — openspec validate observability-baseline --strict PASS.
- Revision checks — openspec validate --all --strict --no-interactive PASS, 12 items/0 failures.
- Artifact status — 4/4 complete. Contract JSON parses. Delta contains 14 requirements/43 scenarios.
- Revision git diff --check and scoped staged diff check PASS.
- Implementation state — 0/8 tasks done across six work packages. Intended pre-merge implementation checkpoint is 7/8 offline, with 6.2 actual S2 acceptance open.

## Last session

- Goal — focused proposal-only correction of G1-01–G1-04.
- Updated proposal, design, delta, contract draft and tasks. Added review-gate1.md with findings, disposition and validation.
- Defined main compatibility maintenance before implementation merge/v2 publication, then protected host installation before exact v2 deployment.
- Recommended operator-only Traefik HTTPS with separate mTLS/session scope and Grafana login, pending explicit exposure approval.
- Fixed storage identity/binding/no-fallback/idempotence and offline ENOSPC criteria. Added series/resource measurement criteria.
- Preserved fallback provenance through canonical equality with AttemptID without another event property or SQL change.

## Broken or unverified

- Existing scalar OpenSpec artifact-rule warnings remain. Written rules applied manually.
- Recommended operator ingress needs Gate 1 acceptance and verified DNS/certificates/operator grants before later enablement.
- Main maintenance review/merge, compatible host installation and implementation/runtime/browser/resource evidence remain future gates.
- Revised-head hosted checks require a new observed result. Prior full repository results apply to the reviewed prior head.
- Existing 50001-to-HTTP-400 behavior and all M0-13 failed/deferred obligations retain their recorded scope.

## Next action

- Independent Gate 1 re-review of this consolidated checkpoint on draft PR #84.
- After approval, explicit Apply request. Gate 2, maintenance merge, implementation merge, publication and live 6.2 remain distinct gates.

## Notes for the reviewer
- review-gate1.md records source evidence and all four proposed dispositions.
- Provisional CPU/RAM limits retained. Cardinality and resource criteria are planning assumptions awaiting measurement.
