"""Protected-main v2 changes retain the exact original v1 envelope."""
import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import policy
import build
import catalog
import delivery
from test_policy import fixture

def expanded():
    payload=copy.deepcopy(fixture())
    lock=policy.observability_lock()
    payload['observability']=dict(plugin=lock['plugin'],grafana_base=lock['components']['grafana_base']['image'])
    for name in policy.OBSERVABILITY:
        payload['images'][name]=('ghcr.io/fixture/observability/grafana@'+policy.digest(b'local derived grafana') if name=='grafana' else 'docker.io/'+lock['components'][name]['image'])
    for env in payload['environments'].values():
        env['render']=policy.digest(b'sealed native render')
        for name,files in policy.OBSERVABILITY_FILES.items():
            env['files'][name]={key:'fixed production fixture '+key for key in files}
            env['workloads'][name]=policy.digest(policy.canonical({k:hashlib.sha256(v.encode()).hexdigest() for k,v in env['files'][name].items()}))
            env['configmaps'][name]=name+'-config-1234567890'
        env['digest']=policy.digest(policy.canonical(env['workloads']))
    return payload



class Compatibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.work.cleanup)
        path=Path(cls.work.name)/'policy.py'
        path.write_bytes(subprocess.check_output(['git','show','b58ebf414dcf399957d6abd69062488ea418393b:scripts/release/policy.py']))
        spec=importlib.util.spec_from_file_location('protected_main_v1',path)
        cls.old=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.old)

    def test_historical_envelope_is_byte_identical(self):
        value=fixture()
        self.assertEqual(self.old.envelope(value),policy.envelope(value))
        self.assertEqual(len(policy.WORKLOADS),13)
        for name in policy.OBSERVABILITY:
            extra=copy.deepcopy(value);extra['images'][name]='ghcr.io/fixture/'+name+'@sha256:'+'a'*64
            for module in [self.old,policy]:
                with self.assertRaises(ValueError):module.envelope(extra)

    def test_v2_catalog_receipt_delivery_and_exact_inventory(self):
        payload=expanded();record=policy.envelope(payload,policy.ARTIFACT_V2)
        self.assertEqual(policy.verify_record(record),payload)
        self.assertEqual(len(payload['images']),17)
        self.assertEqual(len(payload['environments']['s2']['workloads']),12)
        class Store:
            def create(self,key,raw):self.key,self.raw=key,raw;return True
        store=Store();self.assertEqual(policy.publish_once(store,record),record)
        self.assertEqual(json.loads(store.raw),record)
        staged=dict(environment='s2',bundle=record['bundle'],images=payload['images'],versions=payload['versions'],configuration=payload['environments']['s2']['digest'],smoke='passed',operation='fixture')
        approval=dict(approved=True,bundle=record['bundle'],reviewer='independent-reviewer')
        self.assertTrue(policy.eligible(record,staged,approval,False)['eligible'])
        request=dict(slot='s2',action='deploy',source=payload['source'],digest=record['bundle'],fallback_source=fixture()['source'],fallback=policy.envelope(fixture())['bundle'])
        self.assertEqual(delivery.operation(request),request)
        for name in policy.OBSERVABILITY:
            changed=copy.deepcopy(payload);del changed['images'][name]
            with self.assertRaises(ValueError):policy.envelope(changed,policy.ARTIFACT_V2)
        bad=copy.deepcopy(staged);bad['images']=dict(staged['images']);del bad['images']['grafana']
        with self.assertRaises(ValueError):policy.eligible(record,bad,approval,False)
        with self.assertRaises(ValueError):self.old.verify_record(record)

    def test_grafana_lock_and_version_dispatch(self):
        original=expanded()
        for mutate in ['plugin','base','image']:
            payload=copy.deepcopy(original)
            if mutate=='plugin':payload['observability']['plugin']['sha256']='0'*64
            elif mutate=='base':payload['observability']['grafana_base']='grafana/grafana@sha256:'+'0'*64
            else:payload['images']['grafana']='docker.io/grafana/grafana@sha256:'+'0'*64
            with self.assertRaises(ValueError):policy.envelope(payload,policy.ARTIFACT_V2)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.assertFalse(build.expanded_source(root))
