#!/usr/bin/env python3
"""Second targeted repair: attach to the live original owner; never create nodes."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
from native_support import Fixture
from native_evidence import PHASES,identity,read_pass,receipt
from native_resume import same_process,recover_receipts
from native_diagnostics import capture
from native_deadline import request_with_deadline,until_status
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--attachment',type=Path,required=True);p.add_argument('--browser-module',required=True);p.add_argument('--browser-executable',required=True);a=p.parse_args()
root=a.output;attached=json.loads(a.attachment.read_text());owner=attached['owner'];handoff=root/'stack/healthy-cluster.json'
assert same_process(owner),'Original owner identity required'
assert not (root/'prerequisites.json').exists() and not (root/'stack/resource-start.json').exists() and not (root/'stack/abort-validation').exists(),'Resource gate must still be closed'
meta=json.loads(handoff.read_text());assert meta==attached['fixture'];fixture=identity(meta)
f=Fixture(handoff,root/'continuation-identity');assert f.ready(['alloy','victorialogs','prometheus','grafana'])
phases=recover_receipts(root,fixture,sys.executable);children=[];streams=[];timeline=[];result=dict(status='RUNNING',fixture=fixture,targeted_repairs_used=2,owner_exit_code=None,orphan_collector_exit_code=None)
env=dict(os.environ,M014_NATIVE_DIAGNOSTIC='1',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(Path(__file__).resolve().parents[2]/'infra/azure/lifecycle'))
public=root/'operator/public.json';operator=json.loads(public.read_text());directory=Path(operator['cert_directory'])
def process(command,filename,extra=None):
    stream=(root/filename).open('x');streams.append(stream);child=subprocess.Popen(command,env=dict(env,**(extra or {})),stdout=stream,stderr=subprocess.STDOUT,start_new_session=True);children.append(child);return child

def login(deadline=None):
    command=['curl','--noproxy','*','-sS','--cacert',str(directory/'operator-ca.crt'),'--cert',str(directory/'certificate.crt'),'--key',str(directory/'certificate.key'),'--resolve',operator['host']+':443:'+operator['node_ip'],'--output','/dev/null','--write-out','%{http_code}','https://'+operator['host']+'/login']
    return request_with_deadline(command,timeline,subprocess.run,deadline=deadline)

def node_phase(mode,filename):
    command=['docker','--context','default','exec','-e','M014_NATIVE_STACK=1',f.c.nodes['app'],'python3','-B','/src/tools/observability/native-lifecycle-node.py',mode]
    return process(command,filename)
try:
    # Every prerequisite was observed on these exact retained nodes. Nothing
    # completed is rerun and no unavailable exit status is invented.
    (root/'continuation-recovered-receipts.json').write_text(json.dumps(dict(fixture=fixture,phases=phases),indent=2)+'\n')
    f.control('grant',seconds=60);until_status(login,200,timeout=5)
    retire=node_phase('retire','continuation-lifecycle-retire.json');until_status(login,403,timeout=3)
    assert retire.wait(timeout=90)==0,'Native retirement failed'
    read_pass(root/'continuation-lifecycle-retire.json')
    for source in ['auth-service','submission-service','judge-worker']:assert f.http('source','/health',source=source)==''
    resume=node_phase('resume','continuation-lifecycle-resume.json');assert resume.wait(timeout=30)==0
    read_pass(root/'continuation-lifecycle-resume.json')
    f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'retained exact monitoring components',120)
    f.wait(lambda:f.control('status')['monitoring']=='ready','current production-adapted monitoring evidence',30)
    query=json.loads(f.c.exec('app','python3','-B','/src/tools/observability/native-query-fixture.py'));assert query['status']=='PASS'
    path=root/'continuation-lifecycle-result.json';path.write_text(json.dumps(dict(status='PASS',retire=read_pass(root/'continuation-lifecycle-retire.json'),resume=read_pass(root/'continuation-lifecycle-resume.json'),query=query)))
    phases['native-lifecycle-rollback']=receipt(root,fixture,'native-lifecycle-rollback',['native-lifecycle-node.py','retire','resume'],[path],time.monotonic())
    for source in ['auth-service','problem-service','submission-service','judge-worker','envoy']:
        state=f.source(source,Samples=0,Burst=1,FailObservations=False);assert state['samples']==0 and state['burst']==1 and state['failed_observations'] is False
    assert f.ready(['alloy','victorialogs','prometheus','grafana'])
    state=json.loads(f.c.exec('app','env','M014_NATIVE_STACK=1','python3','-B','/src/tools/observability/native-resource-node.py',timeout=30))
    assert state['storage']['plugin_bytes']==237485520 and state['storage']['parent_free']>=8589934592
    state['status']='PASS';path=root/'continuation-resource-state.json';path.write_text(json.dumps(state))
    phases['resource-state']=receipt(root,fixture,'resource-state',['native-resource-node.py'],[path,root/'app-effective-kubelet.json',root/'judge-effective-kubelet.json'],time.monotonic())
    browser=process(['node',str(Path(__file__).with_name('native-operator-browser.mjs')),a.browser_module,a.browser_executable,str(public),str(root/'resource-browser'),str(root/'stack')],'continuation-resource-browser-console.txt',dict(NODE_EXTRA_CA_CERTS=str(directory/'operator-ca.crt')))
    end=time.monotonic()+60
    while not (root/'stack/resource-browser-ready.json').exists():
        assert browser.poll() is None and same_process(owner),'Browser or original owner exited before resource gate'
        assert time.monotonic()<end,'Authenticated Editor readiness deadline'
        time.sleep(.25)
    ready=read_pass(root/'stack/resource-browser-ready.json');assert ready['fixture']==fixture and ready['role']=='Editor' and ready['isGrafanaAdmin'] is False
    assert set(phases)==set(PHASES)
    manifest=dict(status='PASS',fixture=fixture,phases=phases,browser_ready_sha256=hashlib.sha256((root/'stack/resource-browser-ready.json').read_bytes()).hexdigest(),continuation='second targeted fixture-only repair; original interruption retained; recovered exit codes unavailable')
    temp=root/'prerequisites.next';temp.write_text(json.dumps(manifest,indent=2)+'\n');temp.replace(root/'prerequisites.json')
    print('CONTINUATION_RESOURCE_GATE_OPEN',flush=True)
    while same_process(owner):
        assert browser.poll() in [None,0],'Resource browser failed'
        time.sleep(.5)
    assert browser.wait(timeout=30)==0
    resource=read_pass(root/'stack/resource-result.json');result.update(status='PASS',resource=resource,owner_exited=True)
except BaseException as error:
    result.update(status='BLOCKED',error=type(error).__name__+': '+str(error))
    capture(f.c,root)
    (root/'stack/abort-validation').touch()
    raise
finally:
    (root/'continuation-request-timeline.json').write_text(json.dumps(timeline,indent=2)+'\n')
    for child in children:
        if child.poll() is None:os.killpg(child.pid,signal.SIGTERM)
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait(timeout=5)
    end=time.monotonic()+60
    while same_process(owner) and time.monotonic()<end:time.sleep(.25)
    for stream in streams:stream.close()
    (root/'continuation-result.json').write_text(json.dumps(result,indent=2)+'\n')
