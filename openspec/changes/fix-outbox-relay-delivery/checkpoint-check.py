"""Read-only bounded checkpoint checks; run from the repository root."""
import re
import json
import hashlib
from datetime import datetime
import subprocess
from pathlib import Path

change = Path('openspec/changes/fix-outbox-relay-delivery')
base = 'a395294d89933c96354ab38512609b1d08178a39'
member = '7ba7b59d0beeb17f35566aa36f1f989bc14ab618'
# Keep the original member-diff base for provenance; scope against reviewed develop.
scope_base = 'eff1bd491e5ac03d76248430652f09997cba9dbc'
reviewed_core = '8e13b47d7bbba46ab3e611a778fdb1aeef7b5c69'

def git(*args):
    return subprocess.check_output(['git', *args], text=True).splitlines()

files = list(change.rglob('*.md')) + list(Path('pkg/outbox').rglob('*.md'))
links = 0
for p in files:
    body = p.read_text()
    for target in re.findall(r'\]\(([^)]+)\)', body):
        if '://' in target:
            continue
        name, separator, anchor = target.partition('#')
        q = (p.parent / name).resolve() if name else p
        assert q.exists(), (p, target)
        if separator:
            headings = re.findall(r'^#{1,6} (.+)$', q.read_text(), re.M)
            assert anchor in [re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-') for h in headings], (p, target)
        links += 1
    for table in re.findall(r'(?:^ *\|.*\n)+', body, re.M):
        rows = table.strip().splitlines()
        assert len(rows) > 1 and len({len(x.split('|')) for x in rows}) == 1, (p, rows)
        assert re.match(r'^\|[- :|]+\|$', rows[1]), (p, rows)

tasks = (change / 'tasks.md').read_text()
marks = re.findall(r'^- \[([ x])\] (\d+\.\d+) ', tasks, re.M)
assert len(marks) == 13
assert {n for state, n in marks if state == 'x'} == {'1.1', '1.2', '1.3', '1.4'}
scenarios = []
for p in (change / 'specs').rglob('spec.md'):
    scenarios += re.findall(r'^#### Scenario: (.+)$', p.read_text(), re.M)
assert len(scenarios) == 36
for scenario in scenarios:
    assert '| ' + scenario + ' |' in tasks, scenario
assert len((change / 'progress.md').read_text().splitlines()) < 40

# Task 1.3 may be checked only with one non-skipped, bounded, cleaned-up execution.
evidence = change / 'evidence/postgres-20261206T111012Z'
for name, digest in json.loads((evidence / 'sha256.json').read_text()).items():
    assert hashlib.sha256((evidence / name).read_bytes()).hexdigest() == digest, name
for name in ['up', 'down', 'db-logs']:
    raw_output = json.loads((evidence / (name + '.json')).read_text())
    assert hashlib.sha256(raw_output['text'].encode('utf-8')).hexdigest() == raw_output['raw_sha256']
run = json.loads((evidence / 'result.json').read_text())
assert run['status'] == 'PASS' and run['source'] == 'f2b46a3a524d3dc0a07118cf31277d36c70ad352'
assert run['fixture_start_commands'] == 1 and run['test_started'] and run['within_window']
assert run['elapsed_seconds'] < 600 and run['cleanup_verified'] and run['owned_port_closed']
assert run['lock']['released'] and not run['activity']['conflicts']
assert not run['test_skips'] and not run['test_failures']
expected_tests = re.findall(r'^func (TestPostgres\w+)\(', Path('pkg/outbox/postgres/store_integration_test.go').read_text(), re.M)
assert len(expected_tests) == 11 and set(run['test_passes']) == set(expected_tests)
output = (evidence / 'tests.txt').read_text()
assert len(re.findall(r'^--- PASS: TestPostgres', output, re.M)) == 11
assert '--- SKIP:' not in output and '--- FAIL:' not in output and '\nPASS\n' in output
limits = json.loads((evidence / 'test-limits.json').read_text())
quota, period = limits['cpu.max'].split()
assert quota != 'max' and int(quota) <= int(period)
assert limits['memory.max'] == '268435456' and limits['memory.swap.max'] == '0'
db = json.loads((evidence / 'database-limits.json').read_text())
assert db['project'] == run['project'] and db['RestartCount'] == 0
assert db['HostConfig']['NanoCpus'] == 1000000000 and db['HostConfig']['Memory'] == 536870912
assert db['HostConfig']['RestartPolicy']['Name'] == 'no' and not db['HostConfig']['Privileged']
assert 'size=256m' in db['HostConfig']['Tmpfs']['/var/lib/postgresql/data']
assert db['Ports']['5432/tcp'][0]['HostIp'] == '127.0.0.1'
assert 'm113_outbox_fixture|M1-13 disposable isolated fixture' in (evidence / 'ready-2.txt').read_text()
cleanup = json.loads((evidence / 'post-cleanup.json').read_text())
assert cleanup['coordinated_lock_released'] and cleanup['coordinated_lock_reacquired'] and cleanup['owned_port_closed']
assert all(v in ([], 'inactive') for v in cleanup['resources'].values())
assert datetime.fromisoformat(run['window'][0]) <= datetime.fromisoformat(run['started_utc'])
assert datetime.fromisoformat(run['ended_utc']) <= datetime.fromisoformat(run['window'][1])
assert datetime.fromisoformat(cleanup['verified_utc']) <= datetime.fromisoformat(run['window'][1])
assert (datetime.fromisoformat(cleanup['verified_utc']) - datetime.fromisoformat(run['started_utc'])).total_seconds() < 600
provenance = json.loads((evidence / 'provenance.json').read_text())
assert 'go1.25.8' in provenance['binary_go_version']
for field, path in [('schema_sha256', 'pkg/outbox/postgres/testdata/schema.sql'),
                    ('test_source_sha256', 'pkg/outbox/postgres/store_integration_test.go')]:
    assert provenance[field] == hashlib.sha256(Path(path).read_bytes()).hexdigest()

matrix = (change / 'integration.md').read_text()
changed = set(git('diff', '--name-only', base + '...' + member))
rows = re.findall(r'^\| `([^`]+)` \| (YES|NO)', matrix.split('## Protected dependencies', 1)[0], re.M)
assert len(rows) == 22 and sum(flag == 'YES' for _, flag in rows) == 10
for p, flag in rows:
    assert (p in changed) == (flag == 'YES'), p
protected = re.findall(r'^\| `([^`]+)` \|', matrix.split('## Protected dependencies', 1)[1], re.M)
assert len(protected) == 15 and all(p in changed for p in protected)
assert not any(p.startswith('pkg/outbox/') for p in changed)
assert not git('diff', '--name-only', '491862d485803f103529bf4b34abf0067f9fdbce..' + member,
               '--', 'pkg', 'services/submission', 'workers/judge')
assert git('merge-base', scope_base, 'HEAD') == [scope_base]
assert not git('diff', '--name-only', reviewed_core, 'HEAD', '--', 'pkg/outbox')
paths = set(git('diff', '--name-only', scope_base)) | set(git('ls-files', '--others', '--exclude-standard'))
assert all(p.startswith(str(change) + '/') or p.startswith('pkg/outbox/') for p in paths), paths
print(f'PASS: {len(files)} Markdown files, {links} local links, tables, 4/13 completed tasks, '
      '36 mapped scenarios, 10 direct + 15 protected overlaps, zero shared-code overlap, reviewed outbox tree unchanged, bounded scope; eleven PostgreSQL PASS with limits/cleanup evidence')
