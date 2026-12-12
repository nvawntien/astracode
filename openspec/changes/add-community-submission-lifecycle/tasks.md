## Community business implementation

- [x] 1.1 Reuse exact review values/ports from PR114 and TrackAccess from PR125 with provenance; verify byte equality and package tests.
- [x] 1.2 Implement bound Community submission eligibility policy using account/solve evidence, full TrackAccess and existing cross-kind reservation policy; verify account/threshold/binding/expiry/limit cases without fabricating authority.
- [x] 1.3 Implement authenticated staff claim and decision application operations through the existing review UoW and same-transaction moderation publications; verify private-text hashing, canonical binding, replay, rollback and commit-uncertainty propagation.
- [ ] 1.4 Complete coordinated admission creation, automatic precheck and approval/publication against actual owner adapters and storage; verify real prerequisite readiness and owning atomic transition/event behavior. Keep dependency-sensitive activation disabled until ready.
- [ ] 1.5 Complete review queue and Community user-facing flows against the stable application contract; verify current authorization and source privacy.
- [x] 1.6 Run relevant Go test/race/vet, repository quick/full and strict OpenSpec; publish small PR and exact issue handoff with remaining dependencies. Do not count doubles as actual SQL/runtime acceptance.
