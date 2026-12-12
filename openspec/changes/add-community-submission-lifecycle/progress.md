# Quiz admission persistence — task 8.4

## Implementation
- Source c6c7692d1c330221e8262d617e630a2a3c0640d0. Branch codex8/quiz-admission starts at #194 2bb5f849, integrates #198 74fc1039 by merge ce9165ce and preserves #181 8614e22e. Only Community progress conflicted. Earlier evidence remains in those parents.
- NewQuizAdmissionLookup resolves a planned review against the actual owned current draft without requiring a preexisting review. The immutable Quiz/content mapping permits command recovery even after approval clears the draft.
- FindQuizAdmission checks the primary before new observations. AdmitQuiz reloads the draft and full cross-kind reservations under the common author/content locks. Merged #170 Recheck evaluates original observations using database time and community-eligibility-v1 (5s lifetime, 2s observation calls outside the transaction).
- Review, original account and solve receipts, track evidence, current pointer, slot, command and content-submitted publication share the existing UoW and Outbox. No new schema, shared application files, routes, configuration or deployment changes.

## Verification
- Real PostgreSQL 15.6 TestQuizAdmissionPostgres passed all seven groups on a disposable non-owner fixture with Goose 3.30 released 1/2 and external lifecycle candidates 4–7 plus quiz-attempts. Fixture removed.
- Used #198 Save, #170 ObserveAdmission/Recheck, #194 structural precheck, #141 lookup and #181 claim/approval path. Test-only account and solve observations exercised the ports. No live external eligibility claim.
- Verified stale/foreign preview, hidden replacement, policy and owner mismatches, expiry during author lock wait, publication rollback, four concurrent retries, three-slot limit, changed command conflict and recovery after approval.
- Problem Go 1.25.8 tests, race and vet passed. Whitespace clean. #194 separately passed full root, 39 strict items and hosted 22 successful checks.

## Next
- Issue #127 comment 7650285911 records exact signatures. Codex7 owns application invocation. Real authenticated account and solves adapters, schema promotion and live delivery remain separate. Task 8.4 stays open pending integrated authorities and runtime acceptance.
