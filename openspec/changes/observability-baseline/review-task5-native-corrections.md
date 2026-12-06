# Task 5.1 independent corrections before native acceptance

Independent review of `8af49e2406530d5522af4c500427d20924126884`: **REQUEST CHANGES**. Retirement classification and authorization-first design were accepted only within their offline evidence scope. No new native fixture was authorized.

| Finding | Disposition prepared for review | Evidence |
| --- | --- | --- |
| M0-14-R01, P1, collector source health uses refused GET | Replaced with existing localhost management-exec health/metrics probe. Scrape refusal and recovery unchanged; source GET remains refused. Actual collector/Fixture/native_http regression reproduces the old failure and verifies corrected success and health/metrics failures. | `tools/observability/native-collector.py:50`, `test_native_collector.py` |
| M0-14-R02, P2, missing authoritative pre-grant | Require before.operator_present exactly true and after.operator_present exactly false. No production authorization change. Mutation regression confirms the old verifier incorrectly accepted a cached positive without an authoritative grant and the corrected verifier rejects it. | `tools/observability/native_retirement.py:47`, `test_native_retirement.py` |
| Bounded integration audit | Original source startup identity now binds post-retirement/pre-gate/every-sample checks; shared budgets and capture-aware scheduling preserve deadlines. Resource browser stops between views after end marker. Existing supervisor/prerequisites and retained restart remain enforced. | `docs/evidence/m0-14-native-review-corrections.md` |

64 offline observability tests pass, including the actual collector and actual browser resource function with boundary doubles; full repository, release/lifecycle, strict rendering/OpenSpec and diff checks pass. These results do not establish native timing or authorize execution. Exact pushed head/hosted CI are recorded in draft PR #84 and the consolidated handoff.

Progress **5/8**; accepted resource seconds **0**. Task 5.1 remains open, 6.1 pending and 6.2 separately gated. This disposition records implemented corrections, not independent acceptance of this new checkpoint. All previous review/failure/evidence and original reader/package provenance remain preserved.
