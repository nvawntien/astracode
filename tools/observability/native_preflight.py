"""Seal complete committed fixture sources and the actual local execution inputs."""
import argparse,hashlib,json,subprocess,tarfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def sources():
    names=subprocess.check_output(['git','ls-files','tools/observability','infra/azure/lifecycle','infra/kubernetes','scripts/release'],cwd=ROOT,text=True).splitlines()
    return {n:sha(ROOT/n) for n in names if (ROOT/n).is_file()}
def inputs(a):
    return [*map(lambda n:a.tools/n,['kustomize','launch-guard','load-fixture.tar','monitoring.oci.tar','traefik.oci.tar','traefik-crds.yaml','plugin.zip']),a.grafana_oci,Path(a.browser_module),Path(a.browser_executable),Path(subprocess.check_output(['which','node'],text=True).strip()),Path(__import__('sys').executable).resolve()]
def node_identity(image):
    return json.loads(subprocess.check_output(['docker','--context','default','image','inspect',image],text=True))[0]['Id']
def archive_image(archive):
    with tarfile.open(archive) as stream:
        index=json.load(stream.extractfile('index.json'));rows=index['manifests']
        assert len(rows)==1 and rows[0]['annotations']['io.containerd.image.name']=='offline.invalid/astracode/observability-load:fixture'
        image=rows[0]['digest'];assert image.startswith('sha256:') and len(image)==71
        for member in stream.getmembers():
            if member.isfile() and member.name.startswith('blobs/sha256/'):
                h=hashlib.sha256();f=stream.extractfile(member)
                while data:=f.read(1024*1024):h.update(data)
                assert h.hexdigest()==member.name.split('/')[-1],'Corrupt archived image blob'
        stream.getmember('blobs/sha256/'+image.removeprefix('sha256:'))
    return image

def workload_runtime(image,mode):
    from native_sources import log_record
    name='m014-executable-'+uuid.uuid4().hex[:12];started=time.monotonic();value={}
    def docker(*args):return subprocess.check_output(['docker','--context','default',*args],text=True,stderr=subprocess.PIPE,timeout=15).strip()
    try:
        ident=docker('run','-d','--name',name,'--network','none','--read-only','--cap-drop','ALL','--user','65532:65532','--memory','128m','--entrypoint','/fixture',image,mode)
        end=time.monotonic()+10
        while True:
            state=json.loads(docker('inspect',name))[0];assert state['State']['Running'],'Synthetic workload exited before readiness'
            try:
                probe=json.loads(docker('exec',name,'/fixture','workload-probe',mode))
                assert probe['status']=='PASS' and probe['mode']==mode
                record=log_record(docker('logs','--tail','10',name),mode)
                control=subprocess.run(['docker','--context','default','exec','-i',name,'/fixture','workload-control',mode],input=json.dumps(dict(Samples=0,Burst=1,FailObservations=False)),capture_output=True,text=True,timeout=10,check=True)
                controlled=json.loads(control.stdout);assert controlled['samples']==0 and controlled['burst']==1 and controlled['failed_observations'] is False and controlled['service']==mode
                break
            except (subprocess.CalledProcessError,AssertionError):
                if time.monotonic()>=end:raise
                time.sleep(.1)
        docker('stop','--time','5',name)
        final=json.loads(docker('inspect',name))[0]
        assert final['State']['ExitCode']==0 and not final['State']['OOMKilled'],'Unclean synthetic workload termination'
        value=dict(status='PASS',mode=mode,image=image,container_id=ident,probe=probe,record=record,control=controlled,exit_code=final['State']['ExitCode'],started_monotonic=started,finished_monotonic=time.monotonic())
        return value
    finally:
        subprocess.run(['docker','--context','default','rm','-f',name],capture_output=True,timeout=15,check=True)

def load_runtime(archive):
    image=archive_image(archive)
    subprocess.run(['docker','--context','default','image','load','--input',str(archive)],capture_output=True,text=True,timeout=30,check=True)
    assert node_identity(image)==image,'Archived immutable image unavailable'
    command=['docker','--context','default','run','--rm','--network','none','--read-only','--cap-drop','ALL','--user','65532:65532','--memory','64m','--entrypoint','/fixture',image,'network-probe','http://127.0.0.1:1']
    response=subprocess.run(command,text=True,capture_output=True,timeout=15)
    from native_probe import classify
    value=classify(response,'network')
    assert value['reason']=='refused','Expected local closed-port executable positive control'
    from native_sources import MODES
    result=dict(status='RUNNING',image=image,executable_probe=value,modes={},archive_sha256=sha(archive))
    try:
        for mode in MODES:result['modes'][mode]=workload_runtime(image,mode)
        result['status']='PASS';return result
    except BaseException as error:
        result.update(status='BLOCKED',error=type(error).__name__,stderr=str(getattr(error,'stderr','')));raise
    finally:
        Path(archive).with_name('load-runtime-'+uuid.uuid4().hex+'.json').write_text(json.dumps(result,indent=2)+'\n')
def verify(a):
    value=json.loads(a.preflight.read_text())
    assert value['status']=='PASS' and value['script_sha256']==sources(),'Complete final-source preflight required'
    assert value['commit']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True),'Committed clean source required'
    assert value['node_image']==a.node_image==node_identity(a.node_image)
    assert value['inputs']=={str(p.resolve()):sha(p) for p in inputs(a)},'Tool/artifact identity changed'
    actual=load_runtime(a.tools/'load-fixture.tar');assert value['load_runtime']['image']==actual['image'] and actual['status']=='PASS','Synthetic runtime artifact changed'
    assert Path('/dev/loop-control').exists() and Path('/sys/module/loop').exists()
    return value
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--tools',type=Path,required=True);p.add_argument('--grafana-oci',type=Path,required=True);p.add_argument('--browser-module',required=True);p.add_argument('--browser-executable',required=True);p.add_argument('--node-image',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    from native_plan import validate_phase_parsers
    assert validate_phase_parsers()==9
    value=dict(status='PASS',commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),script_sha256=sources(),node_image=node_identity(a.node_image),inputs={str(p.resolve()):sha(p) for p in inputs(a)},actual_phase_parsers=9,load_runtime=load_runtime(a.tools/'load-fixture.tar'))
    assert value['node_image']==a.node_image
    a.output.write_text(json.dumps(value,indent=2)+'\n')
