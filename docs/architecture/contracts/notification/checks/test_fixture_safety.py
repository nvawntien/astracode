"""Supervisor tests use fake commands/clock only: no Docker/container/database is started."""
import hashlib,importlib.util,json,shutil,subprocess,tempfile,unittest
from pathlib import Path
from unittest import mock
from repository import ROOT
spec=importlib.util.spec_from_file_location('fixture_supervisor',ROOT/'scripts/notification/postgres_fixture.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Clock:
    def __init__(self):self.value=0
    def __call__(self):return self.value
class Fake:
    def __init__(self,clock):self.clock=clock;self.calls=[];self.supervisor=None;self.exists=False;self.fail=None;self.started=False;self.foreign=False;self.timeout=None;self.create_uncertain_absent=False;self.create_args=[];self.test_envs=[]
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
            return json.dumps([{'Config':{'Labels':{'astracode.notification.owner':'foreign' if self.foreign else self.supervisor.token,'astracode.notification.fixture':'a'*40}},'HostConfig':{'NanoCpus':1000000000,'Memory':536870912,'MemorySwap':536870912,'Tmpfs':dict([self.create_args[self.create_args.index('--tmpfs')+1].split(':',1)]),'Binds':None,'PidsLimit':128,'ShmSize':67108864},'Mounts':[{'Type':'tmpfs'}]}])
        if command=='image':return json.dumps([{'Id':'sha256:'+'c'*64}])
        if command=='port':return '127.0.0.1:'+('54322' if self.fail=='port' else '54321')
        if command=='rm':
            if self.fail=='cleanup':raise module.FixtureFailure('synthetic removal failure')
            self.exists=False;return ''
        if '-test.run' in args:
            self.test_envs.append(dict(env))
            if self.fail=='test':raise module.CommandFailure(1,'synthetic failed test','')
            name=args[args.index('-test.run')+1].strip('^$')
            if self.fail=='skip':return '--- SKIP: '+name+' (0.01s)\n'
            return '--- PASS: '+name+' (0.01s)\n'
        return ''
class Safety(unittest.TestCase):
    def execute(self,fail=None,timeout=None,foreign=False,uncertain=False,plan="foundation",root=ROOT):
        temp=tempfile.TemporaryDirectory(prefix='m110-supervisor-unit-');self.addCleanup(temp.cleanup);p=Path(temp.name);clock=Clock();fake=Fake(clock);fake.fail=fail;fake.timeout=timeout;fake.foreign=foreign;fake.create_uncertain_absent=uncertain
        supervisor=module.Supervisor({'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic-test-only','SLICE':plan},runner=fake,clock=clock,state=p/'evidence',lock_path=p/'lock',root=root);fake.supervisor=supervisor
        with mock.patch.object(module,'local_broker_port',return_value='54321'):code=supervisor.run()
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
        for args in [['bash','scripts/test-notification-postgres.sh'],['python3','scripts/notification/postgres_fixture.py'],['bash','scripts/test-notification-kafka.sh'],['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants']]:
            result=subprocess.run(args,cwd=ROOT,env=env,capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode,2);self.assertIn('Inherited fixture enrollment/state is forbidden',result.stderr)
    def test_generic_wrapper_rejects_mixed_notification_window(self):
        result=subprocess.run(['bash','scripts/test-postgres-integration.sh','TestFoundationSchemaInvariants','OtherSuite'],cwd=ROOT,capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,2);self.assertIn('exclusive bounded invocation',result.stderr)

    def test_managed_plan_executes_only_new_role_sql(self):
        if not (ROOT/module.POSTGRES_PACKAGE/'managed_live_test.go').is_file():
            # DEV-READY member branches intentionally do not import R10's managed
            # implementation. Test its absence as refusal, not SKIP or success.
            calls=[];s=module.Supervisor({'SLICE':'managed','NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},runner=lambda *a,**k:calls.append(a))
            with self.assertRaisesRegex(module.FixtureFailure,'Missing actual managed'):s.run()
            self.assertEqual(calls,[]);return
        code,s,f=self.execute(plan='managed');self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^TestManagedRuntimeRoleSQL$'])

    def feature_root(self,plan):
        temp=tempfile.TemporaryDirectory(prefix='m110-selector-synthetic-');self.addCleanup(temp.cleanup);root=Path(temp.name)
        package,flags,groups=module.PLANS[plan]
        for name,file in groups.items():
            path=root/package/file;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text((path.read_text() if path.exists() else 'package fixture\n')+'func '+name+'(t *testing.T) {}\n')
        if plan=='realtime':
            (root/package/'replica_live_fixture_test.go').write_text('package fixture\nfunc runC04OwningReplicaFixture(t *testing.T) {}\n')
            (root/package/'replica_live_transport_test.go').write_text('package fixture\n')
        for path in ['scripts/notification/postgres_fixture.py','scripts/test-notification-kafka.sh','scripts/notification/fixture-roles.sql',*[str(p.relative_to(ROOT)) for p in (ROOT/'services/notification/migrations').glob('*.sql')]]:
            target=root/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,target)
        return root

    def test_inbox_runs_actual_feature_groups_never_foundation_or_version_probes(self):
        root=self.feature_root('inbox');code,s,f=self.execute(plan='inbox',root=root)
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        names=[a[a.index('-test.run')+1] for a,_ in f.calls if '-test.run' in a]
        self.assertEqual(names,['^TestInboxSnapshotConsistency$','^TestReadRetryAfterMutation$'])
        self.assertFalse(any('down' in a for a,_ in f.calls))
        self.assertEqual(s.receipt['artifact_sha256']['scripts/notification/postgres_fixture.py'],hashlib.sha256((ROOT/'scripts/notification/postgres_fixture.py').read_bytes()).hexdigest())

    def test_realtime_registers_owning_member_helper_with_explicit_tag(self):
        code,s,f=self.execute(plan='realtime',root=self.feature_root('realtime'))
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        compile=next(a for a,_ in f.calls if a[:2]==['go','test'])
        self.assertIn('-tags=notification_fixture',compile);self.assertEqual(compile[-1],module.REALTIME_PACKAGE)
        names=[a[a.index('-test.run')+1] for a,_ in f.calls if '-test.run' in a]
        self.assertEqual(names,['^TestRealtimeReplicaAcceptance$'])

    def test_realtime_revision_registers_four_actual_groups_without_c04(self):
        code,s,f=self.execute(plan='realtime-revision',root=self.feature_root('realtime-revision'))
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        compile=next(a for a,_ in f.calls if a[:2]==['go','test'])
        self.assertEqual(compile[-1],module.POSTGRES_PACKAGE)
        self.assertNotIn('-tags=notification_fixture',compile)
        names=[a[a.index('-test.run')+1] for a,_ in f.calls if '-test.run' in a]
        self.assertEqual(names,['^'+name+'$' for name in module.PLANS['realtime-revision'][2]])
        self.assertEqual(s.receipt['slice'],'realtime-revision')
        self.assertEqual(s.env['SLICE'],'realtime')

    def test_missing_feature_source_rejected_before_engine_or_lock(self):
        for plan in ['inbox','realtime','realtime-revision','moderation','moderation-kafka']:
            root=self.feature_root(plan);package,_,groups=module.PLANS[plan];(root/package/next(iter(groups.values()))).unlink()
            calls=[];s=module.Supervisor({'SLICE':plan,'NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},root=root,runner=lambda *a,**k:calls.append(a))
            with self.assertRaisesRegex(module.FixtureFailure,'Missing actual'):s.run()
            self.assertEqual(calls,[])

    def test_missing_moderation_source_never_claims_foundation_coverage(self):
        root=self.feature_root('moderation');(root/module.POSTGRES_PACKAGE/'moderation_live_test.go').unlink()
        calls=[];s=module.Supervisor({'SLICE':'moderation','NOTIFICATION_FIXTURE_ALLOW':'1','NOTIFICATION_RESOURCE_AUTH_REF':'synthetic'},root=root,runner=lambda *a,**k:calls.append(a))
        with self.assertRaisesRegex(module.FixtureFailure,'Missing actual moderation'):s.run()
        self.assertEqual(calls,[])

    def test_realtime_missing_member_helper_rejected_before_resources(self):
        root=self.feature_root('realtime');(root/module.REALTIME_PACKAGE/'replica_live_fixture_test.go').unlink()
        with self.assertRaisesRegex(module.FixtureFailure,'Missing actual member C04'):module.resolve_plan(root,'realtime')

    def test_legacy_member_baseline_does_not_require_managed_implementation(self):
        root=self.feature_root('inbox');code,_,_=self.execute(plan='inbox',root=root);self.assertEqual(code,0)
        with self.assertRaisesRegex(module.FixtureFailure,'Missing actual managed'):module.resolve_plan(root,'managed')

    def test_moderation_runs_only_the_actual_registered_groups(self):
        root=self.feature_root('moderation');code,s,f=self.execute(plan='moderation',root=root)
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        names=[args[args.index('-test.run')+1] for args,_ in f.calls if '-test.run' in args]
        self.assertEqual(names,['^TestModerationSQLAtomicity$','^TestModerationSQLReplayAndConflict$','^TestModerationSQLPrivacy$'])
        self.assertFalse(any('TestFoundation' in n for n in names))

    def test_moderation_kafka_runs_only_actual_broker_group_with_shared_limits(self):
        code,s,f=self.execute(plan='moderation-kafka',root=self.feature_root('moderation-kafka'))
        self.assertEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
        self.assertEqual(s.receipt['fixture_kind'],'kafka')
        names=[a[a.index('-test.run')+1] for a,_ in f.calls if '-test.run' in a]
        self.assertEqual(names,['^TestModerationKafkaRebalanceReplayAndHold$'])
        self.assertEqual(sum(a[:4]==['docker','--context','default','create'] for a,_ in f.calls),1)
        self.assertFalse(any('psql' in a or 'createdb' in a or 'up' in a for a,_ in f.calls))
        self.assertFalse(any('prepare-goose.py' in ' '.join(a) for a,_ in f.calls))
        self.assertIn(module.KAFKA_IMAGE,next(a for a,_ in f.calls if a[:5]==['docker','--context','default','image','inspect']))
        self.assertIn('KAFKA_CFG_OFFSETS_TOPIC_REPLICATION_FACTOR=1',f.create_args)
        self.assertIn('KAFKA_CFG_ADVERTISED_LISTENERS=INTERNAL://127.0.0.1:9092,EXTERNAL://127.0.0.1:54321',f.create_args)
        self.assertIn('/bitnami/kafka:rw,nosuid,nodev,size=268435456,uid=1001,gid=0',f.create_args)
        self.assertEqual(s.receipt['resource_observation']['Memory'],536870912)
        self.assertEqual(f.test_envs[0]['NOTIFICATION_TEST_KAFKA_PORT'],'54321')
        self.assertEqual(f.test_envs[0]['NOTIFICATION_TEST_KAFKA_CLUSTER_ID'],s.receipt['cluster_id'])
        self.assertEqual(f.test_envs[0]['NOTIFICATION_TEST_SOURCE'],'a'*40)
        self.assertLessEqual(s.receipt['elapsed_seconds'],300)

    def test_moderation_kafka_failure_skip_timeout_and_port_mismatch_cleanup(self):
        for fail,timeout in [('test',None),('skip',None),('port',None),(None,'/opt/bitnami/kafka/bin/kafka-topics.sh')]:
            code,s,f=self.execute(fail=fail,timeout=timeout,plan='moderation-kafka',root=self.feature_root('moderation-kafka'))
            self.assertNotEqual(code,0);self.assertTrue(s.receipt['cleanup_verified'])
            self.assertFalse(f.exists)
            self.assertEqual(sum(a[:4]==['docker','--context','default','create'] for a,_ in f.calls),1)
            self.assertLessEqual(s.receipt['elapsed_seconds'],300)
