import copy,json,tempfile,unittest
from pathlib import Path
from native_sources import MODES,verify_sources
class SourcePrerequisites(unittest.TestCase):
 def test_all_five_before_admission_and_refusal_of_invalid_sources(self):
  for defect in [None,'image','node','restart','probe','logs','cri']:
   with self.subTest(defect=defect),tempfile.TemporaryDirectory() as tmp:
    class Cluster:
     nodes=dict(app='app',judge='judge')
     def kubectl(self,*args):
      mode=next((v.removeprefix('pod/') for v in args if v.removeprefix('pod/') in MODES),'auth-service');role='judge' if mode=='judge-worker' else 'app'
      if 'get' in args:return json.dumps(dict(metadata=dict(uid=mode),spec=dict(nodeName='wrong' if defect=='node' else role,containers=[dict(image='wrong' if defect=='image' else 'exact')]),status=dict(phase='Running',containerStatuses=[dict(ready=True,restartCount=1 if defect=='restart' else 0,state=dict(running={}))])))
      if 'exec' in args:return json.dumps(dict(status='BLOCKED' if defect=='probe' else 'PASS',mode=mode,health_status=200,metrics_status=200))
      if 'logs' in args:return json.dumps(dict(service=mode,message='wrong' if defect=='logs' else 'Synthetic fixture verdict',event='submission.verdict.persisted',correlation_id='synthetic',attempt_id='attempt',submission_id=1))
     def exec(self,*a,**kw):return json.dumps(dict(containers=[dict(id=m,metadata=dict(name=m),labels={'io.kubernetes.pod.uid':m},image=dict(userSpecifiedImage='wrong' if defect=='cri' else 'exact')) for m in MODES]))
     def wait(self,check,*a):assert check()
    path=Path(tmp)/'sources.json'
    if defect:
     with self.assertRaises(AssertionError):verify_sources(Cluster(),'exact',path)
     self.assertFalse(path.exists())
    else:
     result=verify_sources(Cluster(),'exact',path);self.assertEqual(set(result['modes']),set(MODES))
     self.assertEqual(result['modes']['judge-worker']['node'],'judge')
 def test_archive_identity_is_selected_without_consulting_mutable_tag(self):
  import hashlib,io,tarfile
  from native_preflight import archive_image
  blob=b'actual manifest';digest=hashlib.sha256(blob).hexdigest()
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'load.tar'
   with tarfile.open(p,'w') as t:
    index=json.dumps(dict(manifests=[dict(digest='sha256:'+digest,annotations={'io.containerd.image.name':'offline.invalid/astracode/observability-load:fixture'})])).encode()
    for name,data in [('index.json',index),('blobs/sha256/'+digest,blob)]:
     info=tarfile.TarInfo(name);info.size=len(data);t.addfile(info,io.BytesIO(data))
   self.assertEqual(archive_image(p),'sha256:'+digest)
