"""Materialize the review-only compatibility diff in an isolated temporary tree."""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[2]
PATCH=ROOT/'docs/evidence/m0-14-task-5-1-completion/operator-compatibility-candidate.diff'
FILES=['infra/kubernetes/observability/ingress.yaml','infra/azure/lifecycle/operator_access.py','infra/azure/lifecycle/edge_lease.py']

def materialize(directory):
    directory=Path(directory)
    subprocess.run(['git','-C',str(directory),'init','-q'],check=True,capture_output=True)
    for name in FILES:
        destination=directory/name;destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((ROOT/name).read_bytes())
    subprocess.run(['git','-C',str(directory),'apply','--check',str(PATCH)],check=True,capture_output=True)
    subprocess.run(['git','-C',str(directory),'apply',str(PATCH)],check=True,capture_output=True)
    return {name:directory/name for name in FILES}
