import copy,unittest
from native_resource import evaluate,LIMITS

class AcceptanceThresholds(unittest.TestCase):
 def inputs(self):
  base=dict(monotonic=0,components={name:dict(uid=name,ready=True,restarts=0,cpu=dict(usage_usec=0,throttled_usec=0),working_set=int(memory*.5),rss=100,memory_current=100,memory_events=dict(oom_kill=0),logs=[],api_connections=2 if name=='alloy' else 0) for name,(cpu,memory) in LIMITS.items()},storage=dict(image_bytes=4294967296,used=400000000,parent_free=10000000000,plugin_bytes=237485520,wal=100,head_chunks=100),active_series=100,head_series=100,compactions=0,rows_ingested=0,samples_appended=0,k3s_cpu_ticks=0,ticks_per_second=100)
  last=copy.deepcopy(base);last['monotonic']=1800
  for row in last['components'].values():row['cpu']['usage_usec']=1000000
  return [base,last]
 def test_fixed_budget_pass_and_resource_calculation(self):
  value=evaluate(self.inputs(),[20,40,80],1800)
  self.assertEqual(value['status'],'PASS');self.assertEqual(value['browser_p95_ms'],80)
  self.assertEqual(value['components']['grafana']['cpu_core_seconds'],1)
 def test_missing_or_failing_acceptance_cannot_be_reported_passed(self):
  for change in ['duration','memory','cpu','restart','oom','readiness','replacement','series','storage','reserve','plugin','latency','missing_queries']:
   with self.subTest(change=change):
    samples=self.inputs();row=samples[-1]['components']['alloy'];duration=1800;latencies=[100]
    if change=='duration':duration=1799
    elif change=='memory':row['working_set']=int(LIMITS['alloy'][1]*.81)
    elif change=='cpu':row['cpu']['usage_usec']=1800*1000000
    elif change=='restart':row['restarts']=1
    elif change=='oom':row['memory_events']['oom_kill']=1
    elif change=='readiness':row['ready']=False
    elif change=='replacement':row['uid']='other'
    elif change=='series':samples[-1]['active_series']=6001
    elif change=='storage':samples[-1]['storage']['used']=4294967296*.81
    elif change=='reserve':samples[-1]['storage']['parent_free']=8589934591
    elif change=='plugin':samples[-1]['storage']['plugin_bytes']=1
    elif change=='latency':latencies=[5001]
    else:latencies=[]
    with self.assertRaises(AssertionError):evaluate(samples,latencies,duration)
