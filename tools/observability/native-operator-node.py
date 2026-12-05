#!/usr/bin/env python3
"""Disposable operator authority. Real journal/RPC/lease; synthetic prior core verification.

No canonical receipt, VM window or live ingress authorization is created.
"""
from datetime import datetime,timedelta,timezone
import hashlib,json,os,pwd,subprocess,sys,threading,time,uuid
from pathlib import Path
if not Path('/.dockerenv').exists() or os.environ.get('M014_NATIVE_STACK')!='1':raise SystemExit('Disposable native fixture only')
sys.path.insert(0,'/src/infra/azure/lifecycle')
from activation_record import Journal,V2
from activation_client import ActivationClient
from edge_lease import serve
from configuration import MONITORING,mounted_config
import local_rpc,observer_proxy,telemetry_storage as storage

STATE='/run/astracode/native-operator-state.sock'
CONTROL='/run/astracode/native-operator-control.sock'
if sys.argv[1]=='edge':
 import operator_access
 check=operator_access.permitted
 def audit(value,headers,peer,now=None):
  accepted=check(value,headers,peer,now)
  cert=operator_access.certificate_fingerprint(headers)
  print(json.dumps(dict(accepted=accepted,peer=peer,scope=value.get('observability_operator'),peer_matches=peer in value.get('peers',[]),certificate_parsed=bool(cert),certificate_matches=cert in value.get('fingerprints',[]),host=headers.get('X-Forwarded-Host'),proto=headers.get('X-Forwarded-Proto'),method=headers.get('X-Forwarded-Method'),uri=headers.get('X-Forwarded-Uri'),client=headers.get('X-Forwarded-For'))),flush=True)
  return accepted
 operator_access.permitted=audit
 address=Path('/etc/astracode/bootstrap-network').read_text().split()[1]
 serve(address,lambda:ActivationClient(STATE,timeout=1),lambda:ActivationClient(STATE,timeout=1))
 raise SystemExit()

def cri(*args):return json.loads(subprocess.check_output(['/bin/crictl',*args],stderr=subprocess.PIPE,timeout=6))

def observe():
 expected=json.loads(Path('/fixture/expected-monitoring.json').read_text())
 rows=[]
 for item in cri('ps','-o','json')['containers']:
  name=item['metadata']['name']
  if name not in MONITORING or item['labels'].get('io.kubernetes.pod.namespace')!='astracode-app':continue
  detail=cri('inspect','-o','json',item['id']);uid=item['labels']['io.kubernetes.pod.uid']
  rows.append(dict(workload=name,uid=uid,container=item['id'],image=item['image']['userSpecifiedImage'],config=mounted_config(name,uid,detail['status']['mounts']),pid_namespace=os.readlink('/proc/'+str(detail['info']['pid'])+'/ns/pid')))
 return dict(app=dict(epoch=Path('/run/astracode/epoch').read_text().strip(),telemetry=dict(mount=storage.current_attestation(),containers=rows),operator_proxy=observer_proxy.observe(cri)),judge=dict(epoch=Path('/fixture/judge-epoch').read_text().strip()))

now=datetime.now(timezone.utc);generation=str(uuid.uuid4());ticket=str(uuid.uuid4());session=str(uuid.uuid4())
expected=json.loads(Path('/fixture/expected-monitoring.json').read_text())
# The prior verified core record is an explicit offline precondition, while
# current monitoring/peer observations and all access enforcement are native.
release='sha256:'+hashlib.sha256(json.dumps(expected,sort_keys=True).encode()).hexdigest()
directory=Path('/srv/astracode/data/native-operator');directory.mkdir(mode=0o700)
journal=Journal(directory,'s3',{},None,observe)
journal.generation=generation
request=dict(id=ticket,release=release,session=generation,environment='s3',app_epoch='synthetic-app-epoch',judge_epoch='synthetic-judge-epoch',deadline=(now+timedelta(hours=2)).isoformat())
state=dict(phase='ready',generation=generation,epochs=dict(app=request['app_epoch'],judge=request['judge_epoch']),expires=request['deadline'],heartbeat=now.isoformat(),app_seen=now.isoformat(),contest=False,tester_open=True,in_flight=None,last_verified=release,clean_drain=False,submission_uid=None,verified_releases={},operation=dict(request=request,phase='verified',run='native-fixture',monitoring='pending',expected=dict(release_format=V2,images=expected['images'],workloads=expected['workloads'])))
journal.save(state)
certificate=Path('/fixture/operator/certificate.der').read_bytes();fingerprint=hashlib.sha256(certificate).hexdigest()
roster=Path('/etc/astracode/observability-operators.json');roster.write_text(json.dumps(dict(fingerprints=[fingerprint])));roster.chmod(0o640)

