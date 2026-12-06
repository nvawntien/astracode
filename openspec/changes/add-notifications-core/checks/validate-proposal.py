#!/usr/bin/env python3
"""Offline proposal checks only; never imports or exercises Notification runtime."""
from pathlib import Path
import collections, copy, json, re, subprocess
import yaml
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate

change = Path(__file__).resolve().parents[1]
root = change.parents[2]
api = yaml.safe_load((change/'contracts/notification.openapi.yaml').read_text())
validate(api)
assert api['x-planning-only'] is True
ops = [op for methods in api['paths'].values() for op in methods.values()]
assert len(ops) == len({x['operationId'] for x in ops}) == 5
examples = 0
for op in ops:
    assert op['x-owner']=='Notification' and op['x-compatibility'].startswith('NON-BREAKING')
    assert {'positive','negative'} <= op['x-request-examples'].keys()
    for response in op['responses'].values():
        for content in response.get('content',{}).values():
            if 'example' not in content or '$ref' not in content['schema']: continue
            schema = {**api, '$ref': content['schema']['$ref']}
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(content['example'])
            examples += 1
    if 'requestBody' in op:
        c=op['requestBody']['content']['application/json']
        validator=Draft202012Validator({**api,'$ref':c['schema']['$ref']},format_checker=FormatChecker())
        validator.validate(c['example'])
        assert list(validator.iter_errors(op['x-request-examples']['negative']['body']))
        examples += 1
cross_api=yaml.safe_load((change/'contracts/problem-moderation.openapi.yaml').read_text())
validate(cross_api)
assert cross_api['x-planning-only'] and cross_api['x-owning-milestone']=='M1-07/M1-08'
for methods in cross_api['paths'].values():
    for cross_op in methods.values():
        assert cross_op['x-owner']=='Problem'
        for response in cross_op['responses'].values():
            for content in response.get('content',{}).values():
                if 'example' in content:
                    Draft202012Validator({**cross_api,'$ref':content['schema']['$ref']},format_checker=FormatChecker()).validate(content['example'])
                    examples+=1
assert sum(len(re.findall(r'\brpc\s+\w+',p.read_text())) for p in (change/'contracts/proto').rglob('*.proto'))==6
notification = api['paths']['/api/v1/notifications']['get']['responses']['200']['content']['application/json']['example']['data']['items'][0]
v=Draft202012Validator({**api,'$ref':'#/components/schemas/Notification'},format_checker=FormatChecker())
for field,value in [('reference',{'contest_id':'11111111-1111-4111-8111-111111111111','schedule_revision':'1','starts_at':'2026-12-06T02:00:00Z'}),('reason_category','unsafe free text')]:
    bad=copy.deepcopy(notification);bad[field]=value
    assert list(v.iter_errors(bad)), field+' mismatch should fail'
bad=copy.deepcopy(notification);bad.pop('reason_category');assert list(v.iter_errors(bad))
assert notification['reference']['subject']=='9223372036854775807' # no Number conversion
cases=json.loads((change/'contracts/api-cases.json').read_text())
assert len(cases['cases'])==10 and cases['planning_only']
assert {c['operation'] for c in cases['cases']} <= {o['operationId'] for o in ops}|{'all'}

text=(change/'tasks.md').read_text()
ids=re.findall(r'^- \[ \] \d+\.\d+ (T\d\d)\b',text,re.M)
assert len(ids)==len(set(ids))==14 and not re.search(r'^- \[[xX]\]',text,re.M)
cards=(change/'contributors.md').read_text()
assert set(re.findall(r'^### (T\d\d)$',cards,re.M))==set(ids)
blocks=re.split(r'^### (T\d\d)\s*$',cards,flags=re.M)
deps={}
for i in range(1,len(blocks),2):
    task,body=blocks[i:i+2]
    line=re.search(r'\*\*Prerequisites:\*\* ([^\n]+)',body).group(1)
    deps[task]=set(re.findall(r'\bT\d\d\b',line))
    for field in ['Objective / why','Requirements/contracts','Role / wave','Owned files','Shared files','Required behavior/deliverables','Positive, negative, authorization and concurrency tests','Verification','External dependencies','Done/evidence/PR/non-goals/gap handling']:
        assert '**'+field+':**' in body,(task,field)
