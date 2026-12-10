"""Public pinned image metadata and synthetic observations; no Docker/network."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from repository import ROOT

SCRIPT = ROOT / 'scripts/notification/image_identity.py'
DATA = ROOT / 'scripts/notification/testdata/postgres-15.6'
spec = importlib.util.spec_from_file_location('image_identity', SCRIPT)
identity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(identity)


class ImageIdentity(unittest.TestCase):
    def setUp(self):
        self.references = [(DATA / (name + '.json')).read_bytes()
                           for name in ['index', 'manifest', 'config']]
        self.observation = json.loads((DATA / 'index-inspect.json').read_text())

    def verify(self, observation=None, references=None):
        return identity.verify_image(self.observation if observation is None else observation,
                                     *(self.references if references is None else references))

    def test_actual_index_backed_observation_preserves_id_and_verifies_graph(self):
        original = copy.deepcopy(self.observation)
        proof = self.verify()
        self.assertEqual(proof['observed_id'], identity.INDEX)
        self.assertEqual(proof['verified_config'], identity.CONFIG)
        self.assertEqual(proof['verified_manifest'], identity.MANIFEST)
        self.assertEqual(proof['representation'], 'index_backed')
        self.assertEqual(proof['rootfs_layers'], 9)
        self.assertEqual(self.observation, original)
        self.assertNotEqual(proof['observed_id'], proof['verified_config'])

    def test_classic_config_backed_observation_requires_same_graph(self):
        classic = copy.deepcopy(self.observation)
        classic['Id'] = identity.CONFIG
        del classic['Descriptor']
        self.assertEqual(self.verify(classic)['representation'], 'config_backed')
        classic['RootFS']['Layers'].reverse()
        with self.assertRaisesRegex(identity.IdentityError, 'rootfs'):
            self.verify(classic)

    def test_each_reference_requires_its_exact_digest_and_size(self):
        for index in range(3):
            for replacement in [b'', self.references[index][:-1],
                                bytes([self.references[index][0] ^ 1]) + self.references[index][1:]]:
                with self.subTest(index=index, replacement_size=len(replacement)):
                    refs = self.references.copy()
                    refs[index] = replacement
                    with self.assertRaises(identity.IdentityError):
                        self.verify(references=refs)

    def test_unapproved_observation_never_passes_by_name_or_bare_index(self):
        changes = [
            {'Id': 'postgres:15.6-alpine'}, {'Id': identity.MANIFEST},
            {'Architecture': 'arm64'}, {'Os': 'windows'}, {'RepoDigests': []},
            {'RepoDigests': ['postgres:15.6-alpine']}, {'Descriptor': None},
            {'Descriptor': {'digest': identity.INDEX}},
            {'Descriptor': {**self.observation['Descriptor'], 'size': 1}},
            {'Descriptor': {**self.observation['Descriptor'], 'mediaType': 'unknown'}},
            {'Descriptor': {**self.observation['Descriptor'], 'digest': identity.CONFIG}},
            {'RootFS': {'Type': 'layers', 'Layers': []}},
            {'RootFS': {**self.observation['RootFS'], 'Layers': list(reversed(self.observation['RootFS']['Layers']))}},
            {'RootFS': None}, {'Config': None},
            {'Config': {**self.observation['Config'], 'Cmd': ['untrusted']}},
            {'Config': {**self.observation['Config'], 'Env': ['PRIVATE=value']}},
        ]
        for change in changes:
            with self.subTest(keys=list(change)):
                observation = copy.deepcopy(self.observation)
                observation.update(change)
                with self.assertRaises(identity.IdentityError):
                    self.verify(observation)

    def test_classic_id_cannot_carry_an_unsupported_descriptor(self):
        observation = copy.deepcopy(self.observation)
        observation['Id'] = identity.CONFIG
        with self.assertRaisesRegex(identity.IdentityError, 'classic_descriptor'):
            self.verify(observation)

    def test_cli_rejection_retains_only_safe_category(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            marker = 'private-environment-value'
            observation = copy.deepcopy(self.observation)
            observation['Config']['Env'] = [marker]
            (folder / 'inspect.json').write_text(json.dumps([observation]))
            output = folder / 'proof.json'
            command = [sys.executable, '-B', str(SCRIPT), '--inspect', str(folder / 'inspect.json'),
                       '--output', str(output)]
            for name in ['index', 'manifest', 'config']:
                command += ['--' + name, str(DATA / (name + '.json'))]
            result = subprocess.run(command, capture_output=True, text=True, timeout=3)
            self.assertNotEqual(result.returncode, 0)
            report = output.read_text()
            self.assertEqual(json.loads(report)['category'], 'observed_config_mismatch')
            self.assertNotIn(marker, result.stdout + result.stderr + report)
