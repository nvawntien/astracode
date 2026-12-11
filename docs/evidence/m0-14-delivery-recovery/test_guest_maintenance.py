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
from unittest import mock
from datetime import datetime, timedelta, timezone

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guest_maintenance as maintenance
import guest_csr
import guest_csr_sign
import guest_csr_cleanup
import recovery_request
import guest_recovery_probe
import guest_identity_probe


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
        cls.expected_issuer = subprocess.check_output([
            cls.openssl, 'x509', '-in', str(cls.old_cert), '-noout', '-issuer', '-nameopt', 'RFC2253',
        ], text=True).strip().removeprefix('issuer=')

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

    def test_csr_generator_executes_with_original_key_and_operation_binding(self):
        operation_id = 'm014-csr-fixture-001'
        cert_hash = hashlib.sha256(self.old_cert.read_bytes()).hexdigest()
        run = subprocess.run([
            sys.executable, '-B', str(HERE / 'guest_csr.py'),
            '--kubeconfig', str(self.config), '--username', 'astra-activation',
            '--subject', self.expected_subject, '--certificate-sha256', cert_hash,
            '--issuer', self.expected_issuer,
            '--operation-id', operation_id, '--kubectl', str(self.kubectl),
            '--openssl', self.openssl,
        ], capture_output=True, text=True, check=True)
        rows = run.stdout.splitlines()
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0].startswith('M014_CSR_RESULT='))
        result = json.loads(rows[0].split('=', 1)[1])
        self.assertEqual(result['status'], 'prepared')
        self.assertEqual(result['operation_id'], operation_id)
        self.assertEqual(result['certificate_sha256'], cert_hash)
        csr = base64.b64decode(result['csr_base64'], validate=True)
        self.assertIn(b'BEGIN CERTIFICATE REQUEST', csr)
        self.assertNotIn(self.client_key.read_text(), run.stdout)
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_csr_packaged_shell_executes_with_bound_operation(self):
        payload = self.directory / 'csr-payload.sh'
        operation_id = 'm014-csr-payload-001'
        args = [sys.executable, '-B', str(HERE / 'guest_csr.py'),
                '--kubeconfig', str(self.config), '--username', 'astra-activation',
                '--subject', self.expected_subject, '--operation-id', operation_id,
                '--issuer', self.expected_issuer,
                '--certificate-sha256', hashlib.sha256(self.old_cert.read_bytes()).hexdigest(),
                '--kubectl', str(self.kubectl), '--openssl', self.openssl,
                '--emit-payload', str(payload)]
        subprocess.run(args, check=True, capture_output=True)
        self.assertEqual(payload.stat().st_mode & 0o777, 0o600)
        subprocess.run(['bash', '-n', str(payload)], check=True)
        result = subprocess.run(['bash', str(payload)], check=True, capture_output=True, text=True)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith('M014_CSR_RESULT='))
        record = json.loads(lines[0].split('=', 1)[1])
        self.assertEqual((record['status'], record['operation_id']), ('prepared', operation_id))
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_generator_and_installer_use_k3s_kubectl_prefix(self):
        wrapper = self.directory / 'fake-k3s'
        wrapper.write_text('#!/bin/sh\n[ "$1" = kubectl ] || exit 2\nshift\nexec "' + str(self.kubectl) + '" "$@"\n')
        wrapper.chmod(0o755)
        result = guest_csr.generate(self.config, username='astra-activation',
                                    expected_subject=self.expected_subject, expected_issuer=self.expected_issuer,
                                    expected_cert_sha256=hashlib.sha256(self.old_cert.read_bytes()).hexdigest(),
                                    operation_id='m014-k3s-test-001', kubectl=[str(wrapper), 'kubectl'], openssl=self.openssl)
        self.assertEqual(result['status'], 'prepared')
        output = maintenance.install(self.config, self.certificate, expected_user='astra-activation',
                    expected_subject=self.expected_subject, expected_issuer=self.expected_issuer,
                    expiry_cutoff=(datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
                    minimum_remaining_seconds=600, backup=self.backup, kubectl=[str(wrapper), 'kubectl'],
                    openssl=self.openssl, apply=True)
        self.assertEqual(output['status'], 'installed')

    def test_identity_probe_reports_public_identity_without_private_key(self):
        result = guest_identity_probe.observe({'astra-activation':str(self.config)}, 'm014-id-test-001',
                                             kubectl=str(self.kubectl), openssl=self.openssl,
                                             client_ca=str(self.ca_cert))
        self.assertEqual(result['identities']['astra-activation']['subject'], self.expected_subject)
        self.assertEqual(result['identities']['astra-activation']['issuer'], self.expected_issuer)
        self.assertEqual(result['client_ca_sha256'], hashlib.sha256(self.ca_cert.read_bytes()).hexdigest())
        self.assertNotIn(self.client_key.read_text(), json.dumps(result))
        payload = self.directory / 'identity.sh'
        subprocess.run([sys.executable, '-B', str(HERE / 'guest_identity_probe.py'), '--role', 'app',
                        '--operation-id', 'm014-id-test-001', '--k3s', '--emit-payload', str(payload)],
                       check=True, capture_output=True)
        subprocess.run(['bash', '-n', str(payload)], check=True)
        judge_config = self.directory / 'judge.kubeconfig'
        judge = json.loads(self.original)
        judge['contexts'][0]['context']['user'] = 'astra-node-judge'
        judge['users'][0]['name'] = 'astra-node-judge'
        judge_config.write_text(json.dumps(judge)); judge_config.chmod(0o600)
        mapping = self.directory / 'judge-map.json'
        mapping.write_text(json.dumps({'astra-node-judge':str(judge_config)}))
        judge_payload = self.directory / 'judge-identity.sh'
        subprocess.run([sys.executable, '-B', str(HERE / 'guest_identity_probe.py'), '--role', 'judge',
                        '--operation-id', 'm014-id-test-002', '--kubectl', str(self.kubectl),
                        '--config-map', str(mapping), '--emit-payload', str(judge_payload)],
                       check=True, capture_output=True)
        subprocess.run(['bash', '-n', str(judge_payload)], check=True)
        executed = subprocess.run(['bash', str(judge_payload)], capture_output=True, text=True, check=True)
        observed = json.loads(executed.stdout.removeprefix('M014_ID_RESULT='))
        self.assertEqual(observed['operation_id'], 'm014-id-test-002')
        self.assertIn('astra-node-judge', observed['identities'])

    def test_csr_generator_rejects_changed_identity_certificate_and_key(self):
        arguments = dict(username='astra-activation', expected_subject=self.expected_subject,
                         expected_issuer=self.expected_issuer,
                         expected_cert_sha256=hashlib.sha256(self.old_cert.read_bytes()).hexdigest(),
                         operation_id='m014-csr-fixture-002', kubectl=str(self.kubectl), openssl=self.openssl)
        for changed in ({'expected_subject': 'CN=other'}, {'expected_issuer': 'CN=other'},
                        {'expected_cert_sha256': '0' * 64}, {'operation_id': '../unsafe'},
                        {'operation_id': 'm014-invalid-'}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                guest_csr.generate(self.config, **dict(arguments, **changed))
        value = json.loads(self.original)
        value['users'][0]['user']['client-key-data'] = base64.b64encode(self.other_key.read_bytes()).decode('ascii')
        self.config.write_text(json.dumps(value))
        with self.assertRaises(ValueError):
            guest_csr.generate(self.config, **arguments)

    def test_recovery_request_uses_actual_retained_b_identity(self):
        release = 'sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78'
        source = '0855e6bb8cf66af1484294952048c0170c427dc7'
        op_id = '55da224d-4e09-405c-953d-ffecd3a407b3'
        state = {'in_flight': op_id, 'operation': {'phase': 'recovery-required',
                 'boot': 'prior-boot', 'request': {'id': op_id, 'release': release},
                 'sources': {release: source}}}
        histories = {'auth': 1, 'problem': 1, 'submission': 1}
        targets = {owner: 'target-' + owner for owner in histories}
        probe = {'status':'observed', 'operation_id':'m014-test-observation',
                 'observed_at':datetime.now(timezone.utc).isoformat(),
                 'journal_sha256':'a' * 64, 'journal_after_sha256':'b' * 64,
                 'journal':state, 'histories':histories, 'app_boot':'new-boot',
                 'history_details':{owner:{'target':targets[owner], 'history':[[0,True],[1,True]]} for owner in targets}}
        request = recovery_request.build(probe, 'm014-test-observation', targets)
        self.assertEqual(request['source'], source)
        self.assertEqual(request['digest'], release)
        self.assertEqual(request['fallback'], release)
        self.assertEqual(request['recovery'], {'operation': op_id, 'versions': histories})
        for changed_state, changed_histories, boot in [
            (dict(state, in_flight='different'), histories, 'new-boot'),
            (state, dict(histories, problem=True), 'new-boot'),
            (state, histories, 'prior-boot'),
            (dict(state, operation=dict(state['operation'], sources={release: '0' * 40})), histories, 'new-boot'),
        ]:
            with self.assertRaises(ValueError):
                recovery_request.build(dict(probe, journal=changed_state, histories=changed_histories, app_boot=boot),
                                       'm014-test-observation', targets)
        with self.assertRaises(ValueError):
            recovery_request.build(probe, 'm014-other-observation', targets)
        with self.assertRaises(ValueError):
            recovery_request.build(dict(probe, observed_at=(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat()),
                                   'm014-test-observation', targets)
        with self.assertRaises(ValueError):
            recovery_request.build(probe, 'm014-test-observation', dict(targets, auth='wrong'))
        wrong_details = dict(probe['history_details'], auth={'target':targets['auth'], 'history':[[0,True]]})
        with self.assertRaises(ValueError):
            recovery_request.build(dict(probe, history_details=wrong_details), 'm014-test-observation', targets)

    def test_recovery_probe_generated_shell_reads_fresh_histories(self):
        boot = self.directory / 'boot-id'
        boot.write_text('11111111-1111-4111-8111-111111111111\n')
        journal = self.directory / 'journal.json'
        journal.write_text(json.dumps({'in_flight': '55da224d-4e09-405c-953d-ffecd3a407b3',
            'verified_releases': {'sha256:'+'b'*64: {'versions': {'auth':1}, 'smoke':'passed', 'evidence':{'large':'x'*30000}}},
            'operation': {'phase':'recovery-required', 'boot':'old-boot', 'request': {
                'id':'55da224d-4e09-405c-953d-ffecd3a407b3', 'release':'sha256:' + 'a' * 64},
                'sources': {}}}))
        fake = self.directory / 'runuser'
        fake.write_text("""#!/usr/bin/env python3
import json,os,pathlib,sys
if os.environ.get('M014_TEST_MUTATE'):
 p=pathlib.Path(os.environ['M014_TEST_JOURNAL']);x=json.loads(p.read_text())
 if os.environ['M014_TEST_MUTATE']=='heartbeat': x['app_seen']='changed'
 else: x['in_flight']='different'
 p.write_text(json.dumps(x))
name=next(x.removeprefix('service=astra_fence_') for x in sys.argv if x.startswith('service=astra_fence_'))
print(json.dumps({'database':name+'_db','target':'fixture','history':[[0,True],[1,True]]}))
""")
        fake.chmod(0o755)
        payload = self.directory / 'probe.sh'
        args = [sys.executable, '-B', str(HERE / 'guest_recovery_probe.py'), '--operation-id', 'm014-probe-test-001',
                '--journal', str(journal), '--boot', str(boot), '--runuser', str(fake)]
        subprocess.run(args + ['--emit-payload', str(payload)], check=True, capture_output=True)
        subprocess.run(['bash', '-n', str(payload)], check=True)
        result = subprocess.run(['bash', str(payload)], check=True, capture_output=True, text=True)
        self.assertLess(len(result.stdout.encode()), 3100)
        record = json.loads(result.stdout.removeprefix('M014_RECOVERY_PROBE='))
        azure_result = {'value': [{'level': 'Info', 'code':'ProvisioningState/succeeded', 'message': result.stdout}]}
        self.assertEqual(guest_recovery_probe.parse_result(azure_result, 'm014-probe-test-001'), record)
        with self.assertRaises(ValueError):
            guest_recovery_probe.parse_result(azure_result, 'm014-probe-other-001')
        with self.assertRaises(ValueError):
            guest_recovery_probe.parse_result({'value': [{'level': 'Info', 'code':'ProvisioningState/succeeded', 'message': result.stdout * 2}]}, 'm014-probe-test-001')
        with self.assertRaises(ValueError):
            guest_recovery_probe.parse_result({'value': [{'level': 'Info', 'code':'ProvisioningState/succeeded', 'message': result.stdout[:40]}]}, 'm014-probe-test-001')
        self.assertEqual(record['operation_id'], 'm014-probe-test-001')
        self.assertEqual(record['histories'], {'auth':1, 'problem':1, 'submission':1})
        self.assertEqual(record['journal']['in_flight'], '55da224d-4e09-405c-953d-ffecd3a407b3')
        self.assertNotIn('PGPASSWORD', result.stdout)
        env = dict(os.environ, M014_TEST_JOURNAL=str(journal), M014_TEST_MUTATE='heartbeat')
        self.assertEqual(subprocess.run(args, env=env, capture_output=True).returncode, 0)
        env['M014_TEST_MUTATE'] = 'operation'
        self.assertNotEqual(subprocess.run(args, env=env, capture_output=True).returncode, 0)

    def test_client_signer_ca_is_distinct_from_unchanged_server_ca(self):
        server_ca_key = self.directory / 'server-ca.key'
        server_ca = self.directory / 'server-ca.pem'
        subprocess.run([self.openssl, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                        '-keyout', str(server_ca_key), '-out', str(server_ca), '-days', '5',
                        '-subj', '/CN=m014-server-ca'], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        value = json.loads(self.original)
        value['clusters'][0]['cluster']['certificate-authority-data'] = base64.b64encode(server_ca.read_bytes()).decode('ascii')
        self.config.write_text(json.dumps(value, sort_keys=True))
        original = self.config.read_bytes()
        args = dict(expected_user='astra-activation', expected_subject=self.expected_subject,
                    expected_issuer=self.expected_issuer,
                    expiry_cutoff=(datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
                    minimum_remaining_seconds=600, backup=self.backup, kubectl=str(self.kubectl),
                    openssl=self.openssl, client_ca=self.ca_cert,
                    client_ca_sha256=hashlib.sha256(self.ca_cert.read_bytes()).hexdigest())
        with self.assertRaises(ValueError):
            maintenance.install(self.config, self.certificate, **dict(args, client_ca_sha256='0' * 64))
        self.assertEqual(self.config.read_bytes(), original)
        result = maintenance.install(self.config, self.certificate, **args, apply=True)
        self.assertEqual(result['status'], 'installed')
        after = json.loads(self.config.read_bytes())
        self.assertEqual(after['clusters'], value['clusters'])
        self.assertEqual(self.backup.read_bytes(), original)

    def test_csr_signer_executes_and_rejects_existing_identity_mismatch(self):
        record = guest_csr.generate(
            self.config, username='astra-activation', expected_subject=self.expected_subject,
            expected_issuer=self.expected_issuer,
            expected_cert_sha256=hashlib.sha256(self.old_cert.read_bytes()).hexdigest(),
            operation_id='m014-csr-sign-001', kubectl=str(self.kubectl), openssl=self.openssl)
        state = self.directory / 'csr-state.json'
        fake = self.directory / 'signer-kubectl'
        fake.write_text("""#!/usr/bin/env python3
import base64,datetime,json,os,pathlib,sys
args=sys.argv[1:]
state=pathlib.Path(os.environ['M014_FAKE_CSR_STATE'])
if 'get' in args:
 print(state.read_text() if state.exists() else '')
elif 'create' in args:
 x=json.load(sys.stdin);x['metadata']['uid']='fixture-uid';x['metadata']['resourceVersion']='1';x['metadata']['creationTimestamp']=datetime.datetime.now(datetime.timezone.utc).isoformat();x['status']={};state.write_text(json.dumps(x))
elif 'replace' in args:
 x=json.load(sys.stdin);current=json.loads(state.read_text())
 if os.environ.get('M014_FAKE_REPLACE_RACE') == '1': current['metadata']['uid']='replacement';current['metadata']['resourceVersion']='2';state.write_text(json.dumps(current))
 if x['metadata']['uid'] != current['metadata']['uid'] or x['metadata']['resourceVersion'] != current['metadata']['resourceVersion']: raise SystemExit(1)
 x['status']['certificate']=base64.b64encode(pathlib.Path(os.environ['M014_FAKE_ISSUED']).read_bytes()).decode();state.write_text(json.dumps(x))
elif 'delete' in args:
 body=json.load(sys.stdin);current=json.loads(state.read_text());pre=body['preconditions']
 if pre['uid'] != current['metadata']['uid'] or pre['resourceVersion'] != current['metadata']['resourceVersion']: raise SystemExit(1)
 state.unlink();print('{}')
else: raise SystemExit(2)
""")
        fake.chmod(0o755)
        record_path = self.directory / 'record.json'
        record_path.write_text(json.dumps(record))
        output = self.directory / 'issued-from-csr.pem'
        ownership_path = self.directory / 'csr-ownership.json'
        env = dict(os.environ, M014_FAKE_CSR_STATE=str(state), M014_FAKE_ISSUED=str(self.new_cert))
        args = [sys.executable, '-B', str(HERE / 'guest_csr_sign.py'), '--record', str(record_path),
                '--name', 'm014-csr-sign-001-activation', '--cutoff',
                (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
                '--client-ca', str(self.ca_cert), '--client-ca-sha256',
                hashlib.sha256(self.ca_cert.read_bytes()).hexdigest(), '--output', str(output),
                '--receipt', str(ownership_path),
                '--expected-user', 'astra-activation', '--expected-subject', self.expected_subject,
                '--expected-issuer', self.expected_issuer,
                '--expected-operation-id', 'm014-csr-sign-001',
                '--kubectl', str(fake)]
        invalid_issuer = list(args)
        invalid_issuer[invalid_issuer.index('--expected-issuer') + 1] = 'CN=other'
        rejected = subprocess.run(invalid_issuer, env=env, capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(state.exists())
        run = subprocess.run(args, env=env, capture_output=True, text=True, check=True)
        issued = json.loads(run.stdout.removeprefix('M014_ISSUE_RESULT='))
        self.assertEqual((issued['status'], issued['csr_uid']), ('issued', 'fixture-uid'))
        self.assertEqual(output.read_bytes(), self.new_cert.read_bytes())
        self.assertEqual(output.stat().st_mode & 0o777, 0o600)
        output.unlink()
        payload = self.directory / 'issue-payload.sh'
        subprocess.run(args + ['--emit-payload', str(payload)], env=env, capture_output=True, check=True)
        subprocess.run(['bash', '-n', str(payload)], check=True)
        packaged = subprocess.run(['bash', str(payload)], env=env, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(packaged.stdout.removeprefix('M014_ISSUE_RESULT='))['csr_uid'], 'fixture-uid')
        existing = json.loads(state.read_text())
        existing['spec']['request'] = base64.b64encode(b'different').decode()
        state.write_text(json.dumps(existing))
        output.unlink()
        rejected = subprocess.run(args, env=env, capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(output.exists())
        state.unlink()
        raced = subprocess.run(args, env=dict(env, M014_FAKE_REPLACE_RACE='1'), capture_output=True, text=True)
        self.assertNotEqual(raced.returncode, 0)
        self.assertFalse(output.exists())
        replacement = json.loads(state.read_text())
        self.assertEqual(replacement['metadata']['uid'], 'replacement')
        self.assertFalse(replacement['status'].get('conditions'))
        existing['spec']['request'] = record['csr_base64']
        existing['status']['certificate'] = base64.b64encode(self.wrong_key_cert.read_bytes()).decode()
        state.write_text(json.dumps(existing))
        rejected = subprocess.run(args, env=env, capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(output.exists())
        existing['status']['certificate'] = base64.b64encode(self.new_cert.read_bytes()).decode()
        state.write_text(json.dumps(existing))
        early_args = list(args)
        early_args[early_args.index('--cutoff') + 1] = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        rejected = subprocess.run(early_args, env=env, capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(output.exists())
        existing['metadata']['uid'] = 'replacement'
        state.write_text(json.dumps(existing))
        with mock.patch.dict(os.environ, env), self.assertRaises(ValueError):
            guest_csr_cleanup.cleanup(record, issued, kubectl=str(fake))
        self.assertTrue(state.exists())
        existing['metadata']['uid'] = 'fixture-uid'
        state.write_text(json.dumps(existing))
        issued_path = self.directory / 'issued.json'
        issued_path.write_text(json.dumps(issued))
        cleanup_payload = self.directory / 'cleanup-payload.sh'
        subprocess.run([sys.executable, '-B', str(HERE / 'guest_csr_cleanup.py'),
                        '--prepared', str(record_path), '--issued', str(issued_path),
                        '--expected-operation-id', 'm014-csr-sign-001',
                        '--expected-name', 'm014-csr-sign-001-activation',
                        '--kubectl', str(fake), '--emit-payload', str(cleanup_payload)],
                       env=env, capture_output=True, check=True)
        subprocess.run(['bash', '-n', str(cleanup_payload)], check=True)
        removed_process = subprocess.run(['bash', str(cleanup_payload)], env=env,
                                         capture_output=True, text=True, check=True)
        removed = json.loads(removed_process.stdout.removeprefix('M014_CSR_CLEANUP='))
        with mock.patch.dict(os.environ, env):
            absent = guest_csr_cleanup.cleanup(record, issued, kubectl=str(fake))
        self.assertEqual(removed['status'], 'deleted')
        self.assertEqual(absent['status'], 'already-absent')
        ownership_path.unlink()
        failed_issue = subprocess.run(args, env=dict(env, M014_FAKE_ISSUED=str(self.wrong_key_cert)),
                                      capture_output=True, text=True)
        self.assertNotEqual(failed_issue.returncode, 0)
        ownership = json.loads(ownership_path.read_text())
        self.assertEqual(ownership['status'], 'owned')
        self.assertTrue(state.exists())
        with mock.patch.dict(os.environ, env):
            self.assertEqual(guest_csr_cleanup.cleanup(record, ownership, kubectl=str(fake))['status'], 'deleted')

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
            "--client-ca", str(self.ca_cert), "--client-ca-sha256", hashlib.sha256(self.ca_cert.read_bytes()).hexdigest(),
            "--expected-issuer", self.expected_issuer,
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
            "--client-ca", str(self.ca_cert), "--client-ca-sha256", hashlib.sha256(self.ca_cert.read_bytes()).hexdigest(),
            "--expected-issuer", self.expected_issuer,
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
        with self.assertRaises(ValueError):
            maintenance.build_run_command_payload(HERE / "guest_maintenance.py", ["--kubeconfig", str(self.config), "--already-quiesced", "--apply"], operation_id)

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
        azure_message = {"value": [{"code": "ProvisioningState/succeeded", "level": "Info", "message": "[stdout]\n" + marker + "\n[stderr]"}]}
        self.assertEqual(maintenance.parse_guest_result(azure_message, expected_operation_id=operation_id)["status"], "installed")
        self.assertEqual(maintenance.parse_guest_result(json.dumps(azure_message), expected_operation_id=operation_id)["status"], "installed")
        issued_marker = 'M014_ISSUE_RESULT=' + json.dumps({'status':'issued','operation_id':operation_id,'csr_name':'fixture'})
        issued_result = {'value':[{'code':'ProvisioningState/succeeded','level':'Info','message':issued_marker}]}
        self.assertEqual(maintenance.parse_operation_marker(issued_result, prefix='M014_ISSUE_RESULT=', expected_operation_id=operation_id, allowed_statuses=('issued',), expected_csr_name='fixture')['status'], 'issued')
        with self.assertRaises(ValueError):
            maintenance.parse_operation_marker(issued_result, prefix='M014_ISSUE_RESULT=', expected_operation_id=operation_id, allowed_statuses=('issued',), expected_csr_name='different')
        with self.assertRaises(ValueError):
            maintenance.parse_guest_result({'value': [{'code':'ProvisioningState/failed', 'level':'Error', 'message':marker}]}, expected_operation_id=operation_id)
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

    def test_deadline_gate_cannot_reduce_required_cleanup_reserve(self):
        now = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        cutoff = (now + timedelta(hours=2)).isoformat()
        for reserve in (0, 1, 1199):
            with self.subTest(reserve=reserve), self.assertRaises(ValueError):
                maintenance.deadline_gate(cutoff, 300, reserve, now=now)
        self.assertEqual(maintenance.deadline_gate(cutoff, 300, 2400, now=now)[
            "cleanup_reserve_seconds"], 2400)

    def test_deadline_gate_rejects_noninteger_and_boolean_budgets(self):
        now = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        cutoff = (now + timedelta(hours=2)).isoformat()
        for invalid in (True, False, None, "300", 300.0, float("nan"), float("inf")):
            with self.subTest(phase=repr(invalid)), self.assertRaises(ValueError):
                maintenance.deadline_gate(cutoff, invalid, 1200, now=now)
            with self.subTest(reserve=repr(invalid)), self.assertRaises(ValueError):
                maintenance.deadline_gate(cutoff, 300, invalid, now=now)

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
        reduced_reserve = subprocess.run([
            sys.executable, "-B", str(script), "gate", "--cutoff", enough,
            "--phase-seconds", "300", "--cleanup-reserve-seconds", "1199",
        ], capture_output=True, text=True)
        self.assertEqual(reduced_reserve.returncode, 1)
        self.assertIn('"status":"blocked"', reduced_reserve.stdout)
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
