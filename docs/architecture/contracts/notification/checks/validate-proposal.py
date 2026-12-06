#!/usr/bin/env python3
"""Offline planning audit; models/fixtures are not runtime acceptance evidence."""
from pathlib import Path
import collections,copy,hashlib,json,re,tempfile
import yaml
from jsonschema import Draft202012Validator,FormatChecker
from openapi_spec_validator import validate

contracts=Path(__file__).resolve().parents[1]
root=contracts.parents[3]
program=root/'docs/architecture/notification'
ledger=json.loads((program/'ledger.json').read_text())

def location(base,change_id):
    active=base/change_id
    archived=list((base/'archive').glob('*-'+change_id))
    assert not(active.exists() and archived), 'Both active and archived: '+change_id
    if active.exists():return active
    assert len(archived)==1, 'Missing/ambiguous child: '+change_id
    return archived[0]
def blocks(text):
    return {b.splitlines()[0].strip():('### Requirement: '+b.strip()).strip() for b in re.split(r'^### Requirement: ',text,flags=re.M)[1:]}
def digest(value):return hashlib.sha256(value).hexdigest()

# Existing OpenAPI framework: validate both documents and every request/response example.
api=yaml.safe_load((contracts/'notification.openapi.yaml').read_text())
validate(api)
ops=[o for m in api['paths'].values() for o in m.values()]
assert len(ops)==5 and len({o['operationId'] for o in ops})==5 and api['x-planning-only']
examples=0
for filename,owner in [('notification.openapi.yaml','Notification'),('problem-moderation.openapi.yaml','Problem')]:
    doc=yaml.safe_load((contracts/filename).read_text());validate(doc);assert doc['x-planning-only']
    for methods in doc['paths'].values():
        for op in methods.values():
            assert op['x-owner']==owner and op['x-compatibility'].startswith('NON-BREAKING')
            assert {'positive','negative'} <= op['x-request-examples'].keys()
            if owner=='Notification':assert op['x-authorization-policy']=='docs/architecture/notification/authorization.md'
            for response in op['responses'].values():
                for content in response.get('content',{}).values():
                    if 'example' in content and '$ref' in content['schema']:
                        Draft202012Validator({**doc,'$ref':content['schema']['$ref']},format_checker=FormatChecker()).validate(content['example']);examples+=1
            if 'requestBody' in op:
                c=op['requestBody']['content']['application/json'];v=Draft202012Validator({**doc,'$ref':c['schema']['$ref']},format_checker=FormatChecker())
                v.validate(c['example']);assert list(v.iter_errors(op['x-request-examples']['negative']['body']));examples+=1
for name in ['InboxPage','UnreadCount','ReadState']:
    assert {'unread_count','version'}<=set(api['components']['schemas'][name]['required'])
item=api['paths']['/api/v1/notifications']['get']['responses']['200']['content']['application/json']['example']['data']['items'][0]
v=Draft202012Validator({**api,'$ref':'#/components/schemas/Notification'},format_checker=FormatChecker())
for key,value in [('reason_category','unsafe free text'),('reference',{'contest_id':'11111111-1111-4111-8111-111111111111','schedule_revision':'1','starts_at':'2026-12-06T02:00:00Z'})]:
    bad=copy.deepcopy(item);bad[key]=value;assert list(v.iter_errors(bad))
assert item['reference']['subject']=='9223372036854775807'
cases=json.loads((contracts/'api-cases.json').read_text());assert cases['planning_only'] and len(cases['cases'])==14
assert {c['operation'] for c in cases['cases']}<={o['operationId'] for o in ops}|{'all'}
claims_schema=json.loads((contracts/'ticket-claims.schema.json').read_text());Draft202012Validator.check_schema(claims_schema)
claims={'iss':'astracode/notification-service','aud':'notification-stream','purpose':'notification_stream','sub':'11111111-1111-4111-8111-111111111111','role':'moderator','session_iat':100,'session_exp':230,'iat':200,'exp':230}
cv=Draft202012Validator(claims_schema,format_checker=FormatChecker());cv.validate(claims)
for key,value in [('purpose','submission_stream'),('sub','not-a-uuid'),('role','contributor')]:
    bad={**claims,key:value};assert list(cv.iter_errors(bad))
