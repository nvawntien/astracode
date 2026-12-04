## Context

See `proposal.md` for motivation and scope. This assessment uses develop `8c377b0492ccf9b50d42ae322aea54d886661eaa`, also the current feature-branch base after fetching origin. Baseline `QUICK=1 scripts/verify.sh` passed on December 4, 2026. The OpenSpec context resolves to this repository and schema `spec-driven`. Config context is valid, but its artifact rules are YAML scalar strings which CLI 1.13.0 warns it ignores. This plan applies those written constraints manually without changing shared configuration.

References are `docs/codebase/{ARCHITECTURE,FLOWS,DATA}.md`, `docs/architecture/{deployment,security,finops}.md`, canonical `environment-delivery`, archived `2026-12-04-azure-walking-skeleton/{design,progress,review-gate2}.md` and `docs/evidence/m0-13-phase-a.md`. Accepted ADR-0004, ADR-0006, ADR-0011, ADR-0012 and ADR-0013 constrain topology, migrations, sandbox and lifecycle. ADR-0005 remains a Proposed convention reference. NFR-O01 and partial NFR-O02 drive scope, with NFR-S08 governing telemetry disclosure. Existing reliability, financial and deployment gates continue through environment-delivery.

### Source assessment

| Finding from preliminary review | Current source evidence and consequence |
|---|---|
| Formatted request strings | `pkg/middleware/logger.go` uses SugaredLogger formatted strings and embeds method, raw path, status and identity in message text |
| ANSI inside JSON | `colorMethod` always adds escape sequences even when `pkg/logger/zap.go` selects the production JSON encoder |
| No operation correlation | `pkg/requestctx/requestctx.go` carries client IP only, `request_metadata.go` accepts edge-overwritten client IP only, Go logs do not consume request ID |
| Missing service/release identity | `NewLogger` has level/encoder/caller and optional file core, without service/environment/release fields |
| Error duration missing | UnifiedLogger returns after error logging before its success-only latency expression |
| Raw path disclosure | UnifiedLogger and Recovery use URL.Path, Envoy generated access logs use PATH without query, still containing dynamic IDs |
| Raw errors/stacks/panics | UnifiedLogger prints AppError root and stack, Recovery uses zap.Any panic and debug.Stack, outbox/consumer/executor adapters use zap.Error |
| Incomplete outcome severity | c.Errors controls access-log branch, direct response.Error does not attach an error, status-only failures can enter the INFO branch |
| Probe failures hidden | UnifiedLogger returns for every `/health` outcome |
| Recovery order | Auth, Problem and Submission routers register Recovery before UnifiedLogger, so a panic unwinds completion before outer recovery |
| gRPC extension points unused | `pkg/grpc/options.go` supports chainable unary and stream interceptors, service and Worker composition currently supplies no shared correlation/logging chain |
| Background context gap | Submission relay reads persisted Payload bytes with its independent Start context, without original request context |
| Partial Kafka context | Job/result consumers and publishers include selected submission/attempt/topic/offset fields but shared messages have no correlation field |
| Worker JSON defect | Worker Wire output passes `ProvideServiceName()` value `judge-worker` as NewLogger's mode argument. JSON selection requires literal `release`, so managed info configuration alone still selects console encoding |

Additional inspected paths include CreateSubmission, RejudgeSubmission, ApplyJudgeResult, worker ProcessJudgeJob, KafkaResultPublisher, job/result consumers, SSE SubmissionEvents handler, shared Sarama configuration, gRPC dependency providers and executor client. Raw errors on these paths require an allowlist audit, including startup and shutdown. The executor already has diagnostic RPC timing and cache fields to reuse. Preserve cache behavior while removing unsafe error text. Successful cache polls, testcases and stream messages need no new INFO records.

`pkg/response/errors.go` explicitly maps CodeInternalError 50001 to HTTP 400. ADR-0005 describes a different target rule. Record actual HTTP 400 plus internal application outcome. Changing status mapping belongs to a separate behavior change. `pkg/response/response.go` currently writes responses without internal outcome metadata, which explains the proposed metadata addition.

Create and Rejudge serialize JobMessage within the transaction. `outbound/outbox/relay.go` sends stored bytes, then MarkPublished, with five persisted publication retries. ApplyJudgeResult locks the submission and ignores old attempts and already-terminal results, then publishes SSE only after commit. Preserve these boundaries and existing offset/DLT decisions, including their current limitations. M1-13 owns reliability redesign.

