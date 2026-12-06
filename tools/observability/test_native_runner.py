"""Exercise the runner's real preflight-to-reuse boundary without creating nodes."""
import json,os,runpy,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import native_support
ROOT=Path(__file__).resolve().parents[2]
class StopAfterReuse(Exception):pass
class Child:
    def poll(self):return 0
    def wait(self,timeout=None):return 0
class RunnerEnvironment(unittest.TestCase):
    def test_child_authorization_is_also_present_at_actual_parent_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp);(out/'stack').mkdir();(out/'stack/healthy-cluster.json').write_text('{}')
            preflight=out/'preflight.json';preflight.write_text(json.dumps(dict(status='PASS',script_sha256={})))
            children=[]
            def launch(command,**options):children.append(options['env']);return Child()
            def reuse(handoff,output):
                self.assertEqual(children[0]['M014_NATIVE_DIAGNOSTIC'],'1')
                self.assertEqual(os.environ.get('M014_NATIVE_DIAGNOSTIC'),'1','parent and child fixture authorization must agree')
                raise StopAfterReuse()
            argv=['native-acceptance.py','--node-image','sha256:'+'1'*64,'--tools',str(out),'--grafana-oci',str(out/'fixture.tar'),'--output',str(out),'--preflight',str(preflight),'--browser-module','unused','--browser-executable','unused']
            original=Path.exists
            def exists(path):return True if str(path) in ['/dev/loop-control','/sys/module/loop'] else original(path)
            with patch.dict(os.environ,{},clear=True),patch('sys.argv',argv),patch('subprocess.Popen',side_effect=launch),patch.object(native_support,'Fixture',side_effect=reuse),patch.object(Path,'exists',exists):
                with self.assertRaises(StopAfterReuse):runpy.run_path(str(ROOT/'tools/observability/native-acceptance.py'),run_name='__main__')
            self.assertEqual(len(children),1)
