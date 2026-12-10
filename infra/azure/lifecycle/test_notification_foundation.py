"""Offline v1/v3, role, render and no-effects cases. Never starts a resource or claims staging."""
import base64,copy,json,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from test_notification_release import v3
from test_policy import fixture
from policy import envelope,ARTIFACT_V3,ARTIFACT
from release_catalog import Catalog
from node_state import RecoveryRequired
import release_profile as profiles
from notification_smoke import verify_snapshot,TABLES
from runtime_secrets import generate
import yaml
ROOT=Path(__file__).resolve().parents[3]
class NotificationFoundation(unittest.TestCase):
 def test_catalog_profiles_and_artifact_are_version_bound(self):
  for value in [fixture(),v3()]:
   for slot in ['s2','s3']:
    payload=copy.deepcopy(value);payload['kind']='canonical' if slot=='s2' else 'rehearsal';record=envelope(payload,ARTIFACT_V3 if payload.get("contract_version")==3 else ARTIFACT)
    class Controller:
     operation='synthetic'
     def call(self,*args,**kwargs):return record
    with patch("reader_capabilities.require_v3",return_value={}):result=Catalog(Controller(),value['images']['go-judge'].split('@')[1]).verified_bundle(record['bundle'],slot)
    self.assertEqual(result['versions'],value['versions'])
 def test_unexpected_notification_in_legacy_runtime_is_not_accepted(self):
  self.assertNotIn('notification-service',profiles.app_workloads({},'s2'))
  self.assertNotIn('notification-service',profiles.app_workloads({'contract_version':3},'s3'))
  self.assertIn('notification-service',profiles.app_workloads({'contract_version':3},'s2'))
 def test_no_effects_snapshot_requires_all_owned_evidence(self):
  sample=dict(schema_version=2,role='notification_service',features_disabled=True,listen_address='127.0.0.1:8084',counts=dict.fromkeys(TABLES,0),fingerprints=dict.fromkeys(TABLES,'a'*32));verify_snapshot(sample)
  for field in ['schema_version','role','features_disabled','listen_address','counts','fingerprints']:
   value=copy.deepcopy(sample);del value[field]
   with self.assertRaises(RecoveryRequired):verify_snapshot(value)
 def test_staging_render_and_testing_isolation(self):
  renders={s:list(yaml.safe_load_all(subprocess.check_output(['kustomize','build','infra/kubernetes/overlays/'+s],cwd=ROOT))) for s in ['staging','testing']}
  self.assertFalse(any(o['metadata']['name']=='notification-service' for o in renders['testing']))
  objects=renders['staging'];deployment=next(o for o in objects if o['kind']=='Deployment' and o['metadata']['name']=='notification-service');spec=deployment['spec'];pod=spec['template']['spec'];container=pod['containers'][0]
  self.assertEqual(spec['replicas'],0);self.assertEqual(container['command'],['/platform/launch-guard']);self.assertEqual(container['resources']['limits'],{'cpu':'1','memory':'512Mi'});self.assertTrue(container['securityContext']['readOnlyRootFilesystem']);self.assertFalse(pod['automountServiceAccountToken'])
  self.assertFalse(any(o['kind'] in ['Service','Ingress','IngressRoute'] and o['metadata']['name']=='notification-service' for o in objects))
  template=next(o for o in objects if o['kind']=='PodTemplate' and o['metadata']['name']=='approved-notification-service');self.assertEqual(template['template']['spec'],pod)
  for kind in ['Job','PodTemplate']:
   migration=next(o for o in objects if o['kind']==kind and o['metadata']['name']==('migrate' if kind=='Job' else 'approved-migrate'))
   target=migration['spec']['template']['spec'] if kind=='Job' else migration['template']['spec'];self.assertIn('postgres-ca',[v['name'] for v in target['volumes']])
 def test_notification_migrations_are_original_accepted_bytes(self):
  import hashlib
  receipt=json.loads((ROOT/'docs/architecture/notification/evidence/add-notifications-core/owning-sql-corrected.json').read_text())
  for path,pin in receipt['source_artifact_sha256'].items():
   if '/migrations/' in path:self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),pin)

class Clock:
 def __init__(self):self.now=0
 def __call__(self):return self.now
 def sleep(self,n):self.now+=max(n,.01)
