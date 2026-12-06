## Context

See [proposal.md](proposal.md). Authoritative fetched base: `2c557509c460717bf43b08d9a63942b4fd3c906b` (`origin/develop`, 2026-12-06). Existing clean `feature/add-content-tracks` was fast-forwarded from `8c377b0`; no unique commits or working files were discarded. Other worktrees were inventoried, not modified.

Observed implementation:

- Problem owns catalog data in `problem_db`. `internal/domain/entity/problem.go`, the PostgreSQL DAO and HTTP DTOs have no track. `List`, `Count`, `ListByAuthor` and `CountByAuthor` combine difficulty/search/tag; ordering is creation time descending. Public list responses include statements, making post-pagination redaction unsafe.
- `/api/v1/problems` and slug reads are public; `/api/v1/my/problems` is owner-scoped; staff lists and owner/staff detail/authoring share `/api/v1/admin/problems`. M1-01 permits Users to author Hidden drafts and locks the Problem row for mutation. Its supported roles and ownership checks remain authoritative.
- `GetProblem` RPC checks actor/visibility and returns identity/title/slug/limits. Redis `problem:submission:v1:` caches role-independent metadata for five seconds, with request-specific checks after cache reads. Payload validation has no track field. Hide/update/delete invalidate best-effort.
- Submission calls Problem before writing submission, attempt and outbox together. Worker-only `GetTestCase` is a separate trusted internal package-delivery path, not a public learner read. No entitlement runtime exists on this base.
- Website `problemApi`, `adminProblemApi`, shared types and contributions views need additive track fields/filter controls. Track must never become a browser-only access decision.

Sources: [ARCHITECTURE](../../../docs/codebase/ARCHITECTURE.md), [FLOWS](../../../docs/codebase/FLOWS.md), [DATA](../../../docs/codebase/DATA.md), [DEVELOPMENT](../../../docs/codebase/DEVELOPMENT.md), [contracts](../../../docs/architecture/contracts/README.md), [security](../../../docs/architecture/security.md). NFR-D05 governs versioned migration; NFR-S03 motivates the transitional denial boundary. Full entitlement/teasers remain M1-04.

### Prerequisites and parallel work

| Evidence | Status and consequence |
|---|---|
| M0-04 `archive/2026-11-21-baseline-problem-catalog` | Archived; tasks complete; progress records strict/full verification. Canonical catalog has 24 requirements; notably all Published content is currently public. This delta deliberately narrows that rule for the new track. |
| M1-01 `archive/2026-11-22-remove-contributor-role` | Archived by `6ba6227`; tasks complete; progress preserves role/row-lock/testcase/CI evidence. Pilot prerequisite satisfied. |
| M1-02 `archive/2026-11-25-add-versioned-migrations` | Archived by `1e09bef`; ten tasks complete; Gate 2 review round 2 says approved. Older progress pending wording is historical, not evidence of an unarchived dependency. |
| ADR-0005 / PR #85 | Accepted on baseline; HTTP envelope, compatibility labels, protobuf presence and unchanged legacy judge messages apply. |
| ADR-0011 | Accepted by maintainer direction; official Goose v3.30.0, independent service versions, no runtime DDL. ADR-0006 applies only where retained. |
| ADR-0007 / PR #86 at `174173312c1af9affd8d423dde56858a3a6fc4cd` | Proposed; ownership/unknown-track and entitlement boundary suggestions inform review, not approval. M1-03 does not implement its entitlement headers, Contest reservation or background-recipient RPCs. |
| M0-14 / PR #84 at `2fe37476b67d982da542c49501cd9bfd4929c43d` | Open draft; tasks 5.1, 6.1, 6.2 incomplete. Coordinate overlapping use-case/RPC files; no observability acceptance or operational fixture is implied here. |
| M1-06 remote branch at `2347b5df77e96be1207c9b94f1a2bed9f59774df` | Unmerged contract proposal; no PR found in the inspected PR inventory. Problem content-submitted/moderation payloads carry content identity but no track. Do not add track or producers here. Future producers coordinate optional metadata under ADR-0005; absent track must never imply DSA. Its nonempty-only correlation validator and stale ADR status need owner reconciliation with accepted ADR-0005. Combined contest.finished standings/rating semantics remain M1-06/M0-12 work. |

Baseline `openspec list --json` reported no active changes. Remote M0-14 and M1-06 folders were read through committed Git objects, without importing their obsolete in-flight Azure folder or editing another worktree. No canonical `events/` or `openapi/` directory exists on this baseline; machine-readable drafts stay in this change until implementation review.

## Goals / Non-Goals

**Goals:** A small, mandatory coding-problem classification, compatible DSA migration and track-aware discovery, with no premature premium exposure.

