## 1. Contract and reuse
- [x] 1.1 Record NON-BREAKING early API, pending owner decisions and doc impact; verify strict OpenSpec validation.
- [x] 1.2 Import exact reviewlifecycle and contenttrack bytes in separate reuse commit with provenance; verify blob equality and reused package tests.

## 2. Bounded application
- [ ] 2.1 Implement safe published read and trusted actor/current TrackAccess checks with DSA containment; verify read/access/secrecy tests.
- [ ] 2.2 Implement exact immutable revision evaluation and owning atomic attempt/result + existing event intent port; verify valid/stale/invalid input tests.
- [ ] 2.3 Implement same-attempt durable replay contract, binding conflicts and sanitized failure behavior; verify replay/revision/restart-double/rollback tests.

## 3. Evidence and handoff
- [ ] 3.1 Cover all delta scenarios including expiry, publication loss, malformed IDs/options, secrecy, changed revision, replay/conflict and missing runtime; run Problem module tests/race/vet and shared tests.
- [ ] 3.2 Run full make test and strict OpenSpec, record evidence/limitations in progress.md, commit authored work and leave clean tree; verify status and commit scopes.
