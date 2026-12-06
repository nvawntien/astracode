# Planning verification and Gate 1 evidence

Historical planning record. The subsequent authorized bounded apply and its current evidence are in
[bounded-apply-evidence.md](bounded-apply-evidence.md); statements below describe planning time only. The latest revised checkpoint is
[review-continuation.md](review-continuation.md).

No implementation tasks or runtime acceptance tests were executed. This is an implementation proposal, not an
apply session. M0-12 is complete via PR #86, merge a395294; M1-13 is a separate planning branch from that develop.

## Exact commands/results

- `openspec context --json`: resolved /home/vantien/Projects/go/astracode-m1-13, nearest repo root; config context
  applied. Existing rules fields are YAML strings instead of arrays; CLI warns it ignores them. Their constraints
  were manually followed; the shared config was not edited.
- `openspec list --json`: no active local changes before creation. `openspec list --specs` and `openspec show
  submission --type spec` / related judging/migration reads grounded the capability choice and preservation rules.
- `openspec new change fix-outbox-relay-delivery`: scaffold created using configured spec-driven workflow.
- `openspec instructions <proposal|specs|design|tasks> --change fix-outbox-relay-delivery --json`: templates and
  dependencies read before each required artifact. Artifacts and dependencies reread from disk.
- `OPENSPEC_TELEMETRY=0 openspec validate fix-outbox-relay-delivery --strict --no-interactive`: PASS.
- `OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive`: 12 passed, 0 failed; existing main-spec
  informational notices about long requirements remain.
- `OPENSPEC_TELEMETRY=0 openspec status --change fix-outbox-relay-delivery`: 4/4 planning artifacts complete; this
  file-existence status is not task implementation or Gate 1 approval.
- `python3 /tmp/m1-13-planning-check.py`: PASS. Local links/tables, 13 unchecked tasks, 17 scenarios with evidence
  mapping, 21 existing implementation/doc targets (10 direct overlaps), 15 protected member paths and change-only
  scope checked. Checker source is included in the draft PR for reproducibility.
- `git diff --check` and staged/committed diff whitespace checks: PASS.
- `GOTOOLCHAIN=go1.25.8 go version`: go1.25.8 linux/amd64 available. Default `go version` is experimental 1.27;
  it is not the implementation toolchain. No Wire/protobuf generation was run.
- `gh pr view 84 --json headRefOid,state`, committed Git diff and object reads: PR open at refreshed head
  491862d485803f103529bf4b34abf0067f9fdbce. Matrix uses that exact snapshot; runtime seams were unchanged from
  the initial 23b8442 inspection. No member worktree/native fixture was accessed.

## Skipped / not evidence

`make test-quick` and `make test` were not run locally for planning; they create local environment files, install
dependencies and run runtime suites. No Go unit/integration/race, PostgreSQL/Kafka fault injection, migration,
promtool evaluator, native fixture, benchmark, live telemetry, cutover or deployment was executed in this session.
Those named tests/tasks are future evidence. Existing PR CI runs independently and exact run status is recorded
in the draft PR; success on unchanged runtime code is not M1-13 implementation acceptance.

## Gate 1 review checklist

- Approve new publication/fact/stream/recovery layout and coordinated old-writer cutover, not mixed-old/new operation.
- Review claim token/expiry fencing, immutable resend and late duplicate versus first-progress ordering distinction.
- Confirm M0-14 wait boundary and observer interpretation handoff; no replacement correlation helper.
- Confirm M1-06 schema/lane/key expectations and synthetic-only shared contracts, no milestone takeover.
- Receive Codex 3 / M1-04 transition handoff confirmation through owning review without expanding their work.
- Review delivery-plan corrections in handoffs.md separately; plan remains unedited.
- Assign independent disposable acceptance resources and alert-loading review later, not native/shared runners now.
- Stop at Gate 1. Any apply, member integration, merge or deployment requires separate authorization.

## Five-finding Gate 1 revision

M1-13-01: contracts/relay.md reviewed registry/uniqueness/evolution rules; M1-13-02: design capacity/supervised
Sarama lifecycle and fresh database-clock checks; M1-13-03: enforced bounded/resumable cutover and compatible
forward recovery; M1-13-04: failure classification and separate corrupt-data remediation; M1-13-05:
contracts/observability.md counter/threshold/freshness/SLO meanings and owner handoffs. Proposal and tasks reflect
these choices; 13 tasks remain unchecked, with the original pre/post-M0-14 split unchanged.

Read-only refresh: `git diff 4f1cef3..491862d -- pkg services/submission workers/judge` returned no runtime changes.
Full member path intersection rerun at 491862d485803f103529bf4b34abf0067f9fdbce: 10 direct overlaps and 15 protected
dependencies unchanged; new helper packaging adds one non-overlapping existing Dockerfile target. Existing Sarama
v1.46.2 module-cache SyncProducer/AsyncClose sources were inspected, not executed. No member/native fixture run.

Revision commands: `python3 /tmp/m1-13-planning-check.py` (PASS: 30 mapped future scenarios, 13 unchecked tasks,
22 existing targets, overlap/protected paths, links, Markdown tables and change-folder-only scope);
`OPENSPEC_TELEMETRY=0 openspec validate fix-outbox-relay-delivery --strict --no-interactive` (PASS);
`OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive` (12 items passed, 0 failed);
`git diff --check` (PASS). Exact revision SHA/CI results and checker source are recorded in PR #89 after push.
The earlier 17-scenario evidence above is historical. No migration, sender, lock-contention, fault-injection,
shutdown or alert runtime acceptance was executed. External cutover authority, resource authorization, M0-14
integration, M1-06 mapping review and independent Gate 1 re-review remain gates, not assumed approvals.
