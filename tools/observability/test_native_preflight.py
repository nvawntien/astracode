"""Executable artifact checks must fail before node creation, even with good hashes."""
import json,subprocess,tarfile,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from native_preflight import load_runtime
class ExecutablePreflight(unittest.TestCase):
 def test_dynamic_scratch_runtime_failure_is_never_a_pass(self):
  with tempfile.TemporaryDirectory() as tmp,patch('native_preflight.node_identity',return_value='sha256:'+'a'*64),patch('native_preflight.archive_image',return_value='sha256:'+'a'*64) as archive,patch('subprocess.run',return_value=subprocess.CompletedProcess([],255,'','exec /fixture: no such file or directory')):
   with self.assertRaisesRegex(RuntimeError,'Probe execution failed'):load_runtime(Path(tmp)/'fixture.tar')
 def test_executable_probe_is_bound_to_actual_archive_and_has_no_network(self):
  image='sha256:'+'a'*64
  with tempfile.TemporaryDirectory() as tmp,patch('native_preflight.node_identity',return_value=image),patch('native_preflight.archive_image',return_value='sha256:'+'a'*64) as archive,patch('native_preflight.sha',return_value='archive'),patch('native_preflight.workload_runtime',return_value={'status':'PASS'}),patch('subprocess.run',return_value=subprocess.CompletedProcess([],0,json.dumps(dict(kind='network_denial',reason='refused',status=0,elapsed_ms=0)),'')) as run:
   self.assertEqual(load_runtime(Path(tmp)/'fixture.tar')['status'],'PASS')
   archive.assert_called_once_with(Path(tmp)/'fixture.tar')
   command=run.call_args.args[0];self.assertEqual(command[command.index('--network')+1],'none');self.assertIn('--read-only',command);self.assertIn(image,command)
 def test_actual_firewall_producer_emits_common_receipt_shape(self):
  import runpy,sys,native_cluster
  from native_evidence import read_pass
  root=Path(__file__).resolve().parents[2]
  with tempfile.TemporaryDirectory() as tmp:
   directory=Path(tmp);out=directory/'out';work=directory/'work';(work/'operator').mkdir(parents=True);(work/'operator/certificate.der').write_bytes(b'synthetic certificate')
   handoff=directory/'healthy-cluster.json';handoff.write_text(json.dumps(dict(image='pinned')));(directory/'active-fixture.json').write_text(json.dumps(dict(fixture_image='pinned')))
   class Cluster:
    nodes=dict(app='fixture-app',judge='fixture-judge');prefix='fixture'
    def docker(self,*args):return json.dumps([dict(NetworkSettings=dict(Networks={'fixture':dict(IPAddress='172.18.0.2')}))])
    def kubectl(self,*args,**kw):
     if 'service/wrong-original-api' in args:return json.dumps(dict(spec=dict(clusterIP='10.43.0.2')))
     if any('pod/source-' in arg for arg in args):return json.dumps(dict(status=dict(phase='Running')))
     return '{}'
    def wait(self,check,*a,**kw):assert check()
    def exec(self,*args,**kw):return '200' if 'python3' in args else '{}'
   cluster=Cluster();cluster.work=work
   class Child:
    def terminate(self):pass
   def run(command,**kw):
    url=next(arg for arg in command if arg.startswith('http'))
    value=dict(kind='network_denial',reason='timeout',status=0,elapsed_ms=3000)
    if url=='https://10.43.0.1/readyz':value.update(kind='http',reason='response',status=401)
    if '18080' in url:value.update(kind='http',reason='response',status=403)
    return subprocess.CompletedProcess(command,0,json.dumps(value),'')
   argv=['native-host-firewall.py','--handoff',str(handoff),'--output',str(out)]
   with patch('sys.argv',argv),patch.object(native_cluster.Cluster,'reuse',return_value=cluster),patch('subprocess.run',side_effect=run),patch('subprocess.Popen',return_value=Child()),patch('builtins.print'):
    runpy.run_path(str(root/'tools/observability/native-host-firewall.py'),run_name='__main__')
   result=read_pass(out/'result.json');self.assertEqual(len(result['checks']),26);self.assertEqual(len(result['observations']),26)
   self.assertEqual(result['observations']['app_exact_api_service_post_dnat']['status'],401)
