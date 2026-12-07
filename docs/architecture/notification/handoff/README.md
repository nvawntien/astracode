# Notification contributor handoff — all 19 tasks

Prepared under the Orchestrator's explicit four-member assignment instruction. This assigns work; it does
**not** approve a child Gate 1, authorize child Apply, reserve resources or publish F-READY. No GitHub handles
were supplied: Member 1–4 below are the actual assigned role labels, not invented account identities.

## Assignment and authority

| Accountable child owner | Contributor | Assigned tasks | Child / review packet | DEV-READY implementation eligible after own Gate 1 and explicit Apply |
|---|---|---|---|---|
| Member 1 | Member 1, strongest backend | C01–C06 (6) | `add-notification-realtime` / [Gate 1](gate1-realtime.md) | C01–C03; C04 fixture construction/deterministic cases only |
| Member 2 | Member 2, backend | A01–A03, A05–A06 (5) | `add-notification-inbox` / [Gate 1](gate1-inbox.md) | A01–A03 local code and deterministic tests |
| Member 2 | Member 4, dedicated UI | A04 (1) | Same Inbox child and PR; no second child owner | Isolated A04 module/mocks, no route/shell activation |
| Member 3 | Member 3, backend | B01–B07 (7) | `add-moderation-notifications` / [Gate 1](gate1-moderation.md) | B01/B02; B03/B05 logic against internal ports/doubles only |

Total **19 unique tasks**, all currently unchecked. These are the permanent A/B/C IDs; the member numbering
is different from the workstream letters. Member 2 alone owns Inbox task accounting, including A04 evidence.
The four paste-ready prompts are [Member 1](member-1-realtime.md), [Member 2](member-2-inbox.md),
[Member 3](member-3-moderation.md), [Member 4](member-4-ui.md).

No feature implementation is authorized immediately by this handoff: three child Gate 1/Apply approvals are
still outstanding. Once that one-time approval is recorded, members proceed through the explicitly permitted
sequence without per-task permission. A05/A06, B04/B06/B07 and C05/C06 remain assigned now; their full execution
or completion needs the dependencies below. Preparing test plans, blocker records and draft evidence is allowed;
it does not complete those tasks or broaden the approved DEV-READY scope.

## Immutable implementation baseline and documentation delivery

Branch base: **`ba3a36e152b8cfcfe0026142f94ea280f544c0fb`**. It contains the approved policy/validator and
implementation ancestor `b058120a8845833122b91b5f9778e4873cd7ba8a`. Record that ancestor as `implementation_base`;
record ba3a36e as the branch base. Do not merge/cherry-pick the later R10 runtime changes from PR95 into member
branches. The handoff documentation is delivered separately at the exact documentation checkpoint reported in
PR95; it is not a replacement implementation baseline.

Self-owned REST: `notification-rest-r1`, SHA256
`84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`, sole authority
`openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml`.
Schema2: Goose00001 `e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a`;
Goose00002 `c724c3e7ef0a3df34e23d6f3a5c6ce37cc4b23ba3c7dbf8f062eedbac49d534e`.
Other frozen interfaces/Actor/ticket hashes are in [DEV-READY manifest](../dev-ready.json).
Actual baseline CI:21 successes/three intentional skips. Actual owning SQL is pinned at df327d2,14.813992s
with measured caps/cleanup. Actual A/B/C probes passed. These are Foundation proofs, not completed feature tests.

Use a separate documentation-reading path: fetch the exact handoff checkpoint given by the Orchestrator/PR95,
then `git show <handoff-sha>:docs/architecture/notification/handoff/member-2-inbox.md` (substitute your file).
Do not guess a moving branch as the reviewed handoff revision. Import the complete read-only handoff directory
so its relative links resolve, plus only your own child planning files and baseline binding. Never import
R10 runtime files or the current central ledger wholesale. The exact procedure follows.

## One-time child start, then unattended progress

1. Read root AGENTS, your child proposal/design/tasks/progress, your prompt and its Gate 1 packet. Inspect
   `git worktree list`, branches and remote develop. Never replace an existing branch/worktree.
2. Create your assigned branch from ba3a36e using your prompt. Make a **proposal-only binding commit** containing
   your child owner/baseline/contract scope and its reviewed handoff reference. Open one draft child PR to develop.
   This first PR must contain planning/contracts only beyond the approved baseline; clearly disclose that the
   unmerged DEV-READY Foundation ancestry appears in the develop diff. Request scoped child review, not approval
   of inherited Foundation/R10 changes. No feature Apply before approval.
3. Reviewer and Orchestrator review the exact child proposal head and record independent Gate 1 plus explicit
   bounded Apply. The central ledger owner records legitimate `Proposed → Gate1Approved → Implementing`,
   `gate1_sha`, both receipts/history, and reviewed REST contract refs for Inbox/Realtime. Child owner records
   `implementation_base` in their exclusive `children/<change-id>.json`. Never fabricate these records yourself.
