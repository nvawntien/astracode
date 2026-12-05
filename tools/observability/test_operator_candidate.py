"""Review candidate only. Production trustForwardHeader:false stays unchanged."""
import base64
from email.message import Message
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from operator_candidate import materialize

class OperatorCandidate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        files=materialize(Path(cls.tmp.name))
        path=files['infra/azure/lifecycle/operator_access.py']
        spec=importlib.util.spec_from_file_location('candidate_operator_access',path)
        cls.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.module)

    def test_leaf_only_chain_and_one_header_bounds(self):
        leaf=b'synthetic public leaf';issuer=b'synthetic public issuer';other=b'unrostered leaf'
        def header(parts):
            value=Message();value['X-Forwarded-Tls-Client-Cert']=','.join(base64.b64encode(x).decode() for x in parts);return value
        fingerprint=hashlib.sha256(leaf).hexdigest()
        self.assertEqual(self.module.certificate_fingerprint(header([leaf,issuer])),fingerprint)
        self.assertNotEqual(self.module.certificate_fingerprint(header([other,leaf])),fingerprint)
        for parts in [[leaf,b''],[leaf]*2,[leaf,issuer,other,b'four',b'five']]:
            self.assertIsNone(self.module.certificate_fingerprint(header(parts)))
        value=header([leaf]);value['X-Forwarded-Tls-Client-Cert']=value['X-Forwarded-Tls-Client-Cert']
        self.assertIsNone(self.module.certificate_fingerprint(value))
        value=Message();value['X-Forwarded-Tls-Client-Cert']='x'*16385
        self.assertIsNone(self.module.certificate_fingerprint(value))

    def test_review_patch_keeps_certificate_whitelist_and_denies_upgrades(self):
        files=materialize(Path(tempfile.mkdtemp(dir=self.tmp.name)))
        value=files['infra/kubernetes/observability/ingress.yaml'].read_text()
        self.assertNotIn('trustForwardHeader:',value)
        self.assertIn('maxResponseBodySize: 4096',value)
        self.assertIn('alpnProtocols: [http/1.1]',value)
        self.assertIn('amount: 8',value)
        self.assertLess(value.index('        - name: observability-operator-concurrency'),value.index('        - name: observability-operator-session'))
        self.assertIn('request_queue_size = 32',files['infra/azure/lifecycle/edge_lease.py'].read_text())
        self.assertIn('!PathPrefix(`/api/live`)',value)
        self.assertIn('!HeaderRegexp(`Upgrade`',value)
        self.assertIn('!HeaderRegexp(`Connection`',value)
        self.assertNotIn('      - Upgrade',value)
