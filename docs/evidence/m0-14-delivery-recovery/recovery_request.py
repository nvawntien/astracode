#!/usr/bin/env python3
"""Construct a recover request from a fresh authoritative journal and histories.

This helper does not authorize, dispatch or modify a deployment. Production
admission remains responsible for all observation, termination and fencing gates.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts' / 'release'))
from delivery import operation

RELEASES = {
    'sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179': 'a72fb5ba40162e6bdba34276846125b90d73c131',
    'sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78': '0855e6bb8cf66af1484294952048c0170c427dc7',
    'sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e': '55d867396df0a3d3a1d5d6f961d7ed1f860d9214',
}


def build(probe, expected_operation_id, expected_targets, *, now=None):
    if (not isinstance(probe, dict) or probe.get('status') != 'observed' or
        probe.get('operation_id') != expected_operation_id or
        not re.fullmatch(r'[0-9a-f]{64}', probe.get('journal_sha256', '')) or
        not re.fullmatch(r'[0-9a-f]{64}', probe.get('journal_after_sha256', ''))):
        raise ValueError('operation-bound probe evidence required')
    observed = datetime.fromisoformat(probe['observed_at'].replace('Z', '+00:00'))
    current = now or datetime.now(timezone.utc)
    if observed.tzinfo is None or not timedelta(0) <= current - observed <= timedelta(seconds=120):
        raise ValueError('probe evidence is stale or future-dated')
    journal, histories, app_boot = probe.get('journal'), probe.get('histories'), probe.get('app_boot')
    details = probe.get('history_details')
    if (not isinstance(expected_targets, dict) or set(expected_targets) != {'auth', 'problem', 'submission'} or
        not isinstance(details, dict) or set(details) != set(expected_targets) or
        any(not expected_targets[owner] or not isinstance(details[owner], dict) or
            details[owner].get('target') != expected_targets[owner] for owner in expected_targets)):
        raise ValueError('owning database target identity differs')
    if not isinstance(journal, dict) or not isinstance(histories, dict):
        raise ValueError('journal and histories must be objects')
    op = journal.get('operation')
    if not isinstance(op, dict) or not isinstance(op.get('request'), dict):
        raise ValueError('current retained operation is required')
    req = op['request']
    if not journal.get('in_flight') or journal['in_flight'] != req.get('id'):
        raise ValueError('in-flight operation identity differs')
    if op.get('phase') not in {'recovery-required', 'running', 'approved'}:
        raise ValueError('retained operation phase is not recoverable')
    if (not isinstance(app_boot, str) or not app_boot or not op.get('boot') or app_boot == op['boot'] or
        app_boot == (journal.get('last_app_boot') or op['boot'])):
        raise ValueError('recovery requires a different observed App boot')
    if set(histories) != {'auth', 'problem', 'submission'} or any(type(x) is not int or x < 0 for x in histories.values()):
        raise ValueError('exact owning histories required')
    for owner in histories:
        ledger = details[owner].get('history')
        expected_length = histories[owner] + 1 if histories[owner] else 0
        if (not isinstance(ledger, list) or len(ledger) != expected_length or
            any(not isinstance(row, list) or len(row) != 2 or type(row[0]) is not int or
                row[0] != i or row[1] is not True for i, row in enumerate(ledger))):
            raise ValueError('owning version does not match its contiguous ledger')
    digest = req.get('release')
    source = (op.get('sources') or {}).get(digest)
    if digest not in RELEASES or RELEASES[digest] != source:
        raise ValueError('retained release is not an accepted immutable source')
    # Identical candidate and fallback guarantee the schema contract checked by
    # protected admission. This does not assert verified-release history.
    return operation({'slot': 's2', 'action': 'recover', 'source': source,
                      'digest': digest, 'fallback_source': source, 'fallback': digest,
                      'recovery': {'operation': journal['in_flight'], 'versions': histories}})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--probe', required=True)
    parser.add_argument('--expected-operation-id', required=True)
    parser.add_argument('--expected-targets', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(json.loads(Path(args.probe).read_text()), args.expected_operation_id,
                               json.loads(Path(args.expected_targets).read_text())),
                         sort_keys=True, separators=(',', ':')))
        return 0
    except (ValueError, KeyError, TypeError) as error:
        print('recovery request refused: ' + type(error).__name__, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
