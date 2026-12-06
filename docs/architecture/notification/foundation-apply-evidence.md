# Foundation Apply authority and evidence

## Exact approval

The Orchestrator explicitly reports independent Foundation-only Gate 1 PASS at
`a354bac37ce7df7d97c6add5e12407d38d73b90a` and authorizes F01–F09 Apply on PR #95.
Reviewed develop: `0855e6bb8cf66af1484294952048c0170c427dc7`. This records the supplied human instruction,
not a fabricated GitHub review, external-owner approval, Gate 2 or lifecycle completion.
The same reviewed, unchanged self-owned Notification REST revision is frozen for Foundation use; the
cross-owner Problem candidate and all external wire sets remain unapproved. No canonical API publication.

## Resource authorization

The Orchestrator separately authorizes one local Notification-only PostgreSQL fixture window: one container,
1 CPU, 512 MiB, five minutes, isolated temporary database/roles, no host database volume, cleanup required.
No Azure, other fixture or deployment authorization. Execution/result evidence is recorded only after the run.

## Receipt convention

Every task result refers to a committed implementation ancestor and an executed command/result. A later
receipt-only commit may record its CI/review result; it need not know its own SHA. Review/CI receipts bind the
reviewed implementation source, not the commit that stores the receipt. Any runtime/contract edit after that
review invalidates the corresponding coverage and requires fresh review. Git ancestry and coverage checks
must distinguish receipt-only changes; a changed status string alone grants nothing.
