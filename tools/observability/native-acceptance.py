#!/usr/bin/env python3
"""One authorized fresh cluster, reused for all phases; never a retry loop."""
import argparse,copy,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from native_support import Fixture
from native_diagnostics import capture
from native_plan import stage_command,validate_phase_parsers
from native_preflight import verify
from native_evidence import identity,receipt,read_pass,PHASES
ROOT=Path(__file__).resolve().parents[2];TOOLS=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--node-image',required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--grafana-oci',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight',type=Path,required=True);p.add_argument('--browser-module',required=True);p.add_argument('--browser-executable',required=True);p.add_argument('--repair-window-seconds',type=int,default=0);a=p.parse_args()
assert 0<=a.repair_window_seconds<=600
# An existing directory can contain stale acceptance markers even when startup
# handoff happens to look healthy. Never reuse it for a new authorization.
if a.output.exists():raise ValueError('Fresh output directory required')
preflight=verify(a)
a.output.mkdir(parents=True,mode=0o700)
assert validate_phase_parsers()==9
assert Path('/dev/loop-control').exists() and Path('/sys/module/loop').exists(),'existing loop prerequisites required'
# This explicitly authorized entrypoint uses reuse in this process as well as
# child helpers. Keep both under the same existing fixture guard.
os.environ['M014_NATIVE_DIAGNOSTIC']='1'
env=dict(os.environ,M014_NATIVE_DIAGNOSTIC='1',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(ROOT/'infra/azure/lifecycle'))
repairs_used=0
children=[];streams=[];f=None;fixture=None;phases={};result=dict(checks={},scope='one fresh private native fixture; synthetic core workloads, actual monitoring controls')
def process(command,log,extra=None):
    stream=(a.output/log).open('w');streams.append(stream)
    item=subprocess.Popen(command,cwd=ROOT,env=dict(env,**(extra or {})),stdout=stream,stderr=subprocess.STDOUT,start_new_session=True);children.append(item);return item
def stage(name,script,*args):
    global repairs_used
    attempt=0
    while True:
        attempt+=1
        directory=a.output/(name if attempt==1 else name+'-attempt-'+str(attempt))
        command=stage_command(sys.executable,script,handoff,directory,*args)
        started=time.monotonic();item=process(command,directory.name+'-console.txt');code=item.wait()
        path=directory/('denials-result.json' if name=='operator-denials' else 'result.json')
        try:
            if code:raise RuntimeError('Native phase '+name+' failed: '+str(code))
            phases[name]=receipt(a.output,fixture,name,command,[path],started)
            result['checks'][name]='PASS';return
        except (RuntimeError,AssertionError,FileNotFoundError) as error:
            capture(f.c,a.output)
            failure=dict(status='BLOCKED',fixture=fixture,phase=name,attempt=attempt,command=command,error=str(error),resource_gate='CLOSED',script_sha256=hashlib.sha256((TOOLS/script).read_bytes()).hexdigest())
            (a.output/(directory.name+'-failure.json')).write_text(json.dumps(failure,indent=2)+'\n')
            repair=a.output/'repair-phase.json';end=time.monotonic()+a.repair_window_seconds
            print('PHASE_FAILED_DIAGNOSTICS_HELD',name,attempt,flush=True)
            if repairs_used>=2:raise RuntimeError('Two authorized targeted phase repairs already used')
            while time.monotonic()<end and not repair.exists():
                if (a.output/'stack/abort-validation').exists() or owner.poll() is not None:raise error
                time.sleep(.25)
            if not repair.exists():raise error
            request=json.loads(repair.read_text());repair.rename(a.output/(directory.name+'-repair.json'))
            assert request['fixture']==fixture and request['phase']==name and request['attempt']==attempt
            assert request['script_sha256']==hashlib.sha256((TOOLS/script).read_bytes()).hexdigest()
            assert validate_phase_parsers()==9
            repairs_used+=1;result['targeted_repairs_used']=repairs_used
def wait_for(check,description,timeout):
    end=time.monotonic()+timeout
    while not check():
        if owner.poll() is not None and not check():raise RuntimeError('Native owner exited during '+description)
        if time.monotonic()>end:raise RuntimeError('Timed out '+description)
        time.sleep(.25)
