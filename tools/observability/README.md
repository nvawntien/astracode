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
