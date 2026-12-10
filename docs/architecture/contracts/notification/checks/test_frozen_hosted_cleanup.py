"""Execute the actual embedded postflight with fake /proc/Docker only; no processes."""
import contextlib,io,json,os,re,sys,tempfile,textwrap,types,unittest
from pathlib import Path
from unittest.mock import patch
from repository import ROOT

WORKFLOW=ROOT/'.github/workflows/notification-frozen-sql-campaign.yml'
TOKEN='123-1-coordination-candidate'
MARKER=b'NOTIFICATION_FROZEN_INVOCATION='+TOKEN.encode()

class HostedCleanupGuard(unittest.TestCase):
    def invoke(self,processes=(),*,denied=False,exited=False,zombie=False,reused=False,containers='',expired=False,replacement=False,two_generations=False,replacement_zombie=False):
        raw=WORKFLOW.read_text()
        block=re.search(r'timeout 8s python3 .*?<<\'PYCODE\'\n(.*?)\n          PYCODE',raw,re.S)[1]
        code=textwrap.dedent(block)
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);proc=folder/'proc';proc.mkdir();evidence=folder/'evidence';evidence.mkdir()
            for number,comm,state,environment in processes:
                entry=proc/str(number);entry.mkdir()
                (entry/'stat').write_text(f'{number} ({comm}) {state} '+' '.join(['0']*18+['123']))
                (entry/'environ').write_bytes(environment)
            original_open=type(proc).open;original_read=type(proc).read_text;reads={}
            def fake_open(path,*args,**kwargs):
                if path.name=='environ' and args and args[0]=='rb' and denied:raise PermissionError('synthetic')
                if path.name=='environ' and args and args[0]=='rb' and (exited or replacement):
                    if replacement:
                        child=proc/'99';child.mkdir()
                        (child/'stat').write_text('99 (detached child) '+('Z' if replacement_zombie else 'S')+' '+' '.join(['0']*18+['456']))
                        (child/'environ').write_bytes(MARKER+b'\0')
                    path.unlink();(path.parent/'stat').unlink();path.parent.rmdir();raise FileNotFoundError('synthetic')
                if path.name=='environ' and args and args[0]=='rb' and zombie:
                    state=path.parent/'stat';state.write_text(state.read_text().replace(') S ',') Z '));raise PermissionError('synthetic')
                return original_open(path,*args,**kwargs)
            def fake_read(path,*args,**kwargs):
                if path.name=='stat' and path.parent.name=='99' and two_generations and path.exists():
                    grandchild=proc/'100';grandchild.mkdir()
                    (grandchild/'stat').write_text('100 (detached grandchild) S '+' '.join(['0']*18+['789']))
                    (grandchild/'environ').write_bytes(MARKER+b'\0')
                    path.unlink();(path.parent/'environ').unlink();path.parent.rmdir()
                    raise FileNotFoundError('synthetic final child exit')
                value=original_read(path,*args,**kwargs)
                if path.name=='stat' and reused:
                    reads[str(path)]=reads.get(str(path),0)+1
                    if reads[str(path)]>1:value=value[:-3]+'456'
                return value
            def fixture_path(*parts):
                return proc if parts==('/proc',) else Path(*parts)
            fake_pathlib=types.SimpleNamespace(Path=fixture_path)
            captured=io.StringIO();error=None
            with patch.dict(os.environ,{'RUNNER_TEMP':str(evidence),'SOURCE_SHA':'a'*40},clear=True),patch.object(sys,'argv',['cleanup','postflight',TOKEN]),patch.dict(sys.modules,{'pathlib':fake_pathlib}),patch('subprocess.check_output',return_value=containers),patch.object(type(proc),'open',fake_open),patch.object(type(proc),'read_text',fake_read),patch('time.monotonic',side_effect=[0,4] if expired else lambda:0),contextlib.redirect_stdout(captured):
                try:exec(compile(code,str(WORKFLOW),'exec'),{})
                except SystemExit as exc:error=exc
            status=evidence/'frozen-postflight-cleanup.json'
            return error,json.loads(status.read_text()) if status.exists() else None,captured.getvalue()

    def test_clean_and_unrelated_processes_pass_without_environment_disclosure(self):
        error,status,output=self.invoke([(12,'unrelated','S',b'SECRET=private\0NOTIFICATION_FROZEN_INVOCATION=other\0')])
        self.assertIsNone(error);self.assertEqual(status['fixture_processes'],0);self.assertNotIn('private',output)
    def test_every_compiler_and_detached_child_fails(self):
        for comm in ['go','compile','asm','link','detached child (arbitrary)']:
            with self.subTest(comm=comm):
                error,status,output=self.invoke([(12,comm,'S',MARKER+b'\0')])
                self.assertIsNotNone(error);self.assertEqual(status['fixture_processes'],1);self.assertNotIn(TOKEN,output)
    def test_marker_requires_exact_environment_entry(self):
        error,status,_=self.invoke([(12,'compile','S',b'PREFIX_'+MARKER+b'\0'+MARKER+b'-other\0')])
        self.assertIsNone(error);self.assertEqual(status['fixture_processes'],0)
    def test_same_uid_permission_uncertainty_fails_closed(self):
        error,status,_=self.invoke([(12,'compile','S',b'')],denied=True)
        self.assertIsNotNone(error);self.assertEqual(status['process_inspection_uncertain'],1)
    def test_confirmed_exit_race_is_harmless(self):
        error,status,_=self.invoke([(12,'compile','S',MARKER)],exited=True)
        self.assertIsNone(error);self.assertEqual(status['process_inspection_uncertain'],0)
    def test_zombies_before_and_during_inspection_are_harmless(self):
        for state,transition in [('Z',False),('S',True)]:
            error,status,_=self.invoke([(12,'compile',state,MARKER)],zombie=transition)
            self.assertIsNone(error);self.assertEqual(status['fixture_processes'],0)
    def test_pid_reuse_fails_closed(self):
        error,status,_=self.invoke([(12,'link','S',MARKER)],reused=True)
        self.assertIsNotNone(error);self.assertEqual(status['process_inspection_uncertain'],1)
    def test_environment_bound_fails_closed(self):
        error,status,_=self.invoke([(12,'link','S',b'x'*2097153)])
        self.assertIsNotNone(error);self.assertEqual(status['process_inspection_uncertain'],1)
    def test_scan_deadline_fails_closed(self):
        error,_,_=self.invoke([(12,'link','S',MARKER)],expired=True)
        self.assertIsNotNone(error)
    def test_remaining_container_fails(self):
        error,status,_=self.invoke(containers='container\n')
        self.assertIsNotNone(error);self.assertEqual(status['containers'],1)
    def test_marker_only_applies_to_timed_invocation(self):
        text=WORKFLOW.read_text()
        self.assertEqual(text.count('env NOTIFICATION_FROZEN_INVOCATION="$invocation_marker"'),1)
        self.assertNotIn('export NOTIFICATION_FROZEN_INVOCATION',text)
        self.assertNotIn('NOTIFICATION_FROZEN_INVOCATION:',text)

    def test_new_detached_child_after_census_parent_exit_fails_closed(self):
        error,status,_=self.invoke([(12,'compile','S',MARKER)],replacement=True)
        self.assertIsNotNone(error);self.assertEqual(status['fixture_processes'],0)
        self.assertEqual(status['new_live_identities'],1)
    def test_download_diagnostics_precede_unchanged_pin_and_are_uploaded(self):
        text=WORKFLOW.read_text();gate=text.index("printf '%s  %s")
        for suffix in ['sha256','bytes']:
            name='frozen-goose-download.'+suffix
            self.assertLess(text.index('> "$RUNNER_TEMP/'+name+'"'),gate)
            self.assertIn('${{ runner.temp }}/'+name,text)
        self.assertIn('cce6e6371670f0654adc0ece407b81a22e53ba51e24e17a80ff7a0e25cda8548',text)

    def test_final_census_child_exit_hiding_unlisted_grandchild_fails_closed(self):
        error,status,_=self.invoke([(12,'compile','S',MARKER)],replacement=True,two_generations=True)
        self.assertIsNotNone(error);self.assertEqual(status['fixture_processes'],0)
        self.assertEqual(status['new_live_identities'],0)
        self.assertEqual(status['process_inspection_uncertain'],1)
    def test_new_final_census_zombie_is_unstable(self):
        error,status,_=self.invoke([(12,'compile','S',MARKER)],replacement=True,replacement_zombie=True)
        self.assertIsNotNone(error);self.assertEqual(status['new_live_identities'],1)