**Non-Goals:** See proposal. In particular no membership capability, shared TrackAccess entitlement implementation, event emission, new content kind, gateway exposure or production operation. Limit content-moderation changes to enforcing catalog classification on existing authoring/testcase paths; its review workflow, role system, row locks and object lifecycle do not change. A narrow content-moderation delta qualifies CM-01/02/05/12/13/14/15 because their existing unconditional permissions would conflict with P2–P3. Existing scenarios are preserved and qualified to DSA where needed; no moderation lifecycle is added.

## Decisions

All choices below are proposed. P1–P3 specifically require Gate 1 acceptance; normative delta wording does not approve them.

### P1 — persisted requirement with compatible omitted input

Use a closed domain value with exact external strings `dsa`, `beyond-leetcode`. No case folding, whitespace trimming or fallback for supplied track. Creation omission means DSA; empty string, null, malformed type and unknown strings are invalid. List omission means all eligible tracks; repeated query keys are invalid even if identical. Explicit premium filtering on public/ordinary owner lists yields an empty page, not a public preview. Staff selects either track or omits for both. Individual reads use stored classification, never a request-supplied selector.

Alternative: require track in every create request. This is a new required REST input and BREAKING under ADR-0005; it needs a coordinated website change and release. The proposed default preserves old DSA clients while requiring track in persistence. No `all`, `system-design`, unknown sentinel or dynamic track administration is introduced.

### P2 — immutable classification

Persist track at creation; updates omit to preserve or explicitly repeat it. Reject different track with 409/conflict, the entire update and tag association write unchanged. Validate invalid supplied track as 400 before testing equality. Immutability applies to staff too and prevents a cached DSA classification from later granting access to premium content. Alternative: staff reclassification with atomic authorization/cache revisions is larger and risks content laundering; defer to an approved future change.

### P3 — safe pre-entitlement transition

| Path / caller | DSA | Beyond LeetCode before M1-04 |
|---|---|---|
| Public list/search/slug, any role | Published only | Exclude from items/count; slug 404 even if Published |
| Own list/detail, User | Existing ownership/visibility | Exclude/404, including former staff author |
| Own list, staff | Own records | Own records |
| Staff list/detail | Existing staff rules | Staff inspection, Hidden drafts normally; mistakenly Published records remain inspectable for hide/delete |
| Create/edit/delete/testcase HTTP | Existing role/ownership/lock rules | Staff only; creation Hidden; no User author exemption |
| Publish | Existing staff transition | 403, even for staff, no state change |
| Submission `GetProblem` metadata | Existing actor/visibility | Staff only; deny User as NotFound before any submit/outbox writes |
| Trusted worker package fetch | Existing trusted internal worker boundary | Existing boundary for staff-authorized judging; never publicly routed |

Do not implement a permissive flag that can switch premium public reads on. M1-04 must explicitly replace this gate with reviewed entitlement enforcement on every read path and independently retain Hidden/deleted/ownership constraints. No premium content is seeded here. No teaser/title/slug/statement/limits leak through public results or totals. Global tag directory remains taxonomy-only, without content associations or premium counts.

Alternative safest restriction: reject all Beyond LeetCode creation until M1-04. Gate 1 may select that and remove staff-draft acceptance cases. The preferred draft option enables engineering fixtures and authoring without learner exposure; it does not approve premium learner access.

### Filtering, mapping and pagination

Pass typed optional track and visibility eligibility into application ports. Apply identical predicates in list and count queries before offset/limit, including author, soft deletion, track, publication, difficulty, escaped literal title/slug search and active-tag rules for public reads. Preserve inactive-tag matching for own/staff. Use `created_at DESC, id DESC` for deterministic ties and test page boundaries on equal timestamps; this refines the existing creation-time order. No total_pages addition: current response is `{items,total,page,limit}`, retained as a legacy shape under ADR-0005. Shared track field does not change existing numeric IDs, limit units, statement payload or global slug uniqueness.

### Persistence and migration

Add the next owning Problem SQL version (currently `00001_initial_schema.sql`, so planned `00002_add_content_tracks.sql`): add text track, backfill every existing row including soft-deleted rows to `dsa`, enforce NOT NULL plus CHECK of two exact values and a database default `dsa` for old insert compatibility. Use one transactional Goose migration. Domain and DTO boundaries still reject explicit invalid input; database default applies only to omission, never null. Store exact hyphenated `beyond-leetcode` as the requested domain identifier, a documented exception to ADR-0005's default lower_snake_case enum convention; review this explicitly rather than silently renaming it.

Do not rewrite migration 00001, run AutoMigrate, reset a volume or touch another database. Raise only Problem's expected schema version in `pkg/schema/startup.go`; Auth/Submission remain version 1. Verify CHECK failure, rollback on migration failure, existing-row preservation and repeat Goose up. Consider an index only if query-plan evidence warrants one; no speculative performance infrastructure.

### Internal metadata and cache

Add `string track = 6` to GetProblemResponse (draft in contracts); domain ports, repository projection and RPC mapper return the canonical value. Preserve all request fields, units and status mappings. Old clients ignore the new field. New Submission adapters reject empty/unknown track as unavailable metadata, not DSA; unavailable/denied metadata prevents durable submission/attempt/outbox creation. Existing gRPC one-second deadline, cancellation and read retry behavior stay intact. No change to Kafka or submission persistence; track is not a client-authoritative submission field.

