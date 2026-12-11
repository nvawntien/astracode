## Context

Implement the integration vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-01, NC-06, NC-09. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central integration owner. Prerequisites: inbox, moderation, realtime, email, reminder. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**I01 — Assemble reviewed features without deferring Foundation tooling.** Own `container/providers; cmd/server; config`. Acceptance: Module CI/migration/harness and necessary generated clients already exist in Foundation/approved child tasks; only assembly/shared compatibility reconciliation here.

**I02 — Implement reviewed Auth private servers under Auth ownership review.** Own `Auth eligible-email/directory inbound adapters and owning approved migrations`. Acceptance: Separate secure method-scoped listener, original public RPC unchanged, complete snapshot/eligibility/privacy/isolated-capacity tests; generated schema already approved.

**I03 — Register public routes and shared frontend shell centrally.** Own `envoy/routes and gateway config; Header/AppShell; shared API glue`. Acceptance: Trusted exp provenance/route parity; unified Actor for all surfaces, no direct-header bypass; private methods never gateway exposed.

**I04 — Run owned-stack and replica/session integration acceptance.** Own `approved integration fixtures/evidence`. Acceptance: SQL/Kafka/SMTP/Auth/Frontend concurrency/recovery cases; no source server readiness inferred; managed single-replica ADR constraint retained.

**I05 — Coordinate joint remote and managed-readiness evidence.** Own `cross-owner gate ledger only`. Acceptance: M1-07/08, M1-13, M2-01 and platform evidence scoped by capability; unproven channels remain off, no circular demand for full M2-01 before client work.

**I06 — Publish runbooks/contracts and per-child evidence mapping.** Own `permanent program/contract index/codebase docs; own progress`. Acceptance: Retain accepted event/ADR bytes, classify owner gates, validate links/strict specs, map every scenario to evidence; no canonical plan edit.

**I07 — Prepare Gate 2 and actual lifecycle receipts.** Own `PR/evidence only; ledger status after genuine actions`. Acceptance: Independent cross-tool/human review, exact-head CI, approved staging/session, official archive separately authorized and postmerge CI; no general staging exemption or self-approval.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

## Shared REST contract ownership

This change owns the sole evolving Notification REST draft in contracts/notification.openapi.yaml and the explicitly cross-owner Problem candidate in contracts/problem-moderation.openapi.yaml. A/C propose owned-operation edits through the central contract owner with reason, compatibility, affected operation IDs/contributors, examples/tests and reviewed revision/hash. Before archive, verify actual integrated behavior and promote the finalized Notification draft by move to docs/architecture/contracts/openapi/notification.yaml, update registry/index/manifests/references and record acceptance; retain no competing editable draft. Problem canonical publication needs M1-07/M1-08 owner approval. See the permanent contract-management policy.


## Member-facing shared integration boundaries

