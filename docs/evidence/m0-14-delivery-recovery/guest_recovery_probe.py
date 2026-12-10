#!/usr/bin/env python3
"""Read bounded App recovery evidence without changing Journal or database state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys


def parse_result(raw, operation_id):
    if isinstance(raw, bytes):
        raw = raw.decode('utf-8', 'strict')
    value = json.loads(raw) if isinstance(raw, str) else raw
    if not isinstance(value, dict) or not isinstance(value.get('value'), list):
        raise ValueError('invalid Run Command result')
    lines = []
    for row in value['value']:
        if (row.get('level') != 'Info' or row.get('code') != 'ProvisioningState/succeeded' or
            not isinstance(row.get('message'), str)):
            raise ValueError('Run Command reported a guest error')
        lines.extend(line for line in row['message'].splitlines() if line.startswith('M014_RECOVERY_PROBE='))
    if len(lines) != 1:
        raise ValueError('guest result missing or ambiguous')
    record = json.loads(lines[0].split('=', 1)[1])
    if record.get('status') != 'observed' or record.get('operation_id') != operation_id:
        raise ValueError('guest result does not match observation')
    return record


def probe(operation_id, *, journal_path='/srv/astracode/data/activation/deployment.json',
          boot_path='/proc/sys/kernel/random/boot_id', runuser='runuser'):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{6,60}[a-z0-9]', operation_id):
        raise ValueError('invalid observation ID')
    journal = Path(journal_path)
    before = journal.read_bytes()
    value = json.loads(before)
    op = value.get('operation')
    if not isinstance(op, dict) or not isinstance(op.get('request'), dict):
        raise ValueError('retained operation absent')
    req = op['request']
    selected = {k: op.get(k) for k in ('phase', 'boot', 'sources', 'migration_uid', 'migration_job')}
    selected['migration'] = {'observed_versions': (op.get('migration') or {}).get('observed_versions')}
    selected['termination'] = {'sealed_recovery': (op.get('termination') or {}).get('sealed_recovery')}
    selected['request'] = {k: req.get(k) for k in ('id', 'action', 'release', 'app_epoch', 'judge_epoch', 'session', 'deadline')}
    result = {'status': 'observed', 'operation_id': operation_id,
              'observed_at': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
              'app_boot': Path(boot_path).read_text().strip(),
              'journal_sha256': hashlib.sha256(before).hexdigest(),
              'journal': {k: value.get(k) for k in ('in_flight', 'phase', 'generation', 'epochs', 'clean_drain', 'last_app_boot', 'last_verified', 'verified_releases', 'forward_required')},
              'histories': {}, 'history_details': {}}
    if not re.fullmatch(r'[0-9a-f-]{36}', result['app_boot']):
        raise ValueError('invalid App boot ID')
    result['journal']['operation'] = selected
    verified = value.get('verified_releases') or {}
    result['journal']['verified_releases'] = {
        digest: {key: item.get(key) for key in ('versions', 'operation', 'ready', 'smoke')}
        for digest, item in verified.items()
    }
    for owner in ('auth', 'problem', 'submission'):
        cmd = [runuser, '-u', 'astra-activation', '--', 'env',
               'PGSERVICEFILE=/etc/astracode/fencer-pg-service.conf', 'psql', '-XqAt',
               '-v', 'ON_ERROR_STOP=1', 'service=astra_fence_' + owner, '-c',
               "SET statement_timeout='10s'; SELECT json_build_object('database',current_database(),'target',astra_control.target_id(),'history',astra_control.history());"]
        run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=True)
        if len(run.stdout) > 65536:
            raise ValueError('history output exceeds bound')
        detail = json.loads(run.stdout)
        ledger = detail['history']
        if (detail['database'] != owner + '_db' or not isinstance(ledger, list) or len(ledger) == 1 or
            any(not isinstance(row, list) or len(row) != 2 or type(row[0]) is not int or
                row[0] != i or row[1] is not True for i, row in enumerate(ledger))):
            raise ValueError('owning history is not a complete contiguous ledger')
        result['histories'][owner] = len(ledger) - 1 if ledger else 0
        result['history_details'][owner] = {'target': detail['target'], 'history': ledger}
    after = journal.read_bytes()
    later = json.loads(after)
    # Poll heartbeats may change while read-only owner queries run. A change to
    # operation or fencing state makes the combined observation unusable.
    protected = ('in_flight', 'phase', 'generation', 'epochs', 'clean_drain',
                 'last_app_boot', 'last_verified', 'verified_releases', 'forward_required', 'operation')
    if any(value.get(key) != later.get(key) for key in protected):
        raise ValueError('journal operation or fencing state changed during observation')
    result['journal_after_sha256'] = hashlib.sha256(after).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--operation-id', required=True)
    parser.add_argument('--journal', default='/srv/astracode/data/activation/deployment.json')
    parser.add_argument('--boot', default='/proc/sys/kernel/random/boot_id')
    parser.add_argument('--runuser', default='runuser')
    parser.add_argument('--emit-payload')
    args = parser.parse_args()
    try:
        if args.emit_payload:
            source = Path(__file__).resolve().read_bytes()
            marker = 'M014_PROBE_' + hashlib.sha256(source).hexdigest()[:20]
            argv = ['--operation-id', args.operation_id, '--journal', args.journal, '--boot', args.boot, '--runuser', args.runuser]
            payload = ('set -eu\npython3 - ' + shlex.join(argv) + " <<'" + marker + "'\n" + source.decode() + '\n' + marker + '\n').encode()
            fd = os.open(args.emit_payload, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload);stream.flush();os.fsync(stream.fileno())
            print('M014_PROBE_PACKAGE=' + json.dumps({'status':'prepared','sha256':hashlib.sha256(payload).hexdigest()}))
            return 0
        record = json.dumps(probe(args.operation_id, journal_path=args.journal, boot_path=args.boot, runuser=args.runuser), sort_keys=True, separators=(',', ':'))
        if len(record.encode()) > 3000:
            raise ValueError('bounded guest projection exceeded')
        print('M014_RECOVERY_PROBE=' + record)
        return 0
    except Exception as error:
        print('M014_RECOVERY_PROBE=' + json.dumps({'status':'failed','operation_id':args.operation_id,'error':type(error).__name__}, separators=(',', ':')))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
