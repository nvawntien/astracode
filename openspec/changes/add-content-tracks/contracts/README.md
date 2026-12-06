# M1-03 contract drafts — pending Gate 1

These drafts are planning artifacts, not active runtime contracts. [Design](../design.md) P1–P3 must be accepted before apply. Accepted ADR-0005 governs shape and compatibility; ADR-0007 and M1-06 remain proposals.

## REST — NON-BREAKING additions; validation tightening disclosed

The incremental OpenAPI 3.1 document `problem.openapi.yaml` describes only the track surface and applicable operations. Existing full problem fields, creation requirements, numeric limits and other filters remain governed by current DTOs and canonical catalog requirements; `x-incremental-contract` makes this limitation explicit. It is not a replacement schema that accepts track-only create requests. Implementation must integrate these additions into complete operation schemas.

- Public `GET /api/v1/problems`, owner `GET /api/v1/my/problems`, staff `GET /api/v1/admin/problems`: optional scalar `track`, exact `dsa|beyond-leetcode`. Omitted = all eligible tracks; empty/null literal/unknown/repeated keys invalid. Combine with page/limit/difficulty/search/tag_slug before list and count. Preserve `{items,total,page,limit}`, page 1/limit 20 defaults, max limit 100. Do not add or require total_pages in this legacy response.
- Public `GET /api/v1/problems/{slug}` and privileged `GET /api/v1/admin/problems/{problem_id}`: track in each allowed representation. Track never overrides slug/ID or caller authorization. Existing numeric IDs, global slugs and configured numeric limit values are unchanged.
- `POST /api/v1/admin/problems`: optional track; omitted = DSA (P1), supplied null/empty/unknown invalid. Normal Users may create DSA only; staff may create either track, always Hidden under existing creation behavior.
- `PUT /api/v1/admin/problems/{problem_id}`: omitted preserves; identical accepted; changed supported track rejects entire mutation with HTTP 409 / code 40900 (P2). Invalid value: 400 / 40000 for application validation or existing 40001 binder validation. No new business code.
- `PATCH /api/v1/admin/problems/{problem_id}/publish`: Beyond LeetCode denied with HTTP 403 / code 40300, including staff (P3). HTTP create/edit/delete/testcase controls must enforce staff-only premium management. Former staff gets no owner exemption.
- Public/ordinary User premium direct reads return HTTP 404 / 40400 without content. Lists return empty items and zero total for explicit premium-only requests. Supported track does not confer access. Guest protected routes remain 401; User staff-list access remains 403. Errors use `{status:"error",code,msg}` and omit data; gateway may return empty/non-JSON 401. Preserve legacy 50001→400 mapping, rather than correcting it here.

Response fields and optional inputs are additive. Previously ignored supplied `track` now constrains/rejects requests: disclose this input-validation tightening to review. If classified BREAKING, website must change in the same PR/release per ADR-0005. No new required REST input. Existing callers omitting track retain DSA behavior because migrated records are DSA. The exact hyphenated identifier `beyond-leetcode` is an explicit proposed exception to the lower_snake_case default, preserving the authorized delivery-plan value.

Authentication is the existing gateway JWT and propagated trusted claims, not client-supplied identity headers. No new routes, headers, public direct-service trust or entitlement claims. Staff on public endpoints receives the public policy, not staff detail privileges.

## gRPC — NON-BREAKING field addition

Source-of-truth change during apply only: `proto/problem/v1/problem.proto`, package `problem.v1`, `GetProblemResponse` adds:

```proto
// Canonical stored track: exactly dsa or beyond-leetcode. Empty/unknown is unusable metadata.
string track = 6;
```

Fields 1–5 retain number/type/meaning/units; request fields remain problem_id=1, actor_user_id=2, actor_role=3. No renumber/reuse or reserved-field changes. Native string preserves the domain values without inventing numeric-enum fallback semantics. Response is always nonempty on the new server. Empty from an old server, unknown value, or absent/invalid cached track cannot become DSA. New consumers treat invalid response track as Problem service unavailable and do not create submission/attempt/outbox rows. Existing consumers ignore field 6; server-side denial remains authoritative.

Trust: Submission supplies actor identity derived from verified gateway claims over the existing private service path. These fields are not service authentication; no new public RPC exposure is permitted. A request ID confers no authority. No JWT/entitlement propagation changes.

| Condition | gRPC result | Submission translation |
|---|---|---|
| Nonpositive problem ID | InvalidArgument | Existing invalid-problem-ID error |
| Missing actor identity/role | Unauthenticated | Existing actor-unauthenticated error |
| Unsupported/retired role | PermissionDenied | Existing actor-forbidden error |
| Missing/deleted, Hidden DSA denied, or Beyond LeetCode denied to User | NotFound | Existing problem-not-found error; no durable writes |
| Invalid stored track | NotFound (unavailable content) | Existing problem-not-found error; no durable writes |
| Deadline/cancellation | DeadlineExceeded/Canceled | Existing deadline/cancellation behavior |
| Database unavailable/internal | Internal/Unavailable as existing handler maps | Existing service-unavailable error |
| New caller receives empty/unknown track | Caller-side unusable response | Existing service-unavailable error |

Retain one-second caller timeout and bounded read-only retries within that deadline; do not add mutation retries. Test actual existing HTTP mappings at Submission, rather than changing its error registry. GetTestCase fields and Worker access contract do not change; only staff-authorized premium submission metadata can lead to judging. No official inputs/expected outputs enter learner responses.

Toolchain blocker: repository DEVELOPMENT has no established generation command. Establish installed protoc and Go plugin versions and reproducible generation before editing source/generated files. Do not guess commands.

## Compatibility fixtures and coordination

Synthetic cases: legacy create without track→Hidden DSA; explicit DSA roundtrip; staff premium draft→public 404/User 404; repeated/empty/null/case-variant/unsupported inputs→400; changed track→409 without partial update; publish premium→403; old RPC response empty track→unavailable; old client ignores field 6 while updated server denies unauthorized premium; old cache/v2 missing track→database reload; warm staff cache→User denial. Full scenario-to-evidence mapping belongs in implementation progress.md.

Redis is private: bump v1→v2 namespace, require exact track and all existing payload fields, reapply caller policy on every hit/load, retain TTL/deadlines and best-effort invalidation. New decoders never infer DSA from missing state. Complete fleet cutover and no-premium-data rollback guard are mandatory before draft authoring; additive wire syntax alone cannot guarantee mixed-fleet safety.

No event schema, producer, topic, judge message, gateway route or identity-header changes. M1-06 may later propose optional track metadata; no missing event track can be treated as authorization or DSA. That owner's stale correlation/ADR status and Contest completion issues are not resolved here.
