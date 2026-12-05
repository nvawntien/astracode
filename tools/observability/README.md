# Task 1.1 compatibility fixtures

`contract.json` freezes the approved diagnostic schema, event boundaries, correlation/fallback convention, metric names/dimensions, provisional resource/storage constraints and release transition order. `components.lock.json` records exact Linux/amd64 images and the signed datasource archive checksum. The legacy Go fixtures preserve the baseline wire definitions with source hashes.

Run from the repository root.

```sh
python3 tools/observability/test-contracts.py
go test -v tools/observability/fixtures/*.go
```

The Python release tests exercise current strict v1 validation and a candidate v2 contract model, including canonical receipt/manifest binding and mutation refusal. The wire tests exercise old structs and candidate metadata interpretation. Production v2 readers belong to Task 5.1 and production correlation belongs to Task 3.1. These fixtures do not establish those later tasks' completion.

Download the plugin archive from the exact URL in the lock and verify its SHA-256. Provide its local path to the integration fixture. Optional browser verification requires an installed Playwright package and its Chromium browser. Keep these tooling dependencies outside the repository.

```sh
python3 tools/observability/check-stack.py \
  --plugin-archive /tmp/m014-task11-plugin/plugin.zip \
  --output /tmp/m014-stack-evidence \
  --browser-module /tmp/m014-browser/node_modules/playwright/index.mjs
```

The fixture builds a local Grafana image from the pinned base and archive, requires valid plugin signature verification, starts four resource-limited containers on an internal Docker network, and queries a synthetic structured record through Alloy, VictoriaLogs and the Grafana backend plugin. It requires an actual log frame/row with the expected displayed message and diagnostic fields, a normalized environment/service stream, anonymous POST query denial and authenticated Explore displaying that message when the browser module is supplied. Local Docker bridge addresses are reachable only from the development host/network. No host ports are published.

The log source is a temporary synthetic file. Kubernetes API discovery/RBAC, operator Traefik mTLS/session access, dashboards, workload instrumentation and retained filesystem setup remain later tasks. The fixture's temporary data directories provide measurements, with production storage containment reserved for the approved static-volume work. A brief local sample establishes candidate compatibility and startup behavior. Task 5.1 has the 30-minute workload/resource acceptance fixture and Task 6.2 has actual S2 evidence.

Output contains synthetic query results, browser screenshot, component logs and resource observations. A random local Grafana password exists only for the fixture. Containers, network and temporary data are cleaned up. Images downloaded into the local Docker cache remain available. The derived local image identity is a configuration digest, with canonical registry manifest identity assigned only by later protected publication.


## Partial Task 5.1 fixtures

The deployment/resource harness is **blocked, not an accepted runner**. Read
[`m0-14-task-5-1-incomplete.md`](../../docs/evidence/m0-14-task-5-1-incomplete.md)
before using it. It refuses execution without `M014_NATIVE_DIAGNOSTIC=1` and
requests private cgroups; that revised isolation has not been validated. The
previous host-cgroup run stalled during Alloy configuration rollout. Do not use
its initial Ready state as native security or 30-minute resource acceptance.

`native-node.Dockerfile` describes the temporary local K3s tooling guest. Supply
an explicitly verified local `TOOL_IMAGE`; the observed prior input was
`sha256:fa2dceb756a96256718666006951505aecde6f05610691619282aa79b9d2efc7`.
The separately preserved executed recipe and node image identity are evidence,
not published platform images. The synthetic load helper calls production
Zap/metrics helpers, but it does not perform real Submission transactions,
Kafka delivery or sandbox execution; owning integration evidence remains
separate. Build it with Go 1.25.8 from `pkg` using the Go source-file path.

The independent `run-native-storage.py` fixture passed real ext4/loop and ENOSPC
checks. It formats only its newly created disposable files inside a local
privileged container; never run its inner fixture on retained/live storage.
The production storage helper's first-time initialization still requires an
explicit capacity argument, exact parent identity and absence of retained
image/identity state. Successful storage tests do not establish Kubernetes or
application readiness.