def grant(seconds=60):
 journal.revoke_operator('native-fixture',session)
 return journal.grant_operator('native-fixture',ticket,release,session,(datetime.now(timezone.utc)+timedelta(seconds=seconds)).isoformat(),[fingerprint])

def mutate(kind):
 with journal.lock:
  value=journal.read()
  if kind=='release':value['last_verified']='sha256:'+'0'*64
  elif kind=='restore':value['last_verified']=release
  elif kind=='close':value['phase']='draining'
  elif kind=='window':value['expires']=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
  else:raise ValueError('unknown native negative fixture')
  journal.save(value)
 return dict(changed=kind)

def fixture_operation():
 # Each destructive binding/lifecycle negative ends its operation. A new
 # synthetic prior-core precondition is explicit, with a new ticket/session;
 # it never makes a retired or stale grant valid again.
 global ticket,session
 with journal.lock:
  ticket=str(uuid.uuid4());session=str(uuid.uuid4())
  value=json.loads(json.dumps(state));value['operation']['request']['id']=ticket
  value['epochs']={role:observe()[role]['epoch'] for role in ['app','judge']}
  value['operation']['request'].update(app_epoch=value['epochs']['app'],judge_epoch=value['epochs']['judge'])
  value['operation']['expected']=dict(release_format=V2,images=expected['images'],workloads=expected['workloads'])
  journal.save(value)
 return dict(operation=ticket,scope='new synthetic prior verified core precondition; no live authority')

ordinary=dict(tester=True,smoke=False)
def tester_snapshot():
 return dict(**ordinary,until=(datetime.now(timezone.utc)+timedelta(seconds=2)).isoformat())
def ordinary_scope(tester,smoke):
 if type(tester)!=bool or type(smoke)!=bool:raise ValueError('fixture booleans required')
 ordinary.update(tester=tester,smoke=smoke)
 return dict(**ordinary)

def watcher():
 while True:
  try:
   views=observe();journal.observe_current(**views)
   with journal.lock:
    value=journal.read();value.update(heartbeat=datetime.now(timezone.utc).isoformat(),app_seen=datetime.now(timezone.utc).isoformat());journal.save(value)
   if journal.read()['operation']['monitoring']=='pending':journal.act('monitoring',operation=ticket,status='ready')
  except Exception as error:print('Native observation unavailable:',type(error).__name__,flush=True)
  time.sleep(.5)
threading.Thread(target=watcher,daemon=True).start()
threading.Thread(target=local_rpc.serve,args=(STATE,'astra-poller',dict(operator=lambda:journal.act('operator'),tester=tester_snapshot)),daemon=True).start()
Path('/fixture/operator/public-session.json').write_text(json.dumps(dict(operation=ticket,release=release,scope='synthetic prior verified core; actual journal, current telemetry/Traefik CRI and RPC enforcement')))
local_rpc.serve(CONTROL,0,dict(grant=grant,revoke=lambda:journal.revoke_operator('native-fixture',session),mutate=mutate,fixture_operation=fixture_operation,ordinary=ordinary_scope,retire=lambda:journal.act('monitoring',operation=ticket,status='retired'),status=lambda:dict(monitoring=journal.read()['operation']['monitoring'],proxy=journal.observations['app'].get('operator_proxy') if journal.observations else None)))