def curl_login():
    meta=json.loads(public.read_text());directory=Path(meta['cert_directory'])
    return subprocess.run(['curl','--noproxy','*','-sS','--max-time','5','--cacert',str(directory/'operator-ca.crt'),'--cert',str(directory/'certificate.crt'),'--key',str(directory/'certificate.key'),'--resolve',meta['host']+':443:'+meta['node_ip'],'--output','/dev/null','--write-out','%{http_code}','https://'+meta['host']+'/login'],capture_output=True,text=True).stdout
handoff=a.output/'stack/healthy-cluster.json';public=a.output/'operator/public.json';audit=a.output/'operator-audit.jsonl'
owner=process([sys.executable,'-B',str(TOOLS/'native-stack.py'),'--node-image',a.node_image,'--tools',str(a.tools),'--grafana-oci',str(a.grafana_oci),'--kustomize',str(a.tools/'kustomize'),'--output',str(a.output/'stack'),'--prerequisites',str(a.output/'prerequisites.json')],'stack-console.txt')
try:
    wait_for(handoff.exists,'four-component startup',360);f=Fixture(handoff,a.output/'initial-verification');fixture=identity(json.loads(handoff.read_text()));result['fixture']=fixture
    startup=a.output/'stack/source-startup.json';source_proof=read_pass(startup);assert source_proof['nodes']==f.c.nodes
    from native_sources import MODES
    assert set(source_proof['modes'])==set(MODES) and all(row['status']=='PASS' for row in source_proof['modes'].values())
    phases['source-startup']=receipt(a.output,fixture,'source-startup',['native_sources.verify_sources'],[startup],time.monotonic())
    for role in ['app','judge']:
        config=json.loads(f.c.kubectl('get','--raw=/api/v1/nodes/'+role+'/proxy/configz'))
        assert config['kubeletconfig']['containerLogMaxSize']=='5Mi' and config['kubeletconfig']['containerLogMaxFiles']==2
        (a.output/(role+'-effective-kubelet.json')).write_text(json.dumps(dict(status='PASS',configuration=config),indent=2)+'\n')
    production_expected=(f.work/'expected-monitoring.json').read_bytes()
    production_alloy=f.kube('get','deployment/alloy')
    stage('alloy-update','native-alloy-update.py');f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'all components after exact config change',120)
    stage('retirement-policy','native-retirement-policy.py');stage('security','native-security.py')
    for name in ['submission-service','judge-worker']:
        value=f.c.exec('app','python3','-B','/src/tools/observability/native-query-fixture.py','--service',name)
        mapping=a.output/(name+'-mapping.json');mapping.write_text(value+'\n');phases['mapping-'+name]=receipt(a.output,fixture,'mapping-'+name,['native-query-fixture.py','--service',name],[mapping],time.monotonic());(a.output/(name+'-query.json')).write_bytes((f.work/'native-query-result.json').read_bytes())
    # Return the immutable-revision test to the exact production bytes before
    # operator/lifecycle/resource acceptance, through the same approval order.
    (f.work/'expected-monitoring.next').write_bytes(production_expected);(f.work/'expected-monitoring.next').replace(f.work/'expected-monitoring.json')
    volumes=production_alloy['spec']['template']['spec']['volumes']
    for kind,target in [('podtemplate','approved-alloy'),('deployment','alloy')]:
        patch=dict(template=dict(spec=dict(volumes=volumes)))
        if kind=='deployment':patch=dict(spec=patch)
        f.c.kubectl('-n','astracode-app','patch',kind+'/'+target,'--type=merge','-p',json.dumps(patch))
    f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'restored exact production configuration',120)
    restored=f.kube('get','deployment/alloy')
    assert restored['spec']['template']['spec']['volumes']==volumes
    assert (f.work/'expected-monitoring.json').read_bytes()==production_expected
    uid=f.kube('get','pods','-l','app.kubernetes.io/name=alloy')['items'][0]['metadata']['uid']
    code="import sys,json;sys.path.insert(0,'/src/infra/azure/lifecycle');from configuration import mounted_config;import subprocess;rows=json.loads(subprocess.check_output(['/bin/crictl','ps','-o','json']))['containers'];row=next(x for x in rows if x['metadata']['name']=='alloy' and x['labels'].get('io.kubernetes.pod.uid')=="+repr(uid)+");detail=json.loads(subprocess.check_output(['/bin/crictl','inspect','-o','json',row['id']]));print(mounted_config('alloy',"+repr(uid)+",detail['status']['mounts']))"
    actual=f.c.exec('app','python3','-B','-c',code)
    assert actual==json.loads(production_expected)['workloads']['alloy'],'Exact production mounted Alloy config required'
    restored_path=a.output/'production-restored.json';restored_path.write_text(json.dumps(dict(status='PASS',mounted_digest=actual,volumes=volumes,expected_sha256=hashlib.sha256(production_expected).hexdigest())))
    phases['production-restored']=receipt(a.output,fixture,'production-restored',['production-mounted-config-reader'],[restored_path],time.monotonic())
    stage('operator','native-operator-setup.py','--crds',a.tools/'traefik-crds.yaml','--kustomize',a.tools/'kustomize')
    f.c.exec('judge','python3','-B','-c',"from pathlib import Path;Path('/run/astracode').mkdir(exist_ok=True);Path('/run/astracode/epoch').write_text('synthetic-judge-epoch\\n')")
    process(['docker','--context','default','exec','-e','M014_NATIVE_STACK=1',f.c.nodes['judge'],'python3','-B','/src/tools/observability/native-operator-node.py','judge-observer'],'judge-observer.txt')
    wait_for(lambda:(f.work/'judge-observation.json').exists(),'Judge original observations',5)
    process(['docker','--context','default','exec','-e','M014_NATIVE_STACK=1',f.c.nodes['app'],'python3','-B','/src/tools/observability/native-operator-node.py','authority'],'operator-authority.jsonl')
    f.wait(lambda:f.control('status')['monitoring']=='ready','production-adapted Journal monitoring ready',30)
    process(['docker','--context','default','exec','-u','astra-poller','-e','M014_NATIVE_STACK=1',f.c.nodes['app'],'python3','-B','/src/tools/observability/native-operator-node.py','edge'],'operator-audit.jsonl')
    f.control('grant',seconds=60);f.wait(lambda:curl_login()=='200','actual mTLS operator access',5)
    stage('operator-denials','native-operator-denials.py','--public',public,'--audit',audit)
    stage('host-firewall','native-host-firewall.py')
    stage('admitted','native-admitted.py','--public',public,'--audit',audit)
    browser_output=a.output/'browser';browser_output.mkdir()
    metadata=json.loads(public.read_text());ca=str(Path(metadata['cert_directory'])/'operator-ca.crt')
    browser=process(['node',str(TOOLS/'native-operator-browser.mjs'),a.browser_module,a.browser_executable,str(public),str(browser_output)],'browser-console.txt',dict(NODE_EXTRA_CA_CERTS=ca))
    stage('shared-listener','native-shared-listener.py','--public',public,'--browser-done',browser_output/'browser-result.json','--operator-audit',audit)
    assert browser.wait()==0,'Integrated browser failed'
    phases['browser']=receipt(a.output,fixture,'browser',browser.args,[browser_output/'browser-result.json'],time.monotonic());result['checks']['browser']='PASS'
    stage('collector','native-collector.py')
    f.control('grant',seconds=60);f.wait(lambda:curl_login()=='200','operator open before retirement',5)
    retire=process(['docker','--context','default','exec','-e','M014_NATIVE_STACK=1',f.c.nodes['app'],'python3','-B','/src/tools/observability/native-lifecycle-node.py','retire'],'lifecycle-retire.json')
    f.wait(lambda:curl_login()=='403','operator closed during retirement',3)
    assert retire.wait()==0,'Native retirement failed'
    for source in ['auth-service','submission-service','judge-worker']:assert f.http('source','/health',source=source)==''
    assert process(['docker','--context','default','exec','-e','M014_NATIVE_STACK=1',f.c.nodes['app'],'python3','-B','/src/tools/observability/native-lifecycle-node.py','resume'],'lifecycle-resume.json').wait()==0,'Retained resume failed'
    f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'retained restart of exact components',120)
    f.wait(lambda:f.control('status')['monitoring']=='ready','new operation current monitoring evidence',30)
    f.c.exec('app','python3','-B','/src/tools/observability/native-query-fixture.py')
    lifecycle_path=a.output/'native-lifecycle-result.json';lifecycle_path.write_text(json.dumps(dict(status='PASS',retire=read_pass(a.output/'lifecycle-retire.json'),resume=read_pass(a.output/'lifecycle-resume.json'))))
    phases['native-lifecycle-rollback']=receipt(a.output,fixture,'native-lifecycle-rollback',['native-lifecycle-node.py','retire','resume'],[lifecycle_path],time.monotonic())
    result['checks']['native-lifecycle-rollback']='PASS'
    (a.output/'prerequisite-results.json').write_text(json.dumps(result,indent=2)+'\n')
    for source in ['auth-service','problem-service','submission-service','judge-worker','envoy']:
        state=f.source(source,Samples=0,Burst=1,FailObservations=False);assert state['samples']==0 and state['burst']==1 and state['failed_observations'] is False
    assert f.ready(['alloy','victorialogs','prometheus','grafana'])
    resource_state=json.loads(f.c.exec('app','env','M014_NATIVE_STACK=1','python3','-B','/src/tools/observability/native-resource-node.py',timeout=30))
    assert resource_state['storage']['plugin_bytes']==237485520 and resource_state['storage']['parent_free']>=8589934592
    resource_state['status']='PASS';state_path=a.output/'resource-state.json';state_path.write_text(json.dumps(resource_state))
    phases['resource-state']=receipt(a.output,fixture,'resource-state',['native-resource-node.py'],[state_path,a.output/'app-effective-kubelet.json',a.output/'judge-effective-kubelet.json'],time.monotonic())
    resource_browser=process(['node',str(TOOLS/'native-operator-browser.mjs'),a.browser_module,a.browser_executable,str(public),str(a.output/'resource-browser'),str(a.output/'stack')],'resource-browser-console.txt',dict(NODE_EXTRA_CA_CERTS=ca))
    wait_for(lambda:(a.output/'stack/resource-browser-ready.json').exists(),'authenticated Editor browser ready',60)
    ready=read_pass(a.output/'stack/resource-browser-ready.json');assert ready['fixture']==fixture and ready['role']=='Editor' and ready['isGrafanaAdmin'] is False
    assert set(phases)==set(PHASES)
    manifest=dict(status='PASS',fixture=fixture,phases=phases,browser_ready_sha256=hashlib.sha256((a.output/'stack/resource-browser-ready.json').read_bytes()).hexdigest())
    pending=a.output/'prerequisites.next';pending.write_text(json.dumps(manifest,indent=2)+'\n');pending.replace(a.output/'prerequisites.json')
    wait_for(lambda:(a.output/'stack/resource-start.json').exists(),'resource start',10)
    while owner.poll() is None:
        if resource_browser.poll() not in [None,0]:raise RuntimeError('Resource browser failed')
        time.sleep(.5)
    assert owner.returncode==0,'Resource acceptance failed';assert resource_browser.wait(timeout=30)==0
    result['resource']=json.loads((a.output/'stack/resource-result.json').read_text());assert result['resource']['status']=='PASS'
    result['status']='PASS'
except BaseException as error:
    result.update(status='BLOCKED',error=type(error).__name__+': '+str(error))
    if f is not None:capture(f.c,a.output)
    (a.output/'stack').mkdir(exist_ok=True)
    (a.output/'stack/abort-validation').touch()
    raise
finally:
    if f is not None:
        try:[f.c.exec(role,'env','M014_NATIVE_STACK=1','python3','-B','/src/tools/observability/native-operator-node.py','stop-fixture-children') for role in ['app','judge']]
        except Exception:pass
    for item in children[1:]:
        if item.poll() is None:
            import signal
            os.killpg(item.pid,signal.SIGTERM)
        try:item.wait(timeout=5)
        except subprocess.TimeoutExpired:os.killpg(item.pid,signal.SIGKILL);item.wait(timeout=5)
    if owner.poll() is None:
        try:owner.wait(timeout=60)
        except subprocess.TimeoutExpired:owner.terminate();owner.wait(timeout=40)
    owner.wait(timeout=5)
    for stream in streams:stream.close()
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
