# Independent review remediation checkpoint

Gate 1 remains OPEN. No self-approval; 0/14 implementation tasks complete.

| Finding | Disposition and review evidence |
|---|---|
| G1-01 | Contract revised: separate standings-finalized; combined finished retained with revision/input/application identity. See semantic handoff §Contest lifecycle and both schemas. Correction/rerating remains a separate product decision. |
| G1-02 | Contract revised: monotonic attempt revision, trusted admission versus receipt/completion, replacement and authoritative recovery dependency. Synthetic duplicate/stale/rejudge/late/replay/unknown tests; no runtime revision implementation claimed. |
| G1-03 | Identity/window revised and fixtures added. BLOCKED for delivery activation: schedule-validity mechanism and late-registration/reschedule catch-up policy need Orchestrator selection from documented alternatives. |
| G1-04 | KPI mapping supplied; track and actual Pending fact added. Incomplete denominators, broken pre-check classification, cohort/calendar policy and Auth publication owner remain explicit limitations/decisions. No Analytics implemented. |
| G1-05 | Consumer routing enforced; raw bytes and lossless signed-int64 range verified. Unknown optional fields remain compatible; producer allowlists/correlation retained. Synthetic tests do not prove durable effects. |
| G1-06 | Owner-controlled moderation read proposal, accepted ADR baseline and M1-13 handoff reconciled. Auth registration/verification remain Auth-owned but implementation task assignment requires Orchestrator. No Notification → Problem details RPC added. |

Inventory: 12 → 14 event types; added contest.standings-finalized and problem.review-pending.
Draft schemas changed before first release; no deployed v1 upgrade asserted.
Baseline: PR #88 692b939829afabf0bf9dc53f8c6893378d4b3e6c; develop a395294d89933c96354ab38512609b1d08178a39.
Both assigned worktrees were clean and had no post-reviewed commits. Fetch origin succeeded; GitHub resolves
legacy remote go-judge-system to nvawntien/astracode. No remote URL or branch replacement performed.

Verification commands (run in M1-06 worktree):

- `npm --prefix docs/architecture/contracts/events/checks ci --ignore-scripts`: passed, locked 6 packages, zero audit vulnerabilities.
- `npm --prefix docs/architecture/contracts/events/checks test`: passed, 133 tests including all registry schemas/examples and new positive/negative cases.
- `openspec validate add-notification-event-contract --strict --no-interactive`: passed.
- `openspec validate --all --strict --no-interactive`: passed, 12 items; existing long-requirement informational notices.
- `make test-quick`: passed on clean baseline.
- Local Markdown target check: 7 contract/planning Markdown files, 22 relative targets, zero missing. External links not fetched; accepted ADR/source evidence read via committed Git objects.
- `git diff --check`: passed.
- `git diff --name-only 692b939 -- pkg services workers website proto envoy .github`: empty; no runtime, judge, gateway or CI edits.

The standalone Harness Engineering document is absent; applicable harness instructions are AGENTS.md,
openspec/config.yaml, docs/process/workflow.md and scripts/verify.sh. progress.md was absent at baseline.
The broader planned integration-events.md is absent. Neither absence is hidden by creating unrelated docs.
- `make test`: passed full Go tests/vet/race, benchmark/JWK checks, website typecheck/tests/build, Compose configuration and strict OpenSpec. Existing website ESLint warnings remain; no check was weakened.
- `GOTOOLCHAIN=go1.25.8 make test`: PASS. The initial ambient run used Go 1.27 and warned; this rerun used the required version. Existing website lint warnings remain.
- Final compatibility follow-up: exact numeric identity guards do not constrain unknown optional numeric fields; two additional raw fixtures cover wide integers/exponents. Final suite: 133 PASS.
