# add-contests progress

## Verified state
- PR116 prior head c46f94da; executable predecessor c3f3bd5f had23SUCCESS/3conditional skips. Those checks are historical, not approval of this increment. Existing accepted Core/Authority/Scheduler work and frozen evidence remain preserved.
- Tasks1.1–1.5,2.1,2.3,3.4 remain complete; no additional task is claimed complete while real native/journey dependencies are missing.
- This session baseline make test-quick PASS,26strict items. Changed Contest module race/tagged compilation and vet PASS; current strict OpenSpec26/26, Compose config and website typecheck PASS.
- Actual focused PostgreSQL15.6/Goose3.30:19named Authority/Scheduler/Lifecycle/Runtime suites plus12Authority subtests PASS, zero executed skips. Includes committed admission closure before RPC, stable request/recovery, exact snapshot cutoff, newer local rejudge correction, out-of-order/contradictory facts, deduplication, Admin pagination/role boundaries, atomic publication rollback and lost final COMMIT recovery.
- Owning Goose Up/no-op Up and forward-only Down refusal PASS. Rebuilt read-only non-root runtime health/list smoke and graceful shutdown exit0 PASS; own container/socket cleanup verified.

## Last session
- Implemented explicit Orchestrator Option1 in ADR0007§3.3 and the existing Contest delta specification, without direct canonical spec edits. Decision1297627112329; candidate port handoff7627339975.
- Durable Contest admission closure/request UUID use existing JSON persistence; no migration or expected-version change. New admissions/registrations/rescheduling are denied after closure; original admission recovery remains allowed.
- Separate SubmissionFinalizer requires one complete owning immutable snapshot for the entire manifest, including empty/all-aborted sets. Independent batches only refresh live rows; their legacy FinalizationID is ignored. Missing actual client remains unavailable.
- Finalization persists exact owning snapshot/cutoff and final revision. Newer local projections do not force snapshot rewrites; concurrent/later facts become durable pending corrections referenced to frozen standings/snapshot/rating inputs. Existing scoring/attempt reconciliation/shared Outbox are reused.
- Added trusted Admin paginated correction identification; no correction execution/approval UI. Native gateway registration remains Codex1-owned. Public Contest/standings DTOs and Codex3 frontend ownership remain unchanged.
- Runtime image sha256:83f388557c95ae1c0ce2da7020b2aaf1b7bd9970f887ea5730188811f8efc089; unchanged migrations sha256:51e91bea5766eca131660510b6de02f3a23273fa1e6ee1b2996c81e4ac52f4b7. Local only, not published/deployed.
- Logs: task-private home cache codex5-cutoff-{baseline,module,sql,full,openspec,website-typecheck,image}.log. Temporary wrong-root Go invocations and an intermediate test-source syntax error failed before correction; final module/actualSQL verification passes. Historical fixture/quota failures remain failures.

## Broken or unverified
- Full make test FAILS at Notification's immutable ADR0007 whole-file hash after the explicitly authorized policy edit. Exact checker dependency reported1297627464950 to paused Codex1/9. Their source-baseline/checker remains untouched; no bypass or current full-CI PASS is claimed.
- Codex8 owns durable Submission snapshot/bridges/producer and Problem at-start statements/browser Submit contract. Candidate port tests use controlled owning evidence, not actual private/broker/gateway acceptance. Codex1 retains shared contracts/native generation/ACL/gateway/migration registration during pause; no ownership transfer.
- CLI supplies no permissive native clients: scheduling503, finalization pending without owning snapshot, submission/reminder capabilities false. Eligibility-change source/rating-revision integration remains pending owning contracts; rating/ELO is not implemented or claimed complete.
- No S3, benchmarks, production, release or deployment changes. Full3.1–3.3/3.5–3.6 and M2-02/M2-03 remain open until actual end-to-end integration. Merge still requires independent exact-head ChatGPT PASS and applicable green CI; no self-approval.

## Next action
- Follow-on M2-03 implementation is tracked in add-elo-rating; exact owner-approved formula and candidate atomic rating/history/read/correction source do not imply deployed/native readiness.
- Publish this focused cutoff/correction increment to PR116 and record exact source/verification plus deployment delta in129. Codex2: no new env/migration/image layout; one Admin GET route needs Codex1 registration.
- Continue Contest-side integration when Codex8 publishes the owning snapshot; Codex3 retains frontend, Codex9 Reminder/Email/eligibility-source coordination, paused Codex1/7/9 ownership is preserved.
