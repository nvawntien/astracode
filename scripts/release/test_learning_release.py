"""Offline V4 release inventory and exact-source CI3 receipt regressions."""

import base64
import json
import unittest

import policy
import release_profile as profiles
from test_notification_release import v3


LEARNING = "learning-service"
SQL = "learning/00001_fixture.sql"
CI3_CHECKS = {
    "go", "notification-contracts", "postgres-integration", "frontend", "edge",
    "compose", "deployment-scripts", "judge-benchmark", "images", "openspec",
}
V3_GOLDEN = "sha256:b0d166c58eae453d922e9c8631634288506bb4fca0fd47f5d430a05c772b66e9"
MISSING = object()


def encoded(raw):
    return base64.b64encode(raw).decode("ascii")


def add_migration(payload, name, raw):
    payload["migration_files"][name] = policy.digest(raw)[7:]
    payload["migration_package"][name] = encoded(raw)


def refresh_workload_digest(environment):
    environment["digest"] = policy.digest(policy.canonical(environment["workloads"]))


def v4():
    payload = v3(3)
    payload["contract_version"] = 4
    payload["images"][LEARNING] = "ghcr.io/fixture/learning-service@" + policy.digest(b"learning")
    payload["versions"]["learning"] = 1
    staging = payload["environments"]["s2"]
    staging["workloads"][LEARNING] = policy.digest(policy.canonical({}))
    refresh_workload_digest(staging)
    add_migration(payload, SQL, b"SELECT 1;")
    payload["migration_package"].update({
        "learning.version": encoded(b"1\n"),
        "learning.0.catalog": encoded(b"a" * 64 + b"\n"),
        "learning.1.catalog": encoded(b"b" * 64 + b"\n"),
    })
    return payload


class ExistingRelease(unittest.TestCase):
    def test_v3_schema3_golden_roundtrip(self):
        payload = v3(3)
        record = policy.envelope(payload, policy.ARTIFACT_V3)
        self.assertEqual(record["bundle"], V3_GOLDEN)
        self.assertEqual(policy.verify_record(record, payload["source"]), payload)
        self.assertEqual(
            tuple(profiles.artifact(number) for number in (1, 2, 3)),
            tuple(f"application/vnd.astracode.release.v{number}+json" for number in (1, 2, 3)),
        )

    def test_existing_ci3_evidence_checkset(self):
        payload = v4()
        ci = payload["ci"]
        self.assertEqual(ci["contract_version"], 3)
        self.assertEqual(ci["checks"], dict.fromkeys(CI3_CHECKS, "success"))
        self.assertEqual(policy.evidence(ci, payload["source"], "42", "1"), ci)


class LearningRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.media = policy.ARTIFACT_V4

    def test_release_inventory_and_v4_envelope_roundtrip(self):
        payload = v4()
        previous = v3(3)
        self.assertEqual(profiles.owners(4), ("auth", "problem", "submission", "notification", "learning"))
        self.assertEqual(profiles.applications(4), profiles.applications(3) | {LEARNING})
        self.assertEqual(profiles.images(4), set(previous["images"]) | {LEARNING})
        self.assertEqual(profiles.workloads(4, "s2"), profiles.workloads(3, "s2") | {LEARNING})
        self.assertEqual(profiles.workloads(4, "s3"), profiles.workloads(3, "s3"))
        for service in ("notification-service", LEARNING):
            self.assertNotIn(service, profiles.workloads(4, "s3"))
        self.assertEqual(profiles.artifact(4), self.media)
        self.assertEqual(payload["ci"], previous["ci"])

        record = policy.envelope(payload, self.media)
        self.assertEqual(policy.verify_record(record, payload["source"]), payload)
        manifest = json.loads(base64.b64decode(record["manifest"]))
        previous_manifest = json.loads(base64.b64decode(policy.envelope(previous, policy.ARTIFACT_V3)["manifest"]))
        for key in ("schemaVersion", "mediaType", "config"):
            self.assertEqual(manifest[key], previous_manifest[key])
        raw = base64.b64decode(record["payload"])
        self.assertEqual(manifest["artifactType"], self.media)
        self.assertEqual(manifest["layers"], [{"mediaType": self.media, "digest": policy.digest(raw), "size": len(raw)}])
        with self.assertRaises(ValueError):
            policy.verify_record(record, "b" * 40)

    def assert_rejected_entries(self, cases):
        for path, value in cases:
            with self.subTest(path=path, value=value if value is not MISSING else "missing"):
                payload = v4()
                parent = payload
                for key in path[:-1]:
                    parent = parent[key]
                if value is MISSING:
                    del parent[path[-1]]
                else:
                    parent[path[-1]] = value
                with self.assertRaises(ValueError):
                    policy.envelope(payload, self.media)

    def test_rejects_missing_or_malformed_image_version_and_package(self):
        self.assert_rejected_entries((
            (("images", LEARNING), MISSING),
            (("images", LEARNING), "ghcr.io/fixture/learning-service:latest"),
            (("versions", "learning"), MISSING),
            (("versions", "learning"), True),
            (("versions", "learning"), 1.0),
            (("versions", "learning"), "1"),
            (("migration_files", SQL), MISSING),
            (("migration_files", SQL), "a" * 64),
            (("migration_package", SQL), MISSING),
            (("migration_package", SQL), encoded(b"SELECT 2;")),
            (("migration_package", "learning.version"), encoded(b"2\n")),
            (("migration_package", "learning.version"), encoded(b"not-a-version\n")),
            (("migration_package", "learning.0.catalog"), MISSING),
            (("migration_package", "learning.0.catalog"), encoded(b"not-a-catalog-digest\n")),
            (("migration_package", "learning.1.catalog"), MISSING),
            (("migration_package", "learning.1.catalog"), "!invalid-base64!"),
        ))
        payload = v4()
        del payload["migration_package"]["learning.version"]
        with self.assertRaises((ValueError, KeyError)) as refusal:
            policy.envelope(payload, self.media)
        if isinstance(refusal.exception, KeyError):
            self.assertEqual(refusal.exception.args, ("learning.version",))

    def test_rejects_broken_source_and_ci3_binding(self):
        self.assert_rejected_entries((
            (("contract_version",), MISSING),
            (("contract_version",), 3),
            (("contract_version",), "4"),
            (("source",), MISSING),
            (("source",), "invalid-source"),
            (("configuration_revision",), "b" * 40),
            (("merge", "source"), "b" * 40),
            (("ci", "source"), MISSING),
            (("ci", "source"), "b" * 40),
            (("ci", "contract_version"), MISSING),
            (("ci", "contract_version"), 4),
            (("ci", "contract_version"), "3"),
            (("ci", "run_url"), "https://github.com/fixture/repo/actions/runs/43/attempts/1"),
            (("ci", "checks", "notification-contracts"), MISSING),
            (("ci", "checks", "postgres-integration"), MISSING),
            (("ci", "checks", "go"), "failure"),
            (("ci", "checks", "learning-contracts"), "success"),
        ))

    def test_rejects_unsupported_learning_schema2_with_complete_package(self):
        payload = v4()
        payload["versions"]["learning"] = 2
        add_migration(payload, "learning/00002_fixture.sql", b"SELECT 2;")
        payload["migration_package"]["learning.version"] = encoded(b"2\n")
        payload["migration_package"]["learning.2.catalog"] = encoded(b"c" * 64 + b"\n")
        with self.assertRaises(ValueError):
            policy.envelope(payload, self.media)

    def test_rejects_unknown_owner_even_with_matching_sql_hash(self):
        payload = v4()
        add_migration(payload, "unknown/00001_fixture.sql", b"SELECT 1;")
        with self.assertRaises(ValueError):
            policy.envelope(payload, self.media)
        payload["versions"]["unknown"] = 1
        payload["migration_package"]["unknown.version"] = encoded(b"1\n")
        for prefix in (0, 1):
            payload["migration_package"][f"unknown.{prefix}.catalog"] = encoded(b"d" * 64 + b"\n")
        with self.assertRaises(ValueError):
            policy.envelope(payload, self.media)

    def test_rejects_wrong_environment_workloads_even_with_matching_digest(self):
        for service in (LEARNING, "notification-service"):
            payload = v4()
            staging = payload["environments"]["s2"]
            testing = payload["environments"]["s3"]
            testing["workloads"][service] = staging["workloads"][service]
            refresh_workload_digest(testing)
            with self.subTest(s3=service), self.assertRaises(ValueError):
                policy.envelope(payload, self.media)

        payload = v4()
        staging = payload["environments"]["s2"]
        del staging["workloads"][LEARNING]
        refresh_workload_digest(staging)
        with self.assertRaises(ValueError):
            policy.envelope(payload, self.media)

    def test_rejects_v3_descriptor_for_v4_payload(self):
        payload = v4()
        with self.assertRaises(ValueError):
            policy.envelope(payload, policy.ARTIFACT_V3)
        record = policy.envelope(payload, self.media)
        for downgrade_artifact_type in (False, True):
            manifest = json.loads(base64.b64decode(record["manifest"]))
            manifest["layers"][0]["mediaType"] = policy.ARTIFACT_V3
            if downgrade_artifact_type:
                manifest["artifactType"] = policy.ARTIFACT_V3
            raw = policy.canonical(manifest)
            downgraded = dict(record, manifest=encoded(raw), bundle=policy.digest(raw))
            with self.subTest(downgrade_artifact_type=downgrade_artifact_type), self.assertRaises(ValueError):
                policy.verify_record(downgraded)


if __name__ == "__main__":
    unittest.main()
