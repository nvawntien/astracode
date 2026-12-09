# P0-COUNTS-01 source verification

P0-S01/S02 correction verification is pending on the corrected source manifest. The results below are retained historical evidence for the pre-correction source and are not substituted for correction verification.

Actual source tested: **fc487c0514f64347fb98955e0e586d3505df475f**. Base: **93dd209ebc9eef85680711887c3d43d8b678e8b8**. Actual hosted merge: **c4850c5f4d0802e533dc59d6e4589787a40de6ff**. The Problem checkout log explicitly confirms this merge of that head into that base; selected sanitized lines are retained in [hosted-problem-source.txt](evidence/hosted-problem-source.txt).

Authority is the actual Orchestrator's P0-COUNTS-01 bounded Apply decision for planning head c9768061, independent ChatGPT coordinator Gate1 PASS, with R01/R02. This report is author verification, not independent source acceptance or a formal GitHub review. At the historical evidence checkpoint d8e302fa, evidence/task/progress changes did not change the tested implementation artifacts. The later S01/S02 addendum intentionally supersedes affected source/candidate hashes and requires new verification.

## Executed checks

| Check | Actual result / source |
| --- | --- |
| Hosted Go1.25.8 Problem `go test ./...` | PASS; [job148231617625](https://github.com/nvawntien/astracode/actions/runs/48283340825/job/148231617625) |
| Hosted Problem `go vet ./...` | PASS; same job |
| Hosted Problem `go test -race ./...` | PASS; same job |
| Hosted pkg/generated-interface compilation, tests/vet/race | PASS; [job148231617705](https://github.com/nvawntien/astracode/actions/runs/48283340825/job/148231617705) |
| Complete source-head CI | SUCCESS; [CI48283340825](https://github.com/nvawntien/astracode/actions/runs/48283340825); 19 successful checks including OpenSpec, 3 intentional conditional skips, 0 failures/pending |
| Hosted strict OpenSpec | PASS; [OpenSpec48283340772](https://github.com/nvawntien/astracode/actions/runs/48283340772) |
| Local permanent M1-06 event contracts | `npm ci --ignore-scripts` then `npm test` in events/checks: 206/206 PASS, 0 skips/failures, 1027.723ms; contract/test inputs unchanged from base |
| Local strict OpenSpec | `openspec validate --all --strict --no-interactive`: 16 passed/0 failed |
| Source/native/candidate integrity | `sha256sum -c .../source-sha256.txt`: all 19 entries PASS |
| Whitespace/scope | Staged and base-to-source `git diff --check` PASS; only approved namespaced source/native/module-test-dependency/change-folder paths changed |
| Released migrations | 00001 `af5a27fa4937f70bfe3e991f3ede5146211575e4a19f2fa494d130c6e32e9edf`; 00002 `bd85a98f68abbf40dd8c5dfe52c18d155b803ba591ff7c66dc89e1241aef5ae2`; unchanged, no active schema version changes |

The 43 new ordinary unit functions are enumerated in [test-inventory.md](test-inventory.md). Hosted package results include adapter 2.031s/race3.048s, persistence 0.028s/race1.116s, use case0.006s/race1.016s and domain0.004s/race1.016s. These are whole-package times, not isolated-test benchmark or runtime capacity evidence. No source-head test failures required a check waiver. Earlier source-check runs superseded by normal pushes are not substituted for the final source head.

## Explicitly not executed or accepted

- Fifteen actual PostgreSQL groups compile in the ordinary suite but skip unless `ASTRACODE_REVIEW_DIGEST_SQL=1` plus the exact isolated loopback fixture is supplied. No such fixture was executed. Existing generic PostgreSQL CI success is not acceptance of these new groups.
- `TestReviewDigestPrivateServerConformance` compiles but skips unless its separate explicit opt-in is set. Its real TLS-over-bufconn fixture is prepared, not executed or accepted as remote security evidence.
- Controlled fixture queue/clock tables demonstrate how the real SQL persistence, MVCC barriers, timestamp boundaries and commit-then-error proxy will be tested. They do not represent authoritative Problem/Quiz lifecycle coverage or production clock conformance.
- Local `make test-quick`/`make test`, Go builds/tests and all resource fixtures were intentionally not run under Codex1's shared-host priority. No Docker/PostgreSQL/Kafka/SMTP/browser/benchmark/cloud resource, runner change, migration execution/promotion, listener/network activation, managed operation, merge or deployment occurred.
- Complete authoritative lifecycle/Quiz persistence is absent. The production constructor still refuses coverage. Real counts availability, reserved capacity, SQL/transport integration, independent source acceptance and lifecycle completion remain NO.

## Handoff and review

[handoff.md](handoff.md) provides concrete consumer instructions and gates; [lifecycle-quiz-scope.md](lifecycle-quiz-scope.md) is the proposed minimum business follow-up, not authorized implementation. Immutable source fc487c05 is sent through existing Issue94/PR100 coordination with a request for focused independent coordinator source review. Member3 retains B04/B05 and no checkbox/evidence was changed on their behalf. The subsequent evidence checkpoint records those exact coordination URLs in progress.md.
