# progress.md — integrate-notifications-core

## Verified state
- Worktree /tmp/codex1-auth-email-native; branch codex1/auth-email-native; base c4173e9526c25917baed01435dcd5bebe3f7927a (PR112). Parent checkout untouched.
- Native F05 source-only continuation supporting I02; I01–I07 remain unchecked. Existing Inbox/Realtime and Foundation acceptance unchanged.
- Auth owner Codex9 acceptance: Issue107 comment7624503332, read through gh. No independent technical/Platform/cross-tool/operational PASS claimed.

## Last session
- Promoted exact candidate to proto/auth/v1/notification_recipient.proto; SHA256 c436abbb023f16b4ebeb3585c68fb4cb9dccf76766fc52a3980d0818741f2847; byte equality against base verified.
- Generated only pkg/pb/auth/v1/notification_recipient.pb.go and notification_recipient_grpc.pb.go with existing generate-contracts.py --set auth-email; unchanged UUID/oneof/privacy comments preserved.
- Existing contract-set and ledger metadata record actual Auth-owner source policy, source/output hashes and generation evidence. No generator changes.
- Verified official protoc36.1 archive SHA256 c4bc672d9d49214dc8cafdceadf4df92182d6ca8e3ec65a56b2d7de5602669b4; plugins protoc-gen-go v1.36.11 / protoc-gen-go-grpc1.6.2; GOTOOLCHAIN=go1.25.8 go version PASS.
- PASS: PATH=/tmp/astracode-notification-protoc36.1/bin:$PATH GOTOOLCHAIN=go1.25.8 python3 scripts/notification/generate-contracts.py --set auth-email --check (exact regenerated output).
- PASS from pkg/: GOTOOLCHAIN=go1.25.8 GOWORK=off go test ./pb/auth/v1 (compile; no test files); same environment go vet ./pb/auth/v1.
- Initial compile command ran from root with wrong ./pb path and failed setup; corrected module-scoped commands above passed.

## Broken or unverified
- Generated definitions/stubs only: no client adapter, Auth handler, private listener, runtime eligibility change or operational activation.
- Focused technical review of this generated-source delta remains pending; owner acceptance is not fabricated into technical/Platform PASS.
- Actual certificate identity, dedicated pool/role/isolation/quota and authorized external recipient smoke remain activation prerequisites. No resources/SQL/Azure/benchmarks used.

## Next action
- Parent arranges focused review and hands immutable source to Codex9 for allocated new client/handler files through Issue107.
- Codex1 retains shared TLS/listener/config registration. No Membership, Platform, CI, schema or public route changes.

## Notes for reviewer
- Scoped generation gate passed using actual Auth-owner acceptance; no gate bypass or generator modification. Generation subject SHA records base candidate ancestry; generated SHA256 values are in the existing ledger.
