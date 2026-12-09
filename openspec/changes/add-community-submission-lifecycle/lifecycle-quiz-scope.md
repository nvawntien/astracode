# Minimum follow-up Apply scope for authoritative Problem/Quiz coverage

Status: **PROPOSED; no follow-up Apply authority is recorded here.** This is the concrete business prerequisite to replace P0's unavailable queue source. It does not expand approved P0-COUNTS-01. Keep M1-07 `add-community-submission-lifecycle` and M1-08 `add-quizzes`; use their existing ownership and review workflow rather than a new Notification tracker. The tables and paths below are candidate source boundaries, not installed objects or accepted business decisions.

The deliverable of this follow-up would be a real, success-capable owning queue for both kinds, with lifecycle writes and coverage evidence. It is smaller than the full Quiz roadmap: quiz answering, attempts, scoring, learner UI, analytics, roadmap integration and quiz teasers are excluded. P1 moderation event producers and the proposed historical-detail API remain separate source/contract decisions; this packet does not authorize either.

## Proposed owning data model

All objects belong to Problem and `problem_db`. A common review model permits one PostgreSQL observation without cross-service SQL. Preserve released migrations 00001/00002 and the active expected schema version. First prepare a new versioned migration candidate under this change's `contracts/`; promotion must select the then-current unused version through the normal owning migration review.

| Candidate object | Minimum persisted authority and invariants |
| --- | --- |
| `quizzes` | Canonical nonzero UUID, author UUID, mandatory supported track, content revision, deletion timestamp, creation/update evidence. An actual reviewable quiz revision must exist; an identity-only row is insufficient Quiz coverage. Retain DSA-only storage containment until a separately reviewed M1-04 promotion. |
| `quiz_revisions` and reviewable question/option records | Immutable revision identity and validated review payload: one nonblank question, exactly four distinct nonblank options, exactly one correct answer, and an explanation, following F-06/Appendix A. Bind track, tags and proposed difficulty to the submitted revision. Private answer material stays Problem-owned and never enters the digest. Runtime quiz answering is outside this slice. |
| `review_contents` | One owning moderation anchor per Problem or Quiz: stable internal UUID, kind, typed `problem_id` or `quiz_id`, and current review ID. Exactly one typed content reference is set; real foreign keys reference `problems`/`quizzes`; unique typed identity prevents duplicate anchors. Do not use an unchecked polymorphic string as the only content reference. |
| `content_reviews` | Stable review UUID, content anchor, immutable submitted revision, submitting author, explicit state (`precheck`, `precheck_failed`, `pending`, `claimed`, `decided`, `superseded`), submitted/Pending/claim/decision evidence, and links to admission/pre-check/final decision. Draft means content without an admitted live review, not `problems.is_hidden`. At most one live current review per content. |
| `review_admissions` | Immutable successful admission evidence tied to review, author, content kind/revision and track: authoritative verified-account evidence, five-distinct-Accepted eligibility evidence, track-access decision and admission time. Persist source/decision identities and bounded result evidence needed to audit the admission; no credentials, tokens or copied personal profile. A count supplied by an untrusted caller is insufficient. |
| `review_prechecks` | Immutable attempt/result identity bound to review and submitted content revision. For Problems bind reference-solution revision/language, testcase-package version/hash and trusted execution outcome. For Quizzes bind the accepted validator/version and complete quiz revision. Only a genuine successful result can establish Pending; failed/system-error results cannot. Preserve separate submission, pre-check completion and actual Pending timestamps. |
| `review_decisions` | Stable immutable decision UUID, review/content/revision binding, authorized deciding staff, supported decision/category and decision time. A final decision is unique for that review. Reasons/comments remain owning private history; the digest never selects them. This prepares the state invariant without implementing the separately gated historical-detail contract. |
| `review_author_admission_locks` | An owning author-keyed row or equivalent reviewed lock discipline serializes the cross-kind admission-limit check with the new live review. Per-content locking alone cannot enforce a three-item author limit across concurrent Problem and Quiz submissions. |