Managed Kubernetes and immutable delivery are present despite the stale final Compose-only sentence in `docs/codebase/ARCHITECTURE.md`. The implementation documentation task corrects only this directly affected statement. M0-13 is archived and merged through PR #83. Historical S2 drain failed, its fix has offline evidence, and S2-FU-01–09 remain deferred. Historical guest/VM observations give no measured monitoring headroom.

## Goals / Non-Goals

Deliver OB-01–OB-14 with one implementation owner proceeding through six dependent work packages. Keep domain rules independent of the log backend, preserve stdout processing during backend failure, and prove every delta scenario using synthetic fixtures and appropriate offline or authorized live evidence.

The proposal owns exclusions. At design level, keep correlation independent from user identity and AttemptID authority, metrics independent from business decisions, and telemetry readiness independent from migration and clean-drain attestation. A new ADR is unnecessary for this reversible tooling and instrumentation choice. A future proposal that changes host trust or topology must use the ADR workflow.

## Decisions

### Shared log schema and lifecycle

Extend Zap and the existing requestctx and DI conventions. A small `logger.FromContext(ctx, baseLogger)` helper attaches validated metadata. Reuse injected base loggers and avoid a global mutable logger or a wrapper interface around Zap methods. Managed output is stdout JSON with file logging disabled. Local console encoding can color encoder presentation only.

| Field | Type and policy |
|---|---|
| timestamp | RFC3339Nano UTC string |
| level | lowercase debug/info/warn/error |
| service | fixed auth-service/problem-service/submission-service/judge-worker, gateway adapter uses envoy |
| environment | verified managed slot from protected configuration, local/unknown explicitly identified |
| version | exact build revision supplied by protected build, unknown in unversioned local processes |
| event, message | fixed taxonomy and short safe text |
| correlation_id | canonical UUID string when applicable |
| correlation_source | gateway, internal_generated, propagated or legacy_attempt |
| caller | optional safe source location, no stack or runtime argument values |
| http_method, http_route, http_status | bounded method, matched template or `unmatched`, actual integer status |
| app_code, duration_ms, response_bytes | optional integer application code, numeric wall duration, integer actual bytes |
| outcome, error_code, error_type | allowlisted classification, no free-form dependency message |
| rpc_method, rpc_direction, destination_service, grpc_code | registered full method or `unknown`, client/server, configured destination, canonical status |
| submission_id, problem_id, outbox_message_id | optional int64 JSON numbers |
| attempt_id, topic, verdict, dependency | validated UUID or fixed vocabulary as applicable |
| partition, offset, retry_count, execution_duration_ms | optional numeric values with documented units |

Release build currently passes VERSION build args and OCI revision labels in `scripts/release/build.py`. Existing Dockerfiles already embed main.version through ldflags. Task 2 must pass that embedded revision into logger construction through existing DI and bind environment from configuration covered by the release digest. Service identity is a DI constant distinct from encoder mode. No guessed deployment identity.

Use typed internal response metadata in shared Success/Error writers and audit direct status-writing handlers. Attach app code and classified outcome without body capture or public response changes. Middleware order becomes metadata/correlation, completion and metrics, recovery, authentication/authorization, handler. Recovery aborts and writes the existing internal error only if headers are uncommitted. After headers commit it records a safe panic classification and preserves actual wire status. Completion remains outside recovery and observes final writer status, size, elapsed time and outcome. Avoid wrapping Gin's writer unless required, and preserve Flusher, Hijacker, CloseNotify and cancellation behavior.

INFO covers ordinary completed outcomes and user errors, WARN covers throttling and recoverable degradation, ERROR covers platform/dependency failures even when a legacy app code maps to HTTP 400. RPC cancellation is classified by cause without turning normal client cancellation into platform failure. Run Code and official user-code verdicts use normal outcome severity. DEBUG stays disabled in staging.

SSE emits lifecycle opened/closed records with outcome terminal/cancelled/write_failed/shutdown and connection duration. Before stream establishment, ordinary HTTP rejection rules apply. After establishment, one stream completion replaces ordinary completion and uses separate connection metrics. No per-event or heartbeat logs. Health failures use a per-service/event limiter of one record per 30 seconds plus suppressed count. Normal non-probe request completion remains unsampled.

