# Locked proposal verification

These are planning/contract checks, not Notification runtime acceptance. From repository root:

```sh
python3 -m venv /tmp/m110-proposal-checks
/tmp/m110-proposal-checks/bin/pip install -r docs/architecture/contracts/notification/checks/requirements.lock
/tmp/m110-proposal-checks/bin/python docs/architecture/contracts/notification/checks/validate-proposal.py
protoc -I docs/architecture/contracts/notification/proto --descriptor_set_out=/tmp/m110-private-contracts.pb --include_imports auth/v1/notification_recipient.proto auth/v1/moderator_directory.proto problem/v1/review_digest.proto contest/v1/reminder_authorization.proto
openspec validate --all --strict --no-interactive
```

The four-file descriptor check emits no generated Go. The Foundation's future pinned runtime-client generator
accepts only owner-reviewed manifest sets; syntax checking these drafts does not approve or implement them.
The audit resolves child artifacts by change ID in active or archived locations, so it does not depend on one
active parent folder. It verifies the eight-child DAG/tasks/exclusive deltas, API examples, shared claims and
illustrative concurrency/recovery fixture consistency, Markdown targets/anchors and immutable accepted sources.
Models/fixtures are not implementation proof. Future actor/frontier/native recovery tests are explicit child tasks.

See the permanent [program](../../../notification/program.md), [verification guide](../../../notification/verification.md)
and [onboarding](../../../notification/onboarding.md). Heavy fixtures, real generated code, Apply, staging and
managed environments remain separately gated. Do not execute future member commands before F-READY publishes.