Review/current-cycle foreign keys may require deferred constraints or an insert-then-link transaction. The candidate must prove content/review ownership and submitted-revision binding with constraints plus transaction tests. A mutable `coverage_complete=true` flag is not authority: promotion evidence must establish installed schema, complete backfill, both real content stores and participation of every relevant mutation path.

Backfill existing `problems` only as visibility-preserving content anchors with no inferred Pending cycle. Hidden drafts, Published content and old hide/publish history contain no authoritative pre-check or review evidence. They cannot be backfilled into the waiting queue. A fresh authoritative Quiz store can validly be empty only after its full reviewable-content/lifecycle path and migration have been accepted; absent Quiz tables or identity shells remain unavailable coverage.

## Admission eligibility and digest population

**P0-R01 remains controlling:** account verification/activity, five distinct Accepted problems, author pending limit and track access are admission checks. Capture and commit their authoritative evidence before a review can enter the lifecycle. Later author suspension/activity or entitlement changes do not remove an otherwise valid Pending or claimed-undecided item from the digest. The count query must not join current Auth/Submission eligibility, recheck current entitlement, or filter authors using a copied mutable profile flag. Any future policy that explicitly cancels a review must be a separately authorized lifecycle transition, not an invisible read-time filter.

The success population is exactly one current admitted review per undeleted content item whose submitted revision has genuine passed pre-check evidence, whose state is Pending or claimed-undecided, and which has no final decision or supersession. A claim changes ownership of review work; it does not remove the item from waiting counts. Exclude Draft, pre-check still running, failed/system-error pre-check, decided, superseded, deleted and structurally inconsistent review rows. `is_hidden` is not a population predicate.

After the model is reviewed, the production observation should have the following shape, adapted to accepted names and constraints:

```sql
WITH waiting AS MATERIALIZED (
    SELECT c.kind, c.problem_id, c.quiz_id
    FROM review_contents c
    JOIN content_reviews r
      ON r.id = c.current_review_id AND r.content_id = c.id
    JOIN review_admissions a
      ON a.review_id = r.id AND a.submitted_revision = r.submitted_revision
    JOIN review_prechecks p
      ON p.id = r.successful_precheck_id
     AND p.review_id = r.id
     AND p.submitted_revision = r.submitted_revision
     AND p.outcome = 'passed'
    WHERE r.state IN ('pending', 'claimed')
      AND r.pending_at IS NOT NULL
      AND r.superseded_at IS NULL
      AND NOT EXISTS (SELECT 1 FROM review_decisions d WHERE d.review_id = r.id)
), population AS (
    SELECT 'problem'::text AS kind
    FROM waiting w JOIN problems p ON p.id = w.problem_id
    WHERE w.kind = 'problem' AND p.deleted_at IS NULL
    UNION ALL
    SELECT 'quiz'::text AS kind
    FROM waiting w JOIN quizzes q ON q.id = w.quiz_id
    WHERE w.kind = 'quiz' AND q.deleted_at IS NULL
)
SELECT count(*) FILTER (WHERE kind = 'problem') AS problem_count,
       count(*) FILTER (WHERE kind = 'quiz') AS quiz_count
FROM population;
```

This is explanatory candidate SQL, not authorized production source. Both aggregates must execute in the same statement/MVCC snapshot through P0's transaction-bound queue port, retaining P0-R02 statement-start/observation/window evidence and exact count bounds. Coverage verification is required before executing it; table errors and inconsistent authority fail unavailable. A structural-invariant violation must be surfaced rather than silently excluded and reported as a complete count. No current-author filters belong in this statement.

## Concrete mutation and source boundary to review

