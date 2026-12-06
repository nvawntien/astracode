#!/usr/bin/env python3
"""Offline synthetic image only: static Go executable in scratch, no publication."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,GOTOOLCHAIN='go1.25.8',CGO_ENABLED='0',GOOS='linux',GOARCH='amd64')
assert 'go1.25.8' in subprocess.check_output(['go','version'],env=env,text=True)
subprocess.run(['go','build','-o',str(a.output.resolve()/'load-fixture'),str(ROOT/'tools/observability/load-fixture/main.go')],cwd=ROOT/'pkg',env=env,check=True)
shutil.copyfile(ROOT/'tools/observability/load-fixture/Dockerfile',a.output/'Dockerfile')
(a.output/'.dockerignore').write_text('*\n!Dockerfile\n!load-fixture\n')
subprocess.run(['docker','--context','default','build','-t','offline.invalid/astracode/observability-load:fixture',str(a.output)],check=True)
subprocess.run(['docker','--context','default','image','save','-o',str(a.output/'load-fixture.tar'),'offline.invalid/astracode/observability-load:fixture'],check=True)
from native_preflight import load_runtime
result=load_runtime(a.output/'load-fixture.tar')
result.update(source_sha256=hashlib.sha256((ROOT/'tools/observability/load-fixture/main.go').read_bytes()).hexdigest(),binary_sha256=hashlib.sha256((a.output/'load-fixture').read_bytes()).hexdigest(),build_environment={k:env[k] for k in ['GOTOOLCHAIN','CGO_ENABLED','GOOS','GOARCH']})
(a.output/'load-identity.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
