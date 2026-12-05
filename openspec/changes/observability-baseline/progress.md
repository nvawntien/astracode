# progress.md — observability-baseline

## Verified state
- Branch — feature/observability-baseline; PR #84 remains draft; reviewed start 385c0001a441912a66c9b7822bbc4506d494319a.
- Reviewed start hosted result — 19 success / 3 intentional skips; existing five task completions preserved.
- Tasks done — 1.1, 2.1, 2.2, 3.1, 4.1; overall 5/8; six work packages / 14 requirements / 43 scenarios unchanged.
- Session baseline `GOTOOLCHAIN=go1.25.8 make test-quick` and final `make test` PASS.
- Lifecycle 84 tests (six root-only skips separately passed in the pinned container); release 40 and main candidate 32 PASS.
- Startup/readiness 10, review-candidate 2 and reader filesystem 6 tests PASS; strict OpenSpec 12/12 and diff checks PASS.
- Strict S3/S2 schema checks — 175 objects / 17 pinned images each; component/plugin locks unchanged.
- Evidence — docs/evidence/m0-14-task-5-1-completion.md and folder; all prior native failures retained.

## Last session
- Implemented source/hash-bound App/Judge reader installation, interrupted resume/startup guards and full capability verification.
- Added host-locked telemetry retirement/normal unmount, quiescence/expiry gates, retained data and independent core evaluation.
- Verified compatible v1 rollback and prepared the exact minimal maintenance diff against current main b58ebf414dcf399957d6abd69062488ea418393b.
- Single authorized changed diagnostic attempt PASS: private delegation, both nodes Ready, initial 3.702s / update 3.898s, actual new config, clean deletion.
- Reused those same nodes; corrected unchanged old monitoring ReplicaSet retirement without admitting changed bytes or new stale Pods.
- Actual App/Judge log frames, timestamps/streams and sensitive-data/anonymous-query checks PASS; 32 native API/network checks PASS.
- Owner authorized a review-only operator compatibility correction after pinned Traefik dropped verified certificate evidence.
- Candidate browser PASS for both dashboards/Explore with non-admin Editor, Viewer denial and existing-cookie expiry/revocation denial.
- Candidate 16 native protocol/security checks PASS; fresh-grant revocation 1.912s, stale-release denial 1.144s, closure 1.471s.
- Owned nodes, networks, cgroup scopes, loops, private working images/keys/passwords cleaned; no global host setting changed.

## Broken or unverified
- Task 5.1 open: candidate in review-task5-operator-compatibility.md needs focused independent review; production setting unchanged.
- Dedicated host-firewall negatives, collector reconnect/rotation/backpressure, sample-limit/freshness and full native lifecycle/rollback remain open.
- Resource fixture NOT STARTED. Used nodes exposed 10Mi/5 rotation; future fixture command now sets 5Mi/2, without another attempt.
- Startup success does not establish the earlier cgroup/Alloy root cause; no capacity, canonical business flow or actual S2 claim.
- Task 6.1 has not begun; Task 6.2 remains open; the 7/8 pre-merge checkpoint has not been reached.

## Next action
- Independently review the exact operator candidate, then explicitly continue its integration and remaining Task 5.1 criteria.
- Rebuild the compatible reader package after any reviewed host-code change; complete resource acceptance last, then Task 6.1.
- Preserve normal independent Gate 2, separately reviewed main maintenance, publication/installation/deployment ordering and Task 6.2 authorizations.

## Notes for the reviewer
- No M0-13 failed/deferred obligation or owner-only review exception transfers; no Azure/startup/live ingress/flags/publication/merge/archive occurred.
