"""Finite Argo migration Job: native quiescence plus the existing fenced Goose runner."""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import signal
import ssl
import subprocess
import tempfile
import time
from urllib.parse import quote
from urllib.request import Request, urlopen
import uuid

from coordinator import GateError, reconcile
import release_profile as profiles

APPLICATIONS = {
    "astracode-app": ("auth-service", "problem-service", "submission-service", "website", "envoy"),
    "astracode-judge": ("judge-worker",),
}


def api(path, body=None):
    credentials = Path("/run/astra/api")
    request = Request(
        "https://kubernetes.default.svc" + path,
        data=json.dumps(body).encode() if body is not None else None,
        method="PATCH" if body is not None else "GET",
        headers={"Authorization": "Bearer " + (credentials / "token").read_text().strip(),
                 "Content-Type": "application/merge-patch+json"},
    )
    with urlopen(request, context=ssl.create_default_context(cafile=str(credentials / "ca.crt")), timeout=10) as response:
        return json.load(response)


def ready_nodes(request=api):
    nodes = request("/api/v1/nodes")["items"]
    selected = [n for n in nodes if n["metadata"].get("labels", {}).get("astracode.io/node-role") in {"app", "judge"}]
    if (sorted(n["metadata"]["labels"]["astracode.io/node-role"] for n in selected) != ["app", "judge"]
            or not all(any(c["type"] == "Ready" and c["status"] == "True" for c in n.get("status", {}).get("conditions", [])) for n in selected)):
        raise GateError("both retained application and judge nodes must be Ready")


def quiesce(request=api, *, timeout=120, pause=time.sleep, notification=False):
    ready_nodes(request)
    applications = dict(APPLICATIONS)
    if notification:
        applications["astracode-app"] += ("notification-service",)
    for namespace, names in applications.items():
        for name in names:
            request(f"/apis/apps/v1/namespaces/{namespace}/deployments/{name}/scale", {"spec": {"replicas": 0}})
    until = time.monotonic() + timeout
    while True:
        remaining = []
        for namespace, names in applications.items():
            selector = quote("app.kubernetes.io/name in (" + ",".join(names) + ")", safe="")
            remaining.extend(request(f"/api/v1/namespaces/{namespace}/pods?labelSelector={selector}")["items"])
        if not remaining:
            ready_nodes(request)
            return
        if time.monotonic() >= until:
            raise GateError("previous application Pods have not terminated; migration remains closed")
        pause(1)


def run_goose(attempt, passwords, renew):
    with tempfile.TemporaryDirectory(prefix="astra-migrate-") as directory:
        root = Path(directory)
        for name, value in dict(passwords, operation=attempt).items():
            path = root / name
            path.write_text(value)
            path.chmod(0o600)
        process = subprocess.Popen(["/usr/local/bin/astra-migrate"],
            env=dict(os.environ, ASTRA_MIGRATION_CREDENTIAL_DIR=directory), start_new_session=True)
        try:
            while True:
                renew()
                try:
                    code = process.wait(timeout=2)
                    break
                except subprocess.TimeoutExpired:
                    continue
            if code:
                raise GateError("Goose migration failed; durable fence retained")
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()


def main():
    deadline = datetime.now(timezone.utc) + timedelta(seconds=540)
    source = os.environ["ASTRA_RELEASE_SOURCE"]
    if not re.fullmatch("[0-9a-f]{40}", source):
        raise GateError("verified release source required")
    package = Path("/migrations")
    profile = profiles.version({"release_format": os.environ["ASTRA_RELEASE_FORMAT"]})
    if int((package / "release.version").read_text()) != profile:
        raise GateError("migration image and verified release formats differ")
    files = {}
    for line in (package / "sha256sums").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        files[name] = digest
    versions = {owner: int((package / (owner + ".version")).read_text()) for owner in profiles.owners(profile)}
    system_id = Path("/run/astra/control/system_id").read_text().strip()

    def lease():
        if datetime.now(timezone.utc) >= deadline:
            raise GateError("migration Job deadline reached")
        return deadline

    def terminated(*_):
        raise GateError("migration Job terminated; durable fence retained")

    signal.signal(signal.SIGTERM, terminated)
    print("Quiescing previous application Pods.", flush=True)
    quiesce(notification=profile == 3)
    operation = dict(id=str(uuid.UUID(os.environ["ASTRA_POD_UID"])), action="deploy",
        contract_version=profile,
        deadline=deadline.isoformat(), recovery_point=source, system_id=system_id,
        migration_files=files, target_versions=versions, rollback_versions=versions)
    print("Verifying and migrating owning schemas with fenced Goose.", flush=True)
    result = reconcile(operation, package, run_goose, lease)
    print("Owning schemas verified:", json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except GateError as error:
        raise SystemExit(str(error))
    except Exception:
        # Never print credentials, connection details, SQL or application data.
        raise SystemExit("Managed migration stopped; inspect Job status and retained database fence before retry.")
