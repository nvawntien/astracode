## Context

Contributor-executable Foundation: module/CI, migration harness, shared authorization/offset/native interfaces and A/B/C probes before feature code.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns no added behavioral delta. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central Foundation owner. Prerequisites: none beyond its own Gate 1 and separately authorized Apply. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**F01 — Register Notification module in repository verification and required CI immediately.** Own `services/notification/go.mod; scripts/verify.sh; CI module/test matrix`. Acceptance: Go1.25.8 make test-quick/full and exact-head CI explicitly run Notification; TestFoundationDefaultDisabled passes; no silent unregistered module or business workers.

**F02 — Create reviewed owning schema/entities and migration startup contract.** Own `services/notification/migrations/ (versioned corrections, original00001 preserved); internal/domain; schema-version adapter`. Acceptance: TestFoundationSchemaInvariants and role/rollback/version-mismatch cases pass in separately approved owning SQL fixture; no runtime DDL.

**F03 — Implement shared Actor/session/visibility and exact ticket-claim primitives.** Own `internal/application/port; internal/domain/auth; inbound/http/trust adapter; approved gateway exp metadata contract`. Acceptance: TestSharedActorPolicy covers original iat/exp, token-role refresh semantics, cutoff, unsupported role, digest predicate, forged/missing expiry and unavailable revocation; no business handlers.

**F04 — Provide transactional effect/disposition and contiguous partition frontier infrastructure.** Own `internal/adapter/inbound/kafka/base; internal/application/port; postgres transaction/disposition helpers`. Acceptance: TestPartitionFrontier blocks later completion, handles observed numeric gaps, unsupported/malformed durable disposition and rebalance generation; permanent raw/identity fixture conformance passes.

**F05 — Freeze shared native DTOs and reviewed generation tooling before clients.** Own `internal/application/port; contracts manifest; generation targets and approved proto/package ownership registry`. Acceptance: Pinned protoc/plugins generation and regeneration-diff check pass for approved contract sets; unapproved external sets fail explicitly and are not imported; first approved client generation belongs here or affected child first adapter task, never integration.

**F06 — Publish deterministic doubles and executable A/B/C contract probes.** Own `internal/testkit; internal/contracttest/inbox; internal/contracttest/moderation; internal/contracttest/realtime`. Acceptance: Each make test-notification-unit SLICE=inbox/moderation/realtime command compiles/runs meaningful shared-policy/transaction/event/session probes without remote services or fixtures.

**F07 — Register migration/owning-DB harness and slice test commands.** Own `scripts/test-notification-postgres.sh; Makefile notification unit/db targets; scripts/test-postgres-integration.sh registration`. Acceptance: Reviewed make test-notification-db SLICE=... entrypoints exist and reject missing resource opt-in/incorrect marker; approved foundation SQL run records source/limits/cleanup; skipped tests are not PASS evidence.

**F08 — Wire disabled service composition and core contract/CI checks.** Own `internal/container; cmd/server; config; generation/contract CI checks; private listener test setup; explicitly approved R10 release/managed/staging source extension`. Acceptance: TestNoWorkersUnderDefaultFlags, ingress/schema health and cleanup tests pass; no public feature route or SMTP starts; API/proto/206 checks and approved generated-diff check run in CI from Foundation.

**F09 — Publish F-READY candidate evidence and lifecycle publication recipe.** Own `Foundation README; permanent ledger candidate receipt; gate checklist`. Acceptance: All three slice probes, quick/full, locked contracts, SQL harness and exact-head CI pass; candidate commit recorded, actual ready_commit remains null until genuine merge/staging/archive/postmerge receipts.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Foundation must register module checks, migration harness, codegen/check entrypoints and all three slice probes before F-READY. It enables no business route/worker.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

Foundation F08 runs permanent contract/lifecycle commands and synthetic lifecycle fixtures. The proposal-only snapshot validator is deliberately excluded from implementation CI. Shared REST draft stays with Final Integration; Foundation archives retain the stable permanent contract index and published revision/hash.

## Focused Gate 2 acceptance corrections

R09–R11 reopen F02/F04/F07/F08/F09. [NULL/identity SQL cases](../../../docs/architecture/notification/evidence/add-notifications-core/sql-reproductions.md)
and a hardened single-supervisor fixture require new separately authorized SQL acceptance. The self-owned package
and [bounded staging extension proposal](../../../docs/architecture/notification/delivery/README.md) establish the exact additional Platform/release
approval dependency. Shared delivery wiring is not implemented without it. No staging exemption or feature scope expansion.

