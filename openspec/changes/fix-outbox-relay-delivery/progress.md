# fix-outbox-relay-delivery checkpoint

- User-authorized P3 fixture diagnosis, coordination Issue1297650543188 before correction.
- New branch codex8/outbox-marker-fix from PR89 f41a8aa3. Six Source Ready heads untouched.
- Original run48939039326/job150519283388 log retained under home task cache/outbox-parent-death/original-hosted.log.
- Integrated97efed7d unchanged targeted100 PASS; current develop544521e8 lacks pkg/outbox.
- Current-develop isolated accepted-core compatibility copy targeted100 FAILED with original exit2 symptom.
- Diagnostic-only overlay500 reproduced natural reaper strconv.Atoi empty-string failure. Controlled create-before-write handshake reproduces same cause and exit2 without added sleeps.
- Fixture now writes PID to0600 staging file and atomically renames it. waitMarker parsing, deadlines, kernel SIGKILL, subreaper and Wait4 assertions unchanged.
- PR #206 follow-up uses the real publishPIDMarker path with a synchronous rename callback. The regression checks the final path is absent and the actual staged file contains the full PID, has mode 0600 and is closed before the real rename. It reads the published PID through waitMarker.
- PR #206 follow-up verification with Go 1.25.8: focused outbox race checks passed 10 repetitions each for TestPIDMarkerPublishesOnlyCompleteIdentity, TestProcessParentDeathAndReaping and TestProcessCapacityCancellationAndShutdown. TestProcessParentDeathAndReaping passed 30 additional repetitions and go vet ./outbox passed.
- Corrected targeted500 PASS on parent core and current-develop compatibility copy.
- Integrated Outbox race/vet PASS. Parent-core race/vet verification recorded in private logs.
- No runtime implementation/adapter changes, schema, deployment, benchmark or S3 activity.
- Frozen manifests remain unchanged. Codex1 coordinates accepted delta adoption and manifest amendment after review.
- Focused new-source review and CI required. Hosted historical cause remains unobservable directly, but identical local natural and controlled failures prove the fixture bug.
