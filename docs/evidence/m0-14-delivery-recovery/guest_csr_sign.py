#!/usr/bin/env python3
"""Issue or reconcile one exact, operation-bound Kubernetes client CSR."""
import argparse
import base64
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import time

import guest_maintenance as maintenance


def execute(record, *, name, cutoff, client_ca, client_ca_sha256, output,
            expected_user, expected_subject, expected_issuer, expected_operation_id,
            receipt, kubectl='kubectl', kubectl_prefix=(), timeout_seconds=45, clock=None):
    if set(record) != {'status', 'operation_id', 'username', 'subject', 'issuer', 'certificate_sha256',
                       'public_key_sha256', 'ca_sha256', 'kubeconfig_sha256', 'csr_sha256', 'csr_base64'}:
        raise ValueError('unexpected CSR record')
    operation_id = record['operation_id']
    if (record['status'] != 'prepared' or record['username'] != expected_user or
        record['subject'] != expected_subject or record['issuer'] != expected_issuer or operation_id != expected_operation_id or
        not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', operation_id)):
        raise ValueError('invalid CSR operation')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,251}[a-z0-9]', name) or not name.startswith(operation_id + '-'):
        raise ValueError('CSR name must be bound to operation')
    csr = base64.b64decode(record['csr_base64'], validate=True)
    if hashlib.sha256(csr).hexdigest() != record['csr_sha256']:
        raise ValueError('CSR bytes changed')
    ca_path = Path(client_ca)
    if ca_path.is_symlink() or not ca_path.is_file():
        raise ValueError('regular client CA required')
    ca = ca_path.read_bytes()
    if not re.fullmatch(r'[0-9a-f]{64}', client_ca_sha256) or hashlib.sha256(ca).hexdigest() != client_ca_sha256:
        raise ValueError('client CA fingerprint changed')
    deadline = datetime.fromisoformat(cutoff.replace('Z', '+00:00'))
    if deadline.tzinfo is None:
        raise ValueError('cutoff requires timezone')
    now = clock or (lambda: datetime.now(timezone.utc))
    seconds = int((deadline.astimezone(timezone.utc) - now()).total_seconds()) - 120
    if seconds < 600 or timeout_seconds < 1 or timeout_seconds > 90:
        raise ValueError('insufficient bounded certificate lifetime')
    with tempfile.TemporaryDirectory(prefix='m014-csr-check-') as tmp:
        request = Path(tmp) / 'request.pem'
        request.write_bytes(csr)
        subject = maintenance._openssl_text('openssl', ['req', '-in', str(request), '-noout', '-subject', '-nameopt', 'RFC2253']).removeprefix('subject=')
        pub = maintenance._run(['openssl', 'req', '-in', str(request), '-pubkey', '-noout'])
        der = maintenance._run(['openssl', 'pkey', '-pubin', '-outform', 'DER'], input_bytes=pub)
        maintenance._run(['openssl', 'req', '-in', str(request), '-verify', '-noout'])
        if subject != record['subject'] or hashlib.sha256(der).hexdigest() != record['public_key_sha256']:
            raise ValueError('CSR identity differs from prepared identity')
    command = [kubectl, *kubectl_prefix, '--request-timeout=6s']
    spec = {'request': record['csr_base64'], 'signerName': 'kubernetes.io/kube-apiserver-client',
            'expirationSeconds': seconds, 'usages': ['digital signature', 'key encipherment', 'client auth']}
    body = {'apiVersion': 'certificates.k8s.io/v1', 'kind': 'CertificateSigningRequest',
            'metadata': {'name': name, 'labels': {'astracode.io/m014-session': operation_id}}, 'spec': spec}

    def run(args, data=None):
        return subprocess.run(command + args, input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=15, check=True).stdout

    def read():
        raw = run(['get', 'csr', name, '-o', 'json', '--ignore-not-found'])
        return json.loads(raw) if raw.strip() else None

    existing = read()
    if existing is None:
        try:
            run(['create', '-f', '-'], json.dumps(body).encode())
        except (subprocess.SubprocessError, OSError):
            # A client timeout can follow successful creation. Read the exact name;
            # never submit another create automatically.
            pass
        existing = read()
    if not existing:
        raise RuntimeError('CSR creation outcome unavailable')
    actual = existing.get('spec', {})
    labels = existing.get('metadata', {}).get('labels', {})
    uid = existing.get('metadata', {}).get('uid')
    version = existing.get('metadata', {}).get('resourceVersion')
    if (not uid or not version or labels.get('astracode.io/m014-session') != operation_id or
        actual.get('request') != spec['request'] or actual.get('signerName') != spec['signerName'] or
        set(actual.get('usages', [])) != set(spec['usages'])):
        raise ValueError('existing CSR does not match the operation')
    # Persist ownership before approval or certificate verification. This lets
    # cleanup identify the exact object even if any later step fails.
    ownership = {'status': 'owned', 'operation_id': operation_id, 'csr_name': name,
                 'csr_uid': uid, 'csr_sha256': record['csr_sha256']}
    receipt_path = Path(receipt)
    if receipt_path.is_symlink():
        raise ValueError('CSR receipt cannot be a symlink')
    if receipt_path.exists():
        if json.loads(receipt_path.read_text()) != ownership:
            raise ValueError('existing CSR ownership receipt differs')
    else:
        import os
        fd = os.open(receipt_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as stream:
            json.dump(ownership, stream, sort_keys=True, separators=(',', ':'))
            stream.flush()
            os.fsync(stream.fileno())
    created = datetime.fromisoformat(existing.get('metadata', {}).get('creationTimestamp', '').replace('Z', '+00:00'))
    if (created.tzinfo is None or created > now() or
        not isinstance(actual.get('expirationSeconds'), int) or
        actual['expirationSeconds'] < 600 or
        created + timedelta(seconds=actual['expirationSeconds']) > deadline.astimezone(timezone.utc)):
        raise ValueError('CSR timing is invalid')
    conditions = existing.get('status', {}).get('conditions', [])
    if any(c.get('type') in ('Denied', 'Failed') and c.get('status') == 'True' for c in conditions):
        raise ValueError('CSR denied')
    if not any(c.get('type') == 'Approved' and c.get('status') == 'True' for c in conditions):
        approval = copy.deepcopy(existing)
        approval.setdefault('status', {}).setdefault('conditions', []).append({
            'type': 'Approved', 'status': 'True', 'reason': 'M014ScopedClientRenewal',
            'message': 'Operation-bound scoped client certificate renewal',
            'lastUpdateTime': now().isoformat().replace('+00:00', 'Z'),
        })
        try:
            run(['replace', '--raw', '/apis/certificates.k8s.io/v1/certificatesigningrequests/' + name + '/approval', '-f', '-'], json.dumps(approval).encode())
        except (subprocess.SubprocessError, OSError):
            observed = read()
            if (not observed or observed.get('metadata', {}).get('uid') != uid or
                not any(c.get('type') == 'Approved' and c.get('status') == 'True'
                        for c in observed.get('status', {}).get('conditions', []))):
                raise RuntimeError('CSR approval outcome unavailable')
    end = time.monotonic() + timeout_seconds
    while True:
        row = read()
        if not row or row.get('metadata', {}).get('uid') != uid or row.get('spec', {}).get('request') != spec['request']:
            raise ValueError('CSR identity changed during issuance')
        if any(c.get('type') in ('Denied', 'Failed') and c.get('status') == 'True'
               for c in row.get('status', {}).get('conditions', [])):
            raise ValueError('CSR denied during issuance')
        encoded = row.get('status', {}).get('certificate')
        if encoded:
            cert = base64.b64decode(encoded, validate=True)
            break
        if time.monotonic() >= end:
            raise TimeoutError('CSR issuance not observed')
        time.sleep(1)
    destination = Path(output)
    if destination.exists() or destination.is_symlink():
        raise ValueError('new output certificate required')
    with tempfile.TemporaryDirectory(prefix='m014-issued-check-') as tmp:
        checked = Path(tmp) / 'issued.pem'
        checked.write_bytes(cert)
        _, not_after = maintenance._certificate_identity('openssl', checked, ca, record['subject'],
                                                           deadline.astimezone(timezone.utc), 60, now=now())
        issuer = maintenance._openssl_text('openssl', ['x509', '-in', str(checked), '-noout', '-issuer', '-nameopt', 'RFC2253']).removeprefix('issuer=')
        if issuer != expected_issuer:
            raise ValueError('issued certificate issuer differs')
        public = maintenance._run(['openssl', 'x509', '-in', str(checked), '-pubkey', '-noout'])
        public_der = maintenance._run(['openssl', 'pkey', '-pubin', '-outform', 'DER'], input_bytes=public)
        if hashlib.sha256(public_der).hexdigest() != record['public_key_sha256']:
            raise ValueError('issued certificate key differs')
    import os
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(cert)
        stream.flush()
        os.fsync(stream.fileno())
    return {'status': 'issued', 'operation_id': operation_id, 'csr_name': name, 'csr_uid': uid,
            'csr_sha256': record['csr_sha256'], 'certificate_sha256': hashlib.sha256(cert).hexdigest(),
            'not_after': not_after.isoformat(), 'client_ca_sha256': client_ca_sha256}


def main():
    parser = argparse.ArgumentParser()
    for flag in ('record', 'name', 'cutoff', 'client-ca', 'client-ca-sha256', 'output', 'receipt',
                 'expected-user', 'expected-subject', 'expected-issuer', 'expected-operation-id'):
        parser.add_argument('--' + flag, required=True)
    parser.add_argument('--kubectl', default='kubectl')
    parser.add_argument('--k3s', action='store_true')
    parser.add_argument('--emit-payload')
    args = parser.parse_args()
    try:
        if args.emit_payload:
            import os
            source = Path(__file__).resolve().read_bytes()
            dependency = Path(__file__).resolve().with_name('guest_maintenance.py').read_bytes()
            argv = ['--record', args.record, '--name', args.name, '--cutoff', args.cutoff,
                    '--client-ca', args.client_ca, '--client-ca-sha256', args.client_ca_sha256,
                    '--output', args.output, '--kubectl', args.kubectl,
                    '--receipt', args.receipt,
                    '--expected-user', args.expected_user, '--expected-subject', args.expected_subject, '--expected-issuer', args.expected_issuer,
                    '--expected-operation-id', args.expected_operation_id]
            if args.k3s:
                argv.append('--k3s')
            code = ('import base64,sys,types\n'
                    'm=types.ModuleType("guest_maintenance")\n'
                    'sys.modules[m.__name__]=m\n'
                    f'exec(compile(base64.b64decode({base64.b64encode(dependency).decode()!r}),"guest_maintenance.py","exec"),m.__dict__)\n'
                    f'exec(compile(base64.b64decode({base64.b64encode(source).decode()!r}),"guest_csr_sign.py","exec"),globals())\n')
            marker = 'M014_ISSUE_' + hashlib.sha256(code.encode()).hexdigest()[:20]
            payload = ('set -eu\npython3 - ' + shlex.join(argv) + " <<'" + marker + "'\n" + code + marker + '\n').encode()
            fd = os.open(args.emit_payload, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            print('M014_ISSUE_PACKAGE=' + json.dumps({'status': 'prepared',
                  'sha256': hashlib.sha256(payload).hexdigest()}, separators=(',', ':')))
            return 0
        result = execute(json.loads(Path(args.record).read_text()), name=args.name, cutoff=args.cutoff,
                         client_ca=args.client_ca, client_ca_sha256=args.client_ca_sha256,
                         output=args.output, receipt=args.receipt, expected_user=args.expected_user,
                         expected_subject=args.expected_subject, expected_issuer=args.expected_issuer,
                         expected_operation_id=args.expected_operation_id,
                         kubectl=args.kubectl,
                         kubectl_prefix=('kubectl',) if args.k3s else ())
    except Exception as error:
        print('M014_ISSUE_RESULT=' + json.dumps({'status': 'failed', 'error': type(error).__name__,
              'operation_id': args.expected_operation_id, 'csr_name': args.name}, separators=(',', ':')))
        return 1
    print('M014_ISSUE_RESULT=' + json.dumps(result, sort_keys=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
