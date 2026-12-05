"""Regressions against the integrated production operator access boundary."""
import base64
from email.message import Message
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'infra/azure/lifecycle'))
import operator_access


class OperatorProduction(unittest.TestCase):
    def test_leaf_only_chain_and_one_header_bounds(self):
        # These public bytes test framing. TLS validates real certificate chains.
        leaf, issuer, other = b'synthetic public leaf', b'issuer', b'unrostered'
        def header(parts):
            value = Message()
            value['X-Forwarded-Tls-Client-Cert'] = ','.join(base64.b64encode(x).decode() for x in parts)
            return value
        fingerprint = hashlib.sha256(leaf).hexdigest()
        self.assertEqual(operator_access.certificate_fingerprint(header([leaf])), fingerprint)
        self.assertEqual(operator_access.certificate_fingerprint(header([leaf, issuer, other, b'root'])), fingerprint)
        self.assertNotEqual(operator_access.certificate_fingerprint(header([other, leaf])), fingerprint)
        for parts in [[], [leaf, b''], [leaf, leaf], [leaf, issuer, other, b'four', b'five']]:
            self.assertIsNone(operator_access.certificate_fingerprint(header(parts)))
        for name in ['X-Forwarded-Tls-Client-Cert', 'x-forwarded-tls-client-cert']:
            value = header([leaf]); value[name] = value['X-Forwarded-Tls-Client-Cert']
            self.assertIsNone(operator_access.certificate_fingerprint(value))
        for raw in ['', '%%%%', '-----BEGIN CERTIFICATE-----broken', 'x' * 16385]:
            value = Message(); value['X-Forwarded-Tls-Client-Cert'] = raw
            self.assertIsNone(operator_access.certificate_fingerprint(value))

    def test_integrated_route_and_overlay_preserve_full_matcher(self):
        value = (ROOT / 'infra/kubernetes/observability/ingress.yaml').read_text()
        self.assertNotIn('trustForwardHeader:', value)
        self.assertIn('maxResponseBodySize: 4096', value)
        self.assertIn('authRequestHeaders:\n      - X-Forwarded-Tls-Client-Cert\n', value)
        self.assertIn('alpnProtocols: [http/1.1]', value)
        self.assertIn('amount: 8', value)
        self.assertLess(value.index('        - name: observability-operator-concurrency'), value.index('        - name: observability-operator-session'))
        self.assertIn('request_queue_size = 32', (ROOT / 'infra/azure/lifecycle/edge_lease.py').read_text())
        suffix = ' && !PathPrefix(`/api/live`) && !HeaderRegexp(`Upgrade`, `.+`) && !HeaderRegexp(`Connection`, `(?i)upgrade`)'
        self.assertIn('Host(`grafana.inactive.invalid`)' + suffix, value)
        for slot, host in [('testing', 'grafana.testing.invalid'), ('staging', 'grafana.staging.astracode.app')]:
            overlay = (ROOT / 'infra/kubernetes/overlays' / slot / 'kustomization.yaml').read_text()
            self.assertIn('Host(`' + host + '`)' + suffix, overlay)