## Authorized R10 source execution

Independent R09/R11 PASS and R10 scope PASS at b058120 were supplied by the Orchestrator; source implementation
is now authorized within F08/F09. Historical records remain untouched. Explicit release v1/v2 profiles preserve
old receipts; only v2 S2 has the inactive Notification workload. Protected-main executor promotion, OCI publication,
managed bootstrap/migrations, actual certificates/role/fencing/admission/shutdown/staging and normal lifecycle
remain separately gated. DEV-READY is separately approved for local A/B/C after each own Gate1/Apply, with
no feature merge/staging/archive/activation before required Foundation dependencies. See permanent onboarding.

## Member 3 dependency review at cfb49b1

This is a **proposed central correction**, requiring focused approval before shared implementation or
member adoption. It neither changes schema2 nor extends bounded child Apply. Review source:
`cfb49b1be0e3eb31c251b82211d30a6709a97435` in PR100. B01 is recorded complete there; B02/B03/B05
remain partial. Foundation's older child packet is not the current member progress record.

### B02 — hold conflicting facts; never classify them as completed

**Recommended policy for approval: durable incident plus partition hold, with no automatic repair/skip.**
`Store.ApplyFactOnce` compares the canonical known-field digest under `(source,event_id)` and rolls back on
`ErrConflict`. Preserve that result and the original fact/effects. PR100's
`TestModerationClaimLeavesConflictAndLaterRecordUnresolved` correctly stops before `Frontier.Durable` and
`MarkOffset`. A conflict is not malformed/unsupported/unselected and must never use those dispositions.

Central F04 would add a separate `event_conflict_incidents` table in a new owning migration: primary key
`(topic text, partition integer>=0, offset_value bigint>=0)`, `value_digest bytea(32)` (length CHECK),
`accepted_known_digest bytea(32)`, `incoming_known_digest bytea(32)`, `first_seen_at timestamptz`.
All fields NOT NULL; the two known digests must differ. Position and digests are immutable; retry inserts
the identical incident idempotently, and mismatching incident bytes fail closed. No raw value, moderation
comment, content, recipient identity, credentials or error text is retained. This is diagnostic evidence,
**not** a transport disposition or effect receipt. Persist it only after rollback of the rejected effect
transaction; incident write failure still holds the partition. A changed raw record at an already recorded
position is a separate transport-integrity alarm, not permission to replace an incident.

Notification owner opens a restricted operator incident containing position, hashes, source checkpoint and
producer-owner investigation reference. The producer owner must identify a decoder/canonicalization defect
or a genuine identity collision. Only an independently reviewed decoder fix that makes the original record
agree with the accepted fact permits ordinary replay; receipt/effects are never rewritten. Genuine conflicting
facts remain held until a separately approved correction policy exists. No SQL deletion, fabricated completed
receipt, offset reset, automatic dead-letter acknowledgement or replacement event can unblock this record by
itself. Ask the broker owner to preserve the record before retention expires through separately authorized
retention controls; if that cannot be guaranteed, stop and escalate rather than log/export its payload.
This deliberately sacrifices availability of the affected partition; other partitions may continue. Operator
acknowledgement of an alert is not resolution. Incident retention/closure tooling requires owner review;
there is no automatic purge while unresolved.

Acceptance: concurrent same-fact duplicates produce one effect; a conflicting known digest produces no new
fact/effect/version/disposition, one immutable incident and no offset advance; incident-storage failure,
restart, replay, later completed work and rebalance all retain the unresolved frontier. Unknown optional
fields remain compatible under the accepted decoder. Central owns the helper/table; Member3 keeps its
consumer/error propagation and may continue deterministic tests without inventing a disposition enum.

### B04 — focused native verdict: REQUEST CHANGES before generation

Candidate bytes exactly match PR95 comment7489728730:

| Set / existing source under docs/architecture/contracts/notification/ | SHA256 |
|---|---|
| digest-directory: proto/auth/v1/moderator_directory.proto | 0b57a825442d5b954f9731a80f7e75bec630670ed4a33ae967d29c15a7c53f2a |
| digest-counts: proto/problem/v1/review_digest.proto | c1745be82fb4485444803b02d87f8ebf41fd9d2bd33c97f21f3107b9337c821e |

