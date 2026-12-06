# M0-14 native acceptance continuation

Reviewed starting head: `4f1cef3edc245fea5453b6092407de61e260e8af`. Independent disposition ACCEPT for T5-03–T5-06 within source/offline scope, with 19 successful hosted checks and three intentional skips. The owner authorizes one additional fresh private native fixture after final executable preflight, reusing its App/Judge nodes, with at most two evidence-driven targeted phase repairs. No replacement, production control change, Azure/global host change, live enablement, protected merge/publication/installation, flag or archive is authorized. M0-13 residual obligations and independent gates remain unchanged.

## Executable and source prerequisites

The static fixture keeps Go 1.25.8, CGO_ENABLED=0, Linux/amd64 and the scratch recipe. The archive's OCI index selects the immutable image; all archived blob hashes are checked, that archive is loaded locally, and execution uses its digest rather than a mutable tag. The network-probe positive control remains required.

All five workload modes are executed in separate read-only, non-root, capability-free standalone containers with no network. Each must start, return health/metrics HTTP 200, emit the actual expected structured record without the sensitive sentinel and exit cleanly on SIGTERM. These checks passed for image `sha256:d58697900cbcde1cc09e0d1b845c7809c4a7ebb74819fd2551d0c4549da888c0`, archive SHA256 `54187642e7ffeae50fce1fa58368affe9d1d952d2f229b33387a47dc47440073`. They are not Kubernetes acceptance or a durable business-flow claim.

The initial expanded probe incorrectly assumed the shared application registry accepts Envoy as an application-metrics identity. Its actual unsupported identity is `unknown`; that is now recorded explicitly for this synthetic Envoy stub, while its structured logs retain `envoy`. The four supported Go modes retain their actual service identities. Production logging/metrics contracts are unchanged. The failed probe is preserved outside the worktree with final sanitized evidence to follow.

Native initialization now verifies all five source Pods before installing production admission: exact image in the Pod and CRI, intended App/Judge node, Running/ready container with zero restarts, actual health/metrics responses and synthetic records. A missing or invalid source cannot be repaired by weakening already-installed admission. The source result is mandatory fixture-bound prerequisite evidence. The previous failed dynamic-binary record remains unchanged.

Full controlled orchestration/parser/source/repair-bound regressions pass: 40 tests. Lifecycle and release checks retain their original scope. The launcher enforces at most two targeted repairs globally, preserves original failures and diagnostics, and leaves the resource gate closed until all required phases pass.

## Native and resource status

Pending clean committed-source preflight and the single authorized native fixture. Progress 5/8; Task 5.1 open, Task 6.1 not begun, Task 6.2 unchecked. No native or 1800-second resource acceptance is inferred from executable or controlled tests. Temporary archives, credentials and raw evidence stay outside the committed worktree; only sanitized durable evidence will be retained.

A standalone check against the locked VictoriaLogs image exposed the actual ingestion counter `vl_rows_ingested_total`, rather than the prepared sampler's `vm_` spelling. The fixture sampler now uses the actual required metric and retains missing-metric refusal; a one-row insertion and regression verify it. All three required Prometheus sampler counters were also checked against the locked image. These are offline measurement-helper corrections, not a component/production change or resource-window pass.