Use a new `problem:submission:v2:` namespace with a required, validated track field. v1 entries are never read as v2; missing/null/unknown/mismatched payloads become misses and reload canonical database state. Database unknown track fails closed. Keep role-independent metadata only, authorize after every cache hit/load and singleflight response, with no cached caller permission. Cache read/write failure falls back to database within existing budgets; it must not fall back to authorization success. Retain best-effort mutation invalidation and TTL, but never rely on TTL for missing-track classification. Test warm staff→User, former staff, corrupted payloads, cancellation and cache outage. P2 plus the cutover fence prevents stale DSA→premium classification; this change does not promise stronger general hide/delete cache consistency than the existing five-second design.

### Interfaces, trust and doc impact

See [contract draft](contracts/README.md) and [OpenAPI fragment](contracts/problem.openapi.yaml). HTTP response additions, optional filter/create/update inputs and new protobuf field are NON-BREAKING; explicit track validation tightens formerly ignored input. If independent review calls that BREAKING, coordinate the website and release per ADR-0005. No routes or headers change. Gateway-authenticated claims remain authoritative; public APIs never trust browser `X-User-*`, and internal actor fields remain behind the current private service boundary. Correlation conveys no authority. Do not adopt proposed entitlement headers or claim new transport identity exists.

Implementation updates `docs/codebase/{ARCHITECTURE,FLOWS,DATA,DEVELOPMENT}.md`, `services/problem/README.md`, relevant website docs, and the contract index/canonical incremental OpenAPI for the implemented subset. Record migration/rollback and M1-04 handoff. Keep accepted ADR text, product docs and canonical specs unchanged until authorized archive. Establish actual protobuf tool versions and generated-code reproducibility before generation; DEVELOPMENT documents no established command. If unavailable, report a blocker rather than inventing tooling.

## Risks / Trade-offs

- Default DSA could hide omitted author intent → Gate 1 P1 review, explicit staff selector, strict supplied-value validation; no bulk premium import.
- Staff-only drafts restrict former staff authors → deliberate temporary boundary, tested on every read/mutation; Gate 1 P3 review required.
- Twenty-four existing catalog requirements plus two additions exceeds the approximate 25 guideline by one → keep two cohesive additions rather than fragment classification across capabilities; reviewer may request consolidation.
- Old serving binaries ignore track → no Beyond LeetCode writes before complete updated-fleet verification; unsafe rollback must be blocked (below).
- Config artifact rules are YAML scalars ignored by OpenSpec 1.13.0 → manually apply the rules from config; do not change harness in this PR. Strict validation alone does not certify their compliance.

## Migration Plan

Planning only; the following is an implementation/release design, not deployment authorization.

1. With Go 1.25.8 and established generation tools, verify DSA-only data inventory. Execute versioned migration on disposable fresh/existing databases, preserve IDs/content/soft deletion; never reset developer data.
2. Managed release owners must run owning migration before activating new Problem binaries (ADR-0011); old schema-version checks may refuse the new schema, so plan a bounded cutover, not assumed rolling compatibility.
3. Keep Beyond LeetCode authoring operationally unavailable until every serving Problem instance runs the new denial policy and v2 cache decoder and every new metadata consumer is compatible. Verify through the actual ingress/RPC paths with synthetic tests. No old/new mixed authoring window is safe.
4. Test staff Hidden draft across public, owner, staff, submission and testcase paths. Verify rejected User submissions leave all three durable writes absent. Only after that evidence may authorized staff draft authoring start. No production settings are edited by M1-03.
5. Rollback before any Beyond LeetCode data exists may use a reviewed down migration after stopping writers and returning the expected version; preserve DSA records. Down migration must reject if any non-DSA track exists. Once premium drafts exist, dropping track or serving old binaries is unsafe: stop affected traffic/authoring and forward-fix with track-aware binaries. No automatic track removal, conversion to DSA or data deletion is permitted.
6. M1-04 owns entitlement and teaser rollout, broader access matrix, and replacement of the temporary hard denial; it must not infer readiness from M1-03 merge or a staff role alone.

## Gate 1 decisions and blockers

P1 (omission/default and filter semantics), P2 (immutability and conflict response), P3 (staff-only Hidden drafts versus reject-all creation) and the fleet/rollback fence require independent review. The hyphenated enum exception and ignored-input compatibility classification require explicit contract review. These are intentionally reviewable proposals requested by the owner, not deferrable implementation guesses. Apply is blocked until those choices are accepted and artifacts reconciled. Runtime integration additionally requires an established protobuf generation toolchain. M0-12/M1-06 unresolved contracts do not block this no-event proposal; entitlement integration later remains gated by their accepted decisions and M1-04. No self-approval is recorded.
