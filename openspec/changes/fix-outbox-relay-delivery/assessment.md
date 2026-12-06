# M1-13 read-only assessment

Snapshot: develop a395294d89933c96354ab38512609b1d08178a39; M0-14 PR #84 head
491862d485803f103529bf4b34abf0067f9fdbce (OPEN when inspected). Git objects were read, not member working files.
No native acceptance fixture, benchmark, broker, database or Azure resource was run/used.

| Evidence path at base | Observed behavior | M1-13 implication |
|---|---|---|
| `services/submission/internal/application/usecase/user/create_submission.go` | Submission + first Attempt + publisher called inside ExecuteInTx | Preserve one owning transaction; no independent shared enqueue commit |
| `services/submission/internal/application/usecase/admin/rejudge_submission.go` | Locks Submission, rechecks terminal eligibility, resets current Attempt, enqueues in same transaction | Preserve row lock/AttemptID fences; relay recovery is not a new Rejudge |
| `services/submission/internal/adapter/outbound/persistence/postgres/tx_manager.go` | Private txKey carries GORM transaction; getDB falls back to default DB | Bridge owning transaction explicitly; reject accidental standalone enqueue |
| `services/submission/internal/adapter/outbound/judge/kafka_judge.go` | Marshals JobMessage and creates PENDING outbox record; requires AttemptID | Keep legacy bytes/key/business validation and M0-14 addition after merge |
| `services/submission/internal/domain/entity/outbox_message.go` | Numeric row/aggregate IDs, topic, payload, statuses, count/reason; no claim, ordering or due time | Shared layout must support string aggregate keys and separate durable publication identity |
| `services/submission/internal/adapter/outbound/persistence/postgres/outbox.go` | JSONB payload, unordered LIMIT 100 over PENDING, no claim; status updates by ID only; failure increments count without FAILED transition | Prevent stale writes, add explicit ordered eligibility and visible recoverability |
| `services/submission/internal/adapter/outbound/outbox/relay.go` | Polls pending rows, skips retry_count >=5, sends then marks published; raw errors and identifiers logged | Poll-count outage exhaustion and global batch starvation are code-grounded risks; not reproduced here |
| `services/submission/internal/adapter/outbound/outbox/relay_test.go` | Fakes cover send/status errors, one threshold log and successful mark | No real locking, concurrency, delayed eligibility, restart or ordering evidence |
| `services/submission/migrations/00001_initial_schema.sql` | Legacy outbox numeric PK/key, JSONB, status/retry count and simple indexes | New owning SQL version; immutable old schema retained as evidence during coordinated cutover |
| `pkg/schema/startup.go` | Submission expected schema version 1 | Update only Submission after new migration; do not overwrite M1-03's independent Problem changes |
| `pkg/kafka/sarama.go` | WaitForAll, idempotent producer, producer retries 3/backoff 250ms, network timeouts 10s | Kafka producer idempotence is not a transaction with PostgreSQL; bound total send/lease behavior |
| `pkg/go.mod` | Existing GORM/Postgres, Sarama, Zap dependencies | Shared core/store need no new framework or service-internal import |
| `scripts/test-postgres-integration.sh` | Disposable PostgreSQL fixtures, migration-first tests, exact pass/non-skip checks | Extend only with independently owned relay fixtures; never reuse M0-14 resource identities |

M0-14 additions observed at the pinned head: optional correlation_id fields and tolerant decoders under pkg/judge;
relay hooks using PayloadContext/PayloadAttemptID, readiness, lifecycle log events and failure metrics; a read-only
outbox observer; service wiring and private metrics. It **does not change** the legacy outbox schema, domain entity,
repository implementation or transaction manager. Its pending observer counts PENDING and retry_count >=5, which
must be reconciled with new states rather than dropped. See [integration.md](integration.md).

No existing `outbox-delivery` capability exists. Submission atomic creation/rejudge/current-attempt requirements
remain intact; the delta adds explicit recovery/compatibility obligations. Judging behavior and schema-migration
policy are constraints, not new scopes. Baseline `openspec list --json` had no local active changes; PR #84's
observability proposal is a separate member scope, not permission to claim its requirements here.

Architectural requirements are in accepted ADR-0005/0007/0011. Implementation prerequisites include separate apply
authorization, M0-14 integration for overlapping files, schema/cutover review and M1-06 handoff before real domain
producers. Runtime evidence requires real independent PostgreSQL/Kafka fault tests, migration reconciliation and
approved observer/alert loading; none is established by this assessment or code inspection.

Follow-up source inspection: Sarama v1.46.2 sync_producer.go lines 128–144 blocks writing Input and receiving
expectation without context; Close lines 178–182 initiates AsyncClose and waits on a WaitGroup. async_producer.go
AsyncClose starts shutdown asynchronously; its name does not promise bounded completion. Source was read from
the existing module cache, not executed. Design therefore uses bounded supervised helpers, not a goroutine wrapper.
Startup version verification is read-only on process start (pkg/schema/startup.go); it cannot fence a surviving old
writer or cached relay send. The revised cutover requires independently verified publisher exclusion and durable
legacy DML guards before bounded backfill, without authorizing managed infrastructure changes.