Bound every encoded record at 16 KiB. Messages come from constants, individual optional text fields are capped at 512 bytes, unsafe fields are discarded before encoding, and a safe minimal record with `details_truncated=true` replaces oversize details while preserving common fields. Suppression keys use fixed event/dependency classes, never user-controlled strings. Repetitive background failures use a burst of five then one record per 30 seconds per key, with bounded aggregate suppression counts. Metrics retain all failure counts. Additive diagnostics must not emit full request/response, source, testcase contents, compiler/sandbox output, Kafka values, SQL arguments, connection strings, JWTs/cookies/tickets/reset tokens, identity or IP by default. Safe caller location and stable error origin category preserve diagnostic origin. Audit affected log calls and framework startup/recovery output as well as shared middleware.

### Correlation and message contracts

Use canonical lowercase UUID strings of exactly 36 bytes. Accept a single parsed UUID without imposing UUID4 version on Envoy IDs, since Envoy can mutate UUID bits for tracing. Multiple values, comma lists, whitespace, invalid and oversized values are unusable. Ignore unusable diagnostic values without rejecting otherwise valid business requests/messages.

`envoy/generate.py` sets use_remote_address=true and relies on default request-ID generation. Edge defaults replace external IDs, but private proxy hops can classify differently. Explicitly configure request-ID generation and external replacement, verify actual Traefik-to-Envoy behavior using the pinned Envoy image, and normalize at trusted ingress so every ingress request gets one valid ID even when the preceding hop is internal. Use the existing edge Lua filter to replace unusable/duplicate values before routing if needed. Access logs and upstream forwarding must observe the final same ID. Extend gateway log output to use bounded route names and correlation_id, dropping raw path. Preserve routes and JWT identity sanitization. Test local and managed configurations from the same generator. These additive diagnostic changes are covered in the transport draft.

Go HTTP initializes context with that ID, or generates one for local/direct missing or malformed metadata. Trust in identity headers continues to rely on protected gateway reachability and existing auth middleware. In gRPC, copy outgoing metadata, set one `x-request-id`, and validate incoming values once. Chain shared interceptors with existing options across Auth PublicUser, Problem, Worker JudgeService and their clients, including Worker-to-executor client diagnostics. Do not require modifications inside the third-party executor. Unary completion observes final status. Client stream observation wraps terminal EOF/error/cancellation once, server stream observation uses final handler outcome, preserving context deadlines and existing chains.

Choose optional `correlation_id` with `omitempty` on JobMessage and ResultMessage. Both consumers use ordinary json.Unmarshal, which ignores unknown fields. The outbox already stores the complete payload bytes, so a JSON extension survives restart without schema DDL. Kafka headers alone would be lost before delayed relay publication unless additional persistence were introduced. A separate column would add unnecessary migration and synchronization work.

Create/Rejudge obtain correlation from context and put it in the job before transaction serialization. Relay extracts only correlation and AttemptID from stored payload for its logger, publishes the original bytes, and adds no semantic payload rewrite. Worker restores metadata into processing context on every retry, including failure-result paths. ResultPublisher reads the same context into its ResultMessage. Submission restores it before applying results. Existing gRPC calls reuse the context.

For absent or unusable correlation with valid AttemptID, use the canonical UUID representation of that AttemptID and set `correlation_source=legacy_attempt`. This is a deterministic diagnostic fallback only. If both IDs are invalid, retain safe broker/outbox coordinates and metadata-invalid classification without fabricating a legacy attempt or changing validation/offset policy. Historical records cannot retroactively gain an original HTTP correlation.

The draft in `contracts/` classifies this as proposed NON-BREAKING. Compatibility fixtures must cover old/new jobs and results in all four producer/consumer combinations, unknown fields, missing/empty/null/malformed diagnostic values, retries, serialization and restart, plus unchanged key/topic/attempt fencing. Old Worker versions drop the new field, so uninterrupted new correlation requires the entire upgraded chain. During mixed rollout legacy fallback can correlate the historical attempt segment. No full-chain claim during that interval.

### Business event boundaries

| Event | Successful observation boundary |
|---|---|
| submission.created | Create transaction returns successful commit |
| submission.rejudge.requested | Rejudge transaction returns successful commit |
| outbox.message.broker_acknowledged | SendMessage returns acknowledgement and coordinates |
| outbox.message.published | MarkPublished succeeds after broker acknowledgement |
| outbox.message.publish_failed | broker failure, classified safe reason |
| outbox.message.status_update_failed | acknowledgement occurred, durable publication status write failed |
| judge.execution.started / judge.execution.completed | overall job execution starts / execution result becomes available, no per-test events |
| judge.result.published | result broker acknowledgement, not verdict persistence |
| submission.verdict.persisted | actual current-attempt transition committed, independent of EventHub presence |
| service.started / service.shutdown.completed | listeners/workers ready / owned resources stopped successfully |

