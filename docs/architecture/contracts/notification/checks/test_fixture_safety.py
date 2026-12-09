"""Fake supervisor safety checks plus one short Python pipe/decoder regression.
No Docker/container/database is started.
"""
import hashlib,importlib.util,json,subprocess,tempfile,unittest
from unittest import mock
from pathlib import Path
from repository import ROOT
spec=importlib.util.spec_from_file_location('fixture_supervisor',ROOT/'scripts/notification/postgres_fixture.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Clock:
    def __init__(self):self.value=0
    def __call__(self):return self.value
class Fake:
    def __init__(self,clock):self.clock=clock;self.calls=[];self.supervisor=None;self.exists=False;self.fail=None;self.started=False;self.foreign=False;self.timeout=None;self.create_uncertain_absent=False
    def __call__(self,args,*,timeout,env,cwd,input=None):
        self.calls.append((args,timeout));self.clock.value+=0.1
        if self.timeout and self.timeout in args:
            self.clock.value+=timeout;raise subprocess.TimeoutExpired(args,timeout)
        if args[:3]==['git','rev-parse','HEAD']:return 'a'*40+'\n'
        if args[:3]==['git','status','--porcelain']:return ''
        if args[:3]==['docker','context','inspect']:return 'unix:///var/run/docker.sock\n'
        command=args[3] if args[:3]==['docker','--context','default'] else ''
        if command=='create':
            intent=json.loads((self.supervisor.state/'intent.json').read_text());assert intent['fixture_name']==self.supervisor.name and intent['owner_token']==self.supervisor.token
            self.exists=not self.create_uncertain_absent
            if self.fail=='create':raise KeyboardInterrupt()
            return 'b'*64
        if command=='start':
            self.started=True
            if self.fail=='start':raise KeyboardInterrupt()
        if command=='container':return json.dumps({'ID':'b'*64}) if self.exists else ''
        if command=='inspect':
            return json.dumps([{'Config':{'Labels':{'astracode.notification.owner':'foreign' if self.foreign else self.supervisor.token,'astracode.notification.fixture':'a'*40}},'HostConfig':{'NanoCpus':1000000000,'Memory':536870912,'MemorySwap':536870912,'Tmpfs':{'/var/lib/postgresql/data':'rw,nosuid,nodev,size=268435456'},'Binds':None,'PidsLimit':128,'ShmSize':67108864},'Mounts':[{'Type':'tmpfs'}]}])
        if command=='image':return json.dumps([{'Id':'sha256:'+'c'*64}])
        if command=='port':return '127.0.0.1:54321'
        if command=='rm':
            if self.fail=='cleanup':raise module.FixtureFailure('synthetic removal failure')
            self.exists=False;return ''
        if '-test.run' in args:
            if self.fail=='test':raise module.CommandFailure(1,'synthetic failed test','')
            name=args[args.index('-test.run')+1].strip('^$');return '--- PASS: '+name+' (0.01s)\n'
        return ''
class Safety(unittest.TestCase):
    def execute(self,fail=None,timeout=None,foreign=False,uncertain=False,plan="foundation"):
        temp=tempfile.TemporaryDirectory(prefix='m110-supervisor-unit-');self.addCleanup(temp.cleanup);p=Path(temp.name);clock=Clock();fake=Fake(clock);fake.fail=fail;fake.timeout=timeout;fake.foreign=foreign;fake.create_uncertain_absent=uncertain
        supervisor=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic-test-only','SLICE':plan},runner=fake,clock=clock,state=p/'evidence',lock_path=p/'lock');fake.supervisor=supervisor
        code=supervisor.run();return code,supervisor,fake
    def test_success_observes_resources_and_records_elapsed(self):
        code,s,f=self.execute();self.assertEqual(code,0);self.assertEqual(s.receipt['fixture_result'],'passed');self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists);self.assertGreater(s.receipt['elapsed_seconds'],0);self.assertEqual(s.receipt['resource_observation']['Memory'],536870912)
        create=next(c for c,_ in f.calls if c[:4]==['docker','--context','default','create']);self.assertIn('--name',create);self.assertEqual(create[create.index('--name')+1],s.name)
    def test_failed_test_still_has_independent_successful_cleanup(self):
        code,s,f=self.execute(fail='test');self.assertNotEqual(code,0);self.assertEqual(s.receipt['fixture_result'],'failed');self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists)
    def test_start_interrupted_before_id_response_still_removes_known_identity(self):
        code,s,f=self.execute(fail='start');self.assertNotEqual(code,0);self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists)
    def test_uncertain_create_can_be_resolved_by_owned_name(self):
        code,s,f=self.execute(fail='create');self.assertNotEqual(code,0);self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists)
    def test_uncertain_create_absence_is_not_fabricated_cleanup_proof(self):
        code,s,f=self.execute(fail='create',uncertain=True);self.assertNotEqual(code,0);self.assertFalse(s.receipt['cleanup_verified']);self.assertIn('uncertain',s.receipt['cleanup_result'])
    def test_cleanup_failure_independent_from_passing_tests(self):
        code,s,f=self.execute(fail='cleanup');self.assertNotEqual(code,0);self.assertEqual(s.receipt['fixture_result'],'passed');self.assertFalse(s.receipt['cleanup_verified'])
    def test_foreign_identity_never_removed(self):
        code,s,f=self.execute(foreign=True);self.assertNotEqual(code,0);self.assertFalse(s.receipt['cleanup_verified']);self.assertFalse(any(c[:4]==['docker','--context','default','rm'] for c,_ in f.calls))
    def test_timeout_reserves_cleanup_and_does_not_retry(self):
        code,s,f=self.execute(timeout='start');self.assertNotEqual(code,0);self.assertEqual(s.receipt['fixture_result'],'timed_out');self.assertTrue(s.receipt['cleanup_verified']);self.assertLessEqual(s.receipt['elapsed_seconds'],300);self.assertEqual(sum(c[:4]==['docker','--context','default','create'] for c,_ in f.calls),1)
    def test_enrollment_environment_cannot_bypass_lock_timeout(self):
        for key in ['NOTIFICATION_FIXTURE_ENROLLED','NOTIFICATION_FIXTURE_STATE']:
            for value in ['0','1','/tmp/foreign']:
                calls=[];s=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic',key:value},runner=lambda *a,**k:calls.append(a))
                with self.assertRaises(module.FixtureFailure):s.run()
                self.assertEqual(calls,[])
    def test_lock_contention_never_starts_container(self):
        import fcntl
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);lock=open(p/'lock','w');self.addCleanup(lock.close);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            calls=[];s=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},runner=lambda *a,**k:calls.append(a),state=p/'state',lock_path=p/'lock')
            self.assertNotEqual(s.run(),0);self.assertEqual(calls,[]);self.assertTrue(s.receipt['cleanup_verified'])

    def test_every_public_entry_rejects_inherited_enrollment_before_engine_access(self):
        import os
        env=dict(os.environ,NOTIFICATION_FIXTURE_ALLOW='1',NOTIFICATION_RESOURCE_AUTH_REF='synthetic',NOTIFICATION_FIXTURE_ENROLLED='1')
        for args in [['bash','scripts/test-notification-postgres.sh'],['python3','scripts/notification/postgres_fixture.py'],['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants']]:
            result=subprocess.run(args,cwd=ROOT,env=env,capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode,2);self.assertIn('Inherited fixture enrollment/state is forbidden',result.stderr)
    def test_generic_wrapper_rejects_mixed_notification_window(self):
        result=subprocess.run(['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants','OtherSuite'],cwd=ROOT,capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,2);self.assertIn('exclusive bounded invocation',result.stderr)

    def test_managed_plan_executes_only_new_role_sql(self):
        code,s,f=self.execute(plan='managed');self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^TestManagedRuntimeRoleSQL$'])

    def test_candidate_plan_runs_only_real_central_sql_tests(self):
        code,s,f=self.execute(plan='coordination-candidate')
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1].strip('^$') for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['TestDigestCandidateNativeTimestampPrecision','TestDigestCandidateRequestBudgetSQL','TestConflictCandidateImmutableSQL','TestDigestCandidateGenerationBindingSQL','TestCoordinationCandidateHelpersSQL'])
        self.assertEqual(len(s.receipt['candidate_sql_sha256']),64)
        self.assertEqual(len(s.receipt['candidate_grants_sha256']),64)
        self.assertTrue(s.receipt['candidate_overlay_committed'])
        self.assertFalse(any('migrate_down'==c['stage'] for c in s.receipt['commands']))

    def test_tcp_readiness_and_failure_diagnostics_preserve_cleanup(self):
        code,s,f=self.execute(fail='test')
        self.assertNotEqual(code,0)
        readiness=[args[-1] for args,_ in f.calls if 'pg_isready' in args[-1]]
        self.assertEqual(len(readiness),1)
        self.assertIn('pg_isready -h 127.0.0.1 -p 5432 -U postgres',readiness[0])
        self.assertTrue(s.receipt['failure_logs_collected'])
        self.assertTrue((s.state/'container-failure.log').is_file())
        self.assertTrue(s.receipt['cleanup_verified'])
        self.assertEqual(sum(c[:4]==['docker','--context','default','create'] for c,_ in f.calls),1)


