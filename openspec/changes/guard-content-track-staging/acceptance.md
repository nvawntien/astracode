# Planned acceptance map — guard-content-track-staging

All feature assertions below are **NOT EXECUTED**. Read-only observations and
planning validation are in preflight.md/progress.md. This map does not turn
future tests or schema examples into live evidence.

| Scenario | Planned verification |
|---|---|
| Quiescent compatible content inventory | Disposable owning SQL + issuer sequence; then real S3/S2 retained DSA provenance |
| Imported or unknown historical association | Disposable PostgreSQL incompatible history; live absence/provenance/CHECK verification only |
| Soft-deleted content lacks provenance | Disposable owner export negative; live include every real deleted identity |
| Missing or altered protection definitions | Disposable schema identity/catalog/definition negatives; live readback against owning migration |
| Stale or replayed inventory approval | Issuer operation/source/config/boot/hash replay tests; bounded S3 safe negative |
| Poller skips the content gate | Direct issuer admit negative with no proof and forged PASS |
| Approval expires during content review | Existing clock/lease/contest/epoch loss tests; S3 safe close/recovery without real SQL interruption |
| Problem first and then Submission | Lifecycle sequence test and observed S3/S2 startup timestamps/permits/image readiness |
| Old or unsupported metadata response | Loopback old/new RPC; no old operational server substituted to manufacture failure |
| Premium or hidden learner metadata | Disposable RPC fixture negatives; live premium input denial and no stored premium under CHECK |
| Problem proof becomes stale | Fake observed Pod/image/config drift and S3 safe replacement/recovery only if independently reviewed |
| Direct consumer authorization before readiness | Issuer barrier test, no actual unguarded consumer startup |
| Required fixture is absent | Disposable missing fixture test; real absent fixture is STOP, never seeded around gate |
| Approved v2 cache operation | Real disposable Redis ACL + live authorized service cold/warm DSA metadata |
| Legacy or unrelated Redis access | Real disposable credential-scoped deny matrix; protected live read-only ACL verification |

M1-03 A01–A24 staging map: execute live DSA public/own/staff catalog, filter
intersection/count/page/order, authoring/update conflict, package permissions,
HTTP/business errors, Run/Submit, histories/detail, SSE, rejudge/profile stats,
RPC/cache and session/role checks against the observed canonical source. Exercise
supplied premium/unknown/malformed input denials without storing premium. Stored
premium owner/non-owner/Hidden/Published, cache corruption and imported-history
injection remain disposable-only evidence from M1-03 and this follow-up; never
inject them into operational databases. Record each inapplicable/unexecuted live
case with its exact disposable evidence rather than marking all live cases PASS.

Retain independent approvals, actual guest platform/probe hashes, immutable
source/bundle/images/config, database target/version/CHECK fingerprints, current
operation/epoch/boot bindings, reviewed snapshot/provenance hashes, sanitized API
status/business codes and no-effect counters, recovery receipts, logs/metrics and
both final deallocated states. No source, token, PII, signed URL or private
inventory payload enters committed evidence. Final review is independent and
neither OpenSpec change is archived by this authorization.