| Existing or proposed path | Required atomic behavior |
| --- | --- |
| `internal/domain/entity/problem.go`; proposed `internal/domain/review/*` and `internal/domain/entity/quiz.go` | Separate visibility from review state; immutable review/revision/pre-check/decision identities and valid state transitions. Do not reinterpret `Publish()`/`Hidden()` as review decisions. |
| `internal/application/port/outbound/problem.go`; proposed review/quiz/admission/pre-check ports | Expose one owning transaction across content, current-cycle reference, review state and supporting authority. External eligibility is obtained through owning APIs/accepted evidence, never cross-database tables. |
| Proposed `internal/application/usecase/review/{submit,complete_precheck,claim,decide}.go` | Serialize author admission and content revision/current cycle. Submit commits evidence plus cycle; trusted completion commits pre-check plus actual Pending transition; claim locks current undecided review; decide commits immutable decision plus terminal state and any accepted visibility mutation. Replays recover existing logical identities. |
| `internal/application/usecase/admin/problem/{create_problem,update_problem,delete_problem,publish_problem,hidden_problem}.go` | Creation remains Draft. Edits/testcase changes cannot mutate the revision under admitted review. Deletion atomically removes live membership or makes the owning deletion visible in the same statement. Existing staff publish/hide paths need an explicit compatibility decision so they cannot bypass accepted review semantics or leave contradictory live cycles. Preserve existing authorization and cache invalidation. |
| `internal/application/usecase/admin/testcase/{upload_testcase,delete_testcase}.go`; associated persistence adapters | Reference-solution/testcase evidence must stay tied to the reviewed immutable revision. Upload/delete cannot invalidate a passed current review silently; either reject while live or apply the explicitly approved supersede/re-precheck policy atomically. Physical object cleanup remains independent and must preserve uncertain-commit protection. |
| Proposed quiz create/revision/update/delete/review application paths | Persist actual validated review payload; enforce the same admission, revision freeze, pre-check/current-cycle, decision and deletion invariants for Quiz. No mock-only or fixture-only path qualifies as production coverage. |
| `internal/adapter/outbound/persistence/postgres/problem.go`; proposed `review*.go` and `quiz*.go` | Keep current `WithLockedProblem` transaction semantics while extending the authoritative writes. Define lock order across author/content/review to prevent cross-kind deadlocks. Use the same owning transaction for all affected state; no asynchronous queue copy or best-effort update after commit. |
| `internal/adapter/outbound/persistence/postgres/review_digest*.go` | Replace unavailable baseline coverage only after both stores/mutations/backfill are accepted. Execute the single observation and invariant/completeness checks through the existing digest transaction. Never enable success from an injected caller boolean. |

Paths are relative to `services/problem/`. Public HTTP/gRPC lifecycle adapters, DTOs, router or gateway changes are **not** implied by these application paths. If the approved slice needs public invocation, enumerate the exact additive contract files and mark NON-BREAKING/BREAKING before requesting source authority. Internal test-only invocation establishes no activated producer or user feature.

## Preconditions and decisions still required

1. Accept this exact bounded lifecycle/Quiz model, source inventory and corresponding delta/tasks through M1-07/M1-08 review. P0 approval permits model documentation only; it does not approve these writes or the success query.
2. Identify the accepted eligibility read contracts and consistency semantics for verified account/five distinct Accepted problems. Decide the author-limit reservation interval across pre-check, Pending and claimed work, so simultaneous cross-kind submissions cannot evade the three-item rule. No fallback based on caller assertions or stale local fixtures.
3. Supply M1-04 authoritative track-access contract/readiness for each affected admission/read path. Until then preserve M1-03's supported-track validation and DSA-only storage/mutation containment, including staff paths. Do not remove `problems_track_dsa_only` or introduce premium Quiz authoring implicitly.
4. Accept Problem reference-solution submission/storage/version semantics and the real automatic pre-check execution dependency. The baseline has testcase packages but no authoritative reference-solution lifecycle. A fabricated `passed` flag, compilation-only check or hidden/public status cannot substitute for the product pre-check. Sandbox limits, official testcase privacy and executor authentication remain unchanged; execution needs its own resource/security authority.
5. Review the concrete F-06 single-correct/four-option revision schema above and the deterministic validator/version used as Quiz pre-check. Product question shape is already supplied; the remaining acceptance is its owning representation and validator, not a new question-type decision. This slice cannot claim Quiz coverage from arbitrary JSON or an identity-only table.
6. Decide edits, deletion, resubmission, staff publish/hide compatibility and claim ownership/release rules for a live review, including whether any permitted operation supersedes the cycle. Preserve accepted product decisions; do not invent claim expiry or automatic cancellation from elapsed time.
7. Approve migration/backfill promotion and actual SQL/private integration execution separately when eligible. Candidate preparation, hosted unit compilation and SQLmock results do not install the schema or prove real coverage. Existing P0 listener/network/certificate/activation exclusions remain.

