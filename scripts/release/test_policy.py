import base64
import copy
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatchcase
import json
from pathlib import Path
import re
import threading
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from policy import (
    APPLICATIONS,
    CHECKS,
    WORKLOADS,
    Refused,
    canonical,
    digest,
    eligible,
    envelope,
    evidence,
    provenance,
    publication_context,
    publish_once,
    verify_record,
    rehearsal_evidence,
    REQUIRED,
    mapped_release,
)
from transport import Blob
import catalog
import verify_receipts


def fixture():
    source = "a" * 40
    files = {
        o + "/00001_initial.sql": base64.b64encode(b"SELECT 1;").decode()
        for o in ("auth", "problem", "submission")
    }
    hashes = {n: digest(b"SELECT 1;")[7:] for n in files}
    for owner in ("auth", "problem", "submission"):
        files[owner + ".version"] = base64.b64encode(b"1\n").decode()
        for i in (0, 1):
            files[f"{owner}.{i}.catalog"] = base64.b64encode(
                ("a" * 64 + "\n").encode()
            ).decode()
    configured = {
        "auth-service",
        "problem-service",
        "submission-service",
        "judge-worker",
        "envoy",
    }
    config = {n: {"config.yaml": "fixture"} for n in configured}
    work = {
        n: digest(
            canonical({k: digest(v.encode())[7:] for k, v in config.get(n, {}).items()})
        )
        for n in APPLICATIONS | {"envoy", "migrate"}
    }
    env = dict(
        workloads=work,
        files=config,
        configmaps={n: n + "-config-1111111111" for n in configured},
        digest=digest(canonical(work)),
    )
    return dict(
        kind="canonical",
        source=source,
        ci=dict(
            source=source,
            run="42",
            attempt="1",
            checks=dict.fromkeys(CHECKS, "success"),
            repository="fixture/repo",
            run_url="https://github.com/fixture/repo/actions/runs/42/attempts/1",
        ),
        merge=dict(source=source, pull_request=12, base="develop"),
        configuration_revision=source,
        versions=dict(auth=1, problem=1, submission=1),
        migration_files=hashes,
        migration_package=files,
        environments=dict(s2=env, s3=env),
        images={
            n: "ghcr.io/fixture/" + n + "@" + digest(n.encode()) for n in WORKLOADS
        },
    )


class Store:
    def __init__(self):
        self.rows, self.lock = {}, threading.Lock()

    def create(self, key, value):
        with self.lock:
            if key in self.rows:
                return False
            self.rows[key] = value
            return True

    def read(self, key):
        return self.rows[key]


