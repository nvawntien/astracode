## 1. Requested bounded early Apply

- [ ] 1.1 Implement the transport-independent Contest foundation and recoverable reservation-confirmation seam. Verify stable identity, registration uniqueness, stale/pending reservation evidence and immutable revision transitions with deterministic tests.
- [ ] 1.2 Implement ADR0014 Authorize and Resolve over the owning transaction. Verify competing attempts, authorization versus reschedule or seal in both orders, terminal immutability, lost responses, exact deadline and deferred same-attempt reevaluation.
- [ ] 1.3 Implement outcome reporting and predecessor validation. Verify legal outcomes per channel, independence, unknown and stale predecessors, lost report recovery, duplicate evidence and sanitized conflicts.
- [ ] 1.4 Prepare additive candidate SQL, owning PostgreSQL repositories and executable SQL tests for the above invariants. Verify both race orders, lock waits crossing start and repeated transaction rollback/recovery using the approved disposable SQL fixture when authorized.
- [ ] 1.5 Submit the exact bounded source for focused independent review and hosted verification. Record actual test names, commit and check results, and send the immutable dependency handoff to PR110 and Issue94.

## 2. Follow-on authority required

- [ ] 2.1 Implement normal and catch-up reminder scheduling and atomic registration/reminder publications through the approved shared outbox pin. Verify real SQL rollback on publication failure, concurrent deduplication and replay, exclusive start, obsolete revision and permanent event validation.
- [ ] 2.2 Resolve E01 and other native mapping questions with the PR110 owners and record the decision against an exact contract hash. Verify the accepted client/server binding, privacy and conformance vectors. Obtain separate authorization before generation or adapter work.
- [ ] 2.3 Update directly affected service architecture, flows and data documentation after corresponding approved source and runtime changes. Verify links and strict OpenSpec validation. Record hosted source, real integration and lifecycle evidence separately.
