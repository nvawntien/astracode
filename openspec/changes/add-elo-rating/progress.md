# add-elo-rating progress

## Verified state
- Parent rating PR156f7c2a5ba implements RATING-R01; its focused review remains requested, with hosted Contest48930213049/OpenSpec48930213043 SUCCESS and inherited Notification failure48930213037. No new PASS/merge is inferred.
- This separate feature/contest-disqualification-evidence increment implements explicit Orchestrator release policy1297644592914; specification/contract updated before source. Task1.9 complete. No preexisting historical contest or account state is backfilled.
- Final module readonly/race/tagged tests and vet PASS. Actual PG15.6/Goose3.30:27top-level suites+18subtests PASS,0executed skips; official Up/no-op Up and exact fixture cleanup verified. Includes stable scoped proof/reordered retry, explicit unsupported versus failed/unknown/available/absent capability, nil proof, mandatory unknown Auth, new creation/no historical backfill, adapter slice alias protection and persisted golden96/-98 history.
- Existing rating/fairness/application/history/correction/read/Authority/Scheduler/Runtime regressions pass. cf-classic-v1 calculation, sorted locking/atomic publication, R01 traversal and public DTOs are unchanged.

## Last session
- Management.Create records a conditional release declaration only for NEW contests at primary CreatedAt. Existing create retries return old metadata unchanged; no client-provided policy or timestamp is accepted.
- NewDisqualifications(store, capabilitySource).Snapshot(ctx, caller, request) is the Contest-owned private evidence seam. It requires explicit cutoff capability knowledge, validates immutable finalized scope/full committed candidates and returns deterministic complete EMPTY evidence only for not-implemented + matching creation declaration.
- Unknown/failed/nil capability, introduced capability, historical/missing/corrupt declaration and mismatched scope stay pending. A complete eligibility response with missing proof never defaults per-user false. Historical Auth and applicable F22 remain required; empty candidate pools preserve their no-op rule without per-user defaults.
- Existing immutable candidate derivation is reused in rating/evidence. Private request slices are cloned to protect the canonical set. Normal application persists typed proof with other eligibility; available evidence must match the per-user disqualified subset.
- No automatic runtime provider, control UI, schema version, migration, new table/store/pipeline, anti-cheat or disqualification subsystem. All new evidence is in existing JSON structures/immutable application. Codex1 retains native/capability enrollment; real account history/F22 providers are not replaced.
- Code/tests and logs: task-private home cache codex5-dq-{module,sql}.log. Controlled historical-account/flag proofs are test-only; real native/Judge/browser rating acceptance is not claimed.

## Broken or unverified
- Common approved ADR0007 hash mismatch remains Codex1-owned: accepted pind41561be0a2e3657b4873c7b535db05fbbe137485fdb7e6228eb4c284b925b03 versus approved content4bf8a5f102956512b7dc57d3394a073c35d6c80bdab17099b5637c655dbd7181. No checker/amendment/pin was modified.
- PR116 accepted parent/schema promotion/merge and current develop integration precede final rating activation. PR157326823a4 has the real owning Submission snapshot; actual private/native methods/clients/ACL remain integration work, not cross-service internal imports.
- Codex9 current UUID visibility PR1656c523e4f is available source; historical coverage/cutoff snapshots are under implementation. Explicit disqualification capability decision and applicable F22 authority must be registered; failures are not unavailable-capability declarations.
- Codex3 owns UI and Codex8 actual participation; Codex2 owns rollout and broker/Judge readiness. No cloud/S3/benchmark/production action. Real two-learner end-to-end flow remains blocked by owning native/migration/evidence integration and required checker/review gates.

## Next action
- Publish exact source/constructor/field requirements in129 to Codex1/Codex9 and request focused new-delta review. Preserve separate reviewed checkpoints R01f7c2a5ba and statement163eb910f73.
- Consume common fix and official parent/schema/native integration, then execute actual new-contest cutoff coverage, rated journey and post-rejudge corrections; do not activate fixture dependencies or claim full PASS while required checks fail.
