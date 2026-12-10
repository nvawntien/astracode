"""Offline observations of the actual Email campaign cleanup predicate."""
import ast
import json
import os
from pathlib import Path
import re
import tempfile
import textwrap
import unittest
from unittest.mock import patch
from repository import ROOT

WORKFLOW = ROOT / '.github/workflows/notification-email-sql-campaign.yml'
BLOCKS = [textwrap.dedent(block) for block in re.findall(
    r"          (?:timeout 4s )?python3 - <<'PYCODE'[^\n]*\n(.*?)\n          PYCODE", WORKFLOW.read_text(), re.S)]
# cleanup_check has arguments before its heredoc, so select that block separately.
CLEANUP = textwrap.dedent(re.search(
    r"python3 - \"\$stage\" \"\$campaign_token\" <<'PYCODE'\n(.*?)\n          PYCODE", WORKFLOW.read_text(), re.S).group(1))
FUNCTION = next(node for node in ast.parse(CLEANUP).body
                if isinstance(node, ast.FunctionDef) and node.name == 'invocation_processes')
NAMESPACE = {}
exec(compile(ast.Module(body=[FUNCTION], type_ignores=[]), str(WORKFLOW), 'exec'), NAMESPACE)

class EmailProcessCleanup(unittest.TestCase):
    def observe(self, rows, environments=None):
        environments = environments or {}
        def read(pid):
            value = environments.get(pid, b'')
            if isinstance(value, Exception):
                raise value
            return value
        return NAMESPACE['invocation_processes'](rows, read, 'unique-run', 100, 1001, 999)

    def test_compiler_linker_and_assembler_survive_without_fixture_arguments(self):
        rows = [f'{pid} 1 100 100 1001 S {name} -o /tmp/go-build/object'
                for pid, name in [(101, 'compile'), (102, 'link'), (103, 'asm')]]
        self.assertEqual(self.observe(rows), ({101, 102, 103}, False))

    def test_detached_reparented_child_retains_invocation_marker(self):
        self.assertEqual(self.observe(['200 1 200 200 1001 S detached'],
            {200: b'PATH=/bin\0NOTIFICATION_EMAIL_CAMPAIGN_TOKEN=unique-run\0'}), ({200}, False))

    def test_detached_child_with_cleared_environment_has_live_ancestry(self):
        self.assertEqual(self.observe(['101 1 100 100 1001 S supervisor',
            '201 101 201 201 1001 S detached', '202 201 202 202 1001 S grandchild']),
            ({101, 201, 202}, False))

    def test_unreadable_environment_is_uncertain_not_clean(self):
        self.assertEqual(self.observe(['201 1 201 201 1001 S unknown'],
            {201: PermissionError('denied')}), (set(), True))

    def test_unrelated_process_zombie_checker_and_exited_process(self):
        rows = ['201 1 201 201 1001 S unrelated', '202 1 100 100 1001 Z compile',
                '999 1 999 999 1001 S checker', '203 1 203 203 1001 S exited']
        self.assertEqual(self.observe(rows, {203: FileNotFoundError()}), (set(), False))

    def test_incomplete_process_snapshot_fails_closed(self):
        with self.assertRaises(ValueError):
            self.observe(['101 1'])

    def test_missing_or_uncertain_supervisor_cleanup_receipt_is_rejected(self):
        block = next(block for block in BLOCKS if "required={'TestEmailCandidateSQLPostLockDeadline'" in block)
        for value in [None, False, 'true']:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as tmp:
                state = Path(tmp) / 'email-fixture'
                state.mkdir()
                (state / 'receipt.json').write_text(json.dumps({'result': 'passed',
                    'cleanup_verified': True, 'process_cleanup_verified': value}))
                with patch.dict(os.environ, {'RUNNER_TEMP': tmp}):
                    with self.assertRaisesRegex(SystemExit, 'Incomplete fixture or cleanup evidence'):
                        exec(compile(block, str(WORKFLOW), 'exec'), {})
