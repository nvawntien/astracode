#!/usr/bin/env bash
# Source-bound callers own the authorization and outer 55s envelope. No fixture execution.
set -euo pipefail
umask 077
current_stage=configuration
stage_started=$SECONDS
finish_stage() {
  printf '{"stage":"%s","exit_status":%d,"elapsed_seconds":%d}\n' "$current_stage" "$1" "$((SECONDS-stage_started))" >> "$PREFETCH_EVIDENCE_DIR/prefetch-stages.jsonl"
}
begin_stage() {
  finish_stage 0
  current_stage=$1
  stage_started=$SECONDS
}
# All working/evidence/control paths must be outside the immutable checkout.
python3 - <<'PY'
import os
from pathlib import Path
root=Path.cwd().resolve();paths={}
for key in ['PREFETCH_CONTROL_DIR','PREFETCH_STATE_DIR','PREFETCH_EVIDENCE_DIR','GITHUB_ENV']:
    path=Path(os.environ[key]).resolve()
    if path.is_relative_to(root) or any(c in str(path) for c in '\r\n'):
        raise SystemExit('Invalid external preparation path')
    paths[key]=path
    if key!='GITHUB_ENV':path.mkdir(mode=0o700,parents=True,exist_ok=True)
folders=[paths[key] for key in ['PREFETCH_CONTROL_DIR','PREFETCH_STATE_DIR','PREFETCH_EVIDENCE_DIR']]
if any(a.is_relative_to(b) or b.is_relative_to(a) for i,a in enumerate(folders) for b in folders[i+1:]):
    raise SystemExit('Preparation directories must be disjoint')
if os.environ['PREFETCH_TARGET_MODULE'] not in ('auth','notification') or os.environ['PREFETCH_WORKSPACE_MODE'] not in ('workspace','module'):
    raise SystemExit('Unsupported preparation profile')
