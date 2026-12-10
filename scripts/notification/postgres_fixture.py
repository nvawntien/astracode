#!/usr/bin/env python3
"""One invocation, one lock/deadline/container. No enrollment env or recursive worker entry point."""
import base64,contextlib,datetime,fcntl,hashlib,json,os,re,signal,socket,subprocess,sys,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TOTAL_SECONDS=300
CLEANUP_SECONDS=30
POSTGRES_PACKAGE='./services/notification/internal/adapter/outbound/persistence/postgres'
KAFKA_PACKAGE='./services/notification/internal/adapter/inbound/kafka'
KAFKA_IMAGE='bitnamilegacy/kafka@sha256:aa0b2aee8c5610dd1d18d48b4f1df0dbe3267b5d4c338d36c9af9cbf0529c0b0'
KAFKA_TOPIC='astracode.problem.events'
KAFKA_TEST='TestModerationKafkaRebalanceReplayAndHold'
KAFKA_TEST_FILE='moderation_broker_live_test.go'
KAFKA_ENTRYPOINT='scripts/test-notification-kafka.sh'
FOUNDATION_SQL_TESTS=(
    'TestFoundationSchemaInvariants',
    'TestFoundationInvariantBindings',
    'TestFoundationEffectOrigins',
)
MODERATION_SQL_TESTS=(
    'TestModerationSQLAtomicity',
    'TestModerationSQLReplayAndConflict',
    'TestModerationSQLPrivacy',
)
MODERATION_TEST_FILE='moderation_live_test.go'

class FixtureFailure(Exception):pass
class CommandFailure(FixtureFailure):
    def __init__(self,code,out,err):super().__init__('command exited '+str(code));self.code=code;self.out=out;self.err=err
class FixtureTimeout(FixtureFailure):pass

def resolve_moderation_source(root,package,filename,tests):
    source=root/package/filename
    if not source.is_file():
        raise FixtureFailure('Missing actual moderation test source: '+filename)
    contents=source.read_text(encoding='utf-8')
    for name in tests:
        if not re.search(r'^func '+name+r'\(',contents,re.M):
            raise FixtureFailure('Missing actual moderation test source: '+name)
    return source

def local_broker_port():
    # A port taken before create makes the invocation fail without a retry.
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0))
        return str(listener.getsockname()[1])