UUID identifiers, Timestamp fields, positive bounded page size and exact int64 counts are suitable. ADR0015's
restricted background directory direction is supported. The following normative contract decisions are not
yet owner-approved; generation is blocked until they are made explicit in the existing contract source/index
and reviewed. No additional response fields are required merely to echo a request: the adapter may bind the
response to its exact request only after these server guarantees are approved.

1. **Auth owner:** confirm active, non-suspended Moderator/Admin eligibility at snapshot observation;
   subsequent role changes do not mutate a frozen directory. Existing REST/SSE visibility still applies.
   **Problem owner (including quiz):** confirm nondeleted Pending plus claimed-undecided waiting items,
   which content kinds are authoritative, and one consistent problem/quiz count snapshot. If quiz coverage
   is unavailable, return an error, never substitute zero. Zero means an authoritative successful query.
2. **Both source owners:** bind request UUID to authenticated caller, due instant and query kind; same-ID
   retries recover one immutable result, including a lost first reply. Reusing a request with changed due
   time/parameters fails FailedPrecondition. Validate due_at as the relevant 09:00 Asia/Ho_Chi_Minh instant;
   observed_at must be within that day's recovery window. Proposed expiry is the exclusive 09:15 cutoff,
   with request tombstones retained through that cutoff so expiry/eviction never recreates a snapshot.
   Any shorter retention requires explicit recovery-policy review. Notification checks all timestamps,
   UUIDs and count range 0..9007199254740991 before freezing evidence.
3. **Auth owner:** first page has no snapshot/token; subsequent pages require the same snapshot and due
   binding. Tokens bind caller/request/snapshot/cursor, are opaque, bounded and non-transferable. Sorted
   UUIDs are globally unique; repeated identical page requests return identical bytes. Empty next token
   alone denotes complete, including a genuinely empty first page. Reject unknown/expired/mixed tokens;
   never silently restart. All pages retain identical observed_at/expires_at. A partial directory has no
   fanout authority. Proposed maximum is 100 pages of 100 IDs; exceeding it is ResourceExhausted, not truncation.
4. **Both owners and Platform/security:** approve certificate-verified private service identity and
   per-method Notification-only authorization, bounded admission and Auth capacity isolation; no public
   lookup or cross-service SQL. Specify InvalidArgument for malformed values, PermissionDenied or
   Unauthenticated for access failure, FailedPrecondition for expired/changed bindings, OutOfRange for
   count overflow and ResourceExhausted for admission/capacity. Unavailable/DeadlineExceeded never means
   empty/zero. Responses/errors/telemetry contain no details, addresses or personal data beyond UUIDs.
5. **Notification and source owners:** freeze retry-budget units: propose 2s per call, at most 3 calls/5s
   per page/count operation, at most nine calls across restart recovery of that same operation. Persist
   retry accounting; a new controller cannot reset it. Directory paging is separately bounded by 100 pages
   and the daily cutoff. This clarifies the existing index's per-operation/batch ambiguity; it is not
   approval for unbounded retries or an aggregate 3-call limit that cannot fetch the directory.

Required contract tests: same request after lost reply; conflicting binding; exact cutoff/expiry and unknown
snapshot; complete empty vs partial directory; stable pagination under concurrent role/queue mutations;
cross-page duplicates/order/token loops/mixed metadata; count overflow/unavailable vs zero; wrong identity,
untrusted certificate and method denial; deadline/restart retry budget. Existing PR100 fanout doubles cover
some client behavior, not source snapshot guarantees. ADR0015 stays Proposed pending independent architecture
and actual Auth acceptance. Problem queue/native approval and Platform security review remain separate.
After approval, central records exact hashes in contract-sets.json and uses the existing pinned
`make generate-notification-contracts CONTRACT_SET=digest-directory` and `CONTRACT_SET=digest-counts`,
with promotion into proto/, generated diff/compile evidence and owner review. No server runtime is a
prerequisite for this contract review/generation, but real remote conformance remains a later gate.

### B03/B05 — smallest additive persistence and fencing contract