These are central I03/I04 boundaries. The Orchestrator separately authorized early source Apply only for
the shared Auth credential prerequisite of I03, including its bounded browser mechanism
([actual authorization](https://github.com/nvawntien/astracode/pull/95#issuecomment-7513291278)).
The rest of Integration Apply remains gated. RESTr1, schema2, migrations, shared Go ports and task IDs remain frozen.

### A04 credential scope and canRetry

Inspected source: AuthProvider owns operation identity/retirement and HttpOnly session reconciliation;
lib/api.ts owns cookie-write serialization, sessionVersion and the existing canRetry callback. The early
I03 implementation adds useAuth().notificationCredentials, backed by that same lifecycle. A mounted flag,
user UUID or AbortController alone is insufficient. Central I03 owns this adapter and its Auth regression tests;
Member4 owns only feature-local UI against this injected, synchronous interface:

```ts
interface NotificationCredentialSource {
  capture(): object | null;
  isCurrent(scope: object): boolean;
  subscribe(onChange: () => void): () => void;
}
```

The object is an opaque reference-equality key, not a JWT, credential, authority grant, timestamp or
serialized version. It contains no publicly readable claims and must not be persisted or logged. Capture
returns one stable object only while the existing AuthProvider owner/user/role is reconciled and its
credential generation is current; otherwise null. isCurrent reads live ownership/generation synchronously,
not a captured React render, and also rejects null/foreign/retired objects and unmounted providers.

Retire the old object and notify subscribers before dispatching any app-controlled login/logout or token
refresh that may change cookies, and on owner/role invalidation/unmount. Keep capture null during uncertainty;
publish a new object only after existing Auth reconciliation establishes the current identity. A failed or
uncertain cookie operation never revives an old object; recovery creates a fresh one. Ordinary profile edits
that do not alter identity/role/credential authority need not rotate it. No JWT decoding, per-Notification
role RPC, session extension or change to Accepted ADR0007 refresh-role policy is introduced.

The approved bounded browser mechanism uses one lib-api-owned non-secret random epoch/phase marker in
same-origin storage and a Web Lock shared by cooperating app cookie writers. Initialization/recovery also
acquires that lock; a crashed writer's hint never causes replay of its lost action. capture/isCurrent reread
the marker synchronously, before delayed storage events. Storage changes, blur/pagehide, visibility loss,
and focus/pageshow revalidation retire the old scope; a successful current /me response and committed Auth
render are required to publish a fresh one. Old render facades cannot capture a later session's scope.
Logout-all/password revocation paths participate in the same boundary; ordinary Auth retry remains outside
the writer lock, preventing nested refresh deadlock. Locally detected missing Web Locks,
inaccessible/malformed storage, pending writes, unsupported roles or unavailable identity evidence fail
closed for that tab's Notification source. This is not a global health assertion about other tabs.
Auth availability is preserved. No personal identifier, credential or token is stored in the marker.

The supported boundary requires every writer to acquire the same lock AND successfully publish markers.
An asymmetric failure is now explicitly reproduced: one cooperating Auth writer cannot write shared
storage, but another tab can still read the previous settled marker. The writer's coordinationFault is
local. After its cookie change finishes, the reader can still accept the old scope, even after acquiring
COOKIE_LOCK. The lock prevents overlap, not detection of an unannounced completed change. Preserving Auth
fallback availability therefore cannot also guarantee global fail-closed scope safety in this case with
the approved marker-only mechanism. Do not classify this tested app-writer failure as covered, or as
merely an unrelated external cookie replacement. The regression intentionally demonstrates the limitation;
it is not a successful safety-acceptance case. Live acceptance remains blocked on an explicit policy:
fail closed for Auth writes when coordination fails (a separately reviewed Auth behavior change), or review
a stronger authority/coordination mechanism. Neither policy change is silently implemented here.

This is a conditional same-origin app-tab boundary, not proof of universal cookie-change detection.
Truly unannounced HttpOnly replacement outside this coordination boundary is unobservable to frontend code;
fresh lifecycle /me reconciliation covers observed return-to-page events, not an unnoticed replacement in
an already active page. A stronger server-attested binding would need separate review. Deterministic tests
exercise two API realms and simulated browser events; actual browser/staged acceptance remains separate.

Member4 captures immediately before each feature request and opts in with
credentialScope: () => source.isCurrent(captured), plus signal. A plain canRetry callback or an external
isCurrent check followed by ordinary fetch does NOT protect dispatch, particularly mutations. The shared
API acquires the existing exclusive COOKIE_LOCK, revalidates the originating scope AND API epoch inside
the lock immediately before fetch, and retains it until response headers (or awaited fetch cancellation).
Cooperating credential writers therefore cannot change cookies between admission and credential attachment.
Response-body reading happens after releasing the lock; check isCurrent before applying success OR error.
An admitted server mutation is not rolled back by discarding its response or aborting the client.

Scoped requests have one 10-second bound over lock wait, fetch, refresh and body read; an earlier caller
cancellation wins. The AbortSignal cancels queued admission and native fetch, and listeners/timers are
cleaned up on return. Holding a lock ends only when the admitted fetch resolves at headers or rejects,
not by abandoning an active fetch promise. This bound is an implementation review baseline, not server-side
rollback or a physical server-transaction deadline. Scoped Auth operations are rejected to avoid nesting
cookie-write locks; unrelated non-opt-in APIs retain their existing behavior.

After a scoped401 the dispatch lock has already been released. Refresh must acquire the same lock anew,
revalidate the originating scope/epoch and existing operation/retry predicate at admission, THEN intentionally
retire it and perform its own bounded cookie write without recursively acquiring the lock. A queued foreign
transition invalidates that admission even when tab-local sessionVersion is unchanged. No obsolete request
may refresh a replacement session. Refresh retirement makes the originating Notification guard false;
a new-scope UI load after Auth reconciliation replaces it rather than replaying under changed credentials.
No feature-local retry loop is needed. canRetry remains available as an additional operation-ownership guard.
Subscribe immediately clears rows/count/page/version watermarks, closes streams/tickets and invalidates
old business work through the Core-owned credentialInvalidation option below. Hard caller/lifetime abort
remains separate; cleanup unsubscribes. Scope/version watermarks use reference identity plus owner/role, never object stringification.

Required deterministic cases: same-scope success/retry; invalidation before dispatch, during401 refresh,
after refresh before replay, and between response/body read and state commit; same-user new credential;
logout/login to another user; role change; failed login/reconciliation; stale React closure; unmount;
foreign object; repeated cleanup. Invalid scope cannot display an old result or trigger refresh/replay.
Member4 owns feature-local consumption and mocks, not AuthProvider/lib-api. Use the immutable central
source-only handoff after its focused independent implementation review; do not import the whole Foundation
branch. Shared deterministic evidence does not satisfy the member's own UI/integration acceptance.

Concrete adapter usage inside the existing AuthProvider tree (illustrative consumer logic, not new UI):

```ts
import { apiRequest, CredentialScopeInvalidation } from '@/lib/api';
const { notificationCredentials: source } = useAuth();
// Inside the feature request effect, capture ONE immutable token.
const captured = source.capture();
if (!captured) return;
const lifetime = new AbortController();
const retired = new CredentialScopeInvalidation();
const invalidate = () => {
  if (!source.isCurrent(captured)) {
    clearOwnedNotificationState(); // feature-owned synchronous invalidation
    retired.invalidate();          // not lifetime.abort()
  }
};
const unsubscribe = source.subscribe(invalidate);
invalidate(); // close capture/subscription races; Core also rechecks at dispatch
void apiRequest(path, {
  signal: lifetime.signal,
  credentialScope: () => source.isCurrent(captured),
  credentialInvalidation: retired,
}).then(
  value => { if (source.isCurrent(captured)) commitValue(value); },
  error => { if (source.isCurrent(captured)) commitError(error); },
);
// Actual caller cancellation/unmount: unsubscribe and abort the hard lifetime.
// Do not use hard lifetime abort for scope-only retirement or scope-state clearing.
return () => { unsubscribe(); retired.invalidate(); lifetime.abort(); };
```

The source token is ephemeral and compared by reference; never serialize it or synthesize a generation in
Notification. Existing feature-local NotificationScope can wrap it without changing frozen REST contracts.
Use the corrected source handoff for focused review and deterministic feature integration. This example
does not waive the asymmetric-failure policy decision or actual browser/live acceptance gate above.

### A04 historical moderation detail

The sole candidate remains contracts/problem-moderation.openapi.yaml, operation
getAuthorizedModerationDecision, owned by M1-07/M1-08. Central must obtain Problem owner acceptance of the
exact candidate/route, immutable review+decision+content binding, author/staff/visibility/track checks,
no-store and safe error mappings before wiring a live adapter. No owner approval or server implementation
is claimed. Member4 uses an injected detail loader and mocked historical responses; never guesses a route,
adds a Notification-to-Problem RPC or persists reason/comment. A notice remains visible when details are
unavailable;403/404/503 disclose no protected text. This gate blocks live detail integration only.

### I04 feature SQL selector registration

Central owns scripts/notification/postgres_fixture.py selection and its fake-runner regression tests;
members own real feature SQL tests and corrections. At inspected PR99 source5e830784, the actual groups are
TestInboxSnapshotConsistency and TestReadRetryAfterMutation. Register SLICE=inbox only after the member's
focused corrected source is identified; pin tests/store/supervisor/migration/grant bytes in a separate
bounded request. The inherited Foundation fallback is not Inbox SQL acceptance.

At inspected PR101 source1815ccfe, no feature SQL test function exists. Member1 supplies the actual
revision/snapshot/session SQL source and function names first; central then registers precisely those names
for SLICE=realtime with no-SKIP/actual-PASS enforcement. Do not create placeholder functions or invent
a suite name. Real SQL must cover committed version visibility, identical owner/digest filtering, absent
recipient zero/read-only behavior and committed update/rollback ordering. Local two-replica SSE/reconnect/
cleanup/p95 tests are a distinct C05/C06 resource request, not covered by one PostgreSQL fixture or unit probes.
No SQL selector registration grants resource execution, child Apply expansion or live integration acceptance.

### A04-AUTH-R01 — separate invalidation and hard transport cancellation

NON-BREAKING optional Core request option, explicitly authorized by the Orchestrator after the confirmed
failure atf1a58698/455ef11e. NotificationCredentialSource's capture/isCurrent/subscribe signatures and
AuthProvider's authoritative lifecycle are unchanged. The old advice to abort the generic caller signal
for every scope notification is superseded by the typed CredentialScopeInvalidation usage above.

Every retirement still immediately invalidates the old token/UI and cancels old business dispatch, queued
lock admission, body handling and replay. COOKIE_LOCK revalidation remains mandatory at dispatch and refresh
admission. Once refresh is admitted, intentional cookie retirement can invalidate its originating business
scope without cancelling its own transport: the Core refresh retains the separate hard caller/deadline
signal until headers or joined fetch cancellation. No old-scope request may replay after that refresh.
The original single10-second bound covers lock waits, refresh and body handling; explicit caller abort,
actual effect-unmount cleanup and timeout still cancel admitted refresh and release its lock only after
fetch settles. Scope-only invalidation never extends the deadline or grants replacement-session authority.
Do not bind the hard lifetime controller to scope-state clearing alone.

External login/logout/account/role changes still retire immediately. Cooperating cookie writers serialize
behind an admitted refresh; they cannot replace cookies during its attachment/headers boundary. No old
business response/retry becomes current, and a fresh token requires authoritative /me reconciliation and
committed Auth state. Ordinary unscoped refresh ownership/deduplication is unchanged. No global isRefreshing
flag, suppressed subscriber event, Auth role-policy change or asymmetric-storage safety waiver is added.
That separately acknowledged limitation and actual browser/live acceptance remain gated.

Actual deterministic author evidence: original aborting-subscriber regression fails at1d0d6ab2 because
refresh.signal.aborted is true; corrected source22155be3 passes61 focused Auth/Core tests (including41
credential cases), typecheck, targeted lint and formatting. New combined cases cover multiple subscribers,
simultaneous401s, foreign realm writers, account/role/logout, pending admission, explicit/unmount/deadline
cancellation, failed refresh and fresh-scope loading. These are fixtures, not real-browser/security/staging
acceptance. I03 and all seven tasks remain unchecked; only this early shared prerequisite is implemented.
