"""Supervisor tests use fake commands/clock only: no Docker/container/database is started."""
import hashlib,importlib.util,json,shutil,subprocess,tempfile,unittest
from pathlib import Path
from unittest import mock
from repository import ROOT
spec=importlib.util.spec_from_file_location('fixture_supervisor',ROOT/'scripts/notification/postgres_fixture.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
MODERATION_GROUPS=[
    'TestModerationSQLAtomicity',
    'TestModerationSQLReplayAndConflict',
    'TestModerationSQLPrivacy',
]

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
            self.create_args=list(args)
            intent=json.loads((self.supervisor.state/'intent.json').read_text());assert intent['fixture_name']==self.supervisor.name and intent['owner_token']==self.supervisor.token
            self.exists=not self.create_uncertain_absent
            if self.fail=='create':raise KeyboardInterrupt()
            return 'b'*64
        if command=='start':
            self.started=True
            if self.fail=='start':raise KeyboardInterrupt()
        if command=='container':return json.dumps({'ID':'b'*64}) if self.exists else ''
        if command=='inspect':
            path,options=self.create_args[self.create_args.index('--tmpfs')+1].split(':',1)
            return json.dumps([{'Config':{'Labels':{'astracode.notification.owner':'foreign' if self.foreign else self.supervisor.token,'astracode.notification.fixture':'a'*40}},'HostConfig':{'NanoCpus':1000000000,'Memory':536870912,'MemorySwap':536870912,'Tmpfs':{path:options},'Binds':None,'PidsLimit':128,'ShmSize':67108864},'Mounts':[{'Type':'tmpfs'}]}])
        if command=='image':return json.dumps([{'Id':'sha256:'+'c'*64}])
        if command=='port':return '127.0.0.1:'+('54322' if self.fail=='port' else '54321')
        if command=='rm':
            if self.fail=='cleanup':raise module.FixtureFailure('synthetic removal failure')
            self.exists=False;return ''
        if '-test.run' in args:
            self.test_env=dict(env)
            if self.fail=='test':raise module.CommandFailure(1,'synthetic failed test','')
            name=args[args.index('-test.run')+1].strip('^$')
            outcome='SKIP' if self.fail=='skip' else 'PASS'
            return f'--- {outcome}: {name} (0.01s)\n'
        return ''
class Safety(unittest.TestCase):
    def execute(self,fail=None,timeout=None,foreign=False,uncertain=False,slice_name='foundation',root=ROOT):
        temp=tempfile.TemporaryDirectory(prefix='m110-supervisor-unit-');self.addCleanup(temp.cleanup);p=Path(temp.name);clock=Clock();fake=Fake(clock);fake.fail=fail;fake.timeout=timeout;fake.foreign=foreign;fake.create_uncertain_absent=uncertain
        supervisor=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic-test-only','SLICE':slice_name},runner=fake,clock=clock,root=root,state=p/'evidence',lock_path=p/'lock');fake.supervisor=supervisor
        with mock.patch.object(module,'local_broker_port',return_value='54321'):
            code=supervisor.run()
        return code,supervisor,fake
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
        for args in [['bash','scripts/test-notification-postgres.sh'],['bash','scripts/test-notification-kafka.sh'],['python3','scripts/notification/postgres_fixture.py'],['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants']]:
            result=subprocess.run(args,cwd=ROOT,env=env,capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode,2);self.assertIn('Inherited fixture enrollment/state is forbidden',result.stderr)
    def test_generic_wrapper_rejects_mixed_notification_window(self):
        result=subprocess.run(['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants','OtherSuite'],cwd=ROOT,capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,2);self.assertIn('exclusive bounded invocation',result.stderr)

    def moderation_root(self,groups=MODERATION_GROUPS):
        temp=tempfile.TemporaryDirectory(prefix='m110-moderation-selector-')
        self.addCleanup(temp.cleanup)
        root=Path(temp.name)
        source=root/module.POSTGRES_PACKAGE/'moderation_live_test.go'
        source.parent.mkdir(parents=True)
        source.write_text('package fixture\n'+''.join(f'func {name}(t *testing.T) {{}}\n' for name in groups))
        fixture_paths=[
            ROOT/'scripts/notification/postgres_fixture.py',
            ROOT/'scripts/notification/fixture-roles.sql',
            *(ROOT/'services/notification/migrations').glob('*.sql'),
        ]
        for path in fixture_paths:
            target=root/path.relative_to(ROOT)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,target)
        return root,source

    def test_moderation_runs_only_the_actual_registered_groups(self):
        root,source=self.moderation_root()
        code,s,f=self.execute(slice_name='moderation',root=root)
        self.assertEqual(code,0)
        self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^'+name+'$' for name in MODERATION_GROUPS])
        self.assertEqual(s.receipt['slice'],'moderation')
        self.assertEqual(s.receipt['test_groups'],MODERATION_GROUPS)
        self.assertEqual(
            s.receipt['artifact_sha256'][source.relative_to(root).as_posix()],
            hashlib.sha256(source.read_bytes()).hexdigest(),
        )
        self.assertFalse(any('down' in args for args,_ in f.calls))
        self.assertTrue(any(
            any('pg_isready -h 127.0.0.1' in arg for arg in args) for args,_ in f.calls
        ))

    def test_missing_moderation_source_never_claims_foundation_coverage(self):
        for missing in [None,MODERATION_GROUPS[1]]:
            with self.subTest(missing=missing):
                root,source=self.moderation_root([name for name in MODERATION_GROUPS if name!=missing])
                if missing is None:
                    source.unlink()
                calls=[]
                state=root/'state'
                lock_path=root/'lock'
                s=module.Supervisor(
                    {'SLICE':'moderation','NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},
                    root=root,runner=lambda *a,**k:calls.append(a),state=state,lock_path=lock_path,
                )
                with self.assertRaisesRegex(module.FixtureFailure,'Missing actual moderation'):
                    s.run()
                self.assertEqual(calls,[])
                self.assertFalse(state.exists())
                self.assertFalse(lock_path.exists())

    def test_moderation_skip_is_a_failed_fixture(self):
        root,_=self.moderation_root()
        code,s,f=self.execute(fail='skip',slice_name='moderation',root=root)
        self.assertNotEqual(code,0)
        self.assertEqual(s.receipt['fixture_result'],'failed')
        self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^'+MODERATION_GROUPS[0]+'$'])

    def test_moderation_kafka_runs_only_the_registered_broker_group(self):
        code,s,f=self.execute(slice_name='moderation-kafka')
        self.assertEqual(code,0)
        self.assertTrue(s.receipt['cleanup_verified'])
        self.assertEqual(s.receipt['fixture_kind'],'kafka')
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^TestModerationKafkaRebalanceReplayAndHold$'])
        self.assertEqual(s.receipt['test_groups'],['TestModerationKafkaRebalanceReplayAndHold'])
        self.assertIn('scripts/test-notification-kafka.sh',s.receipt['artifact_sha256'])
        self.assertEqual(sum(args[:4]==['docker','--context','default','create'] for args,_ in f.calls),1)
        self.assertFalse(any({'psql','createdb','up','scripts/notification/prepare-goose.py'}.intersection(args) for args,_ in f.calls))
        self.assertIn(module.KAFKA_IMAGE,next(args for args,_ in f.calls if args[:5]==['docker','--context','default','image','inspect']))
        self.assertIn(module.KAFKA_PACKAGE,next(args for args,_ in f.calls if args[:2]==['go','test']))
        self.assertIn('127.0.0.1:54321:9094',f.create_args)
        self.assertIn('KAFKA_CFG_ADVERTISED_LISTENERS=INTERNAL://127.0.0.1:9092,EXTERNAL://127.0.0.1:54321',f.create_args)
        self.assertIn('KAFKA_CFG_OFFSETS_TOPIC_REPLICATION_FACTOR=1',f.create_args)
        self.assertIn('/bitnami/kafka:rw,nosuid,nodev,size=268435456,uid=1001,gid=0',f.create_args)
        self.assertEqual(s.receipt['resource_observation']['Memory'],536870912)
        self.assertEqual(f.test_env['NOTIFICATION_TEST_KAFKA_PORT'],'54321')
        self.assertEqual(f.test_env['NOTIFICATION_TEST_KAFKA_CLUSTER_ID'],s.receipt['cluster_id'])
        self.assertEqual(f.test_env['NOTIFICATION_TEST_SOURCE'],'a'*40)
        self.assertLessEqual(s.receipt['elapsed_seconds'],300)

    def test_moderation_kafka_failure_skip_timeout_and_port_mismatch_cleanup(self):
        for fail,timeout in [('test',None),('skip',None),('port',None),(None,'/opt/bitnami/kafka/bin/kafka-topics.sh')]:
            with self.subTest(fail=fail,timeout=timeout):
                code,s,f=self.execute(fail=fail,timeout=timeout,slice_name='moderation-kafka')
                self.assertNotEqual(code,0)
                self.assertTrue(s.receipt['cleanup_verified'])
                self.assertFalse(f.exists)
                self.assertEqual(sum(args[:4]==['docker','--context','default','create'] for args,_ in f.calls),1)
                self.assertLessEqual(s.receipt['elapsed_seconds'],300)

    def test_moderation_kafka_never_reads_foreign_broker_logs(self):
        code,s,f=self.execute(foreign=True,slice_name='moderation-kafka')
        self.assertNotEqual(code,0)
        self.assertEqual(s.receipt['cleanup_result'],'foreign_identity_not_removed')
        self.assertFalse(any(args[:4]==['docker','--context','default','logs'] for args,_ in f.calls))

    def test_missing_moderation_kafka_source_rejected_before_lock_or_engine(self):
        for missing_declaration in (False,True):
            with self.subTest(missing_declaration=missing_declaration), tempfile.TemporaryDirectory() as temp:
                root=Path(temp)
                if missing_declaration:
                    source=root/module.KAFKA_PACKAGE/'moderation_broker_live_test.go'
                    source.parent.mkdir(parents=True)
                    source.write_text('package kafka\n')
                calls=[]
                supervisor=module.Supervisor(
                    {'SLICE':'moderation-kafka','NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},
                    root=root,runner=lambda *a,**k:calls.append(a),state=root/'state',lock_path=root/'lock',
                )
                with self.assertRaisesRegex(module.FixtureFailure,'Missing actual moderation'):
                    supervisor.run()
                self.assertEqual(calls,[])
                self.assertFalse((root/'lock').exists())
