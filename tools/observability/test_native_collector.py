"""Execute the real collector, Fixture transport and native_http contract offline.

Only Kubernetes/HTTP endpoints and elapsed waiting are doubled. No successful
collector child or Fixture.http replacement can bypass the source health call.
"""
import ast,contextlib,io,json,os,runpy,subprocess,sys,tempfile,unittest
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from unittest.mock import patch
import native_cluster,native_http
TOOLS=Path(__file__).resolve().parent

class CollectorTransport(unittest.TestCase):
 def collector(self,legacy=False,probe_failure=None):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);handoff=root/'handoff.json';handoff.write_text('{"image":"pinned"}')
   output=root/'collector';events=[];state={};now=[0.];scaled=[True]
   def tick(seconds=0):now[0]+=max(seconds,.001);return now[0]
   def source(name):return state.setdefault(name,dict(sequence=0,samples=0,burst=1,failed_observations=False))
   def kubectl(*args,**kwargs):
    if args[:3]==('get','pods','-A'):
     events.append('health-pods')
     return json.dumps(dict(items=[dict(metadata=dict(name='auth-service',namespace='astracode-app',uid='original-auth'),spec=dict(nodeName='app',containers=[dict(image='pinned')]),status=dict(phase='Running',containerStatuses=[dict(ready=True,restartCount=0,containerID='containerd://auth')]))]))
    if 'workload-probe' in args:
     self.assertEqual(args[-1],'auth-service');self.assertGreater(kwargs['timeout'],0)
     self.assertEqual(source('auth-service')['samples'],3100);events.append('health-and-metrics-probe')
     return json.dumps(dict(status='PASS',mode='auth-service',health_status=500 if probe_failure=='health' else 200,metrics_status=500 if probe_failure=='metrics' else 200))
    if 'scale' in args:scaled[0]=args[-1]=='--replicas=1';return '{}'
    if 'deployments' in args:return json.dumps(dict(items=[dict(metadata=dict(name='alloy',generation=1),status=dict(readyReplicas=1,observedGeneration=1,updatedReplicas=1))]))
    if 'pods' in args:
     if not scaled[0]:return '{"items":[]}'
     return json.dumps(dict(items=[dict(status=dict(podIP='10.42.0.2'))]))
    raise AssertionError(('Unexpected Kubernetes boundary',args))
   class Cluster:
    work=root
    def kubectl(self,*args,**kwargs):return kubectl(*args,**kwargs)
    def exec(self,role,*args,content=None,**kwargs):
     if any('native_http.py' in arg for arg in args):return json.dumps(native_http.execute(json.loads(content)))
     if 'nft' in args:events.append('nft-fault-boundary');return ''
     if 'python3' in args:return json.dumps([dict(name='0.log',bytes=5000000),dict(name='1.log',bytes=5000000)])
     raise AssertionError(('Unexpected guest boundary',args))
    def wait(self,check,description,timeout):
     self_result=check();events.append(description);assert self_result,description
   def command(command,**kwargs):
    # The real native_http source branch must use exactly this narrow client.
    self.assertEqual(command[:2],['/bin/kubectl','--request-timeout=5s'])
    self.assertIn('workload-control',command);name=command[-1];values=json.loads(kwargs['input']);s=source(name)
    s['sequence']+=10
    for key,target in [('Samples','samples'),('Burst','burst'),('FailObservations','failed_observations')]:
     if key in values:s[target]=values[key]
    events.append(('control',name,values))
    return subprocess.CompletedProcess(command,0,json.dumps(s),'')
   def lookup(command,**kwargs):
    name=next(arg.removeprefix('service/') for arg in command if arg.startswith('service/'))
    return json.dumps(dict(spec=dict(clusterIP={'alloy':'10.43.0.2','prometheus':'10.43.0.3','victorialogs':'10.43.0.4'}[name]))).encode()
   class Response:
    status=200
    def __init__(self,data):self.data=data.encode()
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,size):return self.data[:size]
   def http(request,**kwargs):
    url=urlparse(request.full_url)
    if url.hostname=='10.43.0.2':return Response('loki_write_sent_entries_total 100\n')
    if url.hostname=='10.43.0.4':return Response('{"rows":10,"unique":10}\n')
    query=parse_qs(url.query)['query'][0];rows=[]
    if query.startswith('up{'):
     value=0 if source('auth-service')['samples']==3100 else 1;rows=[dict(value=[0,str(value)])]
    elif query.startswith('astra_observation_success{'):
     value=0 if source('submission-service')['failed_observations'] else 1;rows=[dict(value=[0,str(value)])]
    events.append(('prom',query,rows))
    return Response(json.dumps(dict(data=dict(result=rows))))
   path=TOOLS/'native-collector.py';code=path.read_text()
   if legacy:
    line="result['sample_limit_source_health']=source_health(f.c,modes=('auth-service',))"
    assert line in code
    code=code.replace(line,"assert f.http('source','/health',source='auth-service')==''")
   argv=[str(path),'--handoff',str(handoff),'--output',str(output)]
   original=Path.exists
   def exists(path):return True if str(path)=='/.dockerenv' else original(path)
   with patch.dict(os.environ,M014_NATIVE_STACK='1'),patch.object(Path,'exists',exists),patch.object(native_cluster.Cluster,'reuse',return_value=Cluster()),patch('sys.argv',argv),patch('time.monotonic',side_effect=tick),patch('time.sleep',side_effect=tick),patch('subprocess.run',side_effect=command),patch('subprocess.check_output',side_effect=lookup),patch('urllib.request.urlopen',side_effect=http),patch('subprocess.Popen',side_effect=AssertionError('No real child permitted')),contextlib.redirect_stdout(io.StringIO()):
    if legacy:
     with self.assertRaisesRegex(ValueError,'source control only'):exec(compile(code,str(path),'exec'),dict(__name__='__main__'))
    elif probe_failure:
     with self.assertRaises(AssertionError):exec(compile(code,str(path),'exec'),dict(__name__='__main__'))
    else:runpy.run_path(str(path),run_name='__main__')
   return json.loads((output/'result.json').read_text()),events
 def test_old_fail_new_pass_through_actual_collector_and_transport(self):
  old,events=self.collector(legacy=True)
  self.assertEqual(old['status'],'BLOCKED');self.assertIn('source control only',old['error'])
  self.assertEqual(len(old['checks']),3)
  result,events=self.collector();self.assertEqual(result['status'],'PASS');self.assertEqual(len(result['checks']),6)
  self.assertEqual(result['sample_limit_source_health']['auth-service']['health_status'],200)
  self.assertEqual(result['sample_limit_source_health']['auth-service']['metrics_status'],200)
  refusal=events.index('3000-sample scrape refusal');health=events.index('health-and-metrics-probe');recovery=events.index('scrape recovers')
  self.assertLess(refusal,health);self.assertLess(health,recovery)
  self.assertTrue(any(e[0]=='prom' and e[1]=='astra_fixture_sample{service="auth-service"}' and e[2]==[] for e in events if isinstance(e,tuple)))
 def test_real_health_and_metrics_failure_block_collector_completion(self):
  for endpoint in ['health','metrics']:
   with self.subTest(endpoint=endpoint):
    result,events=self.collector(probe_failure=endpoint);self.assertEqual(result['status'],'BLOCKED')
    self.assertNotIn('sample_limit_3000_failure_preserves_source_health',result['checks'])
 def test_all_direct_source_http_callers_use_only_the_control_contract(self):
  calls=[]
  for path in TOOLS.glob('*.py'):
   for node in ast.walk(ast.parse(path.read_text())):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='http' and node.args and isinstance(node.args[0],ast.Constant) and node.args[0].value=='source':
     calls.append((path.name,node.lineno));self.assertEqual(ast.literal_eval(node.args[1]),'/fixture')
     self.assertEqual(next(ast.literal_eval(k.value) for k in node.keywords if k.arg=='method'),'PUT')
  self.assertEqual([name for name,line in calls],['native_support.py'])
