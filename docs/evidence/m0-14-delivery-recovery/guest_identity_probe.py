#!/usr/bin/env python3
"""Read scoped kubeconfig public identities without emitting private keys."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import tempfile

import guest_maintenance as maintenance

APP = {'astra-poller':'/etc/astracode/rollout.kubeconfig', 'astra-node-app':'/etc/astracode/node-observer.kubeconfig',
       'astra-secret-loader':'/etc/astracode/secret-loader.kubeconfig', 'astra-activation':'/etc/astracode/activation.kubeconfig'}
JUDGE = {'astra-node-judge':'/etc/astracode/node-observer.kubeconfig'}


def observe(configs, operation_id, *, kubectl, openssl='openssl', client_ca=None):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', operation_id):
        raise ValueError('invalid observation ID')
    result = {'status':'observed', 'operation_id':operation_id, 'identities':{}}
    for username, filename in sorted(configs.items()):
        path = Path(filename)
        if path.is_symlink() or not path.is_file():
            raise ValueError('regular kubeconfig required')
        info = path.stat()
        if info.st_nlink != 1 or info.st_mode & 0o027:
            raise ValueError('private kubeconfig required')
        raw = path.read_bytes()
        user, key, server_ca = maintenance._selected_user(maintenance._view(kubectl, path), username)
        cert = base64.b64decode(user['user']['client-certificate-data'], validate=True)
        with tempfile.TemporaryDirectory(prefix='m014-identity-') as scratch:
            cert_path = Path(scratch) / 'cert.pem'
            cert_path.write_bytes(cert)
            cert_der, key_der = maintenance._public_key_der(openssl, cert_path, key)
            if cert_der != key_der:
                raise ValueError('certificate and key differ')
            subject = maintenance._openssl_text(openssl, ['x509','-in',str(cert_path),'-noout','-subject','-nameopt','RFC2253']).removeprefix('subject=')
            issuer = maintenance._openssl_text(openssl, ['x509','-in',str(cert_path),'-noout','-issuer','-nameopt','RFC2253']).removeprefix('issuer=')
            end = maintenance._openssl_text(openssl, ['x509','-in',str(cert_path),'-noout','-enddate']).removeprefix('notAfter=')
        if path.read_bytes() != raw:
            raise ValueError('kubeconfig changed during inspection')
        result['identities'][username] = {'path':filename, 'subject':subject, 'issuer':issuer, 'not_after':end,
            'certificate_sha256':hashlib.sha256(cert).hexdigest(), 'public_key_sha256':hashlib.sha256(cert_der).hexdigest(),
            'server_ca_sha256':hashlib.sha256(server_ca).hexdigest(), 'kubeconfig_sha256':hashlib.sha256(raw).hexdigest(),
            'uid':info.st_uid, 'gid':info.st_gid, 'mode':stat.S_IMODE(info.st_mode)}
    if client_ca:
        path = Path(client_ca)
        if path.is_symlink() or not path.is_file():
            raise ValueError('regular signer CA required')
        result['client_ca_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--role', choices=('app','judge'), required=True)
    parser.add_argument('--operation-id', required=True)
    parser.add_argument('--kubectl', default='/usr/local/bin/k3s')
    parser.add_argument('--k3s', action='store_true')
    parser.add_argument('--client-ca')
    parser.add_argument('--config-map')
    parser.add_argument('--emit-payload')
    args = parser.parse_args()
    try:
        if args.emit_payload:
            source = Path(__file__).resolve().read_bytes()
            dependency = Path(__file__).resolve().with_name('guest_maintenance.py').read_bytes()
            argv = ['--role',args.role,'--operation-id',args.operation_id,'--kubectl',args.kubectl]
            if args.k3s: argv.append('--k3s')
            if args.client_ca: argv.extend(['--client-ca',args.client_ca])
            if args.config_map: argv.extend(['--config-map',args.config_map])
            code = ('import base64,sys,types\n' 'm=types.ModuleType("guest_maintenance")\n' 'sys.modules[m.__name__]=m\n'
                f'exec(compile(base64.b64decode({base64.b64encode(dependency).decode()!r}),"guest_maintenance.py","exec"),m.__dict__)\n'
                f'exec(compile(base64.b64decode({base64.b64encode(source).decode()!r}),"guest_identity_probe.py","exec"),globals())\n')
            marker = 'M014_ID_' + hashlib.sha256(code.encode()).hexdigest()[:20]
            payload = ('set -eu\npython3 - '+shlex.join(argv)+" <<'"+marker+"'\n"+code+marker+'\n').encode()
            fd = os.open(args.emit_payload,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as out: out.write(payload);out.flush();os.fsync(out.fileno())
            print('M014_ID_PACKAGE='+json.dumps({'status':'prepared','sha256':hashlib.sha256(payload).hexdigest()}))
            return 0
        configs = APP if args.role=='app' else JUDGE
        if args.config_map:
            supplied = json.loads(Path(args.config_map).read_text())
            if not isinstance(supplied, dict) or set(supplied) != set(configs) or any(not isinstance(path, str) or not Path(path).is_absolute() for path in supplied.values()):
                raise ValueError('identity map differs from selected role')
            configs = supplied
        result=observe(configs,args.operation_id,
                       kubectl=[args.kubectl,'kubectl'] if args.k3s else args.kubectl,client_ca=args.client_ca)
        encoded=json.dumps(result,sort_keys=True,separators=(',',':'))
        if len(encoded.encode())>3000: raise ValueError('identity projection exceeds output bound')
        print('M014_ID_RESULT='+encoded)
        return 0
    except Exception as error:
        print('M014_ID_RESULT='+json.dumps({'status':'failed','operation_id':args.operation_id,'error':type(error).__name__}))
        return 1


if __name__=='__main__': raise SystemExit(main())
