"""Seal complete committed fixture sources and the actual local execution inputs."""
import argparse,hashlib,json,subprocess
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
def verify(a):
    value=json.loads(a.preflight.read_text())
    assert value['status']=='PASS' and value['script_sha256']==sources(),'Complete final-source preflight required'
    assert value['commit']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True),'Committed clean source required'
    assert value['node_image']==a.node_image==node_identity(a.node_image)
    assert value['inputs']=={str(p.resolve()):sha(p) for p in inputs(a)},'Tool/artifact identity changed'
    assert Path('/dev/loop-control').exists() and Path('/sys/module/loop').exists()
    return value
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--tools',type=Path,required=True);p.add_argument('--grafana-oci',type=Path,required=True);p.add_argument('--browser-module',required=True);p.add_argument('--browser-executable',required=True);p.add_argument('--node-image',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    from native_plan import validate_phase_parsers
    assert validate_phase_parsers()==9
    value=dict(status='PASS',commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),script_sha256=sources(),node_image=node_identity(a.node_image),inputs={str(p.resolve()):sha(p) for p in inputs(a)},actual_phase_parsers=9)
    assert value['node_image']==a.node_image
    a.output.write_text(json.dumps(value,indent=2)+'\n')
