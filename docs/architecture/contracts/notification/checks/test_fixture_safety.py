"""Supervisor tests use fake commands/clock only: no Docker/container/database is started."""
import importlib.util,json,subprocess,tempfile,unittest
from pathlib import Path
from repository import ROOT
spec=importlib.util.spec_from_file_location('fixture_supervisor',ROOT/'scripts/notification/postgres_fixture.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Clock:
    def __init__(self):self.value=0
    def __call__(self):return self.value
class Fake:
    def __init__(self,clock):self.clock=clock;self.calls=[];self.supervisor=None;self.exists=False;self.fail=None;self.started=False;self.foreign=False;self.timeout=None;self.create_uncertain_absent=False;self.image_observation=None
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
        if command=='image':return json.dumps(self.image_observation if self.image_observation is not None else [json.loads((ROOT/'scripts/notification/testdata/postgres-15.6/index-inspect.json').read_text())])
        if command=='port':return '127.0.0.1:54321'
        if command=='rm':
            if self.fail=='cleanup':raise module.FixtureFailure('synthetic removal failure')
            self.exists=False;return ''
        if '-test.run' in args:
            if self.fail=='test':raise module.CommandFailure(1,'synthetic failed test','')
            name=args[args.index('-test.run')+1].strip('^$');return '--- PASS: '+name+' (0.01s)\n'
        return ''
class Safety(unittest.TestCase):
    def execute(self,fail=None,timeout=None,foreign=False,uncertain=False,plan='foundation',image=None):
        temp=tempfile.TemporaryDirectory(prefix='m110-supervisor-unit-');self.addCleanup(temp.cleanup);p=Path(temp.name);clock=Clock();fake=Fake(clock);fake.fail=fail;fake.timeout=timeout;fake.foreign=foreign;fake.create_uncertain_absent=uncertain;fake.image_observation=image
        env={'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic-test-only','SLICE':plan}
        if plan=='auth-directory-candidate':env.update(AUTH_DIRECTORY_FIXTURE_ALLOW='1',AUTH_DIRECTORY_RESOURCE_AUTH_REF='synthetic-test-only')
        supervisor=module.Supervisor(env,runner=fake,clock=clock,state=p/'evidence',lock_path=p/'lock');fake.supervisor=supervisor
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

    def test_auth_candidate_requires_separate_authority_before_engine(self):
        for extra in [{},{'AUTH_DIRECTORY_FIXTURE_ALLOW':'1','AUTH_DIRECTORY_RESOURCE_AUTH_REF':'wrong'}]:
            calls=[];env={'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic','SLICE':'auth-directory-candidate',**extra}
            s=module.Supervisor(env,runner=lambda *a,**k:calls.append(a))
            with self.assertRaisesRegex(module.FixtureFailure,'Separate exact-source Auth'):s.run()
            self.assertEqual(calls,[])

    def test_auth_candidate_missing_named_source_never_falls_back(self):
        calls=[];env={'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic','AUTH_DIRECTORY_FIXTURE_ALLOW':'1','AUTH_DIRECTORY_RESOURCE_AUTH_REF':'synthetic','SLICE':'auth-directory-candidate'}
        from unittest import mock
        with mock.patch.object(module,'AUTH_DIRECTORY_TESTS',['TestMissingAuthOwnerSQL']):
            with self.assertRaisesRegex(module.FixtureFailure,'Missing actual Auth'):module.Supervisor(env,runner=lambda *a,**k:calls.append(a)).run()
        self.assertEqual(calls,[])

    def test_auth_candidate_isolated_db_groups_and_temporary_migration_only(self):
        code,s,f=self.execute(plan='auth-directory-candidate');self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        tests=[a[a.index('-test.run')+1].strip('^$') for a,_ in f.calls if '-test.run' in a]
        self.assertEqual(tests,module.AUTH_DIRECTORY_TESTS);self.assertTrue(s.receipt['candidate_only'])
        compile=next(a for a,_ in f.calls if a[:2]==['go','test']);self.assertEqual(compile[-1],'./services/auth/internal/adapter/outbound/persistence/postgres')
        self.assertFalse(any('notification_db' in a or 'down' in a or 'pull' in a or 'build' in a for a,_ in f.calls))
        self.assertEqual((s.state/'auth-candidate-migrations/00002_moderator_snapshots.sql').read_bytes(),(ROOT/module.AUTH_DIRECTORY_CANDIDATE/'00002_moderator_snapshots.candidate.sql').read_bytes())
        self.assertIn(str(module.AUTH_DIRECTORY_CANDIDATE/'fixture-grants.candidate.sql'),s.receipt['artifact_sha256'])
        self.assertLessEqual(s.receipt['elapsed_seconds'],300)

    def test_auth_candidate_failure_and_timeout_cleanup_without_retry(self):
        for options in [{'fail':'test'},{'timeout':'-test.timeout=90s'}]:
            code,s,f=self.execute(plan='auth-directory-candidate',**options);self.assertNotEqual(code,0);self.assertTrue(s.receipt['cleanup_verified']);self.assertFalse(f.exists)
            self.assertEqual(sum(a[:4]==['docker','--context','default','create'] for a,_ in f.calls),1)
            self.assertLessEqual(s.receipt['elapsed_seconds'],300)

    def test_image_observation_count_and_graph_reject_before_fixture_or_compile(self):
        actual=json.loads((ROOT/'scripts/notification/testdata/postgres-15.6/index-inspect.json').read_text())
        for image in [[],[actual,actual],actual,[{'Id':actual['Id']}]]:
            with self.subTest(shape=type(image).__name__):
                code,s,f=self.execute(image=image)
                self.assertNotEqual(code,0)
                self.assertTrue(s.receipt['cleanup_verified'])
                self.assertFalse(any(c[:4]==['docker','--context','default','create'] or c[:2]==['go','test'] for c,_ in f.calls))

    def test_common_image_call_preserves_actual_index_id_in_create_and_receipt(self):
        code,s,f=self.execute()
        self.assertEqual(code,0)
        identity=s.receipt['image_identity']
        self.assertEqual(identity['representation'],'index_backed')
        self.assertEqual(identity['observed_id'],s.receipt['image_id'])
        self.assertNotEqual(identity['observed_id'],identity['verified_config'])
        create=next(c for c,_ in f.calls if c[:4]==['docker','--context','default','create'])
        self.assertEqual(create[-1],identity['observed_id'])
