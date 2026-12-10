# Notification producer adoption handoff — 2026-12-10

Status: Contest source pin/mapping has actual Codex5 technical concurrence and Codex2 integration technical
acceptance, recorded below. Problem/Quiz has Codex8 owning concurrence, Codex7 consumer compatibility
and actual Codex2 integration technical acceptance7592588737, also recorded below.
Accountable human,
Apply, migration and runtime gates remain open; no such approval is inferred.
This answers Issue94 comment7550854814. It introduces no contract, source, schema or runtime change.

## Immutable source and retained evidence

Contest and Problem/Quiz technically accepted adoption pin:
`3ce3892b413344bd6d76ca0122c281afe1d70165`, paths **only `pkg/outbox/`**.
Its Git subtree is `478e59e24495a9045f227c9cb617f534cebc4768`, identical to independently reviewed
`8e13b47d7bbba46ab3e611a778fdb1aeef7b5c69`, executed PostgreSQL source
`f2b46a3a524d3dc0a07118cf31277d36c70ad352` and evidence checkpoint
`f0d191aeb74f118ba9f61dafdff358164c10d306`.
Independent I01–I04 source acceptance is recorded in baseline-reconciliation.md; no new independent review
is claimed. Contest metadata/pin acceptance is separately recorded below. Eleven real PostgreSQL tests PASS
without skips at f2b46a3a;
postgres-verification.md and evidence/postgres-20261206T111012Z retain the one consumed authorization,
actual Go1.25.8/source hashes, capped fixture/test execution and cleanup. This evidence is reusable only for
identical source/schema/test inputs; it does not cover a new owning-service bridge, migration or Kafka.

Integration owner should extract/review only this subtree into the combined tree, retaining provenance and
existing module dependency ownership. Do not merge the entire PR89 or mixed provisional branch for this dependency.
No generated/proto/gateway changes or new sender infrastructure are needed for adoption.

## Concrete mapping metadata and actual technical acceptance

These are local registry metadata, not new CloudEvents attributes. The permanent M1-06 registry and semantics
remain authoritative for full type/schema/key/cohort. Contest identifiers are technically accepted below;
Problem/Quiz identifiers have owning technical concurrence, consumer compatibility and Codex2 integration
technical acceptance.
Neither status grants bounded producer Apply or runtime use.

| Registry version | Producer | Kind | Full v1 types | Destination | Lane | Cohort | Key format |
|---|---|---|---|---|---|---|---|
| `contest-notification-v1` | `contest` | `contest` | `astracode.contest.registered.v1`, `astracode.contest.starting-soon.v1`, `astracode.contest.finished.v1`, `astracode.contest.standings-finalized.v1` | `astracode.contest.events` | `contest-lifecycle.v1` | `contest-lifecycle` | canonical UUID contest_id |
| `problem-notification-v1` | `problem` | `problem` | `astracode.problem.content-submitted.v1`, `astracode.problem.pre-check-completed.v1`, `astracode.problem.review-pending.v1`, `astracode.problem.moderation-decided.v1` | `astracode.problem.events` | `content-review.v1` | `content-review` | positive decimal content_id |
| `problem-notification-v1` | `problem` | `quiz` | same four Problem full types | `astracode.problem.events` | `content-review.v1` | `content-review` | canonical UUID content_id |

Actual technical receipts:

- [Codex5 owning-bridge concurrence7592123471](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592123471)
  explicitly inspected handoff `3d2b6e4456af5f6d8c1c792ef49b9d505d4037d7` and the pinned Store source.
  Contest already passes its native business `*sql.Tx` through RegistrationPublisher. Propagate every error to
  Transact for rollback; preserve business-before-stream lock order and test local timeout/deadline effects.
- [Codex2 integration technical acceptance7592166999](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592166999)
  accepts exactly the Contest source pin/subtree and all Contest metadata in the table. This resolves the
  technical pin/mapping question. It is an implementation metadata choice under accepted M1-06 semantics,
  not accountable human/Gate approval, schema allocation or bounded task2.1 Apply.

- [Codex8 Problem/Quiz owning technical concurrence7592262335](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592262335)
  accepts the exact Problem/Quiz source pin and metadata rows in this handoff, including positive canonical
  decimal Problem IDs, canonical Quiz UUIDs, all four review types and pre-check pass then Pending as two
  distinct facts in one owning transaction. Codex2 integration technical acceptance is separately recorded below;
  this owning technical concurrence grants no P1 Apply or accountable human approval.

