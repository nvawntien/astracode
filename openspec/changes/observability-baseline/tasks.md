## 1. Observability foundation and contract

One implementation owner completes these six work packages in order. All checkboxes describe future implementation evidence. Gate 1 approval and a new Apply request precede execution. The scenario names below refer to `specs/observability/spec.md`.

- [ ] 1.1 Freeze log field types, event boundaries, severity/redaction/16 KiB limits, correlation validation/fallback, metrics labels and versioned release format from the design and contract drafts. Resolve component image digests, plugin checksum/version support, free-space reserve and exact v2 discriminator in a reviewed compatibility lock. Verify frozen producer schemas/old wire fixtures, pinned image/plugin metadata and a minimal Alloy-to-VictoriaLogs-to-Grafana Explore fixture. Record supported flags, WAL/compaction behavior and candidate resource results without claiming S2 capacity. Evidence covers OB-01, OB-04, OB-06 and OB-12 prerequisites.

## 2. Structured logging and synchronous instrumentation

Depends on 1.1.

- [ ] 2.1 Extend existing Zap/context/DI and internal response metadata, fix Worker encoder-mode composition and bind verified build/environment identity. Implement safe structured completion/recovery ordering, truthful status/app outcome, stream lifecycle, probe suppression and bounded diagnostics. Audit affected startup, shutdown, HTTP, RPC, Kafka and executor log calls for unsafe errors and identity. Verify module-scoped tests for all OB-01–OB-03 scenarios, OB-08 sensitive sentinel/oversize/repetition scenarios, and the legacy 50001-to-400 regression. Test committed-response panic and SSE flushing/cancellation without body capture.
- [ ] 2.2 Integrate normalized gateway ID and chained unary/stream gRPC propagation and completion across existing providers, preserving unrelated metadata, cancellation/deadlines and identity sanitization. Verify all OB-04 scenarios with local and managed generated Envoy configurations, malformed/duplicate IDs, actual Traefik hop classification, service-to-service clients, Run Code and executor-client diagnostics. Run shared gRPC tests and affected service/Worker module tests. Establish existing generation toolchains before regenerating Wire.

## 3. Asynchronous correlation and business events

Depends on 2.2.

- [ ] 3.1 Add tolerant optional metadata to both legacy judge messages, carry it through transactional create/rejudge, durable relay, retries, execution, result publication and verdict persistence, and add truthful business events at the design's success boundaries. Verify every OB-05–OB-07 scenario using old/new job and result compatibility matrices, malformed/null/duplicate/wrong-type properties, relay restart, transaction rollback, acknowledgement/status-write split, DLT diagnostics and stale/duplicate fencing tests. Include failure-result publication and context-aware downstream RPCs. Preserve retry limits, offset decisions and serialized relay payload bytes.

## 4. Metrics and health instrumentation

Depends on 3.1.

- [ ] 4.1 Add private Prometheus instrumentation, fixed route/RPC labels, process collectors, HTTP/RPC in-flight/duration, SSE lifecycle and judge execution/verdict metrics at documented boundaries. Add timeout-bounded read-only Submission backlog and own-group Sarama lag observations with freshness, and distinguish app readiness from scrape health. Verify every OB-09–OB-10 scenario plus OB-08 user-code verdict classification through known-operation counter/histogram assertions, cardinality fixtures, cancellation/panic balancing, missing/negative/uninitialized offsets, observer timeout and collector outage tests. Confirm observers perform no commits, offset resets or cross-service database reads.

## 5. Lightweight observability deployment

Depends on 4.1.

- [ ] 5.1 Integrate locked single-instance monitoring components, baked datasource plugin, private Services, two namespace-scoped collection Roles, restricted service accounts/NetworkPolicies and exactly two provisioned dashboards. Extend exact release inventory, versioned readers, mounted configuration digests, approved workload templates, image/config tamper rejection, rollout classification and compatible v1 rollback. Implement host-owned 4 GiB isolated retained telemetry filesystem, mount/capacity gates, 60-second scrape/refresh, three-day/size retention and bounded log/queue storage. Verify OB-11–OB-13 through strict testing/staging render/schema checks, native disposable Kubernetes RBAC/admission/network negative tests, pinned protocol/Explore/dashboard fixtures, reader/receipt tampering and rollback tests, collector reconnect/rotation/backpressure sequences, missing-mount and ENOSPC containment tests. Confirm monitoring failure leaves core readiness/drain evaluation independent. Record measured offline resources separately from provisional budgets.

## 6. Integration, security validation and staging acceptance

Depends on 5.1. Offline review precedes merge. Actual S2 acceptance follows merge and canonical publication under separate operational authorizations.

- [ ] 6.1 Build the OB-01–OB-14 scenario-to-evidence matrix with all 38 scenario names and no unchecked success claims. Run `make test`, applicable owning-database integration checks, release/lifecycle/security/storage suites, strict OpenSpec and `git diff --check`. Update focused architecture/contracts/codebase/Kubernetes/release documentation and an M0-14 evidence record. Obtain independent cross-agent review and designated Gate 2 review, then protected merge and canonical publication. Evidence covers OB-14 Offline handoff. Keep S2-FU-01–09 and the historical M0-13 failures intact.
- [ ] 6.2 After separately authorized startup/window and exact deployment approval, verify actual off-time, disk reserve, reader/storage prerequisites and deployed immutable identities. Execute the canonical S2 acceptance sequence in the design, covering OB-14 Canonical acceptance and live portions of OB-04–OB-05 and OB-09–OB-13. Record centrally queried App/Judge logs, one full submission chain, durable restart/retry/rejudge/Run Code, HTTP/RPC metrics, both dashboards, measured CPU/RAM/disk/API overhead, core readiness, monitoring outage, authorized storage-pressure and retained lifecycle observations. Confirm shutdown and any separately authorized restart. Failed/missing criteria stay open. Archive only after actual canonical acceptance through the established follow-up workflow.
