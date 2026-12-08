# progress.md — add-notification-realtime

## Verified state
- Branch `feature/add-notification-realtime`; Issue #98 and draft PR #101 authorize bounded C01–C04 Apply. Approved DEV-READY `ba3a36e`, implementation ancestor `b058120`. F-READY remains unpublished.
- C01 acceptance verified on implementation commit `0377656047d87f59572fd69499873a6e8da7f95a` with Go 1.25.8 in an isolated Ubuntu WSL copy. C02–C06 remain pending.
- Focused `go test -count=1`, `go test -race -count=1` and `go vet` passed for the ticket use case, HTTP handler and Foundation Realtime probe. OpenSpec strict change/all (21/21), Notification contracts (75 Python tests, 206 event checks and archive probe), and `git diff --check` passed.

## Last session
- Implemented the Notification ticket use case and isolated REST r1 `POST /api/v1/notifications/events/ticket` adapter using shared Tickets, Actor, Clock, Revocations and ingress verification.
- `TestTicketIssuePreservesOriginalSessionAndExpiry`, `TestTicketIssueRejectsInvalidActor`, `TestTicketVerifyRejectsInvalidCredentials`, `TestTicketRevocationFailsClosedForIssueAndVerify` and `TestTicketTokenRoleAndOwnerRemainBound` cover UTC expiry, original session/role, wrong credentials and ownership, cutoff and dependency failure.
- `TestIssueTicketHTTPResponseMatchesRESTR1`, `TestIssueTicketHTTPRejectsCallerOverridesAndUnsafeSessions` and `TestIssueTicketHTTPSanitizesUnexpectedErrors` cover empty POST, owner overrides, trusted ingress, r1 envelopes, no-store and redacted errors. `TestFoundationRealtimeProbe` remains green.

## Broken or unverified
- Public gateway/listener/certificate wiring, owning SQL, real replicas, p95 and feature activation remain outside the C01 evidence. Full/quick repository checks invoke Docker Compose and were skipped. No resource fixture ran.
- The M0-14 shared-host hold and Foundation/external-owner, integration and lifecycle gates remain in force.

## Next action
- Stop after C01. C02 can begin only in a subsequent requested session within the recorded scope.

## Notes for reviewer
- Scoped implementation commit precedes the matching C01 checkbox and namespaced receipt. Shared contract/auth/schema pins and central lifecycle records are intact.