- [Codex7 consumer compatibility ACK7592265391](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592265391),
  consumer source `d624e577618d8f98afdb62e3adb3c1946d44deb8`, confirms permanent full types/source/topic
  and decimal Problem/UUID Quiz subjects. Moderation selects moderation-decided and pre-check-completed;
  failed pre-check yields an author notice, pass/system_error yields none, and unselected types do not poison
  future deduplication. Preserve distinct pass/Pending facts, historical identities, immutable replay bytes/IDs
  and one cross-type barrier. This is consumer compatibility only, not bridge/schema/producer integration
  approval. No Member3 source/tasks/evidence changes or successful Counts follow.

- [Codex2 Problem/Quiz integration technical PASS7592588737](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592588737)
  closes the Problem metadata question: exact source/tree, `problem-notification-v1` / `content-review.v1`,
  producer/kinds/source/topic/keys and four permanent type rows above are accepted. Pass then Pending remain
  separate ordered facts on the same business transaction; no bypass lane, new wire data or alternate relay.
  Owning bridge/writer/legacy/authorization review and actual producer Apply/schema/SQL/Kafka gates remain.
  Counts remain unavailable until authoritative completeness.

The two Contest receipts preserve four v1 lifecycle metadata rows for stable fingerprint, canonical nonzero UUID contest_id
subject/key, `outbox.UUIDKey`, `Legacy=false`, immutable original bytes and actual producer validation, including
the 65536-byte limit. Only separately authorized registered/starting-soon transitions may be implemented in
Contest task2.1; no finished/standings scope, per-type/revision lane or v2 is authorized. Owner-local migration,
version/catalog/grants/startup and actual bridge atomicity/replay/concurrent cross-type barrier tests remain
required. The shared eleven-test fixture result is not those owning-service results.

Source is `astracode/contest-service` or `astracode/problem-service`, respectively; `Legacy=false`.
Use `outbox.UUIDKey` or `outbox.DecimalKey` accordingly. Include all listed metadata rows in each owning
registry so its fingerprint is stable across separately enabled transitions; do not add per-event/review/schedule
lane suffixes. This does not authorize implementation of finished/finalization or any unrelated feature.
`ValidateData` is required and producer-owned: implement accepted schema plus permanent semantic/correlation
rules; it must not be a permissive stub. Function bodies are not fingerprinted, so changed validation semantics
require reviewed version evolution. No v2 mapping or independent v1 lane per type is authorized.

## Owning transaction and SQL prerequisites

1. Construct the full required immutable publication set and run `Registry.Prepare(fact, inputs)`; keep stable
   logical command/fact identity, global event UUID and separate publication UUIDs. Resolve uncertain business
   commit/replay from owning durable state before enqueue; duplicate INSERT is not command recovery.
2. Call `postgres.Store.Enqueue(ctx, owningTx, prepared)` with the **same existing business `*sql.Tx`**.
   Nil is rejected; the library cannot prove which database created a nonnil transaction. Composition must
   enforce owner/database identity. Problem's GORM context needs a reviewed bridge to its actual underlying
   `*sql.Tx`; never open a second transaction. Contest may pass its current native transaction directly.
3. Roll back business state and every publication on **every** Prepare/Enqueue error, including mapping or
   validation errors that do not abort PostgreSQL automatically. The caller alone commits. Acquire business
   locks first and outbox stream locks last; preserve the owning lock order. Enqueue sets transaction-local
   lock_timeout=2s and statement_timeout=3s; review compatibility with caller deadlines and remaining statements.
4. Provision compatible owner-local `outbox_registry_versions`, `outbox_streams`, `outbox_facts`,
   `outbox_publications`, `outbox_recovery_actions`, constraints/indexes via a separately allocated/reviewed
   owning Goose migration and expected schema version. The exact reference is
   `pkg/outbox/postgres/testdata/schema.sql`; it is a fixture, **not a released migration or runtime DDL**.
   Ensure unqualified names resolve only in the owning database/schema with least privileges. No cross-service
   table access. Do not silently allocate a migration number or promote a candidate.
5. Registry version/fingerprint guards and stream locks establish commit-ordered sequence for producer/kind/key.
   FAILED, leased and retry-wait heads block later types in that destination/lane. Preserve barriers, immutable
   bytes/IDs, required version siblings and consumer effect deduplication. No direct Kafka or alternate relay.
6. Before acceptance, test the actual owning bridge: state rollback on publication failure, complete-set atomicity,
   same-transaction rejection, stable replay, concurrent ordering and cross-type failed-head behavior.
   Shared-store SQL PASS does not replace these tests, real Kafka, runtime/security/capacity or release gates.

