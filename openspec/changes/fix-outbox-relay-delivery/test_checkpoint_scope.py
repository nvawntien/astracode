"""Offline Git regressions: inherited bytes are pinned, never broadly exempted."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from checkpoint_scope import validate_scope

CHANGE = 'openspec/changes/fix-outbox-relay-delivery'


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='outbox-scope-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_AUTHOR_NAME='Offline fixture', GIT_AUTHOR_EMAIL='fixture@example.invalid',
                        GIT_COMMITTER_NAME='Offline fixture', GIT_COMMITTER_EMAIL='fixture@example.invalid')
        self.git('init', '-q')
        self.write('docs/inherited.md', 'original')
        self.write('pkg/outbox/core.go', 'reviewed core')
        self.original = self.commit()
        self.write('docs/inherited.md', 'accepted inherited change')
        self.write('openspec/specs/notification/spec.md', 'accepted archived contract')
        self.inherited = self.commit()

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args],
                                       text=True, env=self.env).splitlines()

    def write(self, path, value):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(value)

    def commit(self):
        self.git('add', '.')
        self.git('-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'offline fixture')
        return self.git('rev-parse', 'HEAD')[0]

    def check(self, original=None, inherited=None):
        validate_scope(self.git, CHANGE, original or self.original,
                       inherited or self.inherited, self.original)

    def test_accepted_inheritance_and_own_change_pass(self):
        self.write(CHANGE + '/handoff.md', 'allowed')
        self.check()
        self.commit()
        self.check()

    def test_unstaged_inherited_file_change_rejected(self):
        self.write('docs/inherited.md', 'unauthorized')
        with self.assertRaises(AssertionError):
            self.check()

    def test_staged_archived_contract_change_rejected(self):
        self.write('openspec/specs/notification/spec.md', 'unauthorized')
        self.git('add', '.')
        with self.assertRaises(AssertionError):
            self.check()

    def test_committed_external_change_rejected(self):
        self.write('docs/inherited.md', 'unauthorized')
        self.commit()
        with self.assertRaises(AssertionError):
            self.check()

    def test_untracked_external_file_rejected(self):
        self.write('services/other/new.go', 'unauthorized')
        with self.assertRaises(AssertionError):
            self.check()

    def test_working_core_change_rejected(self):
        self.write('pkg/outbox/core.go', 'unauthorized')
        with self.assertRaises(AssertionError):
            self.check()

    def test_untracked_core_addition_rejected(self):
        self.write('pkg/outbox/extra.go', 'unauthorized')
        with self.assertRaises(AssertionError):
            self.check()

    def test_committed_core_change_rejected(self):
        self.write('pkg/outbox/core.go', 'unauthorized')
        self.commit()
        with self.assertRaises(AssertionError):
            self.check()

    def test_missing_inheritance_ancestry_rejected(self):
        self.git('checkout', '--detach', '-q', self.original)
        with self.assertRaises(AssertionError):
            self.check()

    def test_invalid_original_ancestry_rejected(self):
        self.write(CHANGE + '/handoff.md', 'allowed')
        descendant = self.commit()
        with self.assertRaises(AssertionError):
            self.check(original=descendant)


if __name__ == '__main__':
    unittest.main()
