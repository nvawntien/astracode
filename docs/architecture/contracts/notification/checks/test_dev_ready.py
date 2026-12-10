"""Approved local-only lifecycle policy; synthetic receipts never publish a real baseline."""
import unittest
from test_lifecycle import Fixture
class LocalPolicy(unittest.TestCase):
 def local(self):
  f=Fixture();f.review_rest();f.approve('inbox');c=f.child('inbox');c['implementation_base']='1'*40
  f.m['dev_ready']={'candidate_sha':'1'*40,'approval':f.ev('orchestrator_policy',scope='DEV-READY local only',allowed_children=['inbox','moderation','realtime']),'contract_revision':f.m['rest']['contracts']['notification-rest']['revision'],'rest_sha256':f.m['rest']['contracts']['notification-rest']['sha256']}
  f.start('inbox');return f
 def test_own_gate1_and_apply_enable_local_implementation(self):self.local().check()
 def test_no_approval_no_provisional_apply(self):
  f=self.local();f.m['dev_ready']['approval']=None
  with self.assertRaises(ValueError):f.check()
 def test_wrong_baseline_rejected(self):
  f=self.local();f.child('inbox')['implementation_base']='2'*40
  with self.assertRaises(ValueError):f.check()
 def test_provisional_merge_rejected(self):
  f=self.local();f.complete('inbox');f.merge('inbox')
  with self.assertRaisesRegex(ValueError,'cannot authorize'):f.check()