Result application returning nil for stale/terminal attempts cannot imply persistence. Use the existing changed-state/event marker after commit, emit skipped diagnostic only at DEBUG if needed. Diagnostics may duplicate under retries, with outbox/attempt identities enabling interpretation. Logs never become the event bus or transaction authority.

### Metrics contract and health

Use the Prometheus Go client with an explicit process registry per service. Expose a private dedicated metrics listener for all four Go services, including Worker which has no HTTP app listener. Allow only Prometheus traffic. Reuse shared middleware and gRPC options. Use fixed target inventory and labels, no general cluster discovery permissions for Prometheus.

| Measurement | Contract and boundary |
|---|---|
| astra_http_requests_total | service, bounded route, method, status_class, outcome |
| astra_http_request_duration_seconds | histogram at ordinary completion, same bounded transport dimensions |
| astra_http_in_flight | current ordinary requests, balanced on panic/cancellation |
| astra_grpc_requests_total / astra_grpc_request_duration_seconds / astra_grpc_in_flight | known method, direction, destination, canonical code where applicable |
| astra_sse_connections / astra_sse_connection_duration_seconds | lifecycle/outcome, excluded from HTTP latency histogram |
| astra_judge_executions_total / astra_judge_execution_duration_seconds / astra_judge_in_flight | completed execution attempts and wall time, verdict bounded by known enum |
| astra_submission_verdicts_persisted_total | actual committed current-attempt transitions, separate from potentially retried execution throughput |
| astra_platform_failures_total | stable component/operation/reason, excludes ordinary user-code verdicts |
| astra_outbox_pending / astra_outbox_oldest_pending_age_seconds / astra_outbox_exhausted | Submission-owned read-only aggregate, includes stuck pending at retry limit |
| astra_kafka_consumer_lag | fixed jobs/results group and topic, summed committed-offset lag across known partitions |
| astra_observation_success / astra_observation_last_success_timestamp_seconds | each backlog/health observation source |
| standard process and Go collectors | process CPU seconds, resident memory and runtime metrics, explicitly process-scoped |

Start with histogram buckets 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10 seconds for ordinary transport and 0.1, 0.5, 1, 2.5, 5, 10, 30, 60, 120 seconds for judge work. Record bucket overflow normally. Bound unknown routes, methods, RPC methods and verdicts to fixed fallback labels. No correlation, user, submission, attempt, error text or raw path labels.

Scrape every 60 seconds, timeout five seconds. Backlog observations every 60 seconds with a five-second timeout, bounded retry and no overlap. Use Submission-owned repository read aggregates. Use Sarama read-only admin/offset calls in the existing consumer processes for their own fixed group, using broker metadata and committed offsets. Never reset/commit through the observer. Existing `collect-kafka-lag.sh` provides operator cross-check semantics without requiring a CLI subprocess or dedicated exporter in service runtime. Missing/uninitialized offsets are unknown. Emit success=0 on read failure and omit the invalid value, with last success timestamp. Dashboards mask values older than 180 seconds or from failed sources. Successful zero needs a successful fresh measurement.

Reuse existing HTTP/gRPC Kubernetes probes and Prometheus up. A scrape proves the metrics listener responds. Show application health from bounded private checks using existing probe semantics, and distinguish it from scrape reachability. Reuse existing `kubectl top` if available and Azure Monitor historical VM observations for operator resource checks. They do not supply historical Pod or process metrics automatically. System Overview shows process CPU/RSS and in-flight work, with explicit Pod/VM coverage notes and operator evidence links. NFR-O02 remains partial for comprehensive saturation, dependency internals and full Pod resource history.

### Collection and private visualization

Deploy one Alloy on App with namespace-scoped pod discovery for `astracode-app` and `astracode-judge`. Separate Roles in those two namespaces allow pod get/list/watch and pods/log get. Bind only Alloy's dedicated service account. Kubernetes RBAC cannot restrict pod log permissions by labels, so namespace-level log read is the disclosed minimum practical discovery scope. Alloy configuration filters required containers, including envoy and four Go services, excluding unrelated containers and payload-bearing debug sources. No cluster role, Secret reads, pod exec, node/proxy, runtime socket, privileged collector or Judge DaemonSet.

