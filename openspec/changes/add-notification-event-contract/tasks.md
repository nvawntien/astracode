## 1. Reconcile the draft

- [ ] 1.1 Reconcile ADR-0005 and ADR-0007 with the draft. Verify Gate 1 records the byte limit, occurrence time, correlation, replay identity, producer scope and comment privacy boundary.
- [ ] 1.2 Review every event trigger, producer, consumer, subject and compatibility label against the design. Verify legacy judge command files are outside the diff.

## 2. Finalize and verify

- [ ] 2.1 Finalize the envelope and payload schemas. Use Draft 2020-12 with format assertions to check every type, numeric IDs, missing fields and wrong types.
- [ ] 2.2 Verify approval, changes requested, rejection with a category, failed pre-checks with author and content identity, and two distinct reminder recipients for the same contest. Check that producer fields exclude addresses, comments, source code and testcases.
- [ ] 2.3 Verify additive fields, unsupported versions that leave no marker, and version switching with stable identity, replay and backlog in the contract fixtures. Review migration evidence requirements and the handoff for runtime consumer-effect tests.
- [ ] 2.4 Verify producer source, topic, subject/key, optional correlation and the complete UTF-8 value cap outside the payload validator. Exercise invalid routing, extra producer fields and oversize values.

## 3. Complete documentation and evidence

- [ ] 3.1 Index the finalized files in the architecture contracts README, check the links and note the absent planned integration-events document and M1-10/M1-13 handoffs.
- [ ] 3.2 Run the reviewed contract checks, strict OpenSpec validation and the repo checks. Record verification and exclusions in `progress.md` during apply.

## 4. Review-remediation acceptance (future Apply; not planning completion)

- [ ] 4.1 Verify independent standings finalization and combined completion with immutable rating input and contest-level normal rating uniqueness.
- [ ] 4.2 Verify revision-aware projection/reconciliation, trusted admission and late/out-of-order/rejudge cases in the owning integrations.
- [ ] 4.3 Obtain Orchestrator review for reminder validity, late registration and reschedule policy; verify durable producer uniqueness and channel validity.
- [ ] 4.4 Review KPI source limitations, actual Pending timing and Auth publication owner assignment.
- [ ] 4.5 Verify raw UTF-8 boundary, consumer routing, exact int64 IDs, supported malformed events and no dedup marker for unsupported versions.
- [ ] 4.6 Review moderation owner-controlled details and pinned M1-13 handoffs; retain durable runtime evidence under the owning milestones.

The original 8 tasks remain unchecked; 6 review-derived acceptance tasks refine their accounting (0/14).
Synthetic planning fixtures do not establish runtime completion or Gate 1 approval.