4. Central owner supplies a documentation-only binding/ledger commit based on ba3a36e for each approved child
   (or an exact equivalent reviewed patch); each child incorporates that commit before ticking tasks. Do not
   cherry-pick the whole current central ledger, which may reference unavailable R10 evidence. Inspect the diff:
   only the required existing lifecycle/contract records and referenced receipt documents, no runtime or foreign
   child task completion. Reviewer/Orchestrator acceptance and commit IDs must be real. If this setup is missing,
   record a gate blocker; review/docs may continue, feature implementation may not.
5. After approval and host release, follow your sequence. No approval is needed after each successful permitted
   task. Commit coherent slices, push normally, update your own progress. Stop only a blocked operation and take
   the next independent permitted task. A changed shared contract/new scope needs review; a passed test does not.

Foundation remains7/9, F-READY unpublished. Child PRs are independent develop-targeting PRs; no long-lived
multi-contributor integration branch. Before eventual feature merge, central owner must reconcile Foundation
ancestry/F-READY into each child and verify its resulting diff; do not prematurely rebase away required evidence.
No force-push. This handoff authorizes no merge at all.

## Materialize a child review packet without importing R10

The accountable owner runs this **once in their newly created clean ba3a36e child worktree**, before Apply.
Member4 does not create another child PR or edit child accounting. Obtain the immutable handoff SHA from the
final PR95 handoff comment/report; use the full SHA, not a moving ref. These are documentation-only Git actions,
not a test/build/resource run. Stop on existing local edits instead of overwriting them.

```sh
# Set these two values to your actual reviewed documentation source and assigned child.
TASK_NOTIFICATION_HANDOFF_SHA=<full-handoff-commit-from-PR95>
TASK_NOTIFICATION_CHILD=add-notification-inbox
# Member1: add-notification-realtime; Member3: add-moderation-notifications.
git status --short
# Proceed only in the fresh clean child worktree created from ba3a36e.
git cat-file -e "$TASK_NOTIFICATION_HANDOFF_SHA^{commit}"
git restore --source="$TASK_NOTIFICATION_HANDOFF_SHA" -- docs/architecture/notification/handoff \
  "openspec/changes/$TASK_NOTIFICATION_CHILD/proposal.md" \
  "openspec/changes/$TASK_NOTIFICATION_CHILD/design.md" \
  "openspec/changes/$TASK_NOTIFICATION_CHILD/progress.md"
python3 - "$TASK_NOTIFICATION_CHILD" <<'BIND'
import json,sys
from pathlib import Path
p=Path('docs/architecture/notification/children')/(sys.argv[1]+'.json')
r=json.loads(p.read_text())
r['implementation_base']='b058120a8845833122b91b5f9778e4873cd7ba8a'
p.write_text(json.dumps(r,indent=2)+'\n')
BIND
git add docs/architecture/notification/handoff "openspec/changes/$TASK_NOTIFICATION_CHILD" \
  "docs/architecture/notification/children/$TASK_NOTIFICATION_CHILD.json"
git commit -m "docs($TASK_NOTIFICATION_CHILD): bind assigned DEV-READY review packet"
git push -u origin "feature/$TASK_NOTIFICATION_CHILD"
case "$TASK_NOTIFICATION_CHILD" in
  add-notification-inbox) TASK_NOTIFICATION_PACKET=gate1-inbox.md ;;
  add-moderation-notifications) TASK_NOTIFICATION_PACKET=gate1-moderation.md ;;
  add-notification-realtime) TASK_NOTIFICATION_PACKET=gate1-realtime.md ;;
  *) echo 'Unknown assigned child; stop' >&2; exit 1 ;;
esac
gh pr create --draft --base develop --head "feature/$TASK_NOTIFICATION_CHILD" \
  --title "$TASK_NOTIFICATION_CHILD: contributor Gate 1" \
  --body-file "docs/architecture/notification/handoff/$TASK_NOTIFICATION_PACKET"
git rev-parse HEAD
```

Record the actual resulting child SHA/PR URL and handoff SHA in the review request. Review all19 designs as
three separate scoped child decisions; request the bounded Apply stated in each packet. No approval exists
merely because the PR was created. Central owner then provides the minimal genuine ledger/contract-receipt
binding on that child ancestry. The shared imported handoff is read-only documentation; each member edits only
their own proposal/progress/task receipt and implementation files. Central controls later shared revisions.

## Dependency waves and safe stopping points