API collection avoids host filesystem access and a Judge collector. It adds API server/kubelet CPU and network traffic and can lose rotated logs while disconnected. Tail readers reconnect with backoff. Single replica avoids intentional duplicate tails, but reconnect can replay entries and cannot guarantee exactly-once logs. Bound batches and retries, keep queue memory within 256 MiB and discard diagnostics after limits while exposing loss counters. Disable unbounded disk buffering. Verify restart, rotation, backpressure, duplicates and gaps with synthetic sequence records and record observed behavior. File tailing would require node access and a Judge agent and is outside the selected baseline.

Use Alloy loki.write to VictoriaLogs `/insert/loki/api/v1/push`, leaving JSON parsing enabled. Configure stream fields only environment and service, retain identifiers as searchable fields. Map `message` to the displayed message without losing the structured contract. Grafana uses the official `victoriametrics-logs-datasource`, built into a derivative digest-pinned Grafana image at build time with a pinned plugin artifact/checksum and signature validation. Use Grafana SQLite persisted inside the telemetry allocation. Datasources and exactly System Overview and Judging Overview are provisioned from versioned files. Explore supplies field queries for environment/service/level/event/correlation_id/submission_id/attempt_id.

Release candidates verified from upstream release APIs on December 4 are Alloy v1.22.0, VictoriaLogs v1.55.0, Prometheus v3.16.0, Grafana v13.3.2 and datasource v0.35.0. These are version candidates for the pinned compatibility fixture. Task 1 resolves registry digests, plugin checksum and version constraints into the reviewed implementation lock. Latest tags and runtime plugin download are prohibited. A version change requires updating that lock and repeating the protocol and Explore tests. Upstream docs establish protocol support, while this exact component combination remains to be validated offline.

Use ClusterIP services with default-deny ingress/egress. Permit Alloy to private API server/DNS and VictoriaLogs, Prometheus to fixed private metrics listeners and required monitoring self-metrics, Grafana to Prometheus and VictoriaLogs, and operator queries only via the authorized management plane. Preserve Judge-to-App dependency restrictions by adding only the named metrics scrape path to Worker. Disable service-account automount except Alloy's narrow token.

The documented routine management transport is Azure Action Run Command to App. Use that existing authorized guest execution path for bounded read-only Grafana API queries and evidence export. Do not open SSH, Kubernetes API, Grafana or store ports publicly to obtain a browser. Interactive dashboard browsing can use an already authorized private operator tunnel if one exists, otherwise remains unavailable through this deployment and API/rendered dashboard evidence covers acceptance. Grafana authenticates operators through a dedicated runtime secret, with anonymous access/sign-up disabled. Monitoring pods receive no application database/password/token secrets. RBAC log visibility and Grafana operator data access need Gate 1 review as a security scope.

### Resources and storage

| Component | CPU request / limit | Memory request / limit |
|---|---|---|
| Alloy | 50m / 200m | 64 / 256 MiB |
| VictoriaLogs | 100m / 300m | 128 / 384 MiB |
| Prometheus | 100m / 500m | 128 / 512 MiB |
| Grafana | 100m / 1000m | 256 / 768 MiB |
| Total | 350m / 2000m | 576 / 1920 MiB |

These owner-supplied starting limits require measurement against App allocatable resources and existing workload requests. App B4s_v2 has four vCPUs and about 16 GiB RAM, Judge B2ls_v2 has two and about 4 GiB. Scheduling budget, burstable VM CPU credits, kubelet/API overhead and runtime use all need separate observations. Initial refresh and scraping are 60 seconds. First reduce log scope, verbosity, retention and query frequency if pressure occurs. No capacity claim follows from old M0-13 guest usage.

The retained App disk defaults to 64 GiB ext4. Current local-path claims request 24+4+8+16=52 GiB, which does not prove 12 GiB is available or reserve that space. Local-path PVC requests do not enforce per-volume writes. Merely requesting a telemetry PVC and setting retention would leave application storage exposed.

