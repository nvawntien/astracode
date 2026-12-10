#!/usr/bin/env python3
"""Prepare an operation-bound client CSR using an existing guest kubeconfig.

Private key bytes remain on the owning host. This utility does not approve or
install certificates; issuance and install have separate protected checks.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

import guest_maintenance as maintenance


def generate(kubeconfig, *, username, expected_subject, expected_issuer, expected_cert_sha256,
             operation_id, kubectl='kubectl', openssl='openssl'):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', operation_id):
        raise ValueError('invalid operation ID')
    if not re.fullmatch(r'[0-9a-f]{64}', expected_cert_sha256):
        raise ValueError('invalid expected certificate hash')
    path = Path(kubeconfig)
    if path.is_symlink() or not path.is_file():
        raise ValueError('regular kubeconfig required')
    info = path.stat()
    if info.st_nlink != 1 or info.st_mode & 0o027:
        raise ValueError('private, single-link kubeconfig required')
    original = path.read_bytes()
    view = maintenance._view(kubectl, path)
    user, key, ca = maintenance._selected_user(view, username)
    certificate = base64.b64decode(user['user']['client-certificate-data'], validate=True)
    if hashlib.sha256(certificate).hexdigest() != expected_cert_sha256:
        raise ValueError('current certificate changed')
    with tempfile.TemporaryDirectory(prefix='m014-csr-') as directory:
        os.chmod(directory, 0o700)
        root = Path(directory)
        cert_path, key_path = root / 'client.pem', root / 'key.pem'
        cert_path.write_bytes(certificate)
        key_path.write_bytes(key)
        os.chmod(cert_path, 0o600)
        os.chmod(key_path, 0o600)
        subject = maintenance._openssl_text(openssl, ['x509', '-in', str(cert_path), '-noout', '-subject', '-nameopt', 'RFC2253']).removeprefix('subject=')
        if subject != expected_subject:
            raise ValueError('complete certificate subject changed')
        issuer = maintenance._openssl_text(openssl, ['x509', '-in', str(cert_path), '-noout', '-issuer', '-nameopt', 'RFC2253']).removeprefix('issuer=')
        if issuer != expected_issuer:
            raise ValueError('complete certificate issuer changed')
        cert_der, key_der = maintenance._public_key_der(openssl, cert_path, key)
        if cert_der != key_der:
            raise ValueError('current certificate and private key differ')
        csr = maintenance._run([openssl, 'x509', '-x509toreq', '-in', str(cert_path), '-signkey', str(key_path)])
        request_path = root / 'request.pem'
        request_path.write_bytes(csr)
        csr_subject = maintenance._openssl_text(openssl, ['req', '-in', str(request_path), '-noout', '-subject', '-nameopt', 'RFC2253']).removeprefix('subject=')
        csr_pub = maintenance._run([openssl, 'req', '-in', str(request_path), '-pubkey', '-noout'])
        csr_der = maintenance._run([openssl, 'pkey', '-pubin', '-outform', 'DER'], input_bytes=csr_pub)
        maintenance._run([openssl, 'req', '-in', str(request_path), '-verify', '-noout'])
        if csr_subject != subject or csr_der != cert_der:
            raise ValueError('CSR identity changed')
    if path.read_bytes() != original:
        raise ValueError('kubeconfig changed during CSR generation')
    return {'status': 'prepared', 'operation_id': operation_id, 'username': username,
            'subject': subject, 'issuer': issuer, 'certificate_sha256': expected_cert_sha256,
            'public_key_sha256': hashlib.sha256(cert_der).hexdigest(),
            'ca_sha256': hashlib.sha256(ca).hexdigest(),
            'kubeconfig_sha256': hashlib.sha256(original).hexdigest(),
            'csr_sha256': hashlib.sha256(csr).hexdigest(),
            'csr_base64': base64.b64encode(csr).decode('ascii')}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kubeconfig', required=True)
    parser.add_argument('--username', required=True)
    parser.add_argument('--subject', required=True)
    parser.add_argument('--issuer', required=True)
    parser.add_argument('--certificate-sha256', required=True)
    parser.add_argument('--operation-id', required=True)
    parser.add_argument('--kubectl', default='kubectl')
    parser.add_argument('--k3s', action='store_true')
    parser.add_argument('--openssl', default='openssl')
    parser.add_argument('--emit-payload')
    args = parser.parse_args()
    try:
        if args.emit_payload:
            if not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', args.operation_id):
                raise ValueError('invalid operation ID')
            current = Path(__file__).resolve()
            source = current.read_bytes()
            dependency = current.with_name('guest_maintenance.py').read_bytes()
            arguments = ['--kubeconfig', args.kubeconfig, '--username', args.username,
                         '--subject', args.subject, '--issuer', args.issuer, '--certificate-sha256', args.certificate_sha256,
                         '--operation-id', args.operation_id, '--kubectl', args.kubectl,
                         '--openssl', args.openssl]
            if args.k3s:
                arguments.append('--k3s')
            code = ('import base64,sys,types\n'
                    'm=types.ModuleType("guest_maintenance")\n'
                    'sys.modules[m.__name__]=m\n'
                    f'exec(compile(base64.b64decode({base64.b64encode(dependency).decode()!r}),"guest_maintenance.py","exec"),m.__dict__)\n'
                    f'exec(compile(base64.b64decode({base64.b64encode(source).decode()!r}),"guest_csr.py","exec"),globals())\n')
            marker = 'M014_CSR_' + hashlib.sha256(code.encode()).hexdigest()[:20]
            payload = ('set -eu\npython3 - ' + shlex.join(arguments) + " <<'" + marker + "'\n" + code + marker + '\n').encode()
            fd = os.open(args.emit_payload, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            print('M014_CSR_PACKAGE=' + json.dumps({'status': 'prepared', 'operation_id': args.operation_id,
                  'sha256': hashlib.sha256(payload).hexdigest()}, separators=(',', ':')))
            return 0
        result = generate(args.kubeconfig, username=args.username,
                          expected_subject=args.subject, expected_issuer=args.issuer,
                          expected_cert_sha256=args.certificate_sha256,
                          operation_id=args.operation_id, kubectl=[args.kubectl, 'kubectl'] if args.k3s else args.kubectl,
                          openssl=args.openssl)
    except Exception as error:
        print('M014_CSR_RESULT=' + json.dumps({'status':'failed', 'operation_id':args.operation_id, 'error':type(error).__name__}, separators=(',', ':')))
        return 1
    print('M014_CSR_RESULT=' + json.dumps(result, sort_keys=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