PY
# The EXIT check runs even on command failure: source mutation never becomes a clean receipt.
finish() {
  local result=$?
  trap - EXIT
  finish_stage "$result"
  if test "$result" -ne 0 && test -f "$PREFETCH_EVIDENCE_DIR/source-before.json"; then
    if ! source_integrity; then result=1; fi
  fi
  exit "$result"
}
source_integrity() {
  python3 - <<'PY'
import hashlib,json,os,subprocess
from pathlib import Path
root=Path.cwd();folder=Path(os.environ['PREFETCH_EVIDENCE_DIR'])
before=json.loads((folder/'source-before.json').read_text())
files=sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and (p.name in ('go.mod','go.sum') or p==root/'go.work' or p==root/'go.work.sum') and '.git' not in p.parts)
after={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in files}
status=subprocess.run(['git','status','--porcelain'],capture_output=True,check=True).stdout
revision=subprocess.run(['git','rev-parse','HEAD','HEAD^{tree}'],capture_output=True,check=True,text=True).stdout.splitlines()
row={'metadata_sha256':after,'metadata_unchanged':after==before['metadata_sha256'],'git_clean':not status.strip(),'source_revision':revision,'source_revision_unchanged':revision==before['source_revision']}
(folder/'source-after.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
if not row['metadata_unchanged'] or not row['git_clean'] or not row['source_revision_unchanged']:raise SystemExit(1)
PY
}
trap finish EXIT
begin_stage source_clean_before
python3 - <<'PY'
import hashlib,json,os,subprocess
from pathlib import Path
root=Path.cwd();folder=Path(os.environ['PREFETCH_EVIDENCE_DIR'])
if subprocess.run(['git','status','--porcelain'],capture_output=True,check=True).stdout.strip():raise SystemExit(1)
files=sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and (p.name in ('go.mod','go.sum') or p==root/'go.work' or p==root/'go.work.sum') and '.git' not in p.parts)
revision=subprocess.run(['git','rev-parse','HEAD','HEAD^{tree}'],capture_output=True,check=True,text=True).stdout.splitlines()
(folder/'source-before.json').write_text(json.dumps({'metadata_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in files},'git_clean':True,'source_revision':revision},sort_keys=True,indent=2)+'\n')
PY
begin_stage goose_download
download_result=0
curl --location --proto '=https' --proto-redir '=https' --max-redirs 3 \
  --max-filesize 43765920 --fail --silent --retry 0 --connect-timeout 10 --max-time 25 \
  --write-out '%{http_code} %{size_download} %{num_redirects}\n' \
  https://github.com/pressly/goose/releases/download/v3.30.0/goose_linux_x86_64 \
  -o "$PREFETCH_STATE_DIR/goose" > "$PREFETCH_EVIDENCE_DIR/goose-response.txt" 2>/dev/null || download_result=$?
printf '%d\n' "$download_result" > "$PREFETCH_EVIDENCE_DIR/goose-exit.txt"
if test -f "$PREFETCH_STATE_DIR/goose"; then
  sha256sum "$PREFETCH_STATE_DIR/goose" > "$PREFETCH_EVIDENCE_DIR/goose-sha256.txt"
  wc -c < "$PREFETCH_STATE_DIR/goose" > "$PREFETCH_EVIDENCE_DIR/goose-bytes.txt"
fi
test "$download_result" -eq 0
begin_stage goose_response
read -r download_status download_bytes download_redirects < "$PREFETCH_EVIDENCE_DIR/goose-response.txt"
[[ "$download_status" == 200 && "$download_bytes" == 43765920 && "$download_redirects" =~ ^[0-3]$ ]]
begin_stage goose_checksum
printf '%s  %s\n' cce6e6371670f0654adc0ece407b81a22e53ba51e24e17a80ff7a0e25cda8548 "$PREFETCH_STATE_DIR/goose" | sha256sum --check --status
chmod 700 "$PREFETCH_STATE_DIR/goose"
begin_stage go_version
GOTOOLCHAIN=local go env GOVERSION > "$PREFETCH_EVIDENCE_DIR/go-version.txt" 2>/dev/null
test "$(cat "$PREFETCH_EVIDENCE_DIR/go-version.txt")" = go1.25.8
begin_stage workspace_prepare
if [[ "$PREFETCH_WORKSPACE_MODE" == workspace ]]; then
  python3 - <<'PY'
import json,os,re
from pathlib import Path
root=Path.cwd().resolve();source=root/'go.work'
if Path(os.environ.get('GOWORK',str(source))).resolve()!=source:raise SystemExit('Unexpected original workspace')
lines=[line.strip() for line in source.read_text().splitlines() if line.strip()]
if lines[:2]!=['go 1.25.8','use ('] or lines[-1]!=')':raise SystemExit('Unsupported frozen workspace directives')
uses=lines[2:-1]
if not uses or any(not re.fullmatch(r'\./[a-zA-Z0-9_/-]+',value) or '..' in Path(value).parts for value in uses):raise SystemExit('Invalid original workspace root')
modules=[(root/value).resolve() for value in uses]
if len(set(modules))!=len(modules) or any(not p.is_relative_to(root) or not (p/'go.mod').is_file() for p in modules):raise SystemExit('Missing original workspace module')
if root/'services'/os.environ['PREFETCH_TARGET_MODULE'] not in modules:raise SystemExit('Target outside original workspace')
folder=Path(os.environ['PREFETCH_STATE_DIR'])/'workspace';folder.mkdir(mode=0o700)
(folder/'go.work').write_text('go 1.25.8\n\nuse (\n'+''.join('  '+json.dumps(str(p))+'\n' for p in modules)+')\n')
(folder/'go.work.sum').write_bytes((root/'go.work.sum').read_bytes())
Path(os.environ['PREFETCH_EVIDENCE_DIR'],'workspace-binding.json').write_text(json.dumps({'go':'1.25.8','original_use':uses,'absolute_use':[str(p) for p in modules]},sort_keys=True,indent=2)+'\n')
PY
  export GOWORK="$PREFETCH_STATE_DIR/workspace/go.work"
else
  export GOWORK=off
fi
export GOTOOLCHAIN=local
begin_stage dependency_download
(cd "services/$PREFETCH_TARGET_MODULE" && go mod download) >/dev/null 2>&1
begin_stage module_closure
(cd "services/$PREFETCH_TARGET_MODULE" && GOPROXY=off GOSUMDB=off go list -m all) >/dev/null 2>&1
begin_stage test_dependency_closure
(cd "services/$PREFETCH_TARGET_MODULE" && GOPROXY=off GOSUMDB=off go list -deps -test -mod=readonly ./internal/adapter/outbound/persistence/postgres) >/dev/null 2>&1
begin_stage source_clean_after
source_integrity
begin_stage image_pull
docker --context default pull --platform linux/amd64 postgres@sha256:8a8d55343d6fc456cb183453e3094ff140b984157b36b48f817dd581654f2aec >/dev/null 2>&1
begin_stage image_tag
docker --context default tag postgres@sha256:8a8d55343d6fc456cb183453e3094ff140b984157b36b48f817dd581654f2aec postgres:15.6-alpine >/dev/null 2>&1
begin_stage image_inspect
docker --context default image inspect postgres:15.6-alpine > "$PREFETCH_STATE_DIR/image-inspect.json" 2>/dev/null
begin_stage image_identity
python3 "$PREFETCH_CONTROL_DIR/image_identity.py" \
  --inspect "$PREFETCH_STATE_DIR/image-inspect.json" \
  --index "$PREFETCH_CONTROL_DIR/testdata/postgres-15.6/index.json" \
  --manifest "$PREFETCH_CONTROL_DIR/testdata/postgres-15.6/manifest.json" \
  --config "$PREFETCH_CONTROL_DIR/testdata/postgres-15.6/config.json" \
  --output "$PREFETCH_EVIDENCE_DIR/image-identity.json" >/dev/null 2>&1
begin_stage workspace_export
# Recheck before publishing GOWORK to subsequent fixture steps.
source_integrity
printf 'GOWORK=%s\n' "$GOWORK" >> "$GITHUB_ENV"
