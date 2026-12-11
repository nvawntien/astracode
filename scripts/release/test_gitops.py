import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import gitops
from policy import Refused, envelope
from test_policy import fixture


class GitOps(unittest.TestCase):
    def record(self):
        payload = fixture()
        payload["images"]["kafka-init"] = payload["images"]["kafka"]
        return envelope(payload)

    def test_all_published_digests_and_receipt_are_preserved(self):
        record = self.record()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(gitops, "latest_source", return_value=record["source"]):
                self.assertTrue(gitops.select(root, record, record["source"]))
            selected = json.loads((root / gitops.VERSION_PATH / "release.json").read_text())
            self.assertEqual(selected, record)
            k = json.loads((root / gitops.VERSION_PATH / "kustomization.yaml").read_text())
            self.assertTrue(all(x["digest"].startswith("sha256:") for x in k["images"]))
            self.assertEqual(len(k["images"]), 12)

    def test_stale_build_cannot_write_desired_state(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(gitops, "latest_source", return_value="b" * 40):
                self.assertFalse(gitops.select(Path(directory), self.record(), "a" * 40))
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_manifest_only_commit_does_not_change_source_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, text=True).strip()
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "source.txt").write_text("code")
            git("add", "."); git("commit", "-qm", "source")
            source = git("rev-parse", "HEAD")
            version = root / gitops.VERSION_PATH
            version.mkdir(parents=True)
            (version / "release.json").write_text("{}")
            git("add", "."); git("commit", "-qm", "version")
            self.assertEqual(gitops.latest_source(root), source)

    def test_tampered_receipt_is_rejected_before_writing(self):
        record = copy.deepcopy(self.record())
        record["bundle"] = "sha256:" + "0" * 64
        with self.assertRaises(Refused):
            gitops.manifests(record, record["source"])


if __name__ == "__main__":
    unittest.main()
