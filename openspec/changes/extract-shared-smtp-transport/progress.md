# progress.md — extract-shared-smtp-transport

## Verified state
- Gate1 PASS and accountable Auth-owner approval at f69ffeadf02363830749ea4c82b7e50f00ae4fd4; bounded S01–S04 Apply authorized.
- Immutable base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; exception extends only to isolated SMTP implementation, no inherited Foundation merge or R10 import.
- S01–S04 source acceptance complete4/5, bound to9f7949bc8fd82912cf1c864f305d1cd5f8243f5d with exact-source CI21-success/3 intentional skips and OpenSpec PASS. S05 remains pending.

## Last session
- Existing correction supervises raw connection with the earliest deadline through TLS cleanup; cancellation watcher is joined before return.
- Unsafe credential pairs/authentication without TLS reject before dialing; unauthenticated local relay remains supported.
- Controlled verified TLS/STARTTLS, bad trust/hostname, DATA/QUIT cancellation, TLS cleanup bounds, no retry and accepted-DATA/QUIT distinction PASS.
- Added TestEarlierCallerOrConfiguredDeadline with real established connection/blocked greeting; both75ms-versus5s directions complete before1s and close the connection.
- Auth QUIT test requires accepted DATA and observed QUIT. Verification/reset rendered subjects/templates/fragment/query token links and existing config/admission suites PASS.
- Host owner released the exclusive hold. Actual Go1.25.8 pkg mailtransport race/vet and all Auth race/vet PASS locally; quick/full PASS, including permanent206 events,75 validators and strict OpenSpec21/21.
- Initial added-test command used the wrong relative working directory and made no edit; corrected it, then ran the actual new regression. No SQL/container/resource operation was retried.

## Broken or unverified
- Focused independent implementation re-review, formal Gate2, controlled staging/Auth regression and archive remain mandatory; no managed email or real mailbox evidence.
- SMTP loopback fixtures are local protocol evidence, not provider/managed acceptance. Existing external-owner/readiness requirements remain.
- Ordinary database fixture tests stay gated/skipped without enrollment; none ran under SMTP checks.

## Next action
- Four task checkboxes/namespaced receipts updated atomically using record-task.py; no other child record or central ledger imported. Validate receipt-only checkpoint and exact-head CI.
- Request focused independent implementation re-review and Auth implementation review; S05 retains own Gate2/controlled staging/archive obligations.
- No merge, staging, archive, deployment, publication or managed activation authorized.

## Notes for reviewer
- Auth MailProvider/templates/links/configuration/admission/observable QUIT behavior unchanged. No retries, Notification delivery policy or worker pool in shared transport.
- No formal GitHub review or undisclosed reviewer identity is asserted; historical approval records are preserved.