class DiagnosticFake(Fake):
    def __init__(self,clock,mode):super().__init__(clock);self.mode=mode
    def __call__(self,args,*,timeout,env,cwd,input=None):
        if '-test.run' in args:
            self.calls.append((args,timeout))
            secret=self.supervisor.redactions[0]
            out='first-sample\n'+'x'*22000+'\nlast-sample μ '+secret+' '+env['DIAGNOSTIC_SECRET']
            err='stderr-prefix '+self.supervisor.redactions[1]
            if self.mode=='failure':raise module.CommandFailure(1,out,err)
            if self.mode=='empty-timeout':raise subprocess.TimeoutExpired(args,timeout)
            failure=subprocess.TimeoutExpired(args,timeout,output=out.encode()+b'\xe2\x82',stderr=err.encode()+b'\xf0\x9f')
            failure.process_cleanup_verified=self.mode=='joined-timeout'
            raise failure
        return super().__call__(args,timeout=timeout,env=env,cwd=cwd,input=input)

class CandidateDiagnostics(unittest.TestCase):
    def execute(self,mode):
        temp=tempfile.TemporaryDirectory(prefix='m110-candidate-diagnostics-');self.addCleanup(temp.cleanup);p=Path(temp.name);clock=Clock();fake=DiagnosticFake(clock,mode)
        s=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic-only','SLICE':'coordination-candidate','DIAGNOSTIC_SECRET':'external-secret-marker'},runner=fake,clock=clock,state=p/'evidence',lock_path=p/'lock');fake.supervisor=s
        return s.run(),s,fake
    def test_complete_failure_output_and_candidate_secret_redaction(self):
        code,s,f=self.execute('failure');self.assertNotEqual(code,0);self.assertTrue(s.receipt['cleanup_verified']);self.assertTrue(s.receipt['process_cleanup_verified']);self.assertFalse(f.exists)
        row=next(r for r in s.receipt['commands'] if r['result']=='failed');d=row['diagnostics'];data=(s.state/d['path']).read_bytes();text=data.decode()
        self.assertIn('first-sample\n'+'x'*22000,text);self.assertIn('last-sample μ [redacted] [redacted]',text);self.assertIn('stderr-prefix [redacted]',text)
        for secret in [*s.redactions,'external-secret-marker']:self.assertNotIn(secret,text)
        self.assertEqual(d['sha256'],hashlib.sha256(data).hexdigest());self.assertEqual(d['bytes'],len(data));self.assertEqual(d['capture'],'all_available_output');self.assertEqual(d['evidence_status'],'incomplete')
        self.assertEqual(sum('-test.run' in args for args,_ in f.calls),1)
    def test_timeout_capture_replaces_partial_utf8_and_preserves_cleanup_distinction(self):
        for mode in ['joined-timeout','uncertain-timeout','empty-timeout']:
            with self.subTest(mode=mode):
                code,s,f=self.execute(mode);self.assertNotEqual(code,0);self.assertEqual(s.receipt['fixture_result'],'timed_out');self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists)
                self.assertEqual(s.receipt['process_cleanup_verified'],mode=='joined-timeout')
                row=next(r for r in s.receipt['commands'] if r['result']=='timed_out');d=row['diagnostics'];text=(s.state/d['path']).read_text()
                self.assertEqual(d['evidence_status'],'incomplete');self.assertEqual(d['stdout_available'],mode!='empty-timeout');self.assertEqual(d['stderr_available'],mode!='empty-timeout')
                if mode!='empty-timeout':self.assertIn('first-sample\n'+'x'*22000,text);self.assertIn('last-sample μ [redacted] [redacted]�',text);self.assertIn('stderr-prefix [redacted]�',text)
                for secret in [*s.redactions,'external-secret-marker']:self.assertNotIn(secret,text)
                self.assertEqual(sum('-test.run' in args for args,_ in f.calls),1)
                self.assertEqual(sum(args[:4]==['docker','--context','default','create'] for args,_ in f.calls),1)

