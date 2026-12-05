"""Disposable local K3s fixture, with native RBAC/admission/CNI and no cloud operation."""
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import time


class Cluster:
    def __init__(self, image, output, *, rotation=None, judge=True):
        if os.environ.get('M014_NATIVE_DIAGNOSTIC') != '1':
            raise RuntimeError('Native acceptance harness is blocked; see docs/evidence/m0-14-task-5-1-incomplete.md. Diagnostic use requires M014_NATIVE_DIAGNOSTIC=1.')
        endpoint = self.docker('context', 'inspect', 'default', '--format', '{{.Endpoints.docker.Host}}')
        if os.environ.get('DOCKER_HOST') or os.environ.get('DOCKER_TLS_VERIFY') or endpoint != 'unix:///var/run/docker.sock':
            raise ValueError('Local default Docker engine required')
        if not image.startswith('sha256:') or len(image) != 71:
            raise ValueError('Exact local native-fixture image configuration required')
        self.image, self.output, self.rotation, self.judge = image, Path(output), rotation, judge
        self.prefix = 'm014-native-' + secrets.token_hex(4)
        self.nodes = {}
        self.network = False
        self.work = Path(tempfile.mkdtemp(prefix='m014-native-', dir='/var/tmp'))
        self.work.chmod(0o700)
        self.output.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def docker(*args, content=None, timeout=120):
        result = subprocess.run(['docker', '--context', 'default', *args], input=content,
                                text=True, capture_output=True, timeout=timeout)
        if result.returncode:
            raise RuntimeError('Local fixture command failed: ' + result.stderr[-3000:])
        return result.stdout.strip()

    def node(self, role):
        name = self.prefix + '-' + role
        args = ['run', '-d', '--user', '0', '--privileged', '--cgroupns=private',
                '--name', name, '--hostname', role, '--network', self.prefix, '--network-alias', role,
                '--memory', '4g' if role == 'app' else '1g', '--cpus', '4' if role == 'app' else '2',
                '--label', 'astracode.fixture=m014-task51', '--log-opt', 'max-size=5m', '--log-opt', 'max-file=2',
                '--tmpfs', '/run', '--tmpfs', '/var/run', '--tmpfs', '/etc/astracode', '--tmpfs', '/srv/astracode',
                '-v', str(self.work) + ':/fixture', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-v', str(Path(__file__).resolve().parents[2]) + ':/src:ro']
        if role == 'judge':
            args += ['-v', str(self.work / 'agent-token') + ':/etc/rancher/k3s/fixture-token:ro']
        args += [self.image, 'server' if role == 'app' else 'agent', '--prefer-bundled-bin',
                 '--node-name', role, '--node-label', 'astracode.io/node-role=' + role]
        if role == 'app':
            args += ['--disable=traefik,servicelb,local-storage,metrics-server', '--secrets-encryption']
        else:
            args += ['--server', 'https://app:6443', '--token-file', '/etc/rancher/k3s/fixture-token']
        if self.rotation:
            args += ['--kubelet-arg=container-log-max-size=' + self.rotation[0],
                     '--kubelet-arg=container-log-max-files=' + str(self.rotation[1])]
        self.nodes[role] = name
        self.docker(*args)

    def exec(self, role, *args, content=None, timeout=30):
        return self.docker('exec', '-i', self.nodes[role], *args, content=content, timeout=timeout)

    def kubectl(self, *args, content=None, timeout=30):
        return self.exec('app', '/bin/kubectl', '--request-timeout=10s', *args, content=content, timeout=timeout)

    def wait(self, check, description, timeout=120):
        end = time.monotonic() + timeout
        last = ''
        while time.monotonic() < end:
            for name in self.nodes.values():
                if self.docker('inspect', '--format', '{{.State.Running}}', name) != 'true':
                    raise RuntimeError('Native node exited: ' + name)
            try:
                value = check()
                if value:
                    return value
            except (RuntimeError, ValueError, subprocess.SubprocessError) as error:
                last = str(error)[-1000:]
            time.sleep(.5)
        raise RuntimeError('Native fixture timed out: ' + description + ' (' + last + ')')

    def __enter__(self):
        try:
            self.docker('network', 'create', '--label', 'astracode.fixture=m014-task51', self.prefix)
            self.network = True
            self.node('app')
            self.wait(lambda: self.kubectl('get', '--raw=/readyz') == 'ok', 'API readiness')
            self.wait(lambda: any(row.get('status') == 'True' and row['type'] == 'Ready'
                                for row in json.loads(self.kubectl('get', 'node/app', '-o', 'json'))['status']['conditions']), 'App node readiness')
            if self.judge:
                token = self.exec('app', 'cat', '/var/lib/rancher/k3s/server/node-token')
                path = self.work / 'agent-token'
                path.write_text(token); path.chmod(0o600)
                self.node('judge')
                self.wait(lambda: any(row.get('status') == 'True' and row['type'] == 'Ready'
                                    for row in json.loads(self.kubectl('get', 'node/judge', '-o', 'json'))['status']['conditions']), 'Judge node readiness')
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *unused):
        for role, name in reversed(list(self.nodes.items())):
            try:
                result = subprocess.run(['docker', '--context', 'default', 'logs', '--tail', '200', name], text=True, capture_output=True)
                logs = result.stdout + result.stderr
                (self.output / (role + '-node.txt')).write_text(logs + '\n')
            except Exception:
                pass
            subprocess.run(['docker', '--context', 'default', 'stop', name], capture_output=True, timeout=30)
            subprocess.run(['docker', '--context', 'default', 'rm', '-v', name], capture_output=True, timeout=30)
        if self.network:
            subprocess.run(['docker', '--context', 'default', 'network', 'rm', self.prefix], capture_output=True, timeout=15)
        (self.work / 'agent-token').unlink(missing_ok=True)