class Publication(unittest.TestCase):
    def test_premerge_rehearsal_requires_every_exact_head_check(self):
        run = dict(
            head_sha="a" * 40,
            event="pull_request",
            path=".github/workflows/rehearsal-checks.yml",
            conclusion="success",
            repository=dict(full_name="fixture/repo"),
            id=42,
            run_attempt=1,
            html_url="https://github.com/fixture/repo/actions/runs/42",
        )
        jobs = [
            dict(name="verify / " + name, conclusion="success") for name in REQUIRED
        ]
        ci = rehearsal_evidence(run, jobs, "a" * 40, "fixture/repo")
        evidence(ci, "a" * 40, "42", "1")
        for altered in (
            dict(run, head_sha="b" * 40),
            dict(run, conclusion="failure"),
            dict(run, path=".github/workflows/ci.yml"),
        ):
            with self.assertRaises(Refused):
                rehearsal_evidence(altered, jobs, "a" * 40, "fixture/repo")
        with self.assertRaises(Refused):
            rehearsal_evidence(run, jobs[:-1], "a" * 40, "fixture/repo")

    def test_distinct_passing_merges_and_same_revision_retry(self):
        store = Store()
        records = []
        for sha in ("a" * 40, "b" * 40):
            value = fixture()
            value["source"] = value["ci"]["source"] = value["merge"]["source"] = sha
            value["configuration_revision"] = sha
            records.append(envelope(value))
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda r: publish_once(store, r), records * 3))
        self.assertEqual(len(store.rows), 2)
        changed = fixture()
        changed["images"]["website"] = "ghcr.io/fixture/website@" + digest(b"different")
        with self.assertRaises(Refused):
            publish_once(store, envelope(changed))
        self.assertEqual(json.loads(store.read("a" * 40 + ".json")), records[0])

    def test_failed_checks_unapproved_revision_and_legacy_ref(self):
        f = fixture()
        for field, wrong in (("source", "b" * 40), ("run", "other"), ("attempt", "2")):
            bad = copy.deepcopy(f["ci"])
            bad[field] = wrong
            with self.assertRaises(Refused):
                evidence(bad, "a" * 40, "42", "1")
        for outcome in ("failure", "skipped", "cancelled"):
            bad = copy.deepcopy(f["ci"])
            bad["checks"]["images"] = outcome
            with self.assertRaises(Refused):
                evidence(bad, "a" * 40, "42", "1")
        for event, ref in (
            ("push", "refs/tags/v1.0.0"),
            ("pull_request", "refs/heads/develop"),
            ("workflow_dispatch", "refs/heads/feature"),
        ):
            with self.assertRaises(Refused):
                publication_context(event, ref, "canonical")
        prs = [
            dict(
                merged_at="date",
                merge_commit_sha="a" * 40,
                base=dict(ref="develop"),
                number=1,
            )
        ]
        self.assertEqual(provenance("a" * 40, prs, ["a" * 40])["pull_request"], 1)
        for sha, history in (("b" * 40, ["a" * 40]), ("a" * 40, [])):
            with self.assertRaises(Refused):
                provenance(sha, prs, history)

    def test_incomplete_or_mismatched_bundle_has_no_receipt(self):
        for target in (
            "images",
            "migration_package",
            "migration_files",
            "environments",
        ):
            value = fixture()
            value[target].pop(next(iter(value[target])))
            with self.assertRaises((Refused, KeyError)):
                envelope(value)
        record = envelope(fixture())
        record["bundle"] = digest(b"mismatch")
        with self.assertRaises(Refused):
            publish_once(Store(), record)
        value = fixture()
        value["environments"]["s2"]["files"]["auth-service"]["config.yaml"] = "changed"
        with self.assertRaises(Refused):
            envelope(value)

    def test_rehearsal_and_promotion(self):
        value = fixture()
        record = envelope(value)
        staged = dict(
            environment="s2",
            bundle=record["bundle"],
            images=value["images"],
            versions=value["versions"],
            configuration=value["environments"]["s2"]["digest"],
            smoke="passed",
            operation="deployment",
        )
        approval = dict(approved=True, reviewer="reviewer", bundle=record["bundle"])
        mapping = dict(schemaVersion=1, tags={"v1.0.0": record["bundle"]})
        self.assertEqual(mapped_release("v1.0.0", mapping, "a" * 40), record["bundle"])
        for tag in ("develop", "a" * 40, "v2.0.0"):
            with self.assertRaises(Refused):
                mapped_release(tag, mapping, "a" * 40)
        self.assertFalse(eligible(record, staged, approval, False)["deploy"])
        for bad, auth, freeze in (
            (dict(staged, environment="s3"), approval, False),
            (dict(staged, smoke="failed"), approval, False),
            (dict(staged, bundle=digest(b"other")), approval, False),
            (staged, {}, False),
            (staged, approval, True),
        ):
            with self.assertRaises(Refused):
                eligible(record, bad, auth, freeze)
        value["kind"] = "rehearsal"
        rehearsal = envelope(value)
        with self.assertRaises(Refused):
            publish_once(Store(), rehearsal)
        with self.assertRaises(Refused):
            eligible(rehearsal, staged, approval, False)

    def test_conditional_storage_adapter_and_interruption(self):
        blob = Blob("syntheticcatalog", "canonical-releases", lambda: "synthetic")
        with patch("transport.request", return_value=(412, {}, b"")) as http:
            self.assertFalse(blob.create("a" * 40 + ".json", b"{}"))
            self.assertEqual(http.call_args.args[3]["If-None-Match"], "*")
            self.assertEqual(http.call_args.args[3]["x-ms-blob-type"], "BlockBlob")
        store = Store()
        record = envelope(fixture())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            path.write_bytes(canonical(record))
            args = SimpleNamespace(
                command="publish",
                kind="canonical",
                sha="a" * 40,
                root=Path(tmp),
                file=path,
            )
            with patch.dict(
                "os.environ", GITHUB_EVENT_NAME="push", GITHUB_REF="refs/heads/develop"
            ), patch("catalog.merge", return_value=fixture()["merge"]), patch(
                "catalog.registry"
            ) as registry, patch(
                "catalog.store", return_value=store
            ):
                registry.return_value.publish.side_effect = OSError(
                    "interrupted OCI upload"
                )
                with self.assertRaises(OSError):
                    catalog.main(args)
                self.assertFalse(store.rows)
                registry.return_value.publish.side_effect = None
                catalog.main(args)
                catalog.main(args)
        self.assertEqual(
            verify_record(json.loads(store.read("a" * 40 + ".json")))["source"],
            "a" * 40,
        )

    def test_workflow_credentials_and_entry_points(self):
        root = Path(__file__).resolve().parents[2]
        workflow = (root / ".github/workflows/publish-canonical.yml").read_text()
        self.assertNotIn("workflow_dispatch", workflow)
        self.assertNotIn("tags:", workflow)
        self.assertIn("publish-canonical-${{ github.sha }}", workflow)
        legacy_publish = (root / ".github/workflows/release-images.yml").read_text()
        self.assertNotIn("workflow_dispatch:", legacy_publish)
        self.assertNotIn("push:", legacy_publish)
        self.assertNotIn("packages: write", legacy_publish)
        legacy = (root / ".github/workflows/deploy-production.yml").read_text()
        self.assertNotIn("workflow_dispatch", legacy)
        self.assertNotIn("secrets.", legacy)
        publish = (root / ".github/workflows/release-candidate.yml").read_text()
        self.assertIn("needs: [context, verify, strict]", publish)
        self.assertIn("if: inputs.kind == 'canonical'", publish)
        self.assertIn("vars.RECEIPT_PUBLISHER_CLIENT_ID", publish)
        self.assertNotIn("STAGING_CLIENT_ID", publish)
        discovery = (root / ".github/workflows/reconcile-releases.yml").read_text()
        normal, _, probe = discovery.partition("\n  probe-publisher:")
        self.assertIn("verify_receipts:", normal)
        self.assertNotIn("source:", normal.partition("\njobs:")[0])
        self.assertIn("vars.RECEIPT_READER_CLIENT_ID", normal)
        self.assertNotIn("RECEIPT_PUBLISHER", normal)
        self.assertIn("!inputs.verify_receipts", normal)
        self.assertIn("!inputs.verify_receipts && vars.M013_PUBLICATION_ENABLED", publish)
        self.assertIn("vars.M013_PUBLICATION_ENABLED != 'true'", probe)
        self.assertIn("vars.M013_DELIVERY_ENABLED != 'true'", probe)
        publisher_call, _, reader_job = probe.partition("\n  probe-reader:")
        for permission in ("actions: read", "packages: write"):
            self.assertIn(permission, publisher_call)
            self.assertNotIn(permission, reader_job)
            self.assertNotIn(permission, publish.partition("\n  probe-receipt:")[2])
        self.assertNotIn("steps:", publisher_call)
        promotion = (root / ".github/workflows/promotion-eligibility.yml").read_text()
        self.assertNotIn("packages: write", promotion)
        self.assertNotIn("docker", promotion)
        self.assertNotIn("RECEIPT_PUBLISHER", promotion)

    def test_receipt_probe_uses_one_non_release_blob_and_requires_real_denials(self):
        def response(status, error=None, body=b""):
            return status, {"x-ms-error-code": error}, body

        results = [
            response(201),
            response(412, "ConditionNotMet"),
            response(409, "BlobImmutableDueToPolicy"),
            response(403, "AuthorizationPermissionMismatch"),
            response(200, body=verify_receipts.PAYLOAD),
            response(200, body=verify_receipts.PAYLOAD),
            response(403, "AuthorizationPermissionMismatch"),
        ]
        with patch.object(verify_receipts, "request", side_effect=results) as http:
            verify_receipts.verify_publisher("publisher-fixture")
            verify_receipts.verify_reader("reader-fixture")
        for call in http.call_args_list:
            self.assertIsNone(re.fullmatch(r"[a-f0-9]{40}[.]json", call.args[0].rsplit("/", 1)[1]))
            self.assertEqual(call.args[0], verify_receipts.PROBE_URL)
        self.assertEqual(
            [call.args[1] for call in http.call_args_list],
            ["PUT", "PUT", "PUT", "DELETE", "GET", "GET", "PUT"],
        )
        self.assertEqual(
            [call.args[3].get("If-None-Match") for call in http.call_args_list],
            ["*", "*", None, None, None, None, "*"],
        )
        with patch.object(verify_receipts, "request", side_effect=[
            response(200, body=verify_receipts.PAYLOAD),
            response(403, "AuthorizationFailure"),
        ]), self.assertRaises(Refused):
            verify_receipts.verify_reader("reader-fixture")

    def test_receipt_probe_rejects_wrong_context_only_on_a_federation_denial(self):
        client = "00000000-0000-0000-0000-000000000001"
        tenant = "00000000-0000-0000-0000-000000000002"
        with patch.dict("os.environ", S4_TENANT_ID=tenant):
            for status, answer in (
                (200, b'{"access_token":"unexpected-fixture"}'),
                (400, b'{"error_codes":[70011]}'),
            ):
                with patch.object(verify_receipts, "request", return_value=(status, {}, answer)):
                    with self.assertRaises(Refused):
                        verify_receipts.exchange("fixture", client, reject_wrong_context=True)
            for status, code in ((400, 700213), (401, 7002131)):
                with self.subTest(status=status, code=code), patch.object(
                    verify_receipts, "request",
                    return_value=(status, {}, json.dumps({"error_codes": [code]}).encode()),
                ):
                    self.assertIsNone(
                        verify_receipts.exchange("fixture", client, reject_wrong_context=True)
                    )

    def test_publisher_federation_requires_the_reviewed_reusable_workflow(self):
        config = json.loads(Path(__file__).with_name("federation.json").read_text())
        self.assertEqual(
            config["subject_template"], ["repository_id", "context", "ref", "workflow_ref"]
        )
        workflow_path = "nvawntien/astracode/.github/workflows"
        callee = f"{workflow_path}/release-candidate.yml@refs/heads/main"
        callers = {
            "canonical-develop": ("develop", "publish-canonical"),
            "canonical-reconcile": ("main", "reconcile-releases"),
        }
        self.assertEqual(config["publisher"].keys(), callers.keys())
        for name, (branch, workflow) in callers.items():
            with self.subTest(credential=name):
                ref = f"refs/heads/{branch}"
                subject = (
                    f"repository_id:1157203560:environment:canonical-publication:"
                    f"ref:{ref}:workflow_ref:{workflow_path}/{workflow}.yml@{ref}"
                )
                pattern = (
                    f"repository_id:*:environment:canonical-publication:"
                    f"ref:{ref}:workflow_ref:*/{workflow}.yml@{ref}"
                )
                self.assertLessEqual(len(pattern), 128)
                self.assertEqual(config["publisher"][name]["properties"], {
                    "issuer": "https://token.actions.githubusercontent.com",
                    "audiences": ["api://AzureADTokenExchange"],
                    "claimsMatchingExpression": {
                        "value": (
                            f"claims['sub'] matches '{pattern}' and "
                            "claims['repository_id'] eq '1157203560' and "
                            f"claims['job_workflow_ref'] eq '{callee}'"
                        ),
                        "languageVersion": 1,
                    },
                })
                def accepts(sub, repository_id="1157203560", job_workflow_ref=callee):
                    return (
                        fnmatchcase(sub, pattern)
                        and repository_id == "1157203560"
                        and job_workflow_ref == callee
                    )

                self.assertTrue(accepts(subject))
                self.assertFalse(accepts(subject, job_workflow_ref=None))
                self.assertFalse(accepts(subject, job_workflow_ref=callee.replace("/main", "/feature")))
                self.assertFalse(accepts(subject, job_workflow_ref=callee.replace("release-candidate", "other")))
                other_repo = subject.replace("1157203560", "123456", 1).replace(
                    "nvawntien/astracode", "another/repo"
                )
                self.assertFalse(accepts(other_repo, repository_id="123456"))
                for wrong_subject in (
                    subject.replace("canonical-publication", "testing-rehearsal"),
                    subject.replace(f"ref:{ref}", "ref:refs/heads/feature"),
                    subject.replace(f"@{ref}", "@refs/tags/main"),
                    subject.replace(f"/{workflow}.yml", "/other.yml"),
                    subject.replace(f"/{workflow}.yml", f"/evil-{workflow}.yml"),
                ):
                    self.assertFalse(accepts(wrong_subject), wrong_subject)
                if name == "canonical-reconcile":
                    self.assertEqual(
                        config["reader"]["reconcile-main"]["properties"]["subject"], subject
                    )


if __name__ == "__main__":
    unittest.main()
