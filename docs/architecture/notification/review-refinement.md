# Focused Gate 1 refinement evidence

Reviewed input: draft PR #95 `edc70e54f0e6c4cb2a7bacbae87f5c7de6bc331a`, independent CI/OpenSpec PASS
(19 successes, three intentional skips). The supported Notification direction and Accepted M1-06/M1-11
contracts are retained. This records proposal dispositions, not independent self-approval or runtime evidence.

| Finding | Disposition / permanent evidence | Actual future acceptance owner |
|---|---|---|
| M110-R01 | Addressed in planning: F01/F05/F07/F08 own module/CI/generation/migration harness, F06 publishes executable A/B/C probes; necessary native generation precedes adapters in F05/B04/D01/E01 | Central Foundation + relevant native owner |
| M110-R02 | Addressed: authorization.md defines one Actor/predicate, original iat/exp ticket binding, same revocation semantics and unchanged Auth refresh-role policy; claims schema and fixture cases added | Foundation policy; A/C consume it |
| M110-R03 | Addressed as Proposed policy: complete frozen daily evidence, zero/no notice, advisory lock + uniqueness, cutoff/in-flight primary recovery; Proposed ADR-0015 scopes new directory | Orchestrator + Auth/Problem; B digest |
| M110-R04 | Addressed: list/read current coherent unread_count/version, first read_at immutable, UI scope/watermark; OpenAPI and cases reconciled | A and common snapshot adapter |
| M110-R05 | Addressed: shared per-partition contiguous durable frontier/generation; native Resolve/report recover complete immutable outcome evidence; no event/ADR changes | Foundation; central authorization / M2-01 |
| M110-R06 | Addressed: permanent ledger plus eight concrete single-owner proposals, 52 unchecked leaf tasks, exclusive delta ownership and explicit lifecycle/GOV-01 | Each child owner; central ledger owner |

## Validation record

Baseline Go1.25.8 quick checks passed before edits. Final locked planning/API audit, descriptor-only native
syntax, strict child/all OpenSpec, permanent 206-test suite, Go1.25.8 quick/full, documentation/scope/whitespace
results and exact pushed-head CI are recorded in PR #95 after actual execution. Pending/unexecuted checks
must not be described as passed; this source record is completed before push with actual local totals.

All runtime SQL/Kafka/SMTP/replica/remote fixtures remain unexecuted in Propose. No migration, generated Go,
handler, runtime dependency, CI configuration, deployment, resource or managed activation change occurs.
ADR-0015 remains Proposed. F-READY merge/archive/ready hashes remain null; no named assignment or owner approval.

## Actual local results before push

- `GOTOOLCHAIN=go1.25.8 make test-quick` and `make test`: PASS, including 627 website tests/build and Go tests/vet/race.
- Locked `npm ci --ignore-scripts` then permanent event `npm test`: 206/206 PASS; `test:archive`: 1/1 PASS.
- `openspec validate --all --strict --no-interactive`: 21/21 PASS, including all eight child changes.
- Fresh isolated venv installed from permanent `checks/requirements.lock`; planning audit PASS: 40 API examples,
  14 API cases, eight children, 52 unchecked tasks, 14 stable cards, 12 exclusive requirements/46 scenarios,
  four native files/six methods, illustrative recovery/offset/version/claim fixtures, 52 Markdown files/217 links.
- `protoc` 36.1 descriptor-only check of all four draft files: PASS; no runtime code generated.
- Scope and whitespace checked before commit; only proposals/permanent planning/contracts/check tools, two doc
  indexes and new Proposed ADR0015. Accepted sources protected by hashes, runtime/canonical/CI untouched.
- No runtime/resource-sensitive fixture run. Existing warnings remain; local Node25 differs from configured hosted
  Node22. Initial index EOF whitespace findings were corrected, with no weakened validation.

Exact final proposal SHA and its hosted CI are posted in PR #95 after completion; the prior reviewed head is
not a substitute. Focused independent acceptance is still required. No actual child lifecycle receipt is supplied.
