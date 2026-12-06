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

## 4. Review-remediation acceptance (M1-06 contracts and owner handoffs)

- [ ] 4.1 Verify independent standings/combined completion contract fixtures and review the handoff of immutable input and contest-level rating uniqueness to M2-01/M2-03.
- [ ] 4.2 Verify synthetic revision/reconciliation cases, including equal AttemptID with conflicting verdict, and assign durable admission/projection/recovery acceptance to M2-01.
- [ ] 4.3 Record approved D01/D02 policies, new protocol independent-review status and execution bounds; assign durable uniqueness, race-safe authorization and channel validity to M2-01/M1-10.
- [ ] 4.4 Review KPI/Pending/track contracts and source limitations; retain Auth publication follow-up and M3-04 source/cohort handoffs without implementing them.
- [ ] 4.5 Verify raw byte limits, selected-schema revision/int64 lexical checks, consumer routing, unsupported-version skipping and optional-field compatibility in isolated fixtures.
- [ ] 4.6 Verify all 14 event aggregate/cohort mappings against committed M1-13 artifacts, inventory consistency and moderation detail handoffs to M1-07/M1-10.

The 8 original tasks remain unchecked pending finalized-checkpoint Gate 1; 6 review-derived acceptance tasks refine their accounting (0/14).
These are M1-06 contract-review/checking tasks only. Durable runtime acceptance belongs to the named owning
milestones and is not an unrelated implementation requirement inside M1-06. D01–D06 approvals are already recorded. Formal review of the new finalized artifacts/protocol is still required before contract-only Apply; neither stage authorizes production runtime Apply. Synthetic fixtures are not durable runtime evidence.


Prepared evidence for every task is mapped in [review-finalization.md](review-finalization.md). This session
performs approved finalization/preparation, including permanent index and isolated checks, without claiming
that the agent has independently approved the new checkpoint or crossed its Gate 1. After formal Gate 1,
execute/reverify these 14 contract-level tasks under Apply and tick only their actual evidence; no other
milestone's runtime completion is required.
