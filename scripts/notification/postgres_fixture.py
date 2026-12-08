#!/usr/bin/env python3
"""One invocation, one lock/deadline/container. No enrollment env or recursive worker entry point."""
import base64,contextlib,datetime,fcntl,hashlib,json,os,re,signal,socket,subprocess,sys,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TOTAL_SECONDS=300
CLEANUP_SECONDS=30
class FixtureFailure(Exception):pass
class CommandFailure(FixtureFailure):
    def __init__(self,code,out,err):super().__init__('command exited '+str(code));self.code=code;self.out=out;self.err=err
class FixtureTimeout(FixtureFailure):pass

# Actual feature tests, never a fallback to Foundation coverage. Missing source
# is rejected before any engine/container access; owners supply their own tests.
POSTGRES_PACKAGE='./services/notification/internal/adapter/outbound/persistence/postgres'
REALTIME_PACKAGE='./services/notification/internal/adapter/inbound/http/handler/realtime'
KAFKA_PACKAGE='./services/notification/internal/adapter/inbound/kafka'
# Reuse the repository's pinned broker; never pull/build inside an enrolled run.
KAFKA_IMAGE='bitnamilegacy/kafka@sha256:aa0b2aee8c5610dd1d18d48b4f1df0dbe3267b5d4c338d36c9af9cbf0529c0b0'
PLANS={
 'foundation':(POSTGRES_PACKAGE,[],{
  'TestFoundationSchemaInvariants':'schema_test.go',
  'TestFoundationInvariantBindings':'invariants_test.go',
  'TestFoundationEffectOrigins':'invariants_test.go'}),
 'managed':(POSTGRES_PACKAGE,[],{'TestManagedRuntimeRoleSQL':'managed_live_test.go'}),
 'inbox':(POSTGRES_PACKAGE,[],{
  'TestInboxSnapshotConsistency':'inbox_live_test.go',
  'TestReadRetryAfterMutation':'inbox_read_live_test.go'}),
 'moderation':(POSTGRES_PACKAGE,[],{
  'TestModerationSQLAtomicity':'moderation_live_test.go',
  'TestModerationSQLReplayAndConflict':'moderation_live_test.go',
  'TestModerationSQLPrivacy':'moderation_live_test.go'}),
 'moderation-kafka':(KAFKA_PACKAGE,[],{
  'TestModerationKafkaRebalanceReplayAndHold':'moderation_broker_live_test.go'}),
 'realtime-revision':(POSTGRES_PACKAGE,[],{
  'TestRevisionLiveSnapshotIsolation':'revision_acceptance_live_test.go',
  'TestRevisionLiveCommittedPolling':'revision_acceptance_live_test.go',
  'TestRevisionLiveVisibilityAndAuthorization':'revision_acceptance_live_test.go',
  'TestRevisionLiveCanceledSnapshotReleasesConnection':'revision_acceptance_live_test.go'}),
 'realtime':(REALTIME_PACKAGE,['-tags=notification_fixture'],{
  'TestRealtimeReplicaAcceptance':'central_live_fixture_test.go'}),
}
def resolve_plan(root, name):
    if name not in PLANS:raise FixtureFailure('No registered '+name+' SQL test source; ask central to register actual owner tests, never substitute Foundation probes')
    package,flags,groups=PLANS[name]
    files=[]
    for test,file in groups.items():
        path=root/package/file
        if not path.is_file() or not re.search(r'^func '+test+r'\(',path.read_text(),re.M):raise FixtureFailure('Missing actual '+name+' test source: '+test)
        files.append(path)
    if name=='realtime':
        helper=root/package/'replica_live_fixture_test.go'
        if not helper.is_file() or 'func runC04OwningReplicaFixture(' not in helper.read_text():raise FixtureFailure('Missing actual member C04 helper; adopt registration on the owning Realtime branch')
        files.extend([helper,root/package/'replica_live_transport_test.go'])
        if not all(p.is_file() for p in files):raise FixtureFailure('Incomplete Realtime fixture sources')
    return package,flags,list(groups),files