class LocalEffect:
 def __init__(self,mode='valid'):
  self.request={'environment':'s2','app_epoch':'epoch'};self.sides={'app':self};self.authority=self;self.mode=mode;self.running=True;self.serial=1;self.snapshots=0;self.events=[]
  self.release={'contract_version':3,'source':'a'*40,'images':{'notification-service':'test.invalid/notification@sha256:'+'a'*64},'environments':{'s2':{'configmaps':{}}}}
 def observation(self):
  row={'workload':'notification-service','uid':str(self.serial),'container':'process'+str(self.serial),'image':self.release['images']['notification-service']}
  if self.mode=='wrong_image':row['image']='wrong'
  return {'epoch':'changed' if self.mode=='wrong_epoch' else 'epoch','containers':[row] if self.running else [],'exited':[dict(row,finished_at=1,exit_code=137 if self.mode=='forced_exit' else 0)] if not self.running else []}
 def notification_snapshot(self,uid):
  self.snapshots+=1
  x=dict(schema_version=2,role='notification_service',features_disabled=True,listen_address='127.0.0.1:8084',counts=dict.fromkeys(TABLES,0),fingerprints=dict.fromkeys(TABLES,'a'*32))
  if self.mode=='mutated' and self.snapshots>1:x['counts']['event_receipts']=1
  return x
 def close_workload(self,*args):self.events.append('revoke')
 def scale(self,name,replicas):self.events.append('sigterm');self.running=False
 def admit(self,*args):self.events.append('admit')
 def replace_images(self,*args):self.serial+=1;self.running=True;self.events.append('restart')
 def wait_ready(self,*args):pass
class SmokeRecovery(unittest.TestCase):
 def test_clean_shutdown_restart_and_no_effects(self):
  from notification_smoke import run
  clock=Clock();effects=LocalEffect();out=run(effects,effects.release,lambda:None,clock=clock,sleep=clock.sleep)
  self.assertEqual(out['bounded_shutdown'],'passed');self.assertLess(effects.events.index('sigterm'),effects.events.index('revoke'));self.assertIn('restart',effects.events)
 def test_mutation_image_epoch_or_forced_shutdown_fail(self):
  from notification_smoke import run
  for mode in ['mutated','wrong_image','wrong_epoch','forced_exit']:
   with self.subTest(mode=mode):
    clock=Clock();effects=LocalEffect(mode)
    with self.assertRaises(RecoveryRequired):run(effects,effects.release,lambda:None,clock=clock,sleep=clock.sleep)
 def test_lease_loss_and_s3_are_not_acceptance(self):
  from notification_smoke import run
  clock=Clock();effects=LocalEffect();effects.request['environment']='s3'
  with self.assertRaises(RecoveryRequired):run(effects,effects.release,lambda:None,clock=clock,sleep=clock.sleep)
  effects.request['environment']='s2'
  def lost():raise RecoveryRequired('lease lost')
  with self.assertRaises(RecoveryRequired):run(effects,effects.release,lost,clock=clock,sleep=clock.sleep)

class ManagedContracts(unittest.TestCase):
 def test_runtime_secret_is_versioned_owning_and_tls_bound(self):
  from runtime_secrets import KEYS
  values={name:{field:name+'-'+field+'-synthetic' for field in fields} for name,fields in KEYS.items()}
  dsn='host=postgres.astracode-app.svc port=5432 dbname=notification_db user=notification_service sslmode=verify-full sslrootcert=/run/astra/pg-ca/ca.crt password='+'a'*64
  values['notification-service-runtime']={'NOTIFICATION_DATABASE_URL':dsn}
  self.assertNotIn('notification-service-runtime',generate(values))
  self.assertEqual(generate(values,3)['notification-service-runtime'],values['notification-service-runtime'])
  for changed in [dsn+' host=evil.invalid',dsn.replace('sslmode=verify-full','sslmode=require'),dsn.replace('dbname=notification_db','dbname=auth_db'),dsn+' options=unsafe']:
   values['notification-service-runtime']['NOTIFICATION_DATABASE_URL']=changed
   with self.assertRaises(ValueError):generate(values,3)
 def test_four_owner_catalog_inspection_is_explicit(self):
  import tempfile,hashlib
  from coordinator import inspect_package,GateError
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);files={}
   for owner in profiles.owners(3):
    (root/owner).mkdir();version=2 if owner=='notification' else 1;(root/(owner+'.version')).write_text(str(version))
    for n in range(1,version+1):
     relative=f'{owner}/{n:05d}_fixture.sql';(root/relative).write_text('SELECT 1;');files[relative]=hashlib.sha256(b'SELECT 1;').hexdigest()
    for n in range(version+1):(root/f'{owner}.{n}.catalog').write_text('a'*64)
   self.assertEqual(set(inspect_package(root,files,3)),set(profiles.owners(3)))
   with self.assertRaises(GateError):inspect_package(root,files,1)
 def test_durable_completion_requires_notification_evidence(self):
  import test_activation_record as records
  f=records.Records();f.setUp();f.req['environment']='s2';f.op['expected'].update(contract_version=3,source='a'*40)
  f.versions['notification']=2;f.op['expected']['images']['notification-service']='repo/notification';f.op['expected']['workloads']['notification-service']='config/notification'
  f.obs['app']['containers']['notification-service']=dict(uid='uid',container='id',workload='notification-service',image='repo/notification',config='config/notification')
  f.run_action('begin',release='release')
  with self.assertRaisesRegex(RecoveryRequired,'Notification'):f.run_action('complete',versions=f.versions,observed=f.obs)
  f.obs['notification_foundation']={'schema':2,'image':'repo/notification','source':'a'*40,'no_effects':'passed','bounded_shutdown':'passed','recovery':'passed'}
  f.run_action('complete',versions=f.versions,observed=f.obs)
