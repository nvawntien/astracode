"""Read-only bounded checkpoint checks; run from the repository root."""
import re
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
assert {n for state, n in marks if state == 'x'} == {'1.1', '1.2', '1.4'}
scenarios = []
for p in (change / 'specs').rglob('spec.md'):
    scenarios += re.findall(r'^#### Scenario: (.+)$', p.read_text(), re.M)
assert len(scenarios) == 36
for scenario in scenarios:
    assert '| ' + scenario + ' |' in tasks, scenario
assert len((change / 'progress.md').read_text().splitlines()) < 40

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
print(f'PASS: {len(files)} Markdown files, {links} local links, tables, 3/13 completed tasks, '
      '36 mapped scenarios, 10 direct + 15 protected overlaps, zero shared-code overlap, reviewed outbox tree unchanged, bounded scope')