Problem pre-check pass and Pending are **two distinct facts**, enqueued in that order in the same owning
transaction; they are not same-lane siblings of one fact. Claim/hide/delete/supersession adds no new event type.
Counts remain UNAVAILABLE until authoritative lifecycle coverage. Historical-detail acceptance and producer
Apply remain separately gated in PR114; moderation recipient UI/digest work remains Codex7/Codex3-owned.

## Safe unpublished checkpoint recovery inventory

Available immutable local objects, inspected without modifying their original worktrees:

| Source | Available material | Adoption restriction |
|---|---|---|
| `cc52fce7a21b76832700899f9e34b81ab83df81c` | Provisional Submission/observation corrections, owner-review-corrections.md and owner-review-evidence | Focused M0-14 semantic verdict requested in PR89 comment7459106258 remains open; not shared-core adoption |
| `bd2321ae0f0a8cc3440745dcae5e8c6c4d28fb0f` | Separately reviewable provisional threshold dashboard amendment | No dashboard loading or broad import |
| `79991754c0be63a22317adf06e60b95380e17554` | Campaign README/tests/run/compose/readiness; provisional worktree clean at this head | Prior resource grant consumed; new dual-owner exact-source/window authorization required for fifteen SQL tests |

Existing provisional path `/home/vantien/Projects/go/astracode-m1-13-provisional` and branch
`wip/m1-13-on-m0-14` remain untouched. Objects are recoverable by explicit narrow reviewed extraction;
no claim is made about unavailable private evaluator/SQL output or unrecorded source. Do not fabricate missing
evidence, retest consumed fixtures, overwrite the worktree or import mixed history to acquire the shared core.

## Current evidence and acceptance still required

Read-only Git subtree equality PASS across all four pins. The full checkpoint now runs against explicit
immutable inherited merge `3ce3892b413344bd6d76ca0122c281afe1d70165`, whose parents are retained SQL
checkpoint `f0d191aeb74f118ba9f61dafdff358164c10d306` and reviewed develop
`0855e6bb8cf66af1484294952048c0170c427dc7`. Original `eff1bd4` ancestry and all historical member/core/SQL
checks remain. Every external tracked/untracked delta from that exact inherited tree is still rejected;
no directory exemption, moving ref, receipt rewriting or source adoption is introduced. Core checks cover
both committed and working-tree changes. Historical stale-check failures remain historical results above.

Ten offline Git regression groups exercise accepted inheritance/own change plus rejected unstaged inherited,
staged canonical-spec, committed external, untracked external, committed/working/untracked core and invalid ancestry
controls. Full checkpoint, those regressions, selected strict OpenSpec and whitespace PASS; no local Go/make,
PostgreSQL/Kafka, Docker or capacity preflight under the shared-host hold. This is checker verification only.

M1-13 remains **4/13**; no task is newly ticked. Contest technical pin/mapping question is resolved by the
actual receipts above; Codex5 carries it into the separately requested bounded task2.1/accountable-owner
decision. Problem/Quiz owning technical concurrence and Codex7 consumer compatibility are recorded;
Codex2 integration technical acceptance is recorded. No owner migration/Apply/runtime authority
is inferred. No merge, archive, deployment or activation.

## Consolidated execution packet eligibility

No new execution is requested or authorized by this checker correction. Reuse the unchanged eleven-test
shared-store result; do not rerun its consumed fixture. The existing provisional fifteen-test Submission packet
at `79991754c0be63a22317adf06e60b95380e17554` has concrete marker/source/hash/one-shot/lock/cgroup/cleanup
controls in its campaign README/readiness/run sources, but its owning review, exact new UTC dual-owner grant,
current host release and cached-artifact checks remain unmet. It is not a Notification producer fixture and
is not imported or executed to acquire this dependency.

For the actual Notification critical path, one consolidated producer acceptance packet can be frozen only after
Codex2 supplies central owning migration/catalog/grants allocation and exact
same-GORM-business-transaction bridge scope requested in Issue94 comment7592603046. Codex2's actual
central note7592589550 reserves no Contest/Problem version and requires service-history inspection plus a
scoped owning proposal first; Notification versions cannot be transferred to those databases. Owning approved source
must then name the actual state/publication rollback, uncertain-commit replay, concurrent cross-type barrier
and deadlines/statement tests with the allocated schema and unchanged adopted core. Concrete service adapters,
those SQL tests and their reviewed resource controller are not yet available here: no runnable command,
approval record, resource slot or successful owning result is fabricated. Reuse existing reviewed fixture
infrastructure when owners supply it; do not introduce another relay or competing resource controller.
