#!/usr/bin/env python3
"""Focused mutation and routing controls for the Para 10 publication boundary."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import integration as review


class Para10Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para10_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para10-baseline'

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == relative else raw

        return patch.object(review, 'safe_bytes', side_effect=read)

    def test_complete_current_publication(self):
        result = review.verify()
        self.assertEqual((result['status'], result['preservedAcceptedFiles'], result['reviewedSuccessors']),
                         ('PASS', 3339, 15))
        self.assertEqual(result['testInventory'], {'acceptedNativeMethods':280, 'currentNativeMethods':284,
                                                'acceptedPythonMethods':88, 'currentPythonMethods':90})
        self.assertEqual(result['semanticAudit']['status'], 'passed')

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_unapproved_successor_and_sealed_history_are_rejected(self):
        receipt = review.load_contract()
        cases = [('app/src/main/assets/easy-hindi/008.json', 'Reviewed successor changed'),
                 (review.PREVIOUS + '/integration.py', 'Unrelated accepted file changed'),
                 (review.DIRECTORY + '/literal-cases.json', 'Review evidence changed')]
        for path, message in cases:
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, message):
                    review.verify_files(receipt)

    def test_outside_para10_row_is_rejected_even_within_reviewed_surah(self):
        def change(raw):
            rows = json.loads(raw)
            next(row for row in rows if row['ref'] == '8:40')['fullAyahEasy'] += ' बदला'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-008.json', change):
            with self.assertRaisesRegex(ValueError, 'outside Para 10 changed: 8:40'):
                review.verify_scope()

    def test_manifest_history_and_builder_logic_are_preserved(self):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'):
                data = json.loads(raw)
                data['reviewStatus'] = '; '.join(data['reviewStatus'].split('; ')[1:])
                return json.dumps(data, ensure_ascii=False).encode()
            return raw

        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted review history changed'):
                review.verify_metadata(self.helper)
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_and_python_test_bodies_are_preserved(self):
        for path, parse, message in [(review.NATIVE, self.helper.native_methods, 'accepted native test body'),
                                     (review.PYTHON_TESTS, self.helper.python_tests, 'accepted Python test body')]:
            methods, _ = parse(review.original(path))
            body = next(iter(methods.values()))
            if path == review.NATIVE:
                replacement = body.replace('{', '{\n        // Unreviewed change.\n', 1)
            else:
                replacement = body.replace('\n', '\n        # Unreviewed change.\n', 1)
            self.assertNotEqual(body, replacement)
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw.replace(body.encode(), replacement.encode(), 1)):
                with self.assertRaisesRegex(ValueError, message):
                    review.verify_test_inventory(self.helper)

    def test_card_parity_receipt_input_cannot_be_dropped(self):
        marker = b"        Path('data/easy-hindi/008.json'),\n"
        with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond'):
                review.verify_runner()
        fixture = b"                         'data/easy-hindi/008.json', 'source-vault/easy-hindi/surah-008.json',\n"
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(fixture, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel controls changed beyond'):
                review.verify_parallel_fixture()
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(b"self.assertEqual(code, 0, result)",
                                                                             b"self.assertEqual(code, 1, result)", 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel controls changed beyond'):
                review.verify_parallel_fixture()

    def test_historical_workflow_argument_cannot_be_dropped(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_accepted_snapshot_is_authenticated(self):
        review.authenticate_snapshot(self.snapshot)

    def test_dirty_accepted_snapshot_is_rejected(self):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if Path(root).resolve() == self.snapshot.resolve() and path == 'source-vault/easy-hindi/surah-008.json':
                return raw + b'\n'
            return raw

        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def test_existing_parent_flags_are_forwarded_without_reinterpretation(self):
        forwarded = ['--accepted-test', 'test_review.py', '--baseline-snapshot', '/tmp/old-parent',
                     '--parent-test', 'test_integration.py', '--replay-parent', 'para26',
                     '--prior-accepted-snapshot', '/tmp/prior-publication']
        # Authenticate and execute the same canonical path even for a relative CLI argument.
        relative_snapshot = os.path.relpath(self.snapshot, Path.cwd())
        args = ['integration.py', '--para10-baseline-snapshot', relative_snapshot, *forwarded]
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status':'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(run.call_args.args[0],
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))
        self.assertEqual(authenticate.call_args.args[0], self.snapshot.resolve())

    def test_direct_para15_scripts_use_the_authenticated_accepted_checkout(self):
        for script in ('verify.py', 'test_review.py', 'test_integration.py'):
            args = ['integration.py', '--para10-baseline-snapshot', str(self.snapshot), '--accepted-para15-test', script]
            with self.subTest(script=script), patch.object(sys, 'argv', args), \
                    patch.object(review, 'verify', return_value={'status':'PASS'}), \
                    patch.object(review, 'authenticate_snapshot') as authenticate, \
                    patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
                review.main()
            self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / script)])
            self.assertEqual(authenticate.call_count, 2)

    def test_failed_parent_replay_still_reauthenticates_both_trees(self):
        args = ['integration.py', '--para10-baseline-snapshot', str(self.snapshot), '--accepted-para15-test', 'verify.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status':'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'parent')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_current_only_cannot_skip_requested_historical_gate(self):
        args = ['integration.py', '--current-only', '--accepted-test', 'test_review.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'Current-only cannot skip'):
                review.main()
        verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