fixtures=json.loads((contracts/'refinement-cases.json').read_text());assert fixtures['planning_only']
a=fixtures['policy_cases'][0];assert a['session_iat']<=a['cutoff']<a['ticket_iat'] and a['expected']=='revoked'
a=fixtures['policy_cases'][1];assert min(a['ticket_iat']+60,a['session_exp'])==a['expected_ticket_exp']
for c in fixtures['version_cases']:
    if 'arrival_versions' in c:
        seen=-1;accepted=[]
        for value in c['arrival_versions']:
            if int(value)>seen:accepted.append(value);seen=int(value)
        assert accepted==c['accepted_versions']
    else:assert c['first_read_at']==c['retry_read_at'] and c['retry_version']==c['after_insert_version']
for c in fixtures['offset_cases']:
    if 'observed' not in c:continue
    prefix=None
    for off in c['observed']:
        if off not in c['durable']:break
        prefix=off+1
    assert prefix==c['expected_commit_next']
assert len(fixtures['native_recovery_cases'])==4 and len(fixtures['digest_cases'])==3
protos=list((contracts/'proto').rglob('*.proto'));assert len(protos)==4
assert sum(len(re.findall(r'\brpc\s+\w+',p.read_text())) for p in protos)==6
proto=(contracts/'proto/contest/v1/reminder_authorization.proto').read_text()
assert 'rpc ResolveReminderAttempt(ResolveReminderAttemptRequest) returns (ReminderAttemptState)' in proto
assert 'message ReminderOutcomeEvidence' in proto and 'int64 outcome_revision' in proto
assert 'ReminderAttemptState state = 1' in proto
sets=json.loads((contracts/'contract-sets.json').read_text());assert sets['planning_only']
for s in sets['sets']:
    assert all((contracts/p).is_file() for p in s['artifacts'])
assert 'directory' not in (contracts/'proto/auth/v1/notification_recipient.proto').read_text().lower()

# Genuine executable child plans, unique delta ownership and acyclic dependency graph.
children=ledger['children'];assert len(children)==8
keys={c['key'] for c in children};assert len(keys)==8 and len({c['change_id'] for c in children})==8
pending={c['key']:set(c['prerequisites']) for c in children}
assert all(x<=keys for x in pending.values())
while pending:
    ready={k for k,d in pending.items() if not d};assert ready,'Cyclic child dependencies'
    pending={k:d-ready for k,d in pending.items() if k not in ready}
diagram=re.search(r'```mermaid\n(.*?)```',(program/'program.md').read_text(),re.S).group(1)
labels={'F':'foundation','A':'inbox','B':'moderation','C':'realtime','D':'email','E':'reminder','S':'smtp','I':'integration'}
diagram_edges={(labels[a],labels[b]) for a,b in re.findall(r'^\s*([FABCDEIS])(?:\[.*?\])?\s*-->\s*([FABCDEIS])',diagram,re.M)}
expected_edges={(p,c['key']) for c in children for p in c['prerequisites']}
assert diagram_edges==expected_edges and len(expected_edges)==11,'Program diagram differs from ledger'
requirements={};task_ids=[];mdfiles=set(program.rglob('*.md'))|set(contracts.rglob('*.md'))
for child in children:
    change=location(root/'openspec/changes',child['change_id']);meta=yaml.safe_load((change/'.openspec.yaml').read_text())
    assert bool(meta.get('skip_specs',False))==child['skip_specs']
    assert child['pr_base']=='develop' and child['owner_role'] and child['gate1']=='pending' and child['gate2']=='pending'
    for field in ['gate1','gate2','merge','staging','archive','activation']:assert child['lifecycle'][field]
    for f in ['proposal.md','design.md','tasks.md','progress.md']:assert (change/f).is_file()
    assert len((change/'progress.md').read_text().splitlines())<=40
    tasktext=(change/'tasks.md').read_text();ids=re.findall(r'^- \[ \] \d+\.\d+ ([A-Z]\d\d)\b',tasktext,re.M)
    assert 5<=len(ids)<=15 and ids==[t['id'] for t in child['tasks']]
    assert not re.search(r'^- \[[xX]\]',tasktext,re.M)
    for t in child['tasks']:
        assert t['owned_files'] and t['acceptance'] and t['parent_cards'];task_ids.append(t['id'])
    owned=[]
    for delta in (change/'specs').rglob('spec.md'):
        for name,block in blocks(delta.read_text()).items():
            req=re.match(r'(NC-\d\d|NTF-RT\d\d)',name)[0]
            assert req not in requirements,'Duplicate delta '+req
            assert 'SHALL' in block and '#### Scenario:' in block and '- **WHEN**' in block and '- **THEN**' in block
            requirements[req]=(name,block);owned.append(req)
    assert set(owned)==set(child['requirement_ids'])
    assert not owned if child['skip_specs'] else bool(owned)
    mdfiles.update(change.rglob('*.md'))
