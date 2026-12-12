## 1. Auth source report

- [x] 1.1 Add strict UTC month interval and explicit retained/unavailable report semantics. Verify domain tests for malformed/future/current/non-UTC boundaries and JSON unavailable values.
- [x] 1.2 Add bounded aggregate reader using only current Auth tables; first qualifying checkout before month filtering. Verify SQL-mock tests for query shape,parameters,error/cancellation and privacy; no shared Membership file edits.
- [x] 1.3 Add application usecase and runnable read-only JSON command using existing config/schema connector. Verify invalid input avoids connection,source errors produce no report,successful command renders aggregate-only output and closes resources.
- [x] 1.4 Document source lineage,coverage limitations and smoke command. Verify README command help and no new env/migration/route requirements.
- [ ] 1.5 Run focused tests/race/vet,existing quick/full and strict OpenSpec checks; publish small develop PR and request exact-head focused review with actual evidence. Record commands/results in progress.md.
