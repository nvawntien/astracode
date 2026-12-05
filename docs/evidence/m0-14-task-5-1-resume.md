# M0-14 Task 5.1 — bounded native fixture resume

Status: **incomplete, 5/8 tasks**. This record preserves the two authorized diagnostic attempts after `db9703626f5f8645adbfb7b624e0ea2fa61dc7cc`. It supplements, and does not replace, the [original failed checkpoint](m0-14-task-5-1-incomplete.md). No monitoring workload was started during this diagnostic session.

## Verified findings

The [host preflight](m0-14-task-5-1-resume/host-preflight.json) records kernel 7.2.3-arch1-3, Docker 29.7.2, cgroup v2/systemd, outer containerd v2.3.5 and runc 1.5.1. The exact retained local guest image is `sha256:176cdd7b0d7ca08f1787d75853b32540e3650802a0336e7c1274d5490962955c`, containing K3s v1.35.10+k3s1, containerd v2.2.10-k3s1 and runc 1.4.2. These are local fixture observations, not Azure platform observations. No owned fixture containers or networks existed at session start.

1. **Attempt 1:** API and both nodes reached readiness. The diagnostic then rejected valid `0::/init` PID-1 membership because its new assertion incorrectly required `0::/`. K3s had moved PID 1 into `/init` and delegated the node's root. Actual App/Judge namespace identities, root inodes and outer Docker scope paths were distinct. This was a diagnostic assertion defect, not evidence that private namespaces failed. The attempt was stopped and removed.
2. **Attempt 2:** the corrected assertion correlated each private cgroup filesystem root inode with its exact outer `docker-<id>.scope` inode, verified distinct cgroup/PID/mount/network/IPC/UTS namespaces and active CPU/memory/PID delegation. Both nodes and the API were Ready. Initial ordinary Deployment rollout passed in 9.095 seconds. A real template update advanced generation to 2, observedGeneration to 2, created the new ReplicaSet and replaced the old Pod. The updated Pod UID was different, and reading `/tmp/ready` through its real exec path returned `second`. The update took 33.943 seconds, including the old probe's default termination grace. [Actual updated Deployment](m0-14-task-5-1-resume/attempt-2/updated-deployment.json), [ReplicaSets](m0-14-task-5-1-resume/attempt-2/updated-replicasets.json), [Pod](m0-14-task-5-1-resume/attempt-2/updated-pods.json) and events/conditions are preserved.

The retained new node diagnostic tails contain no orphaned-cgroup cleanup error. This observation is bounded to the retained logs. It does not establish why the earlier host-cgroup Alloy rollout stalled. Private root isolation and ordinary controller/scheduler reconciliation have now been observed; full monitoring rollout and lifecycle acceptance have not.

## Remaining diagnostic failure and concrete correction

Attempt 2 did **not** pass the final clean-deletion assertion. The test's `exec sleep 3600` ran as container PID 1 and did not handle SIGTERM. It consumed the full default 30-second termination grace, while the test also allowed only 30 seconds to observe disappearance. The retained failure snapshot shows the probe terminated with exit 137 after that grace and its API object still present. Do not label this ordinary graceful deletion successful or infer an OOM from exit 137 alone.

The corrected test-only probe handles TERM/INT and explicitly has a five-second termination grace. In an actual standalone container using the same exact BusyBox image, it exited with code 0, no OOM, in 0.093 seconds. [Probe regression](m0-14-task-5-1-resume/probe-term-regression.json). This verifies the probe correction only; it does not replace Kubernetes deletion evidence. Production readiness, shutdown deadlines, permits and acceptance thresholds were not changed.

`native_readiness.rollout_ready` now reuses production `deployment_ready` and also requires the intended generation/template, one current owned ReplicaSet/Pod, exact selected container/volume/service-account identity and no old or terminating replica. The monitoring runner uses this stronger predicate. Four regressions cover the original generation 2/observedGeneration 1 false positive, wrong configuration, missing updated/available replicas, extra terminating Pods and unrelated ownership. Native attempt 2 exercised the predicate successfully with actual server-defaulted initial and updated resources.

## Authorization boundary and remaining work

The owner allowed one fresh private-cgroup fixture attempt and one additional attempt addressing a concrete finding. Both were used. One additional corrected native attempt was requested explicitly; no third Kubernetes attempt has been run. The diagnostic opt-in remains required. All owned nodes/networks and the standalone probe were removed. No global Docker/kernel/cgroup settings were changed and no unrelated process or resource was touched.

Task 5.1 remains unchecked pending native clean deletion and the rest of its approved rollout, logging, policy, operator-browser, lifecycle/installer/rollback, maintenance-package and 30-minute resource criteria. Task 6.1 and the exact Task 6.2 operational runbook have not started. No new resource acceptance table or capacity claim exists. No Azure action, live ingress, publication, pipeline flag change, protected-main maintenance PR/merge or Gate 2 approval occurred. All previous evidence and M0-13 obligations remain intact.

See [diagnostic summary](m0-14-task-5-1-resume/summary.json) for actual result classes. Readiness and standalone-probe checks are not native observability/security acceptance.