Choose a 4 GiB preallocated filesystem image on the verified retained App mount, mounted by a privileged host-owned systemd unit into the existing local-path provisioning area. This is host setup, with no privileged monitoring pod or new disk. Use separate fixed subdirectories for the four monitoring workloads, bind their approved volumes only within this filesystem, and fail telemetry activation closed when that mount/UUID/capacity check is absent. The application retained-disk gate continues to use the parent App mount. Install and verify this host change through reviewed protected host delivery, preserving disk identity and fencing. Failure to establish isolation leaves monitoring inactive and acceptance open.

Allocate nominal data targets 1.5 GiB VictoriaLogs, 1 GiB Prometheus blocks, 128 MiB Grafana/SQLite and provisioning, 64 MiB Alloy state. Remaining roughly 1.3 GiB absorbs WAL, head chunks, compaction, filesystem metadata and temporary growth. The 4 GiB filesystem provides a combined hard bound, while size retention targets manage component contention. Configure VictoriaLogs three-day retention plus size retention, Prometheus three-day and 1 GiB size retention, and bounded ephemeral-storage/log rotation. Prove WAL/head overhead under pinned versions. A store can run out of telemetry space before three days. Show that loss as degradation.

Before allocation, protected read-only preflight checks actual free parent space, existing application growth allowance and node logs. Require at least 8 GiB parent free after allocation as a provisional safety margin, independently review the application growth reserve, and refuse monitoring setup if it cannot be preserved. No shrinking or reallocating existing application volumes. Application growth can still consume its own remaining disk, so this mechanism specifically contains incremental telemetry writes. Kubelet container-log rotation and component stdout must also be capped and included in host disk observations. Verify ENOSPC inside telemetry while application writes continue, and retained mount recovery after power cycle using offline fixtures then separately authorized S2 evidence.

### Immutable release and lifecycle integration

Exact workload sets exist in `scripts/release/policy.py` and `infra/azure/lifecycle/release_catalog.py`, approved-template ConfigMaps and CEL policy in `infra/kubernetes/base/admission.yaml`, release configuration digests and rollout sets in lifecycle modules. Four extra manifests alone would fail verification. Extend the closed inventory for Alloy, VictoriaLogs, Prometheus and Grafana, including derived Grafana plugin artifact, image digests, mounted config/provisioning digests, service accounts, placements, storage and NetworkPolicies. Preserve rejection of all other workloads and tampered templates. Extend render/admission/configuration tests and release receipts in the same implementation work package.

Use media type `application/vnd.astracode.release.v2+json` for the expanded inventory, retaining strict readers for legacy v1 records so earlier canonical bundles remain readable. Never redefine an old v1 bundle or broaden it to arbitrary workload names. New-format publication and lifecycle readers must be installed and tested through protected delivery before selecting an expanded bundle. Exact source, schemas, executor permit and migration artifacts remain verified. Monitoring configuration belongs to the immutable bundle and is environment-configured without secrets. Versioned reader and old/new configuration tests must cover rollback to the prior application bundle, with monitoring shut down or kept inert as required by that bundle. No extra database migration.

Maintain monitoring rollout/readiness results separately from the core readiness result. A failed monitoring candidate cannot be claimed as successful M0-14 deployment, while application migration gates and service operation do not wait on monitoring health. Boot, expired permits and uncertain release state keep telemetry under the protected workload admission path. Reuse shutdown policies, keep retries bounded, and never make telemetry drain a prerequisite for the authoritative core clean-drain marker. Data can be lost at abrupt shutdown within this baseline. The next authorized restart verifies storage and release before resuming collection.

## Risks / Trade-offs

- API log reads expose namespace logs to Alloy and load kubelets. Limit two namespaces, filter containers, measure overhead, verify denial cases and document transport gaps.
- Four small limits may OOM or throttle under query/compaction bursts. Validate the pinned combination offline, then measure S2. Reduce scope and query frequency before requesting new capacity.
- Shared retained storage requires host mount work. A bounded preallocated filesystem contains telemetry allocation, and mount/ENOSPC tests protect parent persistence.
- Mixed old/new Workers lose original correlation on result reconstruction. Compatibility remains available, with full-chain acceptance after all participating services upgrade.
- Existing status-map and retry/DLT limitations remain visible in diagnostics. Preserve semantics and track independent follow-ups.
- Scope spans four modules and protected release machinery. One owner works sequentially and Gate 1 reviews the six-work-package size against workflow guidance before scheduling.
- Current management transport supports bounded queries and exported evidence. Browser access needs an authorized existing private tunnel, with no public monitoring ingress added.