def local_broker_port():
    # Race with a foreign binder is a failed invocation, never a retry or remote fallback.
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0));return str(listener.getsockname()[1])

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z')
class Runner:
    def __call__(self,args,*,timeout,env,cwd,input=None):
        process=subprocess.Popen(args,cwd=cwd,env=env,stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
        try:out,err=process.communicate(input,timeout=timeout)
        except BaseException:
            with contextlib.suppress(ProcessLookupError):os.killpg(process.pid,signal.SIGKILL)
            process.wait();raise
        if process.returncode:raise CommandFailure(process.returncode,out,err)
        return out

class Supervisor:
    def __init__(self,env,*,runner=None,clock=time.monotonic,root=ROOT,state=None,lock_path=None):
        self.env=dict(env);self.runner=runner or Runner();self.clock=clock;self.root=root;self.state=state;self.lock_path=lock_path or Path(tempfile.gettempdir())/'astracode-owning-postgres-fixtures.lock'
        self.started=None;self.requested=False;self.created=False;self.name='astracode-notification-'+uuid.uuid4().hex;self.token=uuid.uuid4().hex
        self.receipt={'fixture_name':self.name,'owner_token':self.token,'fixture_result':'not_started','cleanup_verified':None,'resource_observation':None,'commands':[]}
    def command(self,label,args,*,env=None,input=None,cleanup=False,limit=60):
        end=self.deadline if cleanup else self.deadline-CLEANUP_SECONDS
        remaining=end-self.clock()
        if remaining<=0:raise FixtureTimeout('no '+('cleanup' if cleanup else 'work')+' budget remains')
        start=self.clock();row={'stage':label,'result':'running'};self.receipt['commands'].append(row)
        try:
            value=self.runner(args,timeout=min(limit,remaining),env=env or self.env,cwd=self.root,input=input)
            row['result']='passed';return value
        except CommandFailure as err:
            row.update(result='failed',exit_code=err.code)
            details=(err.out+'\n'+err.err)[-16384:]
            for key,value in (env or self.env).items():
                if 'PASSWORD' in key and value:details=details.replace(value,'[redacted]')
            (self.state/(label+'.failure.log')).write_text(details)
            raise
        except subprocess.TimeoutExpired as err:
            row['result']='timed_out';raise FixtureTimeout(label+' timed out') from err
        except BaseException:
            row['result']='failed';raise
        finally:row['elapsed_seconds']=round(self.clock()-start,6)
    def docker(self,label,*args,**kwargs):return self.command(label,['docker','--context','default',*args],**kwargs)
    def inspect(self,label,*,cleanup=False):
        text=self.docker(label,'container','ls','--all','--no-trunc','--filter','name=^/'+self.name+'$','--format','{{json .}}',cleanup=cleanup,limit=5)
        rows=[json.loads(line) for line in text.splitlines() if line.strip()]
        if not rows:return None
        return json.loads(self.docker(label+'_detail','inspect',self.name,cleanup=cleanup,limit=5))[0]
    def cleanup(self):
        if not self.requested:self.receipt.update(cleanup_verified=True,cleanup_result='no_container_request');return
        try:
            found=self.inspect('cleanup_inspect',cleanup=True)
            if found is None:
                self.receipt.update(cleanup_verified=bool(self.created),cleanup_result='absent' if self.created else 'create_response_uncertain_absence_not_proof');return
            labels=found['Config'].get('Labels',{})
            if labels.get('astracode.notification.owner')!=self.token or labels.get('astracode.notification.fixture')!=self.receipt.get('source_sha'):
                self.receipt.update(cleanup_verified=False,cleanup_result='foreign_identity_not_removed');return
            self.docker('cleanup_remove','rm','-f',self.name,cleanup=True,limit=10)
            absent=self.inspect('cleanup_verify',cleanup=True) is None
            self.receipt.update(cleanup_verified=absent,cleanup_result='removed_and_absence_verified' if absent else 'still_present')
        except BaseException as err:self.receipt.update(cleanup_verified=False,cleanup_result='cleanup_failed:'+type(err).__name__)
    def run(self):
        if self.env.get('NOTIFICATION_FIXTURE_ALLOW')!='1' or not self.env.get('NOTIFICATION_RESOURCE_AUTH_REF'):raise FixtureFailure('Separate resource opt-in and authorization reference required')
        if any(k in self.env for k in ('NOTIFICATION_FIXTURE_ENROLLED','NOTIFICATION_FIXTURE_STATE')):raise FixtureFailure('Inherited fixture enrollment/state is forbidden')
        selected=self.env.get('SLICE') or 'foundation'
        broker=selected=='moderation-kafka'
        package,flags,tests,files=resolve_plan(self.root,selected)
        if self.env.get('DOCKER_HOST') or self.env.get('DOCKER_TLS_VERIFY'):raise FixtureFailure('Only the local default Docker engine is allowed')
        self.env['GOTOOLCHAIN']='go1.25.8'
        self.started=self.clock();self.deadline=self.started+TOTAL_SECONDS
        self.state=self.state or Path(tempfile.mkdtemp(prefix='astracode-notification-pg.'));self.state.mkdir(parents=True,exist_ok=True)
        self.receipt.update(started_at=utc(),resource_authorization=self.env['NOTIFICATION_RESOURCE_AUTH_REF'],authorized_seconds=TOTAL_SECONDS,cleanup_reserve_seconds=CLEANUP_SECONDS,requested_resources={'containers':1,'cpus':1,'memory_bytes':536870912,'data':'tmpfs_only'})
        artifacts=files+[self.root/'scripts/notification/postgres_fixture.py']
        if broker:artifacts.append(self.root/'scripts/test-notification-kafka.sh')
        else:artifacts.extend([self.root/'scripts/notification/fixture-roles.sql',*sorted((self.root/'services/notification/migrations').glob('*.sql'))])
        self.receipt.update(slice=selected,test_groups=tests,artifact_sha256={str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts})
        lock=None;result=1
        try:
            lock=open(self.lock_path,'w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            endpoint=self.command('docker_context',['docker','context','inspect','default','--format','{{.Endpoints.docker.Host}}'],limit=5).strip()
            if endpoint!='unix:///var/run/docker.sock':raise FixtureFailure('Nonlocal Docker endpoint')
            active=self.docker('active_fixtures','ps','--format','{{.Labels}}',limit=5)
            if 'astracode.disposable' in active or 'astracode.notification.fixture' in active:raise FixtureFailure('Another active owning fixture; coordinate before a new authorized invocation')
            source=self.command('source',['git','rev-parse','HEAD'],limit=5).strip();self.receipt['source_sha']=source
            dirty=self.command('source_clean',['git','status','--porcelain','--','services/notification','scripts/test-notification-postgres.sh','scripts/test-notification-kafka.sh','scripts/test-postgres-integration.sh','scripts/notification','infra/postgres/managed'],limit=5)
            if dirty.strip():raise FixtureFailure('Commit fixture sources before execution')
            image=json.loads(self.docker('image','image','inspect',KAFKA_IMAGE if broker else 'postgres:15.6-alpine',limit=5))[0];image_id=image['Id'];self.receipt['image_id']=image_id
            if not broker:self.command('goose_tool',[sys.executable,'scripts/notification/prepare-goose.py',str(self.state/'goose')],limit=60)
            self.command('compile',['go','test',*flags,'-race','-c','-o',str(self.state/'tests'),package],limit=120)
            # No inherited libpq target/options can redirect this fixture or its tests.
            self.env={k:v for k,v in self.env.items() if not k.startswith('PG') and not k.startswith('NOTIFICATION_TEST_')}
            self.env.update(GOTOOLCHAIN='go1.25.8',NOTIFICATION_TEST_SOURCE=source)
            # The separate C05 selector runs the owning PostgreSQL tests without repeating C04.
            # Their existing enrollment contract calls this the realtime family.
            if selected=='realtime-revision':self.env['SLICE']='realtime'
            owner_password=uuid.uuid4().hex+uuid.uuid4().hex;runtime_password=uuid.uuid4().hex
            self.env['POSTGRES_PASSWORD']=owner_password
            intent=self.state/'intent.json'
            with intent.open('w') as stream:
                json.dump({'fixture_name':self.name,'owner_token':self.token,'source_sha':source,'image_id':image_id,'resource_authorization':self.env['NOTIFICATION_RESOURCE_AUTH_REF']},stream,indent=2);stream.flush();os.fsync(stream.fileno())
            data_path='/bitnami/kafka' if broker else '/var/lib/postgresql/data'
            mount='rw,nosuid,nodev,size=268435456'+(',uid=1001,gid=0' if broker else '')
            port=local_broker_port() if broker else None
            cluster=base64.urlsafe_b64encode(uuid.uuid4().bytes).decode().rstrip('=') if broker else None
            self.receipt.update(fixture_kind='kafka' if broker else 'postgres')
            self.requested=True  # Known name+owner exist before an uncertain create response.
            if broker:
                settings={
                 'KAFKA_KRAFT_CLUSTER_ID':cluster,'KAFKA_CFG_NODE_ID':'1',
                 'KAFKA_CFG_PROCESS_ROLES':'controller,broker','KAFKA_CFG_CONTROLLER_QUORUM_VOTERS':'1@127.0.0.1:9093',
                 'KAFKA_CFG_LISTENERS':'INTERNAL://:9092,EXTERNAL://:9094,CONTROLLER://:9093',
                 'KAFKA_CFG_ADVERTISED_LISTENERS':'INTERNAL://127.0.0.1:9092,EXTERNAL://127.0.0.1:'+port,
                 'KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP':'CONTROLLER:PLAINTEXT,INTERNAL:PLAINTEXT,EXTERNAL:PLAINTEXT',
                 'KAFKA_CFG_CONTROLLER_LISTENER_NAMES':'CONTROLLER','KAFKA_CFG_INTER_BROKER_LISTENER_NAME':'INTERNAL',
                 'KAFKA_CFG_AUTO_CREATE_TOPICS_ENABLE':'false','KAFKA_CFG_NUM_PARTITIONS':'1',
                 'KAFKA_CFG_OFFSETS_TOPIC_REPLICATION_FACTOR':'1','KAFKA_CFG_OFFSETS_TOPIC_NUM_PARTITIONS':'1',
                 'KAFKA_CFG_TRANSACTION_STATE_LOG_REPLICATION_FACTOR':'1','KAFKA_CFG_TRANSACTION_STATE_LOG_MIN_ISR':'1',
                 'KAFKA_CFG_GROUP_INITIAL_REBALANCE_DELAY_MS':'0','KAFKA_HEAP_OPTS':'-Xms128m -Xmx256m'}
                options=[item for key,value in settings.items() for item in ('-e',key+'='+value)]
                self.docker('create','create','--name',self.name,'--cpus=1','--memory=512m','--memory-swap=512m','--pids-limit=128','--shm-size=64m','--user','1001:0','--publish','127.0.0.1:'+port+':9094','--tmpfs',data_path+':'+mount,'--label','astracode.notification.fixture='+source,'--label','astracode.notification.owner='+self.token,*options,image_id,limit=20)
            else:
                self.docker('create','create','--name',self.name,'--cpus=1','--memory=512m','--memory-swap=512m','--pids-limit=128','--shm-size=64m','--publish','127.0.0.1::5432','--tmpfs','/var/lib/postgresql/data:rw,nosuid,nodev,size=268435456','--label','astracode.notification.fixture='+source,'--label','astracode.notification.owner='+self.token,'-e','POSTGRES_PASSWORD',image_id,limit=20)
            self.created=True
            found=self.inspect('created_identity');h=found['HostConfig'];labels=found['Config']['Labels']
            observed={k:h.get(k) for k in ['NanoCpus','Memory','MemorySwap','Tmpfs','Binds','PidsLimit','ShmSize']};observed['mount_types']=[m['Type'] for m in found.get('Mounts',[])];self.receipt['resource_observation']=observed
            if labels.get('astracode.notification.owner')!=self.token or h.get('NanoCpus')!=1000000000 or h.get('Memory')!=536870912 or h.get('MemorySwap')!=536870912 or h.get('PidsLimit')!=128 or h.get('ShmSize')!=67108864 or h.get('Binds') or any(m['Type'] in ('bind','volume') for m in found.get('Mounts',[])) or h.get('Tmpfs',{}).get(data_path)!=mount:raise FixtureFailure('Observed container resources/identity differ from authorization')
            self.docker('start','start',self.name,limit=10)
            if broker:
                self.receipt.update(cluster_id=cluster,topic='astracode.problem.events')
                # One bounded readiness phase, no fixture restart/retry. CLI JVM is separately small.
                self.docker('readiness','exec',self.name,'bash','-ec','for ((n=0;n<120;n++)); do (echo >/dev/tcp/127.0.0.1/9092) >/dev/null 2>&1 && exit 0; sleep .25; done; exit 1',limit=35)
                self.docker('topic','exec','-e','KAFKA_HEAP_OPTS=-Xms32m -Xmx64m',self.name,'/opt/bitnami/kafka/bin/kafka-topics.sh','--bootstrap-server','127.0.0.1:9092','--create','--topic','astracode.problem.events','--partitions','1','--replication-factor','1',limit=35)
                address=self.docker('port','port',self.name,'9094/tcp',limit=5).strip()
                if address!='127.0.0.1:'+port:raise FixtureFailure('Kafka fixture port differs from enrolled listener')
                test_env=dict(self.env,NOTIFICATION_TEST_KAFKA_PORT=port,NOTIFICATION_TEST_KAFKA_CLUSTER_ID=cluster)
            else:
                # One bounded readiness command; no fixture restart or automatic retry.
                self.docker('readiness','exec',self.name,'sh','-ec','for n in $(seq 1 60); do pg_isready -h 127.0.0.1 -U postgres >/dev/null 2>&1 && exit 0; sleep 0.25; done; exit 1',limit=20)
                address=self.docker('port','port',self.name,'5432/tcp',limit=5).strip()
                if not address.startswith('127.0.0.1:') or not address.split(':')[-1].isdigit():raise FixtureFailure('Nonloopback fixture port')
                port=address.split(':')[-1]
                self.docker('database','exec',self.name,'createdb','-U','postgres','notification_db',limit=5)
                owner_env=dict(self.env,PGPASSWORD=owner_password)
                dsn='host=127.0.0.1 port='+port+' user=postgres dbname=notification_db sslmode=disable connect_timeout=2'
                migrate=[str(self.state/'goose'),'-dir','services/notification/migrations','postgres',dsn]
                log=self.command('migrate_up',migrate+['up'],env=owner_env,limit=30);(self.state/'migration.log').write_text(log)
                roles=(self.root/'scripts/notification/fixture-roles.sql').read_text()
                self.docker('runtime_roles','exec','-i',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-v','pw='+runtime_password,'-v','marker=AstraCode disposable Notification fixture:'+source,input=roles,limit=10)
                test_env=dict(self.env,NOTIFICATION_TEST_PORT=port,NOTIFICATION_TEST_PASSWORD=runtime_password,NOTIFICATION_TEST_OWNER_PASSWORD=owner_password)
                managed=self.env.get('SLICE')=='managed'
                if managed:
                    roles="CREATE ROLE notification_owner NOLOGIN; CREATE ROLE notification_runtime NOLOGIN; CREATE ROLE notification_service LOGIN INHERIT; CREATE ROLE astra_fencer NOLOGIN; GRANT notification_runtime TO notification_service; GRANT CONNECT ON DATABASE notification_db TO notification_runtime,notification_owner;"
                    self.docker('managed_identities','exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c',roles,limit=5)
                    definition=(self.root/'infra/postgres/managed/owner.sql').read_text()
                    self.docker('managed_control','exec','-i',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-v','owner=notification_owner','-v','runtime=notification_runtime',input=definition,limit=10)
                    self.docker('managed_grants','exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c','SELECT astra_control.allow_runtime()',limit=5)
            self.receipt['fixture_result']='running'
            for name in tests:
                text=self.command(name,[str(self.state/'tests'),'-test.run','^'+name+'$','-test.v','-test.timeout=90s'],env=test_env,limit=95)
                (self.state/(name+'.log')).write_text(text)
                if '--- SKIP' in text or '--- PASS: '+name+' ' not in text:raise FixtureFailure('Owning integration test skipped or did not pass')
            for version in ((3,2) if selected=='foundation' else ()):
                self.docker('version_'+str(version),'exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c','UPDATE goose_db_version SET version_id='+str(version)+' WHERE id=(SELECT max(id) FROM goose_db_version)',limit=5)
                if version==3:
                    text=self.command('version_rejection',[str(self.state/'tests'),'-test.run','^TestFoundationVersionMismatch$','-test.v','-test.timeout=10s'],env=dict(test_env,NOTIFICATION_TEST_VERSION_REJECT='1'),limit=15)
                    (self.state/'version-test.log').write_text(text)
                    if '--- SKIP' in text or '--- PASS: TestFoundationVersionMismatch ' not in text:raise FixtureFailure('Version rejection skipped')
            if selected=='foundation':
                self.command('migrate_down',migrate+['down'],env=owner_env,limit=20)
                self.command('migrate_reapply',migrate+['up'],env=owner_env,limit=20)
            if not broker:self.docker('catalog','exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c',"SELECT 1/((count(*)=11)::int) FROM pg_tables WHERE schemaname='public' AND tablename<>'goose_db_version'",limit=5)
            self.receipt['fixture_result']='passed';result=0
        except (FixtureTimeout,subprocess.TimeoutExpired):self.receipt['fixture_result']='timed_out'
        except (Exception,KeyboardInterrupt) as err:self.receipt.update(fixture_result='failed',failure_category=type(err).__name__)
        finally:
            if broker and self.created and result!=0:
                # Diagnostic collection shares the existing bounded cleanup budget.
                with contextlib.suppress(BaseException):
                    log=self.docker('broker_diagnostics','logs','--tail','100',self.name,cleanup=True,limit=5)
                    (self.state/'broker.log').write_text(log[-16384:])
            self.cleanup()
            self.receipt.update(finished_at=utc(),elapsed_seconds=round(self.clock()-self.started,6),within_authorized_window=self.clock()-self.started<=TOTAL_SECONDS)
            if not self.receipt['cleanup_verified'] or not self.receipt['within_authorized_window']:result=1
            self.receipt['result']='passed' if result==0 else 'failed'
            (self.state/'receipt.json').write_text(json.dumps(self.receipt,indent=2)+'\n')
            if lock:lock.close()
        return result

def main():
    def stop(signum,frame):raise KeyboardInterrupt()
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    supervisor=Supervisor(os.environ)
    try:result=supervisor.run()
    except FixtureFailure as err:print(str(err),file=sys.stderr);return 2
    print('Notification fixture evidence:',supervisor.state)
    return result
if __name__=='__main__':raise SystemExit(main())
