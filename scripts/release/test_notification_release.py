"""Version-aware release invariants; synthetic payloads, no registry/database/runtime."""
import copy,base64,json,unittest
from test_policy import fixture
# Lifecycle discovery already has a different test_observability module cached.
# Load the release-owned fixture by source path rather than global import order.
import importlib.util
from pathlib import Path
_observability_spec=importlib.util.spec_from_file_location('notification_release_observability_fixture',Path(__file__).with_name('test_observability.py'))
_observability_fixture=importlib.util.module_from_spec(_observability_spec)
_observability_spec.loader.exec_module(_observability_fixture)
expanded=_observability_fixture.expanded
from policy import envelope,verify_record,validate_payload,Refused,digest,canonical,ARTIFACT_V3
import release_profile as profiles

def v3():
 p=expanded();p['contract_version']=3;p['ci']['contract_version']=3;p['ci']['checks']['notification-contracts']='success'
 p['images']['notification-service']='ghcr.io/fixture/notification-service@'+digest(b'notification');p['versions']['notification']=2
 p['environments']=copy.deepcopy(p['environments']);p['environments']['s2']=copy.deepcopy(p['environments']['s2'])
 env=p['environments']['s2'];env['workloads']['notification-service']=digest(canonical({}));env['digest']=digest(canonical(env['workloads']))
 for i in (1,2):
  name=f'notification/{i:05d}_fixture.sql';raw=b'SELECT 1;';p['migration_files'][name]=digest(raw)[7:];p['migration_package'][name]=base64.b64encode(raw).decode()
 p['migration_package']['notification.version']=base64.b64encode(b'2\n').decode()
 for i in (0,1,2):p['migration_package'][f'notification.{i}.catalog']=base64.b64encode(('a'*64+'\n').encode()).decode()
 return p
class Profiles(unittest.TestCase):
 def test_historical_v1_identity_unchanged(self):
  p=fixture();record=envelope(p);self.assertEqual(verify_record(record),p);self.assertEqual(json.loads(base64.b64decode(record['manifest']))['artifactType'],'application/vnd.astracode.release.v1+json');self.assertNotIn('notification-service',p['images'])
 def test_v1_matches_unchanged_historical_encoder_bytes(self):
  from pathlib import Path
  golden=json.loads((Path(__file__).parent/'fixtures/v1-synthetic-golden.json').read_text())
  self.assertTrue(golden['synthetic']);self.assertEqual(envelope(fixture()),golden['record']);verify_record(golden['record'])
 def test_v3_is_explicit_and_staging_only(self):
  p=v3();self.assertEqual(verify_record(envelope(p,ARTIFACT_V3)),p);self.assertEqual(profiles.artifact(p),'application/vnd.astracode.release.v3+json');self.assertNotIn('notification-service',p['environments']['s3']['workloads'])
 def test_mixed_incomplete_or_unexpected_inventory(self):
  for name in ['missing_version','missing_image','extra_image','missing_owner','schema1','legacy_ci','missing_check','s3_workload','missing_s2','unknown_version','bool_version','missing_migration']:
   with self.subTest(name=name):
    p=v3()
    if name=='missing_version':del p['contract_version']
    elif name=='missing_image':del p['images']['notification-service']
    elif name=='extra_image':p['images']['unknown']=p['images']['website']
    elif name=='missing_owner':del p['versions']['notification']
    elif name=='schema1':p['versions']['notification']=1
    elif name=='legacy_ci':del p['ci']['contract_version']
    elif name=='missing_check':del p['ci']['checks']['notification-contracts']
    elif name=='s3_workload':p['environments']['s3']['workloads']['notification-service']=digest(canonical({}))
    elif name=='missing_s2':del p['environments']['s2']['workloads']['notification-service']
    elif name=='unknown_version':p['contract_version']=4
    elif name=='bool_version':p['contract_version']=True
    elif name=='missing_migration':del p['migration_files']['notification/00002_fixture.sql']
    with self.assertRaises(ValueError):validate_payload(p,ARTIFACT_V3)
 def test_legacy_cannot_claim_notification(self):
  p=fixture();p['images']['notification-service']=p['images']['website']
  with self.assertRaises(Refused):validate_payload(p)
if __name__=='__main__':unittest.main()