class CandidateRunner(unittest.TestCase):
    def test_timeout_drain_joins_once_without_duplicate_output(self):
        process=mock.Mock(pid=12345);process.communicate.side_effect=[subprocess.TimeoutExpired(['synthetic'],95,output=b'prefix'),('prefix final','error-final')]
        with mock.patch.object(module.subprocess,'Popen',return_value=process) as spawn,mock.patch.object(module.os,'killpg') as kill:
            with self.assertRaises(subprocess.TimeoutExpired) as caught:module.Runner()(['synthetic'],timeout=95,env={},cwd=ROOT)
        self.assertEqual(caught.exception.output,'prefix final');self.assertTrue(caught.exception.process_cleanup_verified);self.assertEqual(process.communicate.call_args_list,[mock.call(None,timeout=92),mock.call(timeout=2)])
        kill.assert_called_once_with(12345,module.signal.SIGKILL);self.assertEqual(spawn.call_count,1);self.assertEqual(spawn.call_args.kwargs['encoding'],'utf-8');self.assertEqual(spawn.call_args.kwargs['errors'],'replace')
    def test_bounded_drain_join_and_uncertain_termination_keep_available_prefix(self):
        for join_fails in [False,True]:
            with self.subTest(join_fails=join_fails):
                process=mock.Mock(pid=12345);process.communicate.side_effect=[subprocess.TimeoutExpired(['synthetic'],95,output=b'initial',stderr=b'initial-error'),subprocess.TimeoutExpired(['synthetic'],2)]
                if join_fails:process.wait.side_effect=subprocess.TimeoutExpired(['synthetic'],1)
                with mock.patch.object(module.subprocess,'Popen',return_value=process),mock.patch.object(module.os,'killpg'):
                    with self.assertRaises(subprocess.TimeoutExpired) as caught:module.Runner()(['synthetic'],timeout=95,env={},cwd=ROOT)
                self.assertEqual(caught.exception.output,b'initial');self.assertEqual(caught.exception.stderr,b'initial-error');self.assertFalse(caught.exception.process_cleanup_verified)
                process.wait.assert_called_once_with(timeout=1);process.stdout.close.assert_called_once();process.stderr.close.assert_called_once();self.assertEqual(process.communicate.call_count,2)
    def test_interruption_uses_bounded_join_and_does_not_claim_complete_process_cleanup(self):
        process=mock.Mock(pid=12345);process.communicate.side_effect=KeyboardInterrupt();process.wait.side_effect=subprocess.TimeoutExpired(['synthetic'],1)
        with mock.patch.object(module.subprocess,'Popen',return_value=process),mock.patch.object(module.os,'killpg'):
            with self.assertRaises(KeyboardInterrupt) as caught:module.Runner()(['synthetic'],timeout=95,env={},cwd=ROOT)
        self.assertFalse(caught.exception.process_cleanup_verified);process.wait.assert_called_once_with(timeout=1);process.stdout.close.assert_called_once();process.stderr.close.assert_called_once()

class CandidateRunnerPipe(unittest.TestCase):
    def test_incomplete_utf8_timeout_drains_actual_python_pipe(self):
        # Short isolated decoder test for hosted CI, not a SQL/container fixture.
        import os,sys
        script="import os,signal; os.write(1,b'first-sample\\n\\xe2\\x82'); os.write(2,b'stderr-prefix\\n\\xf0\\x9f'); signal.pause()"
        real_popen=subprocess.Popen;children=[]
        def spawn(*args,**kwargs):
            child=real_popen(*args,**kwargs);children.append(child);return child
        with mock.patch.object(module.subprocess,'Popen',side_effect=spawn):
            with self.assertRaises(subprocess.TimeoutExpired) as caught:module.Runner()([sys.executable,'-c',script],timeout=2,env=dict(os.environ),cwd=ROOT)
        self.assertEqual(caught.exception.output,'first-sample\n�');self.assertEqual(caught.exception.stderr,'stderr-prefix\n�');self.assertTrue(caught.exception.process_cleanup_verified);self.assertEqual(children[0].returncode,-module.signal.SIGKILL);self.assertEqual(len(children),1)
