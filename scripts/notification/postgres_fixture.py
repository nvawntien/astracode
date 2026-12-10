#!/usr/bin/env python3
"""One invocation, one lock/deadline/container. No enrollment env or recursive worker entry point."""
import contextlib,datetime,fcntl,hashlib,json,os,signal,subprocess,sys,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TOTAL_SECONDS=300
CLEANUP_SECONDS=30
class FixtureFailure(Exception):pass
class CommandFailure(FixtureFailure):
    def __init__(self,code,out,err):super().__init__('command exited '+str(code));self.code=code;self.out=out;self.err=err
class FixtureTimeout(FixtureFailure):pass

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z')
class Runner:
    def __call__(self,args,*,timeout,env,cwd,input=None):
        process=subprocess.Popen(args,cwd=cwd,env=env,stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',start_new_session=True)
        # Termination/drain/join share the supplied command envelope; they never
        # consume an extra timeout beyond the supervisor's cleanup reservation.
        drain_budget=min(2,timeout/10);join_budget=min(1,timeout/10)
        try:out,err=process.communicate(input,timeout=timeout-drain_budget-join_budget)
        except subprocess.TimeoutExpired as initial:
            with contextlib.suppress(ProcessLookupError):os.killpg(process.pid,signal.SIGKILL)
            # Drain both pipes and join the killed process. communicate returns the
            # entire captured stream, including the prefix from the timed-out call.
            # An escaped descendant retaining a pipe cannot consume cleanup time.
            confirmed=True
            try:out,err=process.communicate(timeout=drain_budget)
            except subprocess.TimeoutExpired as drained:
                confirmed=False
                out=drained.output if drained.output is not None else initial.output
                err=drained.stderr if drained.stderr is not None else initial.stderr
                process.stdout.close();process.stderr.close()
                try:process.wait(timeout=join_budget)
                except subprocess.TimeoutExpired:
                    failure=subprocess.TimeoutExpired(args,timeout,output=out,stderr=err)
                    failure.process_cleanup_verified=False
                    raise failure from None
            failure=subprocess.TimeoutExpired(args,timeout,output=out,stderr=err)
            failure.process_cleanup_verified=confirmed
            raise failure from None
        except BaseException as failure:
            with contextlib.suppress(ProcessLookupError):os.killpg(process.pid,signal.SIGKILL)
            failure.process_cleanup_verified=False # Interrupted capture cannot prove descendants drained.
            try:
                with contextlib.suppress(subprocess.TimeoutExpired):process.wait(timeout=join_budget)
            finally:process.stdout.close();process.stderr.close()
            raise
        if process.returncode:raise CommandFailure(process.returncode,out,err)
        return out

class Supervisor:
    def __init__(self,env,*,runner=None,clock=time.monotonic,root=ROOT,state=None,lock_path=None):
        self.env=dict(env);self.runner=runner or Runner();self.clock=clock;self.root=root;self.state=state;self.lock_path=lock_path or Path(tempfile.gettempdir())/'astracode-owning-postgres-fixtures.lock'
        self.started=None;self.requested=False;self.created=False;self.name='astracode-notification-'+uuid.uuid4().hex;self.token=uuid.uuid4().hex
        self.redactions=[]
        self.receipt={'fixture_name':self.name,'owner_token':self.token,'fixture_result':'not_started','cleanup_verified':None,'resource_observation':None,'commands':[]}
    def sanitize(self,value,env):
        text=value.decode('utf-8',errors='replace') if isinstance(value,bytes) else (value or '')
        # Preserve candidate-specific generated role passwords, including those
        # absent from the host environment, as well as caller-provided secrets.
        secrets=set(self.redactions)|{v for k,v in env.items() if v and any(part in k.upper() for part in ('PASSWORD','SECRET','TOKEN'))}
        for value in sorted(secrets,key=len,reverse=True):
            if value:text=text.replace(value,'[redacted]')
        return text

    def retain_diagnostics(self,label,row,out,err,env,reason):
        details='--- stdout ---\n'+self.sanitize(out,env)+'\n--- stderr ---\n'+self.sanitize(err,env)
        path=self.state/(label+'.'+reason+'.log');data=details.encode('utf-8');path.write_bytes(data)
        row['diagnostics']={'path':path.name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'capture':'all_available_output','stdout_available':out is not None,'stderr_available':err is not None,'evidence_status':'incomplete'}

    def process_cleanup(self,row,verified):
        row['process_cleanup_verified']=verified
        self.receipt['process_cleanup_verified']=self.receipt.get('process_cleanup_verified',True) and verified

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
            self.retain_diagnostics(label,row,err.out,err.err,env or self.env,'failure')
            self.process_cleanup(row,True) # communicate joined this nonzero process.
            raise
        except subprocess.TimeoutExpired as err:
            row['result']='timed_out'
            self.retain_diagnostics(label,row,err.output,err.stderr,env or self.env,'timeout')
            self.process_cleanup(row,getattr(err,'process_cleanup_verified',False))
            raise FixtureTimeout(label+' timed out') from err
        except BaseException as err:
            row['result']='failed'
            self.process_cleanup(row,getattr(err,'process_cleanup_verified',False))
            raise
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
        if (self.env.get('SLICE') or 'foundation') not in ('foundation','inbox','moderation','realtime','email-candidate'):raise FixtureFailure('Unknown fixture slice')
        if self.env.get('DOCKER_HOST') or self.env.get('DOCKER_TLS_VERIFY'):raise FixtureFailure('Only the local default Docker engine is allowed')
        email=self.env.get('SLICE')=='email-candidate'
        if email and (self.env.get('NOTIFICATION_EMAIL_CANDIDATE_ALLOW')!='1' or self.env.get('NOTIFICATION_EMAIL_RESOURCE_AUTH_REF')!=self.env['NOTIFICATION_RESOURCE_AUTH_REF']):raise FixtureFailure('Separate exact-source email candidate authorization required')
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
            if email:
                if source!=self.env.get('NOTIFICATION_EMAIL_SOURCE_SHA'):raise FixtureFailure('Email candidate source differs from authorized SHA')
                files=['openspec/changes/add-notification-email-delivery/contracts/email-delivery.candidate.sql','openspec/changes/add-notification-email-delivery/contracts/email-fixture-grants.candidate.sql','services/notification/internal/adapter/outbound/persistence/postgres/email_delivery_candidate_sql_test.go','services/notification/internal/adapter/outbound/persistence/postgres/email_delivery_campaign_sql_test.go','scripts/notification/postgres_fixture.py','scripts/notification/image_identity.py',*[f'scripts/notification/testdata/postgres-15.6/{name}.json' for name in ('index','manifest','config')]]
                self.receipt.update(slice='email-candidate',candidate_only=True,registry_index='sha256:8a8d55343d6fc456cb183453e3094ff140b984157b36b48f817dd581654f2aec',platform_manifest='sha256:96c1413ba7871a0f3480034a41aca641f0ad1f724eb50f5d8ed668a51b9b22ad',artifact_sha256={name:hashlib.sha256((self.root/name).read_bytes()).hexdigest() for name in files})
                if self.command('candidate_source_clean',['git','status','--porcelain','--',*files],limit=5).strip():raise FixtureFailure('Commit email candidate fixture inputs before execution')
                if not (self.state/'goose').is_file():raise FixtureFailure('Hosted prefetch must supply cached pinned Goose before the bounded invocation')
                if self.env.get('GOPROXY')!='off' or self.env.get('GOSUMDB')!='off':raise FixtureFailure('Email invocation requires prefetched offline Go dependencies')
            dirty=self.command('source_clean',['git','status','--porcelain','--','services/notification','scripts/test-notification-postgres.sh','scripts/test-postgres-integration.sh','scripts/notification'],limit=5)
            if dirty.strip():raise FixtureFailure('Commit fixture sources before execution')
            images=json.loads(self.docker('image','image','inspect','postgres:15.6-alpine',limit=5))
            if not isinstance(images,list) or len(images)!=1:raise FixtureFailure('Pinned image observation count differs')
            image=images[0]
            # Verify immutable content while retaining the daemon's real Id.
            import runpy
            verifier=runpy.run_path(str(self.root/'scripts/notification/image_identity.py'))['verify_image']
            references=self.root/'scripts/notification/testdata/postgres-15.6'
            self.receipt['image_identity']=verifier(image,*[(references/(name+'.json')).read_bytes() for name in ('index','manifest','config')])
            image_id=self.receipt['image_identity']['observed_id'];self.receipt['image_id']=image_id
            self.command('goose_tool',[sys.executable,'scripts/notification/prepare-goose.py',str(self.state/'goose')],limit=60)
            compile_args=['go','test','-race','-c','-o',str(self.state/'tests'),'./services/notification/internal/adapter/outbound/persistence/postgres']
            if email:
                self.env['GOWORK']='off'
                compile_args=['go','-C','services/notification','test','-mod=readonly','-race','-c','-o',str(self.state/'tests'),'./internal/adapter/outbound/persistence/postgres']
                self.receipt['compilation_scope']='owning_notification_module_readonly'
            self.command('compile',compile_args,limit=120)
            # No inherited libpq target/options can redirect this fixture or its tests.
            self.env={k:v for k,v in self.env.items() if not k.startswith('PG') and not k.startswith('NOTIFICATION_TEST_')}
            self.env.update(GOTOOLCHAIN='go1.25.8',NOTIFICATION_TEST_SOURCE=source)
            owner_password=uuid.uuid4().hex+uuid.uuid4().hex;runtime_password=uuid.uuid4().hex
            self.redactions=[owner_password,runtime_password]
            self.env['POSTGRES_PASSWORD']=owner_password
            intent=self.state/'intent.json'
            with intent.open('w') as stream:
                json.dump({'fixture_name':self.name,'owner_token':self.token,'source_sha':source,'image_id':image_id,'resource_authorization':self.env['NOTIFICATION_RESOURCE_AUTH_REF']},stream,indent=2);stream.flush();os.fsync(stream.fileno())
            self.requested=True  # Known name+owner exist before create/start, including an uncertain create reply.
            self.docker('create','create','--name',self.name,'--cpus=1','--memory=512m','--memory-swap=512m','--pids-limit=128','--shm-size=64m','--publish','127.0.0.1::5432','--tmpfs','/var/lib/postgresql/data:rw,nosuid,nodev,size=268435456','--label','astracode.notification.fixture='+source,'--label','astracode.notification.owner='+self.token,'-e','POSTGRES_PASSWORD',image_id,limit=20)
            self.created=True
            found=self.inspect('created_identity');h=found['HostConfig'];labels=found['Config']['Labels']
            observed={k:h.get(k) for k in ['NanoCpus','Memory','MemorySwap','Tmpfs','Binds','PidsLimit','ShmSize']};observed['mount_types']=[m['Type'] for m in found.get('Mounts',[])];self.receipt['resource_observation']=observed
            if labels.get('astracode.notification.owner')!=self.token or h.get('NanoCpus')!=1000000000 or h.get('Memory')!=536870912 or h.get('MemorySwap')!=536870912 or h.get('PidsLimit')!=128 or h.get('ShmSize')!=67108864 or h.get('Binds') or any(m['Type'] in ('bind','volume') for m in found.get('Mounts',[])) or h.get('Tmpfs',{}).get('/var/lib/postgresql/data')!='rw,nosuid,nodev,size=268435456':raise FixtureFailure('Observed container resources/identity differ from authorization')
            self.docker('start','start',self.name,limit=10)
            # One bounded readiness command; no fixture restart or automatic retry.
            self.docker('readiness','exec',self.name,'sh','-ec','for n in $(seq 1 60); do pg_isready -h 127.0.0.1 -p 5432 -U postgres >/dev/null 2>&1 && exit 0; sleep 0.25; done; exit 1',limit=20)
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
            if email:
                candidate=(self.root/'openspec/changes/add-notification-email-delivery/contracts/email-delivery.candidate.sql').read_text()
                self.docker('email_candidate_sql','exec','-i',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db',input=candidate,limit=10)
                grants=(self.root/'openspec/changes/add-notification-email-delivery/contracts/email-fixture-grants.candidate.sql').read_text()
                self.docker('email_candidate_grants','exec','-i',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db',input=grants,limit=5)
            test_env=dict(self.env,NOTIFICATION_TEST_PORT=port,NOTIFICATION_TEST_PASSWORD=runtime_password,NOTIFICATION_TEST_OWNER_PASSWORD=owner_password)
            self.receipt['fixture_result']='running'
            tests=['TestEmailCandidateSQLPostLockDeadline','TestEmailCandidateSQLDurableInvariants'] if email else ['TestFoundationSchemaInvariants','TestFoundationInvariantBindings','TestFoundationEffectOrigins']
            self.receipt['test_groups']=tests
            for name in tests:
                text=self.command(name,[str(self.state/'tests'),'-test.run','^'+name+'$','-test.v','-test.timeout=90s'],env=test_env,limit=95)
                (self.state/(name+'.log')).write_text(text)
                if '--- SKIP' in text or '--- PASS: '+name+' ' not in text:raise FixtureFailure('Owning SQL test skipped or did not pass')
            for version in (() if email else (3,2)):
                self.docker('version_'+str(version),'exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c','UPDATE goose_db_version SET version_id='+str(version)+' WHERE id=(SELECT max(id) FROM goose_db_version)',limit=5)
                if version==3:
                    text=self.command('version_rejection',[str(self.state/'tests'),'-test.run','^TestFoundationVersionMismatch$','-test.v','-test.timeout=10s'],env=dict(test_env,NOTIFICATION_TEST_VERSION_REJECT='1'),limit=15)
                    (self.state/'version-test.log').write_text(text)
                    if '--- SKIP' in text or '--- PASS: TestFoundationVersionMismatch ' not in text:raise FixtureFailure('Version rejection skipped')
            if not email:
                self.command('migrate_down',migrate+['down'],env=owner_env,limit=20)
                self.command('migrate_reapply',migrate+['up'],env=owner_env,limit=20)
            self.docker('catalog','exec',self.name,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','notification_db','-c',"SELECT 1/((count(*)="+('12' if email else '11')+")::int) FROM pg_tables WHERE schemaname='public' AND tablename<>'goose_db_version'",limit=5)
            self.receipt['fixture_result']='passed';result=0
        except (FixtureTimeout,subprocess.TimeoutExpired):self.receipt['fixture_result']='timed_out'
        except (Exception,KeyboardInterrupt) as err:self.receipt.update(fixture_result='failed',failure_category=type(err).__name__)
        finally:
            self.cleanup()
            self.receipt.update(finished_at=utc(),elapsed_seconds=round(self.clock()-self.started,6),within_authorized_window=self.clock()-self.started<=TOTAL_SECONDS)
            if not self.receipt['cleanup_verified'] or not self.receipt['within_authorized_window'] or self.receipt.get('process_cleanup_verified') is False:result=1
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