## Migration Plan

1. After Gate 1 approval and an explicit Apply request, run the baseline checks, execute tasks in dependency order, and record offline evidence in progress.md.
2. Complete safe log/correlation changes and mixed-version fixtures, then metrics and the locked stack integration. Exercise deployment readers and security policies in disposable local environments. No Propose session performs these changes.
3. Independent cross-agent review and designated human Gate 2 review occur on the same PR. Full repository and affected infrastructure checks must pass before protected merge.
4. Merge implementation to develop, publish the exact canonical release using the protected procedure, and record source/bundle/config/image identities. Any needed protected-main host reader update follows its existing review/release path. Pipeline activation requires its own operational authority.
5. Separately authorize S2 startup/window and exact deployment, verify required actual off-time and retained disk, then install reviewed host storage and reader prerequisites. No M0-13 owner-only review exception transfers to M0-14.
6. Execute all OB scenarios applicable to S2 using synthetic data. Trace one submission through persisted verdict, relay restart, retry and rejudge, exercise Run Code and SSE, query App/Judge logs, both dashboards and metrics. Record actual CPU, RSS, VM/Pod observations with their sources, API overhead, disk/WAL use, application/Worker readiness, bounded loss and failure behavior.
7. Check core operation during monitoring outage and contained disk exhaustion using the approved test bounds. Reuse historical evidence only where directly applicable. Perform authorized shutdown and a separately authorized retained restart if needed. Clean-drain/live M0-13 follow-up evidence requires its own criteria and cannot be inferred from telemetry tests.
8. Preserve failed/missing results as open. After canonical acceptance, archive through OpenSpec and retain evidence and unresolved M0-13 obligations. Rollback uses the prior compatible canonical bundle, retains schema version 1/1/1 and application data, disables incompatible telemetry, and never requires telemetry availability.

### Documentation impact

During Apply, update the focused observability section in `docs/architecture/reliability-observability.md` if present, otherwise create only the baseline operational guide authorized by this change. Update `deployment.md`, `security.md`, `finops.md`, contracts index, relevant codebase flow/development notes and Kubernetes/release runbooks for actual controls and measured evidence. Correct the stale Compose-only architecture sentence. Do not generate M0-15 documents, change product requirements or edit accepted ADRs. At Propose, all additions stay inside this change folder.

## Open Questions

Gate 1 review must assess the disclosed namespace-level log authority, host-owned storage isolation, expanded release format and practical size of six work packages. These are proposed concrete decisions, with no renewed request for the already approved stack direction. Exact image digests, plugin checksum, pinned-version minimum resource behavior and final safety margin calibration will be resolved and recorded in Task 1 before deployment implementation. Actual free space, consumption and private tunnel availability require the separately authorized operational preflight, with monitoring kept inactive if prerequisites fail.

### Primary technical references

Checked December 4, 2026. Documentation describes supported mechanisms. The pinned integration still requires runtime tests.

- Alloy API tailing supports one unprivileged collector and reconnect backoff, with additional kubelet overhead. [Alloy source documentation](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.kubernetes/)
- Alloy can ingest via the Loki push endpoint, with JSON fields parsed and stream fields configurable. [VictoriaLogs ingestion](https://docs.victoriametrics.com/victorialogs/data-ingestion/promtail/)
- The official datasource supports provisioned Grafana access and Explore. [VictoriaLogs Grafana integration](https://docs.victoriametrics.com/victorialogs/integrations/grafana/)
- WAL/head/compaction require free space in addition to retained blocks. [Prometheus storage](https://prometheus.io/docs/prometheus/latest/storage/)
- VictoriaLogs supports time and size retention, which delete partitions rather than enforce filesystem capacity. [VictoriaLogs retention](https://docs.victoriametrics.com/victorialogs/)
- Edge request-ID behavior depends on request classification and preservation configuration. [Envoy header handling](https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_conn_man/headers)
- Version candidate release records are [Alloy](https://github.com/grafana/alloy/releases/tag/v1.22.0), [VictoriaLogs](https://github.com/VictoriaMetrics/VictoriaLogs/releases/tag/v1.55.0), [Prometheus](https://github.com/prometheus/prometheus/releases/tag/v3.16.0), [Grafana](https://github.com/grafana/grafana/releases/tag/v13.3.2) and [datasource](https://github.com/VictoriaMetrics/victorialogs-datasource/releases/tag/v0.35.0).
