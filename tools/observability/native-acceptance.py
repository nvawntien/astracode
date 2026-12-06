#!/usr/bin/env python3
"""One authorized fresh cluster, reused for all phases; never a retry loop."""
import argparse,copy,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from native_support import Fixture
from native_diagnostics import capture
from native_plan import stage_command,validate_phase_parsers
ROOT=Path(__file__).resolve().parents[2];TOOLS=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--node-image',required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--grafana-oci',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight',type=Path,required=True);p.add_argument('--browser-module',required=True);p.add_argument('--browser-executable',required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
preflight=json.loads(a.preflight.read_text());assert preflight['status']=='PASS'
for name,digest in preflight['script_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,('Script changed after preflight',name)
assert validate_phase_parsers()==9
assert Path('/dev/loop-control').exists() and Path('/sys/module/loop').exists(),'existing loop prerequisites required'
# This explicitly authorized entrypoint uses reuse in this process as well as
# child helpers. Keep both under the same existing fixture guard.
os.environ['M014_NATIVE_DIAGNOSTIC']='1'
env=dict(os.environ,M014_NATIVE_DIAGNOSTIC='1',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(ROOT/'infra/azure/lifecycle'))
children=[];f=None;result=dict(checks={},scope='one fresh private native fixture; synthetic core workloads, actual monitoring controls')
def process(command,log,extra=None):
    item=subprocess.Popen(command,cwd=ROOT,env=dict(env,**(extra or {})),stdout=(a.output/log).open('w'),stderr=subprocess.STDOUT);children.append(item);return item
def stage(name,script,*args):
    command=stage_command(sys.executable,script,handoff,a.output/name,*args)
    item=process(command,name+'-console.txt');code=item.wait()
    if code:raise RuntimeError('Native phase '+name+' failed: '+str(code))
    result['checks'][name]='PASS'
def wait_for(check,description,timeout):
    end=time.monotonic()+timeout
    while not check():
        if owner.poll() is not None:raise RuntimeError('Native owner exited during '+description)
        if time.monotonic()>end:raise RuntimeError('Timed out '+description)
        time.sleep(.25)
def curl_login():
    meta=json.loads(public.read_text());directory=Path(meta['cert_directory'])
    return subprocess.run(['curl','--noproxy','*','-sS','--max-time','5','--cacert',str(directory/'operator-ca.crt'),'--cert',str(directory/'certificate.crt'),'--key',str(directory/'certificate.key'),'--resolve',meta['host']+':443:'+meta['node_ip'],'--output','/dev/null','--write-out','%{http_code}','https://'+meta['host']+'/login'],capture_output=True,text=True).stdout
handoff=a.output/'stack/healthy-cluster.json';public=a.output/'operator/public.json';audit=a.output/'operator-audit.jsonl'
owner=process([sys.executable,'-B',str(TOOLS/'native-stack.py'),'--node-image',a.node_image,'--tools',str(a.tools),'--grafana-oci',str(a.grafana_oci),'--kustomize',str(a.tools/'kustomize'),'--output',str(a.output/'stack'),'--prerequisites',str(a.output/'prerequisites.json')],'stack-console.txt')
try:
    wait_for(handoff.exists,'four-component startup',360);f=Fixture(handoff,a.output/'initial-verification')
    for role in ['app','judge']:
        config=json.loads(f.c.kubectl('get','--raw=/api/v1/nodes/'+role+'/proxy/configz'))
        assert config['kubeletconfig']['containerLogMaxSize']=='5Mi' and config['kubeletconfig']['containerLogMaxFiles']==2
        (a.output/(role+'-effective-kubelet.json')).write_text(json.dumps(config,indent=2)+'\n')
    production_expected=(f.work/'expected-monitoring.json').read_bytes()
    production_alloy=f.kube('get','deployment/alloy')
    stage('alloy-update','native-alloy-update.py');f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'all components after exact config change',120)
    stage('retirement-policy','native-retirement-policy.py');stage('security','native-security.py')
    for name in ['submission-service','judge-worker']:
        value=f.c.exec('app','python3','-B','/src/tools/observability/native-query-fixture.py','--service',name)
        (a.output/(name+'-mapping.json')).write_text(value+'\n');(a.output/(name+'-query.json')).write_bytes((f.work/'native-query-result.json').read_bytes())
    # Return the immutable-revision test to the exact production bytes before
    # operator/lifecycle/resource acceptance, through the same approval order.
    (f.work/'expected-monitoring.next').write_bytes(production_expected);(f.work/'expected-monitoring.next').replace(f.work/'expected-monitoring.json')
    volumes=production_alloy['spec']['template']['spec']['volumes']
    for kind,target in [('podtemplate','approved-alloy'),('deployment','alloy')]:
        patch=dict(template=dict(spec=dict(volumes=volumes)))
        if kind=='deployment':patch=dict(spec=patch)
        f.c.kubectl('-n','astracode-app','patch',kind+'/'+target,'--type=merge','-p',json.dumps(patch))
    f.wait(lambda:f.ready(['alloy','victorialogs','prometheus','grafana']),'restored exact production configuration',120)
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
    assert browser.wait()==0,'Integrated browser failed';result['checks']['browser']='PASS'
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
    result['checks']['native-lifecycle-rollback']='PASS'
    (a.output/'prerequisite-results.json').write_text(json.dumps(result,indent=2)+'\n')
    resource_browser=process(['node',str(TOOLS/'native-operator-browser.mjs'),a.browser_module,a.browser_executable,str(public),str(a.output/'resource-browser'),str(a.output/'stack')],'resource-browser-console.txt',dict(NODE_EXTRA_CA_CERTS=ca))
    names=['rollout','alloy-update','mapping','cross-node','rbac','admission','network-policy','host-firewall','operator-mtls','operator-session','browser-viewer','dashboards','explore','expiry-revocation','collector-recovery','sample-limits','freshness','native-lifecycle-rollback']
    (a.output/'prerequisites.json').write_text(json.dumps(dict(nodes=f.c.nodes,checks={name:'PASS' for name in names},evidence='prerequisite-results.json')))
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
    (a.output/'stack/abort-validation').touch()
    raise
finally:
    if owner.poll() is None:
        try:owner.wait(timeout=60)
        except subprocess.TimeoutExpired:owner.terminate();owner.wait(timeout=40)
    for item in children:
        if item.poll() is None:item.terminate()
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
