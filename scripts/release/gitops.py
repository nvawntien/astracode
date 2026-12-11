"""Select published digests for native Kustomize; never deploy to a cluster."""

import argparse
import json
import os
from pathlib import Path
import subprocess

from policy import Refused, SHA, verify_record

VERSION_PATH = "infra/kubernetes/gitops/staging"
IMAGE_NAMES = {
    **{n: "offline.invalid/astracode/" + n for n in (
        "auth-service", "problem-service", "submission-service", "judge-worker", "website", "migrate"
    )},
    "go-judge": "offline.invalid/astracode/sandbox",
    "envoy": "envoyproxy/envoy",
    "postgres": "postgres",
    "redis": "redis",
    "kafka": "bitnamilegacy/kafka",
    "minio": "ghcr.io/nvawntien/astracode/dependencies/minio",
    "alloy": "grafana/alloy",
    "victorialogs": "victoriametrics/victoria-logs",
    "prometheus": "prom/prometheus",
    "grafana": "offline.invalid/astracode/grafana",
}


def latest_source(root):
    return subprocess.check_output([
        "git", "log", "--first-parent", "-1", "--format=%H", "HEAD", "--", ".",
        ":(exclude)infra/kubernetes/gitops/**",
    ], cwd=root, text=True).strip()


def manifests(record, source):
    payload = verify_record(record, source)
    if payload["kind"] != "canonical":
        raise Refused("only canonical publication may select staging images")
    images = []
    for name, image in sorted(payload["images"].items()):
        if name == "kafka-init":
            if image != payload["images"]["kafka"]:
                raise Refused("Kafka initialization and broker identities differ")
            continue
        if name not in IMAGE_NAMES:
            raise Refused("unmapped workload: " + name)
        repository, digest = image.rsplit("@", 1)
        images.append({"name": IMAGE_NAMES[name], "newName": repository, "digest": digest})
    return {
        "apiVersion": "kustomize.config.k8s.io/v1beta1", "kind": "Kustomization",
        "resources": ["../../overlays/staging"], "images": images,
    }


def select(root, record, source):
    if not SHA.fullmatch(source):
        raise Refused("exact source required")
    # A late successful build must not overwrite a newer source selection.
    # The workflow subsequently uses a normal fast-forward push, without retry
    # or force, so an intervening branch advance rejects this update atomically.
    if latest_source(root) != source:
        print("Skip stale publication; develop has advanced.")
        return False
    desired = manifests(record, source)
    directory = root / VERSION_PATH
    directory.mkdir(parents=True, exist_ok=True)
    for name, value in (("kustomization.yaml", desired), ("release.json", record)):
        (directory / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    selected = select(args.root, json.loads(args.receipt.read_text()), args.source)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            output.write("selected=" + str(selected).lower() + "\n")
