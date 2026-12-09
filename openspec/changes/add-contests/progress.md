# add-contests progress

## Verified state

- Independent Gate 1 PASS and early Apply tasks 1.1–1.5 remain scoped to PR116. The later review accepted Core and requested CONTEST-R01 for Authority.
- Hosted Contest test, race, vet and tagged compile/list passed at PR head `a52f277a6be56d0174990927a42b1fd4e9dc04b7`, tested merge `713c73b83ef498ae9694e4025568d6abd0a2081e`. [Contest run](https://github.com/nvawntien/astracode/actions/runs/48287926248)
- Tasks 1.1–1.3 verified by the hosted application and adapter package checks. SQL execution and exact-source acceptance tasks 1.4–1.5 remain open.
- Strict OpenSpec passed at the same head. [OpenSpec run](https://github.com/nvawntien/astracode/actions/runs/48287926157)
- Initial hosted runs caught a race-fixture teardown typo, a pending-schedule alias in the test double, and timezone normalization applied outside the callback. All three were corrected before the successful run. Accepted Core production source was unchanged.

## Last session

- CONTEST-R01 walks the complete relevant predecessor chain through terminal no-grant decisions with cycle, binding, context and depth checks. Tests cover unresolved and absent predecessors, same-attempt recovery after authoritative sealing, safe prior grant outcomes, foreign bindings and cycles, cancellation and the 64-link bound.
- Enrolled the standalone Go 1.25.8 module and pgx v5.6.0 in a Contest-only read-only PR workflow. It runs unit/race/vet and compiles and lists tagged SQL tests without running them. The root workspace and legacy workflows are unchanged.
- Prepared composed PostgreSQL tests that queue real application calls on the Contest lock for both commit orders of grant/seal, competing grants, predecessor outcome/reevaluation, and rescheduling. Grant-first rescheduling queues the intent before confirmation. The reverse order queues authorization behind confirmation. The R01 chain and lost commit response cases use typed evidence.
- Prepared a pinned isolated disposable PostgreSQL campaign. The older `verify.sql` is a storage-only fixture and is outside the campaign.

## Broken or unverified

- Requires exact-source SQL execution authorization, actual PostgreSQL results and proof of cleanup. Owning roles, protection from application bypass, physical cutoff enforcement and managed readiness remain separate.
- Native joint owner/security acceptance and Codex2's reviewed outbox pin are pending. Registration publication remains a required transaction-bound seam.
- Full M2-01 continues to require M1-03 and M1-10.
