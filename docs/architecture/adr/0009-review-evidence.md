# M1-11 independent review remediation evidence

ADR-0009 remains **Proposed**. Explicit Orchestrator acceptance is required for the SMTP transport and the
trade-off suppressing uncertain retry even at the cost of a missed reminder. Managed sending remains disabled
until reviewed schedule validity, recipient eligibility and capacity/isolation evidence exists.

Baseline PR #90: `8608a4c38a25f947e70a2f8e355fe029edd45a8f`; no post-reviewed commits or worktree modifications.
Accepted architecture: develop `a395294d89933c96354ab38512609b1d08178a39`, ADR-0005 and ADR-0007 read from
committed sources. Corrected M1-06 dependency: `96e409ff830a18c458d83cb2e083fc866089b17d` (draft PR #88).
Exact reminder schema and semantic handoff were read from that Git object, not an uncommitted member tree.
Auth adapter, SMTP tests/configuration and verification/password-reset source were inspected locally.

| Finding | Disposition | Remaining review |
|---|---|---|
| M1-11-01 | Ownership fencing, possible-start intent, stale sender, claim-expiry recovery, non-acceptance, accepted DATA/failed QUIT, lost DATA reply and post-acceptance crash obligations specified | Proposed missed-email trade-off; M1-10 schema/worker/transport tests and Auth regression evidence |
| M1-11-02 | Corrected exact contract pinned; pending/claimed obsolete schedule work, expiry and reschedule handoff specified | Orchestrator-approved validity mechanism and late-registration/catch-up policy; no Notification → Contest dependency approved |
| M1-11-03 | Separate credentials distinguished from shared quota; explicit Notification limits, retry budgets and reserved Auth capacity gate | Measured controlled-recipient burst evidence, sender/TLS/egress/runtime secret identity checks; managed sending disabled |

Validation in astracode-m1-11:

- `make test-quick`: PASS baseline.
- `openspec validate --all --strict --no-interactive`: PASS, 11 items; existing long-requirement informational notices.
- `make test`: PASS: Go test/vet/race, benchmark/JWK checks, website typecheck, 24 test files/620 tests, build, Compose and strict OpenSpec. Ambient Go 1.27 produced a required-version warning; explicit Go 1.25.8 rerun is recorded below.
- Local Markdown target validation: ADR's 10 relative targets exist; external RFC/GitHub links not fetched. References were verified against committed Git objects and current Auth source.
- `git diff --check`: PASS.
- Changed-file scope: ADR-0009 plus this directly necessary review evidence only. No runtime/CI/deployment changes.

No live email, relay quota/load test, recipient lookup RPC, managed secrets/resources or deployment was performed.
No runtime Apply, accepted ADR edits, OpenSpec archive, self-approval, merge or protection bypass occurred.
Hosted exact-head CI and independent re-review requests are recorded on existing draft PR #90 after push.

- `GOTOOLCHAIN=go1.25.8 make test`: PASS with the required toolchain, including all Auth regression suites. No new SMTP uncertainty/runtime claims are inferred from existing tests.
- Final local Markdown check: 11 relative targets in ADR-0009, all exist. Scope and whitespace rechecked before commit.
