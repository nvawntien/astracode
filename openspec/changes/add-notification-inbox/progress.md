# progress.md — add-notification-inbox

## Verified state
- Candidate branch/worktree: campaign/codex3-inbox / /tmp/codex3-inbox; parent PR99 remains 89d202af7b22473e2eb64875ffbf1c9a6b022939. Implementation source 660164c022963f414017217ae48a1628ee1288da; draft integration candidate PR119 targets PR99's feature branch.
- A01–A03 remain accepted/complete (3/6), independent backend PASS supplied by Orchestrator at b6aba930; actual tested SQL source d4c5c012e63f9db9aaed6d3b8885d6035270ba1c unchanged.
- TestInboxSnapshotConsistency and TestReadRetryAfterMutation: two actual owning PostgreSQL groups,16 subtests,PASS/no skips; supervisor11.798272s, preflight through independent cleanup69.863904s. Original pins/logs/cleanup preserved at evidence/postgres-d4c5c012/README.md; consumed shared-host exception remains closed.
- A05 accepted backend conformance TestInboxFrozenRESTConformance:41 registered examples/19 real HTTP paths, all6notice kinds/no-store. Backend source, migrations, SQL tests and accepted receipts unchanged; no accepted SQL replay.
- PR99 baseline own CI48105878369 and strict OpenSpec48105878383 PASS at89d202af; shared CI correction independently accepted. This is baseline evidence, not candidate-head acceptance.

## Last session
- Adopted exact accepted separate Core Auth source e080a0c69e14402a45cfd45b59c612f28de7173f via provenance-preserving46ecf40c; all three blobs equal accepted812d4b9d. Preserved typed credentialInvalidation versus hard lifetime cancellation.
- Adopted Member4 ten-file A04 commit928a23ffb270bca86054e0edc3f0fa51d8e69f16 via9a1c741c; only feature-local UI/API/state/types/templates/version and four tests. Original author/provenance retained; no whole dependency branch import.
- Source review found full-page equal-version count contradictions bypassed protection after read/SSE advanced watermark beyond the last page.879ab396 adds the missing watermark count guard;660164c0 also prevents overwriting a confirmed first read_at with a contradictory list result. Three regression cases preserve state and recover on coherent refetch.
- Added deterministic joint test in notifications-api.test.ts: actual Inbox/hook/scoped REST API through fetch doubles; SSE-shaped changed→refetch→mark-read→stale snapshot rejection, exact >2^53 versions/body/URL and subscription cleanup. It supplies client composition evidence only, not live SQL/SSE/browser/persistence acceptance.
- Actual local checks: strict child OpenSpec PASS; git diff --check PASS; pinned Prettier3.10.1 formatting of changed source/tests PASS. No local Go/build/SQL/container/resource execution.
- Member4 original handoff Issue96 comments7552305190/7552318723 reports51focused tests,41Core tests,typecheck/lint/format PASS; local production build blocked Google Fonts EACCES. Prior author results are preserved, not mislabeled as candidate verification.
- Candidate hosted CI requested through PR119. Intermediate879ab396 run48587586832 and source660164c0 run48587885448 were in progress/pending when this record was written; current evidence-head CI supersedes both. Final actual results/source/checkout will be recorded in PR119/PR99 comments without claiming pending checks PASS.

## Broken or unverified
- A04–A06 remain unchecked. Actual hosted candidate frontend typecheck/lint/full tests/Next production build, module/race/contracts and full repository verification are pending; strict local child validation alone does not replace them.
- Core shared correction independent PASS remains accepted; new feature corrections/client composition still require independent cross-tool/human review. Same-tool source inspection is not Gate2 approval.
- Codex2 owns Header/AppShell/routes, live credential composition and production REST/Realtime adapters. No shared shell/route/backend/runtime/registry/migration changed here; no live producer required for isolated development verification.
- Historical detail contract/route stays Codex8-owned and unavailable safely; live browser/scope/security/public integration and current Foundation lifecycle remain genuine separate criteria.

## Next action
- Inspect actual final-head hosted frontend build and full checks; correct substantive candidate failures, preserve accepted backend/SQL and Member4/Core provenance. Hand exact source/results to Codex2, Member2 and Member4 through PR99/PR119/Issue94.
- Codex2 integrates the combined tree after applicable reviews and shared-file coordination. No member branch overwritten, protected merge, staging, deployment, activation, archive, Azure or M1-03/PR92 action authorized/performed.

## Notes for reviewer
- Candidate commits:46ecf40c accepted Core adoption;9a1c741c exact Member4 adoption;879ab396 count guard;660164c0 first-read guard and deterministic joint flow. Only own progress additionally changes in this checkpoint; no task completion or native/resource authority inferred.