Schema2 is insufficient: digest_batches has snapshot UUIDs/counts/scan_position but no run generation,
request identity, observation/expiry evidence or complete durable population. Do not hide these in scan_position.
Reserve **00003 only after current committed migration allocation is rechecked and focused approval passes**.
The candidate is additive and owned by central Foundation persistence; it must not be copied into a member
branch as an approved migration. Existing00001/00002 bytes, schema2 startup/catalog and DEV-READY pins stay
unchanged until separately reviewed promotion, schema-version/catalog/role updates and source-specific SQL
acceptance. If the frozen interface must change, use a new optional port/implementation; do not change its hash
behind an implementing member.

Proposed migration contract (all identifiers native UUID; all times timestamptz):

| Existing/new relation | Exact additive representation and invariants |
|---|---|
| digest_run_state (new) | Batch FK; positive generation and nonnull run UUID. Acquisition increments after advisory/batch locks; no lease timestamp is authority |
| digest_requests + digest_rpc_operations (new) | PK(batch_date,source_kind), FK batch; source_kind in counts/directory; stable request row commits before first RPC. Snapshot/time/count fields are all absent before reply or completely bound at successful freeze. Unique request UUID, exclusive expiry, immutable evidence; separate per-page retry operations retain consumed calls across restart |
| digest_directory_members (new) | PK(batch_date,recipient_id), FK to that batch's directory evidence (source_kind fixed directory). No PII. Insert entire validated population and evidence atomically; empty complete directory has evidence with zero members. No partial rows exposed as frozen |
| digest_effect_attempts (new) | PK attempt_id; FK(batch_date,recipient_id) to digest_directory_members. NOT NULL run_generation>0, run_id, target_id, started_at. UNIQUE(batch_date,recipient_id,attempt_id); target fixed by daily recipient identity. A new attempt requires primary proof of predecessor rollback/absence under the batch fence; uncertain outcome cannot permit replacement |
| digest_recipients | Preserve existing columns/uniqueness. New attempt has a deferred composite FK to matching batch/recipient/inbox target; no synthetic backfill receipts |

Evidence trigger checks counts snapshot/counts against digest_batches; directory evidence against the batch
directory UUID. Require both source evidence rows for fanout, except zero counts close the date without a
directory. Frozen evidence, members and attempt bindings are append-only for runtime; no broad DELETE/UPDATE
grant. Existing historical rows without source evidence are recovery-only, never authority for new effects.
Migration tests must explicitly reject NULL-bearing half-bindings and inconsistent historical/new combinations.

Helper contract to coordinate with Member3's RunLock/Lease/BatchStore before code:

- Acquire the existing date/kind advisory lock on a dedicated pgx connection. On that same connection,
  lock the batch row and increment run_generation/set a fresh run_id. Every mutating helper checks both,
  the lock-bearing connection and DB clock window, and holds the batch lock through its transaction.
  Do not obtain a lock on one session and write through an unrelated pool connection. Connection loss
  cancels/joins work; a new lock holder resolves old transactions before acquiring a new durable generation.
- FreezeCounts and FreezeDirectory compare immutable request/snapshot/time bindings. Same evidence is
  idempotent; changed evidence is ErrConflict. Freeze the complete directory and its members in one owning
  transaction. Recovery reuses the durable population, never re-queries and substitutes recipients.
- CommitRecipient locks batch then recipient_state, checks generation/expiry/complete evidence and fixed
  target, and atomically writes attempt, daily recipient, inbox and one version increment. No network call
  inside that transaction. ResolveRecipient reads the primary after waiting/fencing the predecessor; a
  timeout remains unresolved. A zero result is proof only once the predecessor cannot subsequently commit.