## Proposed executable task slice after acceptance

- [ ] LQ01 Finalize accepted reviewable Quiz and moderation constraints, eligibility/pre-check contracts and lock order; add the smallest M1-07/M1-08 delta/tasks with explicit business decisions and contract classifications.
- [ ] LQ02 Prepare immutable owning schema/backfill candidates and version-compatibility/invariant checks; preserve released migration hashes and active versions until promotion authority.
- [ ] LQ03 Implement real immutable Quiz review payload persistence and draft/revision/delete paths with DSA containment; no answering/scoring endpoints.
- [ ] LQ04 Implement authoritative eligibility reads, cross-kind admission serialization and immutable admission evidence; verify concurrent limit enforcement and dependency failure with no partial cycle.
- [ ] LQ05 Implement reference-solution/testcase-bound and Quiz-validator-bound pre-check completion; only trusted passed evidence can atomically establish Pending with its true transition time.
- [ ] LQ06 Implement claim/final-decision/current-cycle/resubmission/deletion transitions and adapt every existing Problem/testcase mutation selected by the accepted compatibility policy.
- [ ] LQ07 Implement the real single-statement queue observation and coverage/invariant checks through P0's existing transaction-bound port. Remove unavailable behavior only for genuinely complete accepted coverage.
- [ ] LQ08 Add deterministic state/admission/privacy tests and SQLmock rollback/query tests. Add actual PostgreSQL tests for concurrent cross-kind admission, reference/revision binding, claim/decision/delete races, superseded-cycle exclusion, genuine empty queues, missing Quiz/schema failures and digest observation consistency across transitions.
- [ ] LQ09 Obtain hosted tests/race/vet/contract/OpenSpec results and separately authorized real SQL acceptance; commit an immutable source handoff with actual readiness levels. No P1 event publication, historical-detail acceptance, listener activation or lifecycle completion claim follows automatically.

Required focused evidence includes `TestReviewAdmissionCrossKindLimit`, `TestReviewAdmissionDependencyFailure`, `TestReviewPrecheckRevisionBinding`, `TestReviewPendingRequiresTrustedPrecheck`, `TestReviewClaimRemainsWaiting`, `TestReviewDecisionAtomicity`, `TestReviewDeleteAndSupersedeAtomicity`, `TestReviewMutationCannotBypassCycle`, `TestQuizReviewableRevisionPersistence`, `TestReviewDigestAuthorEligibilityNotReapplied`, `TestReviewDigestAuthoritativeEmptyQueues`, `TestReviewDigestMissingQuizCoverage` and `TestReviewDigestConcurrentQueueTransitions`. Names are proposed, not implemented or passed. PostgreSQL cases must exercise actual candidate SQL and application transactions; no in-memory fixture substitutes for acceptance.

P1's state-plus-event work must reuse M1-06's permanent `content-review` cohort and Codex2's M1-13 enqueue/relay. The existing GORM transaction-to-`*sql.Tx` bridge, owning outbox migration, immutable facts/publications and failure-order tests remain that separate producer source slice. ADR-0007 still requires state plus every required publication to commit atomically: separate source ownership is not permission to activate business transitions without that producer acceptance. Historical detail must retain its existing proposed contract and obtain explicit owning acceptance before source Apply.
