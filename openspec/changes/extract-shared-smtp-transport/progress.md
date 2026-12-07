# progress.md — extract-shared-smtp-transport

## Verified state
- Technical Gate1 PASS and Auth-owner approval recorded at f69ffeadf02363830749ea4c82b7e50f00ae4fd4; bounded S01–S04 Apply authorized, 0/5 complete.
- Branch base ba3a36e152b8cfcfe0026142f94ea280f544c0fb under the Orchestrator's proposal-only exception.
- Develop lacks Notification program/validator baseline; draft PR discloses inherited Foundation source.

## Last session
- Inspected Auth adapter/MailProvider, existing Auth usecases/admission and Accepted ADR0009.
- Refined existing proposal/design/tasks; no implementation, specs, runtime generation or resources.
- Shared transport source and synthetic transcript tests at ea97c84; Auth adapter returns QUIT errors after accepted DATA.
- Hosted ea97c84 pkg/Auth go test, vet and race passed; full hosted CI21 success/3 skips, OpenSpec passed.

## Broken or unverified
- Auth-owner approval supplied by Orchestrator acting as accountable Auth owner. Hosted synthetic transcript cases ran; complete protocol/Auth regression acceptance remains unproven.
- Focused independent review at 5c5e266 requested deadline, configuration and protocol-evidence corrections.
- Shared-host exclusive hold active until explicit release; no local test/build/fixture was run.
- Local Go1.25.8 quick/full and remaining protocol cases await host release; independent implementation review, controlled staging and archive remain future obligations.

## Next action
- Continue S01–S04 source/review; run tests only after shared-host release, never tick without evidence.
- Preserve own Gate2, controlled staging and official archive obligations. S05 remains uncompleted.

## Notes for reviewer
- S01–S05 remain unchecked; skip_specs true, no user behavior change or new wire contract.
- Hosted CI results are recorded in the draft PR, not inferred here.
