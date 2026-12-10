#!/usr/bin/env python3
"""Executable fixtures for the M0-14 scoped guest maintenance utility."""

import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guest_maintenance as maintenance


class GuestMaintenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.openssl = shutil.which("openssl")
        if not cls.openssl:
            raise unittest.SkipTest("openssl is required for the local certificate fixture")
        cls.temp = tempfile.TemporaryDirectory(prefix="m014-guest-maintenance-test-")
        cls.root = Path(cls.temp.name)
        cls.ca_key = cls.root / "ca.key"
        cls.ca_cert = cls.root / "ca.pem"
        cls.client_key = cls.root / "client.key"
        cls.client_csr = cls.root / "client.csr"
        cls.extension = cls.root / "client.ext"
        cls.extension.write_text("keyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=clientAuth\n")
        subprocess.run([
            cls.openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-keyout", str(cls.ca_key), "-out", str(cls.ca_cert), "-days", "5",
            "-subj", "/CN=m014-test-ca",
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.subject_input = "/CN=astra-activation/O=system:serviceaccounts"
        subprocess.run([
            cls.openssl, "req", "-newkey", "rsa:2048", "-nodes",
            "-keyout", str(cls.client_key), "-out", str(cls.client_csr),
            "-subj", cls.subject_input,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.old_cert = cls._sign(cls.root / "old.pem", 101)
        cls.new_cert = cls._sign(cls.root / "new.pem", 102)
        cls.other_key = cls.root / "other.key"
        cls.other_csr = cls.root / "other.csr"
        subprocess.run([
            cls.openssl, "req", "-newkey", "rsa:2048", "-nodes",
            "-keyout", str(cls.other_key), "-out", str(cls.other_csr),
            "-subj", cls.subject_input,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.wrong_key_cert = cls.root / "wrong-key.pem"
        subprocess.run([
            cls.openssl, "x509", "-req", "-in", str(cls.other_csr), "-CA", str(cls.ca_cert),
            "-CAkey", str(cls.ca_key), "-set_serial", "103", "-days", "2",
            "-extfile", str(cls.extension), "-out", str(cls.wrong_key_cert),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subject = subprocess.check_output([
            cls.openssl, "x509", "-in", str(cls.new_cert), "-noout", "-subject", "-nameopt", "RFC2253",
        ], text=True).strip()
        cls.expected_subject = subject.removeprefix("subject=")

        cls.kubectl = cls.root / "kubectl-fixture"
        cls.kubectl.write_text("""#!/usr/bin/env python3
import base64, json, os, pathlib, sys
args = sys.argv[1:]
index = args.index('--kubeconfig')
config_path = pathlib.Path(args[index + 1])
del args[index:index + 2]
value = json.loads(config_path.read_text())
if args[:2] == ['config', 'view']:
    print(json.dumps(value, sort_keys=True))
elif args[:3] == ['config', 'set-credentials', 'astra-activation']:
    if os.environ.get('M014_FAKE_KUBECTL_FAIL_SET') == '1': raise SystemExit(17)
    certificate = pathlib.Path(next(arg.split('=', 1)[1] for arg in args if arg.startswith('--client-certificate='))).read_bytes()
    user = next(item['user'] for item in value['users'] if item['name'] == 'astra-activation')
    user['client-certificate-data'] = base64.b64encode(certificate).decode('ascii')
    config_path.write_text(json.dumps(value, sort_keys=True))
else:
    raise SystemExit(2)
""")
        cls.kubectl.chmod(0o755)
        cls.systemctl = cls.root / "systemctl-fixture"
        cls.systemctl.write_text("""#!/usr/bin/env python3
import json, os, pathlib, sys
state_path = pathlib.Path(os.environ['M014_FAKE_SYSTEMD_STATE'])
state = json.loads(state_path.read_text())
args = sys.argv[1:]
command, unit = args[0], args[1].removesuffix('.service')
if command == 'show':
    print('LoadState=loaded')
    print('ActiveState=' + state[unit])
elif command in ('stop', 'start'):
    state[unit] = 'inactive' if command == 'stop' else 'active'
    state_path.write_text(json.dumps(state, sort_keys=True))
else:
    raise SystemExit(2)
""")
        cls.systemctl.chmod(0o755)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def _sign(cls, output, serial):
        subprocess.run([
            cls.openssl, "x509", "-req", "-in", str(cls.client_csr), "-CA", str(cls.ca_cert),
            "-CAkey", str(cls.ca_key), "-set_serial", str(serial), "-days", "2",
            "-extfile", str(cls.extension), "-out", str(output),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(prefix="m014-kubeconfig-case-")
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)
        self.config = self.directory / "activation.kubeconfig"
        self.certificate = self.directory / "issued.pem"
        self.certificate.write_bytes(self.new_cert.read_bytes())
        self.certificate.chmod(0o600)
        self.backup = self.directory / "activation.kubeconfig.m014-original"
        key = self.client_key.read_bytes()
        ca = self.ca_cert.read_bytes()
        self.before = {
            "apiVersion": "v1",
            "kind": "Config",
            "current-context": "s2",
            "clusters": [{"name": "s2-cluster", "cluster": {
                "server": "https://127.0.0.1:6443",
                "certificate-authority-data": base64.b64encode(ca).decode("ascii"),
            }}],
            "contexts": [{"name": "s2", "context": {"cluster": "s2-cluster", "user": "astra-activation"}}],
            "users": [{"name": "astra-activation", "user": {
                "client-certificate-data": base64.b64encode(self.old_cert.read_bytes()).decode("ascii"),
                "client-key-data": base64.b64encode(key).decode("ascii"),
            }}],
        }
        self.config.write_text(json.dumps(self.before, sort_keys=True))
        self.config.chmod(0o640)
        self.original = self.config.read_bytes()
        self.original_mode = self.config.stat().st_mode & 0o777

    def invoke(self, *, certificate=None, subject=None, cutoff=None, backup=None, apply=False):
        cutoff = cutoff or (datetime.now(timezone.utc) + timedelta(days=3)).isoformat().replace("+00:00", "Z")
        return maintenance.install(
            self.config, certificate or self.certificate,
            expected_user="astra-activation", expected_subject=subject or self.expected_subject,
            expiry_cutoff=cutoff, minimum_remaining_seconds=600,
            backup=backup or self.backup, kubectl=str(self.kubectl), openssl=self.openssl,
            apply=apply,
        )

    def test_real_atomic_install_preserves_key_context_owner_mode_and_backup(self):
        result = self.invoke(apply=True)
        self.assertEqual(result["status"], "installed")
        self.assertEqual(self.backup.read_bytes(), self.original)
        self.assertEqual(self.config.stat().st_mode & 0o777, self.original_mode)
        after = maintenance._view(str(self.kubectl), self.config)
        expected = json.loads(self.original)
        expected["users"][0]["user"]["client-certificate-data"] = base64.b64encode(self.new_cert.read_bytes()).decode("ascii")
        self.assertEqual(after, expected)
        self.assertEqual(result["backup"], str(self.backup))

    def test_guest_cli_executes_install_and_emits_unique_guest_completion_marker(self):
        operation_id = "m014-install-20261210-001"
        result = subprocess.run([
            sys.executable, "-B", str(HERE / "guest_maintenance.py"), "install",
            "--kubeconfig", str(self.config), "--certificate", str(self.certificate),
            "--username", "astra-activation", "--operation-id", operation_id,
            "--subject", self.expected_subject,
            "--expiry-cutoff", (datetime.now(timezone.utc) + timedelta(days=3)).isoformat().replace("+00:00", "Z"),
            "--minimum-remaining-seconds", "600", "--backup", str(self.backup),
            "--kubectl", str(self.kubectl), "--openssl", self.openssl,
            "--already-quiesced", "--apply",
        ], capture_output=True, text=True, check=True)
        parsed = maintenance.parse_guest_result(result.stdout, expected_operation_id=operation_id)
        self.assertEqual(parsed["status"], "installed")
        self.assertEqual(parsed["username"], "astra-activation")
        self.assertEqual(self.backup.read_bytes(), self.original)

    def test_azure_shell_payload_passes_bash_syntax_and_runs_bound_guest_install(self):
        operation_id = "m014-payload-20261210-01"
        arguments = [
            "--kubeconfig", str(self.config), "--certificate", str(self.certificate),
            "--username", "astra-activation", "--subject", self.expected_subject,
            "--expiry-cutoff", (datetime.now(timezone.utc) + timedelta(days=3)).isoformat().replace("+00:00", "Z"),
            "--minimum-remaining-seconds", "600", "--backup", str(self.backup),
            "--kubectl", str(self.kubectl), "--openssl", self.openssl,
            "--already-quiesced", "--apply",
        ]
        payload_path = self.directory / "payload.sh"
        packaged = subprocess.run([
            sys.executable, "-B", str(HERE / "guest_maintenance.py"), "package",
            "--output", str(payload_path), "--operation-id", operation_id, "--", *arguments,
        ], capture_output=True, text=True, check=True)
        package_line = next(line for line in packaged.stdout.splitlines() if line.startswith("M014_PACKAGE_RESULT="))
        package_result = json.loads(package_line[len("M014_PACKAGE_RESULT="):])
        self.assertEqual(package_result["status"], "prepared")
        self.assertEqual(payload_path.stat().st_mode & 0o777, 0o600)
        payload = payload_path.read_text()
        self.assertEqual(package_result["sha256"], hashlib.sha256(payload.encode()).hexdigest())
        syntax = subprocess.run(["bash", "-n"], input=payload, text=True, capture_output=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)
        executed = subprocess.run(["bash"], input=payload, text=True, capture_output=True, check=True)
        parsed = maintenance.parse_guest_result(executed.stdout, expected_operation_id=operation_id)
        self.assertEqual(parsed["status"], "installed")
        self.assertEqual(self.backup.read_bytes(), self.original)
        with self.assertRaises(ValueError):
            maintenance.build_run_command_payload(HERE / "guest_maintenance.py", ["--kubeconfig", str(self.config)], operation_id)

    def test_dry_run_and_repeat_are_non_mutating_and_idempotent(self):
        result = self.invoke()
        self.assertEqual(result["status"], "validated")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertFalse(self.backup.exists())
        self.invoke(apply=True)
        installed = self.config.read_bytes()
        repeated = self.invoke(apply=True, backup=self.directory / "second-backup")
        self.assertEqual(repeated["status"], "already-installed")
        self.assertEqual(self.config.read_bytes(), installed)
        self.assertFalse((self.directory / "second-backup").exists())

    def test_wrong_key_and_wrong_subject_refuse_without_mutation(self):
        for certificate, subject in ((self.wrong_key_cert, self.expected_subject), (self.new_cert, "CN=wrong")):
            with self.subTest(subject=subject), self.assertRaises(ValueError):
                self.invoke(certificate=certificate, subject=subject, apply=True)
            self.assertEqual(self.config.read_bytes(), self.original)
            self.assertFalse(self.backup.exists())

    def test_expiry_cutoff_and_existing_backup_fail_closed(self):
        too_early = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z")
        with self.assertRaises(ValueError):
            self.invoke(cutoff=too_early, apply=True)
        self.assertEqual(self.config.read_bytes(), self.original)
        self.backup.write_bytes(b"owned prior evidence")
        with self.assertRaises(ValueError):
            self.invoke(apply=True)
        self.assertEqual(self.backup.read_bytes(), b"owned prior evidence")
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_failed_kubectl_candidate_does_not_mutate_or_leave_backup(self):
        old = os.environ.get("M014_FAKE_KUBECTL_FAIL_SET")
        os.environ["M014_FAKE_KUBECTL_FAIL_SET"] = "1"
        try:
            with self.assertRaises(subprocess.CalledProcessError):
                self.invoke(apply=True)
        finally:
            if old is None:
                os.environ.pop("M014_FAKE_KUBECTL_FAIL_SET", None)
            else:
                os.environ["M014_FAKE_KUBECTL_FAIL_SET"] = old
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertFalse(self.backup.exists())
        self.assertEqual(list(self.directory.glob(".activation.kubeconfig.m014-*")), [])

    def test_guest_result_parser_accepts_bytes_and_text_and_rejects_ambiguous_or_failed(self):
        operation_id = "m014-install-0001"
        marker = maintenance.RESULT_PREFIX + '{"status":"installed","username":"astra-activation","operation_id":"m014-install-0001"}'
        self.assertEqual(maintenance.parse_guest_result(b"Provisioning succeeded\n" + marker.encode(), expected_operation_id=operation_id)["status"], "installed")
        self.assertEqual(maintenance.parse_guest_result("ARM message\n" + marker, expected_operation_id=operation_id)["status"], "installed")
        azure_message = {"value": [{"code": "ProvisioningState/succeeded", "message": "[stdout]\n" + marker + "\n[stderr]"}]}
        self.assertEqual(maintenance.parse_guest_result(azure_message, expected_operation_id=operation_id)["status"], "installed")
        self.assertEqual(maintenance.parse_guest_result(json.dumps(azure_message), expected_operation_id=operation_id)["status"], "installed")
        with self.assertRaisesRegex(ValueError, "different maintenance operation"):
            maintenance.parse_guest_result(marker, expected_operation_id="m014-install-0002")
        for payload in (marker + "\n" + marker, maintenance.RESULT_PREFIX + '{"status":"failed"}', b"no marker"):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                maintenance.parse_guest_result(payload)
        with self.assertRaisesRegex(ValueError, "terminal state"):
            maintenance.parse_guest_result(maintenance.RESULT_PREFIX + '{"status":"validated"}')

    def test_service_states_are_restored_on_success_and_action_failure(self):
        state_path = self.directory / "services.json"
        state_path.write_text(json.dumps({
            "astra-node-permits": "active",
            "astra-poller": "active",
            "astra-activation": "inactive",
        }))
        old = os.environ.get("M014_FAKE_SYSTEMD_STATE")
        os.environ["M014_FAKE_SYSTEMD_STATE"] = str(state_path)
        services = ["astra-node-permits", "astra-poller", "astra-activation"]
        try:
            def assert_quiescent():
                self.assertEqual(json.loads(state_path.read_text()), {
                    "astra-node-permits": "inactive",
                    "astra-poller": "inactive",
                    "astra-activation": "inactive",
                })
                return "maintenance-complete"

            result = maintenance.with_services_quiesced(services, assert_quiescent, systemctl=str(self.systemctl))
            self.assertEqual(result, "maintenance-complete")
            self.assertEqual(json.loads(state_path.read_text()), {
                "astra-node-permits": "active",
                "astra-poller": "active",
                "astra-activation": "inactive",
            })
            with self.assertRaisesRegex(RuntimeError, "guest fixture failure"):
                maintenance.with_services_quiesced(
                    services,
                    lambda: (_ for _ in ()).throw(RuntimeError("guest fixture failure")),
                    systemctl=str(self.systemctl),
                )
            self.assertEqual(json.loads(state_path.read_text()), {
                "astra-node-permits": "active",
                "astra-poller": "active",
                "astra-activation": "inactive",
            })
        finally:
            if old is None:
                os.environ.pop("M014_FAKE_SYSTEMD_STATE", None)
            else:
                os.environ["M014_FAKE_SYSTEMD_STATE"] = old

    def test_service_wrapper_rejects_unapproved_units_before_mutation(self):
        state_path = self.directory / "services-reject.json"
        initial = {"unexpected-unit": "active"}
        state_path.write_text(json.dumps(initial))
        old = os.environ.get("M014_FAKE_SYSTEMD_STATE")
        os.environ["M014_FAKE_SYSTEMD_STATE"] = str(state_path)
        try:
            with self.assertRaises(ValueError):
                maintenance.with_services_quiesced(["unexpected-unit"], lambda: None, systemctl=str(self.systemctl))
        finally:
            if old is None:
                os.environ.pop("M014_FAKE_SYSTEMD_STATE", None)
            else:
                os.environ["M014_FAKE_SYSTEMD_STATE"] = old
        self.assertEqual(json.loads(state_path.read_text()), initial)

    def test_deadline_gate_preserves_cleanup_reserve_at_exact_boundary(self):
        now = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        cutoff = (now + timedelta(seconds=1500)).isoformat().replace("+00:00", "Z")
        result = maintenance.deadline_gate(cutoff, 300, 1200, now=now)
        self.assertEqual(result["status"], "continue")
        self.assertEqual(result["remaining_seconds"], 1500)
        with self.assertRaisesRegex(ValueError, "insufficient authorized time"):
            maintenance.deadline_gate(cutoff, 301, 1200, now=now)
        with self.assertRaises(ValueError):
            maintenance.deadline_gate("2026-12-10T20:30:00", 300, 1200, now=now)

    def test_deadline_cli_reports_continue_or_blocked_with_gate_marker(self):
        script = HERE / "guest_maintenance.py"
        enough = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z")
        accepted = subprocess.run([
            sys.executable, "-B", str(script), "gate", "--cutoff", enough,
            "--phase-seconds", "300", "--cleanup-reserve-seconds", "1200",
        ], capture_output=True, text=True)
        self.assertEqual(accepted.returncode, 0)
        self.assertTrue(accepted.stdout.startswith(maintenance.GATE_PREFIX))
        self.assertIn('"status":"continue"', accepted.stdout)
        too_short = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat().replace("+00:00", "Z")
        refused = subprocess.run([
            sys.executable, "-B", str(script), "gate", "--cutoff", too_short,
            "--phase-seconds", "300", "--cleanup-reserve-seconds", "1200",
        ], capture_output=True, text=True)
        self.assertEqual(refused.returncode, 1)
        self.assertTrue(refused.stdout.startswith(maintenance.GATE_PREFIX))
        self.assertIn('"status":"blocked"', refused.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