def broker_container_options(port,cluster):
    settings={
        'KAFKA_KRAFT_CLUSTER_ID':cluster,
        'KAFKA_CFG_NODE_ID':'1',
        'KAFKA_CFG_PROCESS_ROLES':'controller,broker',
        'KAFKA_CFG_CONTROLLER_QUORUM_VOTERS':'1@127.0.0.1:9093',
        'KAFKA_CFG_LISTENERS':'INTERNAL://:9092,EXTERNAL://:9094,CONTROLLER://:9093',
        'KAFKA_CFG_ADVERTISED_LISTENERS':'INTERNAL://127.0.0.1:9092,EXTERNAL://127.0.0.1:'+port,
        'KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP':'CONTROLLER:PLAINTEXT,INTERNAL:PLAINTEXT,EXTERNAL:PLAINTEXT',
        'KAFKA_CFG_CONTROLLER_LISTENER_NAMES':'CONTROLLER',
        'KAFKA_CFG_INTER_BROKER_LISTENER_NAME':'INTERNAL',
        'KAFKA_CFG_AUTO_CREATE_TOPICS_ENABLE':'false',
        'KAFKA_CFG_NUM_PARTITIONS':'1',
        'KAFKA_CFG_OFFSETS_TOPIC_REPLICATION_FACTOR':'1',
        'KAFKA_CFG_OFFSETS_TOPIC_NUM_PARTITIONS':'1',
        'KAFKA_CFG_TRANSACTION_STATE_LOG_REPLICATION_FACTOR':'1',
        'KAFKA_CFG_TRANSACTION_STATE_LOG_MIN_ISR':'1',
        'KAFKA_CFG_GROUP_INITIAL_REBALANCE_DELAY_MS':'0',
        'KAFKA_HEAP_OPTS':'-Xms128m -Xmx256m',
    }
    options=['--user','1001:0']
    for key,value in settings.items():
        options.extend(('-e',key+'='+value))
    return options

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
    def cleanup(self,*,broker_diagnostics=False):
        if not self.requested:self.receipt.update(cleanup_verified=True,cleanup_result='no_container_request');return
        try:
            found=self.inspect('cleanup_inspect',cleanup=True)
            if found is None:
                self.receipt.update(cleanup_verified=bool(self.created),cleanup_result='absent' if self.created else 'create_response_uncertain_absence_not_proof');return
            labels=found['Config'].get('Labels',{})
            if labels.get('astracode.notification.owner')!=self.token or labels.get('astracode.notification.fixture')!=self.receipt.get('source_sha'):
                self.receipt.update(cleanup_verified=False,cleanup_result='foreign_identity_not_removed');return
            if broker_diagnostics and self.deadline-self.clock()>20:
                with contextlib.suppress(BaseException):
                    log=self.docker('broker_diagnostics','logs','--tail','100',self.name,cleanup=True,limit=5)
                    (self.state/'broker.log').write_text(log[-16384:])
            self.docker('cleanup_remove','rm','-f',self.name,cleanup=True,limit=10)
            absent=self.inspect('cleanup_verify',cleanup=True) is None
            self.receipt.update(cleanup_verified=absent,cleanup_result='removed_and_absence_verified' if absent else 'still_present')
        except BaseException as err:self.receipt.update(cleanup_verified=False,cleanup_result='cleanup_failed:'+type(err).__name__)
    def prepare_broker(self,port,cluster):
        self.receipt.update(cluster_id=cluster,topic=KAFKA_TOPIC)
        self.docker('readiness','exec',self.name,'bash','-ec','for ((n=0;n<120;n++)); do (echo >/dev/tcp/127.0.0.1/9092) >/dev/null 2>&1 && exit 0; sleep .25; done; exit 1',limit=35)
        self.docker(
            'topic','exec','-e','KAFKA_HEAP_OPTS=-Xms32m -Xmx64m',self.name,
            '/opt/bitnami/kafka/bin/kafka-topics.sh','--bootstrap-server','127.0.0.1:9092',
            '--create','--topic',KAFKA_TOPIC,'--partitions','1','--replication-factor','1',limit=35,
        )
        address=self.docker('port','port',self.name,'9094/tcp',limit=5).strip()
        if address!='127.0.0.1:'+port:
            raise FixtureFailure('Kafka fixture port differs from enrolled listener')
        return dict(self.env,NOTIFICATION_TEST_KAFKA_PORT=port,NOTIFICATION_TEST_KAFKA_CLUSTER_ID=cluster)

    def run(self):
        if self.env.get('NOTIFICATION_FIXTURE_ALLOW')!='1' or not self.env.get('NOTIFICATION_RESOURCE_AUTH_REF'):raise FixtureFailure('Separate resource opt-in and authorization reference required')
        if any(k in self.env for k in ('NOTIFICATION_FIXTURE_ENROLLED','NOTIFICATION_FIXTURE_STATE')):raise FixtureFailure('Inherited fixture enrollment/state is forbidden')
        selected=self.env.get('SLICE') or 'foundation'
        if selected not in ('foundation','inbox','moderation','moderation-kafka','realtime'):raise FixtureFailure('Unknown fixture slice')
        moderation=selected=='moderation'
        broker=selected=='moderation-kafka'
        package=POSTGRES_PACKAGE
        tests=FOUNDATION_SQL_TESTS
        if moderation:
            tests=MODERATION_SQL_TESTS
            source_file=resolve_moderation_source(self.root,package,MODERATION_TEST_FILE,tests)
            artifacts=[
                source_file,
                self.root/'scripts/notification/postgres_fixture.py',
                self.root/'scripts/notification/fixture-roles.sql',
                *sorted((self.root/'services/notification/migrations').glob('*.sql')),
            ]
        if broker:
            package=KAFKA_PACKAGE
            tests=(KAFKA_TEST,)
            source_file=resolve_moderation_source(self.root,package,KAFKA_TEST_FILE,tests)
            artifacts=[source_file,self.root/'scripts/notification/postgres_fixture.py',self.root/KAFKA_ENTRYPOINT]
            self.receipt['fixture_kind']='kafka'
        if moderation or broker:
            self.receipt.update(
                slice=selected,
                test_groups=list(tests),
                artifact_sha256={
                    path.relative_to(self.root).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in artifacts
                },
            )
        if self.env.get('DOCKER_HOST') or self.env.get('DOCKER_TLS_VERIFY'):raise FixtureFailure('Only the local default Docker engine is allowed')
        self.env['GOTOOLCHAIN']='go1.25.8'
        self.started=self.clock();self.deadline=self.started+TOTAL_SECONDS
        self.state=self.state or Path(tempfile.mkdtemp(prefix='astracode-notification-pg.'));self.state.mkdir(parents=True,exist_ok=True)
        self.receipt.update(started_at=utc(),resource_authorization=self.env['NOTIFICATION_RESOURCE_AUTH_REF'],authorized_seconds=TOTAL_SECONDS,cleanup_reserve_seconds=CLEANUP_SECONDS,requested_resources={'containers':1,'cpus':1,'memory_bytes':536870912,'data':'tmpfs_only'})
        lock=None;result=1
        try:
            lock=open(self.lock_path,'w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            endpoint=self.command('docker_context',['docker','context','inspect','default','--format','{{.Endpoints.docker.Host}}'],limit=5).strip()
            if endpoint!='unix:///var/run/docker.sock':raise FixtureFailure('Nonlocal Docker endpoint')
            active=self.docker('active_fixtures','ps','--format','{{.Labels}}',limit=5)
            if 'astracode.disposable' in active or 'astracode.notification.fixture' in active:raise FixtureFailure('Another active owning fixture; coordinate before a new authorized invocation')
            source=self.command('source',['git','rev-parse','HEAD'],limit=5).strip();self.receipt['source_sha']=source
            dirty=self.command('source_clean',['git','status','--porcelain','--','services/notification','scripts/test-notification-postgres.sh',KAFKA_ENTRYPOINT,'scripts/test-postgres-integration.sh','scripts/notification'],limit=5)
            if dirty.strip():raise FixtureFailure('Commit fixture sources before execution')
            image=json.loads(self.docker('image','image','inspect',KAFKA_IMAGE if broker else 'postgres:15.6-alpine',limit=5))[0];image_id=image['Id'];self.receipt['image_id']=image_id
            if not broker:
                self.command('goose_tool',[sys.executable,'scripts/notification/prepare-goose.py',str(self.state/'goose')],limit=60)
            self.command('compile',['go','test','-race','-c','-o',str(self.state/'tests'),package],limit=120)
            # Bind the tests exclusively to the enrolled fixture.
            self.env={k:v for k,v in self.env.items() if not k.startswith('PG') and not k.startswith('NOTIFICATION_TEST_')}
            self.env.update(GOTOOLCHAIN='go1.25.8',NOTIFICATION_TEST_SOURCE=source)
            intent=self.state/'intent.json'
            with intent.open('w') as stream:
                json.dump({'fixture_name':self.name,'owner_token':self.token,'source_sha':source,'image_id':image_id,'resource_authorization':self.env['NOTIFICATION_RESOURCE_AUTH_REF']},stream,indent=2);stream.flush();os.fsync(stream.fileno())
            mount='rw,nosuid,nodev,size=268435456'
            if broker:
                port=local_broker_port()
                cluster=base64.urlsafe_b64encode(uuid.uuid4().bytes).decode().rstrip('=')
                data_path='/bitnami/kafka'
                mount+=',uid=1001,gid=0'
                publish='127.0.0.1:'+port+':9094'
                options=broker_container_options(port,cluster)
            else:
                data_path='/var/lib/postgresql/data'
                publish='127.0.0.1::5432'
                owner_password=uuid.uuid4().hex+uuid.uuid4().hex;runtime_password=uuid.uuid4().hex
                self.env['POSTGRES_PASSWORD']=owner_password
                options=['-e','POSTGRES_PASSWORD']
            self.requested=True  # Known name+owner exist before create/start, including an uncertain create reply.
            self.docker(
                'create','create','--name',self.name,'--cpus=1','--memory=512m','--memory-swap=512m',
                '--pids-limit=128','--shm-size=64m','--publish',publish,'--tmpfs',data_path+':'+mount,
                '--label','astracode.notification.fixture='+source,'--label','astracode.notification.owner='+self.token,
                *options,image_id,limit=20,
            )
            self.created=True
            found=self.inspect('created_identity');h=found['HostConfig'];labels=found['Config']['Labels']
            observed={k:h.get(k) for k in ['NanoCpus','Memory','MemorySwap','Tmpfs','Binds','PidsLimit','ShmSize']};observed['mount_types']=[m['Type'] for m in found.get('Mounts',[])];self.receipt['resource_observation']=observed
            if labels.get('astracode.notification.owner')!=self.token or labels.get('astracode.notification.fixture')!=source or h.get('NanoCpus')!=1000000000 or h.get('Memory')!=536870912 or h.get('MemorySwap')!=536870912 or h.get('PidsLimit')!=128 or h.get('ShmSize')!=67108864 or h.get('Binds') or any(m['Type'] in ('bind','volume') for m in found.get('Mounts',[])) or h.get('Tmpfs',{}).get(data_path)!=mount:raise FixtureFailure('Observed container resources/identity differ from authorization')
            self.docker('start','start',self.name,limit=10)
            if broker:
                test_env=self.prepare_broker(port,cluster)
            else:
                # One bounded readiness command; no fixture restart or automatic retry.
                ready_host='-h 127.0.0.1 ' if moderation else ''
                self.docker('readiness','exec',self.name,'sh','-ec',f'for n in $(seq 1 60); do pg_isready {ready_host}-U postgres >/dev/null 2>&1 && exit 0; sleep 0.25; done; exit 1',limit=20)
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
            self.receipt['fixture_result']='running'
            for name in tests:
                text=self.command(name,[str(self.state/'tests'),'-test.run','^'+name+'$','-test.v','-test.timeout=90s'],env=test_env,limit=95)
                (self.state/(name+'.log')).write_text(text)
                if '--- SKIP' in text or '--- PASS: '+name+' ' not in text:raise FixtureFailure('Owning integration test skipped or did not pass')
            if not moderation and not broker:
                for version in (3,2):
                    self.docker('version_'+str(version),'exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c','UPDATE goose_db_version SET version_id='+str(version)+' WHERE id=(SELECT max(id) FROM goose_db_version)',limit=5)
                    if version==3:
                        text=self.command('version_rejection',[str(self.state/'tests'),'-test.run','^TestFoundationVersionMismatch$','-test.v','-test.timeout=10s'],env=dict(test_env,NOTIFICATION_TEST_VERSION_REJECT='1'),limit=15)
                        (self.state/'version-test.log').write_text(text)
                        if '--- SKIP' in text or '--- PASS: TestFoundationVersionMismatch ' not in text:raise FixtureFailure('Version rejection skipped')
                self.command('migrate_down',migrate+['down'],env=owner_env,limit=20)
                self.command('migrate_reapply',migrate+['up'],env=owner_env,limit=20)
            if not broker:
                self.docker('catalog','exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c',"SELECT 1/((count(*)=11)::int) FROM pg_tables WHERE schemaname='public' AND tablename<>'goose_db_version'",limit=5)
            self.receipt['fixture_result']='passed';result=0
        except (FixtureTimeout,subprocess.TimeoutExpired):self.receipt['fixture_result']='timed_out'
        except (Exception,KeyboardInterrupt) as err:self.receipt.update(fixture_result='failed',failure_category=type(err).__name__)
        finally:
            self.cleanup(broker_diagnostics=broker and self.created and result!=0)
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