assert len(task_ids)==len(set(task_ids))==52
assert len(requirements)==12
scenarios=sum(b.count('#### Scenario:') for n,b in requirements.values());assert scenarios==46
assert set(re.findall(r'^### (T\d\d)$',(program/'contributors.md').read_text(),re.M))==set(ledger['card_ids'])
assert {p for c in children for t in c['tasks'] for p in t['parent_cards']}==set(ledger['card_ids'])
f=ledger['foundation'];assert not f['published'] and all(f[x] is None for x in ['ready_commit','merge_commit','archive_commit','ci_evidence','staging_evidence'])
assert not ledger['governance']['general_staging_exemption']
assert next(c for c in children if c['key']=='foundation')['adapter_gates']==[]
with tempfile.TemporaryDirectory(prefix='m110-resolver-') as tmp:
    p=Path(tmp);(p/'probe').mkdir();assert location(p,'probe')==p/'probe'
    (p/'archive').mkdir();(p/'probe').rename(p/'archive/2099-01-01-probe');assert location(p,'probe')==p/'archive/2099-01-01-probe'

# Immutable baseline protects accepted sources, while permitting official future added-spec archives.
baseline=json.loads((contracts/'checks/source-baseline.json').read_text())
for group in ['event_files','accepted_adrs']:
    for name,expected in baseline[group].items():assert digest((root/name).read_bytes())==expected,'Accepted source changed: '+name
for capability,expected in baseline['canonical_requirements'].items():
    current=blocks((root/'openspec/specs'/capability/'spec.md').read_text())
    for name,h in expected.items():assert digest(current[name].encode())==h,'Accepted canonical requirement changed: '+name
assert '| Status | Proposed |' in (root/'docs/architecture/adr/0015-notification-moderator-directory.md').read_text()
mdfiles.add(root/'docs/architecture/adr/0015-notification-moderator-directory.md')
mdfiles.update([root/'docs/architecture/README.md',root/'docs/architecture/contracts/README.md'])
def anchors(path):
    seen=collections.Counter();result=set();fence=False
    for line in path.read_text().splitlines():
        if re.match(r'^\s*(```|~~~)',line):fence=not fence;continue
        if fence:continue
        m=re.match(r'^#{1,6}\s+(.+?)\s*#*$',line)
        if not m:continue
        slug=re.sub(r'[^\w -]','',re.sub(r'<[^>]*>','',m[1]).lower()).replace(' ','-');n=seen[slug];seen[slug]+=1;result.add(slug+('-'+str(n) if n else ''))
    return result
links=0
for p in mdfiles:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if '://' in target or target.startswith('mailto:'):continue
        filename,_,fragment=target.partition('#');q=(p.parent/filename).resolve() if filename else p
        assert q.exists(),f'{p.relative_to(root)}: missing {target}'
        if fragment and q.is_file() and q.suffix=='.md':assert fragment in anchors(q),f'{p.relative_to(root)}: missing anchor {target}'
        links+=1
print(f'PASS OpenAPI: 5 Notification + 1 Problem operations, {examples} examples, 14 API cases, shared claims/negative fixtures; four proto files/six RPCs (protoc separately)')
print(f'PASS plans: 8 children, 52 unchecked leaf tasks, 14 stable cards, acyclic 11-edge child DAG, 12 exclusive requirements/{scenarios} scenarios; active/archive resolver fixture')
print(f'PASS {len(mdfiles)} Markdown files/{links} local links+anchors; accepted event/ADR/canonical baselines unchanged; ADR0015 Proposed and F-READY unpublished')
print('LIMIT: fixture/model consistency is not runtime, owner-server, staging, physical fencing, capacity or managed readiness evidence')
