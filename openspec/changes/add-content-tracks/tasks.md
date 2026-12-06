Planning only. All tasks remain unchecked until independent Gate 1 acceptance and a separate apply request. The list assumes proposed P1–P3; reconcile it first if review chooses otherwise.

## 1. Review and persistence

- [ ] 1.1 Record independent Gate 1 decisions for P1–P3, exact enum spelling, compatibility classification and cutover/rollback fence; reconcile artifacts and establish reproducible protobuf toolchain versions. Verify accepted review reference, tool version evidence, `openspec validate add-content-tracks --strict` and a green `GOTOOLCHAIN=go1.25.8 make test-quick` before code work.
- [ ] 1.2 Implement domain track and the next Problem-only Goose migration/backfill/constraints/default, plus Problem expected schema version. Verify fresh/existing/soft-deleted fixture preservation, invalid/null writes, repeat migration, failed migration rollback, independent service versions, and guarded down refusing non-DSA data using disposable PostgreSQL integration tests; run `make test-db` without skipped owning suites.

## 2. Catalog and authoring

- [ ] 2.1 Implement exact presence-aware track input validation, creation omission, immutable updates and staff-only Hidden premium authoring/publication denial under existing row locks, including testcase permission paths. Verify all added and modified authoring/moderation scenarios with Problem domain/use-case/HTTP tests and PostgreSQL concurrent edit/publish tests; assert rejected updates preserve content and tags and a former staff User cannot manage premium packages.
- [ ] 2.2 Add track/visibility predicates consistently to public, own and staff list/count and individual reads, track mappers and stable timestamp/ID ordering. Verify every modified visibility/metadata/filter scenario with role matrices and PostgreSQL combined-filter/pagination tests, including equal timestamps, public active versus own/staff inactive tags, literal wildcard search, hidden/deleted/unknown tracks and a mistakenly Published premium fixture.
- [ ] 2.3 Implement versioned Redis metadata with required track, repository projection, per-request access checks and existing invalidation/budgets. Verify `go test` in Problem cache and metadata use-case packages, covering old/missing/null/unknown/mismatched payload, cache errors, singleflight, cancellation, staff→User warm cache and role loss; no cache failure may authorize content.

## 3. Interfaces and website

- [ ] 3.1 Apply reviewed gRPC field 6 and established generation, update application ports/mappers and Submission response validation without changing persistence or judge events. Verify generation is reproducible, Problem handler and Submission adapter/use-case tests cover empty/unknown track, deadlines, supported/retired roles and denied premium access leaving submission/attempt/outbox absent; confirm existing AttemptID/outbox regression tests pass.
- [ ] 3.2 Integrate reviewed complete incremental OpenAPI contracts and add website track types, filter propagation/reset-to-first-page behavior, staff selector and immutable authoring presentation. Verify valid/invalid contract examples, actual HTTP/business-code mappings, website catalog/contributions/admin tests, `npm run typecheck`, and gateway/router parity; old omitted-input DSA flows and empty premium public results must remain usable.

## 4. Integration and review handoff

- [ ] 4.1 Build a named test/evidence matrix for every added and modified delta scenario, plus mixed-version cutover, rollback guard and cache safety cases from design. Verify fresh and populated disposable database migration followed by real HTTP/RPC public/User/staff access, staff premium draft publication denial and rejected submissions with no durable writes. Record DSA-only pre-cutover and all-serving-version fence evidence without performing production operations.
- [ ] 4.2 Update the design's documentation-impact files and canonical implemented contract index/OpenAPI subset, documenting temporary denial and M1-04/M1-06 handoffs. Verify local links, contract parsing and doc/code consistency; do not edit product docs, accepted ADRs or canonical specs.
- [ ] 4.3 Run `GOTOOLCHAIN=go1.25.8 make test`, applicable PostgreSQL suites without skips, `openspec validate add-content-tracks --strict`, and `git diff --check`; record exact results and scenario evidence in progress.md. Commit with change ID and prepare independent cross-agent/Gate 2 review; no self-approval, merge, deploy or archive under this task.
