"""Fixture management transport respects the existing network boundary."""
import json,os,subprocess,unittest
from unittest.mock import patch
from native_http import execute
class SourceControl(unittest.TestCase):
 def test_judge_control_uses_pod_exec_local_client_and_propagates_failure(self):
  value=dict(service='source',source='judge-worker',path='/fixture',method='PUT',data=dict(Samples=0,Burst=1))
  with patch.dict(os.environ,M014_NATIVE_STACK='1'),patch('pathlib.Path.exists',return_value=True),patch('subprocess.run',return_value=subprocess.CompletedProcess([],0,'{"samples":0}','')) as run:
   self.assertEqual(execute(value)['data']['samples'],0)
   command=run.call_args.args[0];self.assertEqual(command[command.index('-n')+1],'astracode-judge')
   self.assertEqual(command[-3:],['/fixture','workload-control','judge-worker'])
   self.assertEqual(json.loads(run.call_args.kwargs['input']),value['data'])
   run.side_effect=subprocess.CalledProcessError(2,command)
   with self.assertRaises(subprocess.CalledProcessError):execute(value)
 def test_unknown_source_and_non_control_path_are_refused(self):
  with patch.dict(os.environ,M014_NATIVE_STACK='1'),patch('pathlib.Path.exists',return_value=True),patch('subprocess.run') as run:
   for source,path,method in [('untrusted','/fixture','PUT'),('judge-worker','/health','GET')]:
    with self.assertRaises(ValueError):execute(dict(service='source',source=source,path=path,method=method))
   run.assert_not_called()
