#!/usr/bin/env python3
"""Delete one owned CSR using Kubernetes UID and resource-version preconditions."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess


def cleanup(prepared, issued, *, kubectl='kubectl', kubectl_prefix=()):
    op = prepared.get('operation_id')
    name = issued.get('csr_name')
    uid = issued.get('csr_uid')
    if (prepared.get('status') != 'prepared' or issued.get('status') not in {'issued', 'owned'} or
        op != issued.get('operation_id') or not isinstance(op, str) or
        not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', op) or
        not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,251}[a-z0-9]', name) or
        not name.startswith(op + '-') or not uid or
        issued.get('csr_sha256') != prepared.get('csr_sha256')):
        raise ValueError('invalid owned CSR evidence')
    command = [kubectl, *kubectl_prefix, '--request-timeout=6s']
    def call(args, data=None):
        return subprocess.run(command + args, input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=True, timeout=15).stdout
    def read():
        raw = call(['get', 'csr', name, '-o', 'json', '--ignore-not-found'])
        return json.loads(raw) if raw.strip() else None
    row = read()
    if row is None:
        return {'status': 'already-absent', 'operation_id': op, 'csr_name': name, 'csr_uid': uid}
    metadata = row.get('metadata', {})
    version = metadata.get('resourceVersion')
    request = base64.b64decode(row.get('spec', {}).get('request', ''), validate=True)
    if (metadata.get('uid') != uid or not version or
        metadata.get('labels', {}).get('astracode.io/m014-session') != op or
        hashlib.sha256(request).hexdigest() != prepared['csr_sha256']):
        raise ValueError('current CSR is not the owned object')
    body = {'apiVersion': 'v1', 'kind': 'DeleteOptions',
            'preconditions': {'uid': uid, 'resourceVersion': version}}
    try:
        call(['delete', '--raw', '/apis/certificates.k8s.io/v1/certificatesigningrequests/' + name, '-f', '-'],
             json.dumps(body).encode())
    except (subprocess.SubprocessError, OSError):
        # Do not repeat a possibly successful delete; reconcile by exact name.
        if read() is not None:
            raise RuntimeError('CSR deletion not confirmed')
    if read() is not None:
        raise RuntimeError('CSR deletion not confirmed')
    return {'status': 'deleted', 'operation_id': op, 'csr_name': name, 'csr_uid': uid}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--issued', required=True)
    parser.add_argument('--expected-operation-id', required=True)
    parser.add_argument('--expected-name', required=True)
    parser.add_argument('--kubectl', default='kubectl')
    parser.add_argument('--k3s', action='store_true')
    parser.add_argument('--emit-payload')
    args = parser.parse_args()
    try:
        if args.emit_payload:
            import os
            source = Path(__file__).resolve().read_bytes()
            argv = ['--prepared', args.prepared, '--issued', args.issued, '--kubectl', args.kubectl,
                    '--expected-operation-id', args.expected_operation_id, '--expected-name', args.expected_name]
            if args.k3s:
                argv.append('--k3s')
            marker = 'M014_CLEANUP_' + hashlib.sha256(source).hexdigest()[:20]
            code = 'import base64\nexec(compile(base64.b64decode(' + repr(base64.b64encode(source).decode()) + '),"guest_csr_cleanup.py","exec"),globals())\n'
            payload = ('set -eu\npython3 - ' + shlex.join(argv) + " <<'" + marker + "'\n" + code + marker + '\n').encode()
            fd = os.open(args.emit_payload, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            print('M014_CSR_CLEANUP_PACKAGE=' + json.dumps({'status': 'prepared',
                  'sha256': hashlib.sha256(payload).hexdigest()}, separators=(',', ':')))
            return 0
        prepared = json.loads(Path(args.prepared).read_text())
        issued = json.loads(Path(args.issued).read_text())
        if prepared.get('operation_id') != args.expected_operation_id or issued.get('csr_name') != args.expected_name:
            raise ValueError('cleanup target differs from expected operation and name')
        result = cleanup(prepared, issued,
                         kubectl=args.kubectl, kubectl_prefix=('kubectl',) if args.k3s else ())
    except Exception as error:
        print('M014_CSR_CLEANUP=' + json.dumps({'status': 'failed', 'error': type(error).__name__,
              'operation_id': args.expected_operation_id, 'csr_name': args.expected_name}, separators=(',', ':')))
        return 1
    print('M014_CSR_CLEANUP=' + json.dumps(result, sort_keys=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