```mermaid
flowchart LR
 G[Three independent child Gate 1 + bounded Apply] --> A1[A01 + A02]
 A1 --> A3[A03]
 G --> U[A04 UI mocks, Member 4]
 A3 --> UJ[Inbox backend/UI conformance]
 U --> UJ
 G --> B1[B01 mapping]
 B1 --> B2[B02 atomic effects]
 G --> B3[B03 clock/lock policy doubles]
 B3 --> B5[B05 snapshot/fanout logic doubles]
 G --> C1[C01 tickets]
 G --> C2[C02 versions/snapshots]
 C1 --> C3[C03 stream lifecycle]
 C2 --> C3
 C3 --> C4[C04 deterministic reconnect/fixture code]
 FR[F-READY + separately approved resource runs] --> FA[A05/A06, B06/B07, C05/C06 acceptance]
 OG[ADR0015 + Auth/Problem reviewed native contracts] --> B4[B04 approved generation/adapters]
 B4 --> DA[Real digest integration]
 B5 --> DA
```

The M0-14 exclusive window blocks **all new local build/test/fixture/benchmark execution**, including ordinary
member probes and UI typecheck/test runs, until Orchestrator release. Source reading/editing and ordinary Git
are allowed. Release of that hold alone does not authorize containers, SQL/Kafka/two-replica/resource runs.
No member inherits any of Foundation's consumed SQL windows. No measurement-lock reservation during the hold.

| Gate | Blocks | Does not block after child Apply |
|---|---|---|
| F-READY / normal Foundation lifecycle | Full remaining assigned task execution/completion outside approved DEV subset; any feature merge | Permitted isolated A/B/C local slices |
| Explicit resource authorization + host coordination | SQL/Kafka/replica/performance fixtures and their acceptance claims | Fixture source/test design and deterministic code after host release |
| ADR0015 + Auth directory and Problem count review | B04 wire generation/adapters; real digest population/queue acceptance | B01/B02 and B03/B05 pure logic/doubles |
| Problem historical detail contract | Real detail fetch/navigation acceptance | Safe unavailable UI; controlled notice metadata |
| Shared frontend credential-generation integration | Live same-user credential-change guarantees; Header/AppShell/provider wiring | A04 injected opaque-scope tests, no invented AuthProvider field |
| Central harness registration | Feature SQL acceptance: baseline SLICE command does not select new feature suites automatically | Author focused test source in your own files |
| Real producer/server/platform acceptance | Live integration and managed readiness | Contract-based consumer/testkit work |

Known contracts to resolve selectively: baseline digest tables do not expose all run-generation/request/expiry
fields described conceptually in persistence.md. B03/B05 must not invent columns/migrations or claim durable
fencing/immutable snapshot recovery from in-memory state. Central owner must review a complete mapping or an
additive migration before those persistent portions. Likewise, `ErrConflict` has no dedicated transport
`conflict` category in schema2; do not invent one or acknowledge a conflicting fact as successfully applied.
Hold that observed record unresolved and ask the owning contract reviewer for a reviewed disposition mapping.
Other partitions/local tasks can progress. These concrete gaps do not reopen accepted M1-06/ADR decisions.

## Task evidence and final gates

Only the accountable child owner updates its `tasks.md`, `progress.md` and exclusive
`docs/architecture/notification/children/<change-id>.json`. Member 4 submits A04 evidence to Member 2 and records its own blocker/progress in the disjoint subtask file
`docs/architecture/notification/evidence/add-notification-inbox/a04/progress.md`; it is not a second child
lifecycle/task authority. Member 2 summarizes it in the child progress.md.
For each task: commit covered implementation, execute required authorized tests, then record actual source SHA,
commands/results/test names/limits and exclusions in a committed child evidence file. Use the existing
`checks/record-task.py --change <child> --task <ID> --receipt <actual-json>` helper only when **all** task criteria
pass; commit checkbox and namespaced task record together. Partial success keeps the box unchecked. Receipts
use UTC `Z`, real verifier/time/reference, `kind:task_acceptance`, task/change IDs,40-character subject SHA,
`verification_method:owner_verified_artifact`, `result:passed`, commands and honest scope. No synthetic or
copy-pasted passing result. A later receipt commit cites its tested ancestor, never its own unknowable SHA.

Child progress remains under40lines: done/next/blocked, exact source/tests and resource/owner gates. Leave a
blocked task unchecked, record reason/required owner/proof, continue another permitted task. No per-task
Orchestrator approval is required for ordinary in-scope continuation. No uncontrolled autonomous loop over
security/auth/outbox logic; obtain independent review at child gates and any concrete contract change.

Definition of Done for every task includes its prompt's behavior/tests, no unrelated file edits, no privacy
leak, real evidence and normal commit/PR. Task acceptance is not whole-child lifecycle completion. Gate2 needs
all child criteria, independent cross-tool and human review, actual exact-head CI and explicit further authority.
No feature merge, staging, archive, deployment, activation, Azure, registry publication or protection bypass is
authorized. GOV-01 preserves staging/archive and external gates; DEV-READY is not F-READY.
