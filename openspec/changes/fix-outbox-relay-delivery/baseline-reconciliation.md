# Reviewed baseline reconciliation checkpoint

Independent source review accepted I01–I04 at `8e13b47d7bbba46ab3e611a778fdb1aeef7b5c69`.
This checkpoint imports reviewed develop and refreshes evidence/planning only; the reviewed sender, scheduler,
store, fixture definitions and tests under pkg/outbox remain byte-identical. No architecture is reopened.

## Git and ownership evidence

- Reviewed develop: `eff1bd491e5ac03d76248430652f09997cba9dbc`, M1-03 merged by PR #87.
- Normal merge commit: `dec94a9ccda9ab542dcfef3de4e12e2f4fbfde71`; no conflicts or force-push. Member runtime,
  protobuf/OpenAPI, schema-version and migration files arrived unchanged from reviewed develop. They are not
  M1-13-authored changes or execution of blocked integration tasks.
- `git diff --exit-code 8e13b47d7bbba46ab3e611a778fdb1aeef7b5c69 HEAD -- pkg/outbox`: PASS, empty.
- Scope verification uses eff1bd4 as the current PR base. The original a395294 member-diff base and older pins,
  commands, counts and limitations remain retained in integration.md and the historical evidence records.
- M0-14 PR #84 is OPEN at `7ba7b59d0beeb17f35566aa36f1f989bc14ab618` (read through committed Git objects).
  `git diff --stat 0a3ca4429c68e9a7ca66409125f09b90502879e2..7ba7b59d0beeb17f35566aa36f1f989bc14ab618 -- pkg services/submission workers/judge`
  is empty. New paths are member evidence/native tooling; none was executed or modified. The complete intersection
  remains **10 future direct overlaps / 15 protected dependencies**, no pkg/outbox overlap.
- No member branch/worktree, production Submission integration, accepted ADR, M1-06 schema/inventory or shared
  infrastructure was edited. Tasks 2.1–3.3 still require reviewed M0-14 integration and separate authorization.

## Workload acceptance status

The Orchestrator approved PR #91's planning assumptions and draft, then explicitly instructed that it remain
pending normal GitHub review: **not an accepted repository NFR requirement until merged**. It is OPEN at
`0bca0dadbe7d73e781ddc24241647993c4740509`, synchronized with eff1bd4. Its four-file documentation scope,
1,395-contest-submission profile, separate practice/custom/publication hypotheses, 200-participant scope and
74 other unchanged NFR rows passed local verification. PR #91's CI and OpenSpec completed successfully at this
head; exact required-context comparison and review gate are recorded in that PR.

The develop ruleset requires one independent approval and approval of the latest push by a non-pusher. GitHub
reports REVIEW_REQUIRED, with no independent approval. No administrator bypass or merge is authorized here.
M0-15 remains incomplete. PR #89 does not merge the documentation branch or treat its rates as accepted NFRs.
If PR #91 later merges, import it through reviewed develop and append the actual baseline/acceptance evidence;
its current pending state does not block independent reliability or scheduler verification.

## Executed verification on the reconciled baseline

- `(cd pkg && GOTOOLCHAIN=go1.25.8 go version)`: go1.25.8 linux/amd64.
- Prior reviewed baseline `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./... && GOTOOLCHAIN=go1.25.8 go vet ./...)`:
  PASS before the merge.
- Reconciled `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./... && GOTOOLCHAIN=go1.25.8 go vet ./...)`: PASS.
- `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race -count=1 -json ./... > /tmp/m113-reconciliation-race.json)`:
  PASS; **54 top-level tests PASS**, including 25 outbox tests/helper entry point; eleven PostgreSQL tests SKIP;
  zero failures. The extra test versus prior 53-pass evidence comes from merged M1-03 contenttrack tests, not new
  M1-13 runtime code. Prior evidence counts retain their original baseline provenance.
- `OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive`: **13 items PASS**, zero failures;
  merged add-content-tracks adds one item. Existing long-text/config-shape notices are not requirement waivers.
- `OPENSPEC_TELEMETRY=0 openspec validate fix-outbox-relay-delivery --strict --no-interactive`: PASS.
- `python3 openspec/changes/fix-outbox-relay-delivery/checkpoint-check.py`: links/tables, 36 scenario mappings,
  unchanged 3/13 task checks, member intersection/protected paths, eff1bd4 ancestry, unchanged reviewed outbox tree
  and bounded current PR scope PASS. Historical pins are not silently rebased to imply new execution evidence.
- `git diff --check` and `git diff --cached --check`: PASS before the evidence commit.

No new source-test failure occurred. Full make test, database/Kafka/native/shared resource tests, benchmark,
migration/cutover, deployment and Azure operations were not run locally under this bounded authorization.
Existing remote CI PostgreSQL suites are not execution of the eleven opted-out shared-store tests. Exact
post-push CI/check-run evidence is recorded in PR #89 and the final response without a self-referential commit.

## PostgreSQL evidence and task accounting

There is still no positive exclusive host-window confirmation from **both the Orchestrator and M0-14 owner**.
The latest instruction explicitly keeps execution pending. Historical member window/cleanup artifacts and absence
of a visible process do not authorize a new run. No fixture was started, no image pulled and no owned database,
container/network/volume/listener needs cleanup. There is no runtime failure diagnostic or successful SQL evidence.

All eleven tests compile and SKIP: atomic enqueue/immutable bytes; duplicate sibling rollback; concurrent claims;
post-lock DB clock/stale owner; ordered commit/failed lanes; drained mapping evolution; recovery audit/corrupt
refusal; counter/due time; same-version drift/concurrent mapping; dispatch enforcement; expired-dispatch uncertainty.
The last two test names are TestPostgresDispatchStateEnforcement and TestPostgresExpiredDispatchUncertaintyExactlyOnce.
None is represented as a non-skipped PASS. Task 1.3 stays **incomplete**; task total remains **3/13**, not 4/13.

A future run requires the existing exact limits: one independently owned marked PostgreSQL DB/project, ephemeral
loopback port, PostgreSQL 1 CPU/512MiB/256MiB tmpfs, test process 1 CPU/256MiB, <=10 minutes including bounded
failure diagnostics/cleanup, and no concurrent resource-sensitive M0-14 acceptance. Exactly one run; on failure
retain diagnostics and remove only owned resources, without replacement or budget expansion. The current checked-in
fixture definition alone is not window permission or evidence of enforced test-process limits. A future operator
must verify those controls before starting. Do not tick 1.3 without all eleven non-skipped PASS and cleanup proof.

## Focused future sender feasibility

[sender-feasibility-plan.md](sender-feasibility-plan.md) defines a future healthy-connection/current-candidate
experiment: phase timings for spawn/IPC/client init/ACK/Close/reaping, per-publication process/connection overhead,
CPU/memory/FD/PID peaks and short sustained/burst/drain observation against explicitly labelled workload inputs.
It retains the candidate and its bounds, proposes no persistent implementation, and claims no measured capacity
or Contest NFR acceptance. Kafka execution/resource budget and any future harness remain separately unauthorized.

Stop for independent review. No Gate 2, M1-13 merge, bypass, archive, deployment or Azure operation.