assert set(deps)==set(ids) and all(d<=set(ids) for d in deps.values())
order=[];waiting={k:set(v) for k,v in deps.items()}
while waiting:
    ready=sorted(k for k,d in waiting.items() if not d)
    assert ready,'Cyclic task dependency'
    order+=ready
    for task in ready:waiting.pop(task)
    for d in waiting.values():d.difference_update(ready)
dag=re.search(r'```mermaid\n(.*?)```',cards,re.S).group(1)
edges=set()
for line in dag.splitlines():
    chain=re.findall(r'\bT\d\d\b',line)
    edges.update(zip(chain,chain[1:]))
assert edges=={(d,k) for k,ds in deps.items() for d in ds},'DAG/card prerequisites differ'
requirements={};scenarios=0
for capability,old_count,added in [('notification',13,9),('realtime-updates',17,3)]:
    delta=(change/'specs'/capability/'spec.md').read_text()
    names=re.findall(r'^### Requirement: (.+)$',delta,re.M)
    assert len(names)==added
    assert len(re.findall(r'^### Requirement:',(root/'openspec/specs'/capability/'spec.md').read_text(),re.M))==old_count
    assert old_count+added<=25
    for block in re.split(r'^### Requirement: ',delta,flags=re.M)[1:]:
        assert 'SHALL' in block and '#### Scenario:' in block
        assert '- **WHEN**' in block and '- **THEN**' in block
        requirements[block.splitlines()[0]]=True
    scenarios+=len(re.findall(r'^#### Scenario:',delta,re.M))
assert scenarios==37
coverage=(change/'verification.md').read_text()
assert all(re.match(r'((?:NC-\d\d)|(?:NTF-RT\d\d))',name).group(1) in coverage for name in requirements)

# Validate affected Markdown only; unrelated historical baseline links are outside this proposal.
def anchors(path):
    seen=collections.Counter();result=set();fenced=False
    for line in path.read_text().splitlines():
        if re.match(r'^\s*(```|~~~)',line):fenced=not fenced;continue
        if fenced:continue
        m=re.match(r'^#{1,6}\s+(.+?)\s*#*$',line)
        if not m:continue
        slug=re.sub(r'[^\w -]','',re.sub(r'<[^>]*>','',m[1]).lower()).replace(' ','-')
        n=seen[slug];seen[slug]+=1;result.add(slug+('-'+str(n) if n else ''))
    return result
links=0
for p in change.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if '://' in target or target.startswith('mailto:'):continue
        filename,_,fragment=target.partition('#')
        q=(p.parent/filename).resolve() if filename else p
        assert q.exists(),f'{p.relative_to(root)}: missing {target}'
        if fragment and q.is_file() and q.suffix=='.md':assert fragment in anchors(q),f'{p.relative_to(root)}: missing anchor {target}'
        links+=1
baseline='0855e6bb8cf66af1484294952048c0170c427dc7'
assert not subprocess.check_output(['git','diff',baseline,'--','docs/architecture/adr','docs/architecture/contracts/events','openspec/specs'],cwd=root,text=True)
assert subprocess.check_output(['git','rev-parse',baseline+':docs/architecture/contracts/events'],cwd=root,text=True).strip()=='04adcd3f47fdf0f066a365d5def933c4c0200dec'
print(f'PASS: OpenAPI 3.1, 5 Notification + 1 coordinated Problem operations, {examples} response/request examples, typed negative fixtures; 6 private RPCs require separate protoc syntax check')
print(f'PASS: 14 unchecked tasks/cards, acyclic {len(edges)}-edge DAG, 12 requirements / {scenarios} scenarios, canonical totals 22/20')
print(f'PASS: {links} Markdown links/anchors; accepted ADRs, canonical specs and permanent event artifacts unchanged')
print('LIMIT: planning checks and existing 206 fixtures do not establish runtime, private server, quota or deployment readiness')