- The Orchestrator now approves the digest-only admission cutoff: cancel at09:15 and reconcile actual
  already-admitted commits, even if COMMIT wins a cancellation race after cutoff. No replacement attempts,
  historical backlog or fabricated commit timestamps. This supersedes the previous strict digest physical
  commit requirement, not ADR0014/Reminder/email security deadlines. The executable candidate and concrete
  Member3 bridge are in the [Moderation design](../add-moderation-notifications/design.md#focused-central-persistence-candidate-not-member-apply-authorization).

The SQL candidate remains outside active migrations. Its pending review, source-specific SQL acceptance and
future promotion are NOT F08/F09 schema2 acceptance dependencies. Foundation's candidate and both conditional
resource authorizations retain their original scope. Event-owner review of B02, Member3/Notification review
of the bridge and owner review of native candidates remain required before affected adoption.

### Source-only precision correction and promotion boundary

Member3's actual bridge agreement is recorded in PR100 comment7519886726: stable request UUIDs,
PrepareRequest/ReserveCall before I/O, live lock versus separately locked primary recovery,
TargetID/Exists with no invented commit timestamp, and central transaction/uniqueness/version ownership.
Their remaining concrete blocker is exact native observed_at recovery: protobuf Timestamp supports
nanoseconds, whereas PostgreSQL timestamptz preserves only microseconds. No consumer agreement beyond
that actual statement is inferred, and central does not modify their adapter or task evidence.

The isolated candidate retains the approved native contract unchanged. digest_requests adds an explicit
observed_at_submicro remainder (0..999), required only with a complete frozen snapshot, immutable with
its observation and included in the exact fenced runtime column grant. FreezeEvidence stores the UTC
microsecond projection plus remainder; identical replay and ReadFrozenDigestEvidence reconstruct the
exact native timestamp. The latter reads immutable positive evidence only: missing evidence is not
permission for another RPC or effect, nor proof that an uncertain predecessor rolled back. Callers still
need the existing generation/session fence, durable request identity and retry reservation. Source native
ObservedAt differs from DigestRecipientResult.ObservedAt (the primary recovery observation), and neither
is a fabricated physical commit time. Expiry remains the exact approved daily09:15 instant.

Prepared tests cover the actual pgx binary timestamp codec at submicrosecond boundaries, negative/NULL
remainders, identical replay, changed-by-one-nanosecond rejection and primary reconstruction. They are
new pending tests, not acceptance borrowed from the historical ac49e47d run. The accepted candidate
receipt and its old SQL/grant hashes remain byte-for-byte historical evidence. New source-specific unit
and owning SQL verification, focused review and promotion authorization are required for these bytes.

Promotion remains separate from Foundation's accepted schema2: recheck00003 allocation; approve the
additive migration; update expected schema version, startup-role verification, runtime grants, local and
managed catalog/prefix fingerprints and migration-image acceptance together. Preserve00001/00002 bytes
and deploy migrations before any enabled consumer; old schema2 startup remains fail-closed on an
unexpected promoted schema. No active migration, schema version, catalog, member interface pin or runtime
is changed by this candidate. Foundation F08/F09 acceptance and its consumed successful resource windows
are not invalidated. Do not copy this whole branch or its ledger into a member branch.

### Focused precision review and exact promotion preparation

Independent ChatGPT review ofb6c2dc960310b91b4d1f5837fa544815426b609d returned REQUEST CHANGES,
PREC-R01: LoadEvidence still bypassed exact reconstruction. The source-only correction uses the same
reconstruction helper in that session-bound recovery path and adds actual counts AND directory tests after
generation takeover: exact native equality, replay using the recovered evidence, one-nanosecond conflict,
and unchanged original evidence after the rejected replay. This is prepared test source, not a new PASS.

The reviewed member bridge in PR100 comment7519886726 remains the integration contract: use the durable
PrepareRequest/ReserveCall before I/O; pass exact source ObservedAt to FreezeEvidence; recover counts and
the sealed directory through LoadEvidence while holding the new session generation; use separately locked
ResolveDigestRecipient for uncertain recipient commits. CommitRecipient owns attempt/recipient/inbox/version
atomicity and returns TargetID/Exists without fabricated CommittedAt. The feature owns only its typed
InboxWriter and application mapping. No member branch, interface pin or task receipt is edited centrally.

| Promotion obligation after focused acceptance/authorization | Exact existing surface and required evidence |
|---|---|
| Allocate additive owning migration | Recheck committed migration allocation, then promote the reviewed candidate into services/notification/migrations/00003_digest_coordination.sql. Preserve00001/00002 byte-for-byte; no ad-hoc runtime SQL |
| Expected schema/startup | services/notification/internal/adapter/outbound/persistence/postgres/schema.go and schema/managed tests: expected version3, exact old+new grants/functions, no operator-recovery privilege or ADMIN OPTION for runtime. Current schema2 binary must still reject unexpected schema3 |
| Exact runtime grants | scripts/notification/fixture-roles.sql and infra/postgres/managed/owner.sql: translate the candidate's exact SELECT/INSERT/column-UPDATE/EXECUTE grants, including observation remainder, into existing guarded allow_runtime; no broad UPDATE/DELETE or recovery inserts |
| Catalog/migration package | infra/postgres/managed/notification-catalog.sql, package-prefixes.sh, Dockerfile and coordinator.py: independently generated0..3 prefixes, all reviewed SQL/function/grant hashes and serialized migration/writer fencing; no invented schema3 fingerprint or old-image acceptance |
| Release and disabled smoke | Reviewed V3 release version metadata/build/catalog checks plus infra/azure/lifecycle/notification_smoke.py and its tests must bind the new actual schema/catalog. Preserve historical V1/V2/V3-schema2 artifacts; no source-only receipt relabeled as staged schema3 |
| Consumer rollout | After approved migration-before-start and exact runtime role evidence, supply the smallest central helper/migration/catalog handoff for Member3 to adopt. Do not merge the whole PR104 or overwrite their task/ledger records. Schema2 DEV-READY and Foundation acceptance remain historical and usable in their scope |
| Actual acceptance | New candidate owning SQL for corrected helpers, then separately authorized promoted-Goose/schema3/local+managed privilege/startup/catalog/image acceptance. Mocks/codecs do not establish those results; real producer/server/security/staging gates remain |

No row in this table is executed by preparation. Candidate SQL/grants remain outside active migrations,
schemaVersion remains2, and original ac49e47d receipt/hash evidence remains immutable. New precision
source needs focused independent re-review and source-pinned verification; no consumed resource window
can be reused. Actual source tests/commands/hashes are published in PR104 for review before execution.

### B06/B07 — executable feature-test registration boundary

At cfb49b1 there are no owning moderation/digest SQL tests: moderation_effect_test.go uses a fake pgx
transaction; fanout tests use a storage double. Existing SLICE=moderation executes Foundation SQL names only.
It must never be reported as feature acceptance. Central will register **real existing** member test functions
in scripts/notification/postgres_fixture.py, using its existing compiled postgres package, invariantPool
enrollment/marker, guarded loopback roles and shared supervisor. No second runner or arbitrary DSN.

Agreed registration targets for Member3 to supply (proposed names, not tests claimed to exist):

| Target in postgres/moderation_live_test.go or digest_live_test.go | Required actual SQL assertions |
|---|---|
| TestModerationFactAtomicitySQL | accepted fact+effect+inbox+version one transaction; failure at each write rolls all back; duplicate/concurrent replay increments once; conflicting known fields leave original intact and no completed disposition |
| TestDigestEvidenceAndGenerationSQL | generation takeover/stale writer, dedicated lock session loss/reacquisition, immutable complete source evidence, expiry/NULL/mixed bindings, empty directory/zero count, least-privilege runtime access |
| TestDigestRecipientRecoverySQL | daily unique recipient+target+inbox+version, partial restart, lost COMMIT reply and primary reconciliation; no replacement while unresolved; exclusive admission cutoff, cancellation racing COMMIT and actual primary recovery with no fabricated commit time |

Central updates the selector only after these test functions exist and are reviewed, requires every named
test to PASS without SKIP and rejects an empty/missing selection. Keep Foundation and managed suites explicitly
separate. Schema3 would also require updating hard-coded version/table-count/catalog expectations under review.
This is a concrete registration mapping, not fabricated passing tests or permission to implement member files.

SQL resource request, once reviewed source exists and the host is explicitly released: one source-pinned
SLICE=moderation invocation through the existing supervisor, one container/1CPU/512MiB/tmpfs, maximum300s
including independently verified cleanup, no remote/Azure/host volume/retry. This needs **fresh authorization**;
the authorized managed-role run cannot be reused. Kafka offset/rebalance acceptance requires a separate
reviewed, authorized broker fixture: committed effect then lost offset, conflicting offset followed by later
work, broker restart/redelivery, revocation during transaction and generation-fenced commits. No broker
runner/resource bounds are approved yet; deterministic session tests are not broker acceptance.

Use supported Go1.25.8 Linux hosted verification for repository quick/full, launch guards and POSIX fixture
tools. Ordinary member unit tests may run on independent Windows machines; do not weaken Linux guards or
skip required checks to compensate. Central shared-host builds/tests remain held until explicit release.
