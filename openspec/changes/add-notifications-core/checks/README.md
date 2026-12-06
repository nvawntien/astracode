# Proposal-only verification tools

These checks validate planning artifacts, not a Notification runtime. Do not count them as task completion.
From the repository root, create an isolated validation-tool environment (no application dependencies):

```sh
python3 -m venv /tmp/m110-proposal-checks
/tmp/m110-proposal-checks/bin/pip install -r openspec/changes/add-notifications-core/checks/requirements.lock
/tmp/m110-proposal-checks/bin/python openspec/changes/add-notifications-core/checks/validate-proposal.py
protoc -I openspec/changes/add-notifications-core/contracts/proto --descriptor_set_out=/tmp/m110-private-contracts.pb --include_imports auth/v1/notification_recipient.proto problem/v1/review_digest.proto contest/v1/reminder_authorization.proto
openspec validate add-notifications-core --strict --no-interactive
openspec validate --all --strict --no-interactive
```

The script validates OpenAPI 3.1/examples and typed negative fixtures, task/card IDs and dependencies, matching
Mermaid edges, requirement/scenario accounting, Markdown local targets/anchors, and unchanged accepted sources.
The descriptor command validates private draft syntax only; do not add `--go_out` during Propose.

Run the existing permanent 206-test suite using its locked npm instructions and repository quick/full checks as
recorded in the [verification guide](../verification.md). No resource-sensitive integration fixture is authorized
by this README. Planned feature tests/commands in [task cards](../contributors.md) become usable only after
reviewed foundation Apply, which is not authorized in this phase.
