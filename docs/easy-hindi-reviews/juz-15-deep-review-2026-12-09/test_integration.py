#!/usr/bin/env python3
"""Mutation controls for the Para 15 publication boundary and accepted replay."""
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


class Para15Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para15_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para15-baseline'

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == relative else raw

        return patch.object(review, 'safe_bytes', side_effect=read)

    def test_complete_current_publication(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual((result['preservedAcceptedFiles'], result['reviewedSuccessors'],
                          result['preservedNativeMethods'], result['currentNativeMethods']),
                         (3251, 13, 269, 280))
        self.assertEqual(result['semanticAudit']['status'], 'passed')

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_unrelated_source_change_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('source-vault/easy-hindi/surah-019.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_unapproved_reviewed_successor_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/017.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_changed_reading_evidence_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/README.md', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_accepted_review_history_cannot_be_removed(self):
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

    def test_builder_logic_cannot_change_with_metadata(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_test_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values()))
        changed = body.replace('{', '{\n        // Unapproved retained assertion change.\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_accepted_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values()))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                review.verify_native(self.helper)

    def test_incoming_para16_native_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzSixteenFreshRereadWordCardsAtBothWidths']
        changed = body.replace('verifyParaSixteenPublishedCardParity();', '')
        self.assertNotEqual(body, changed)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_retained_native_helper_cannot_drop_adjacent_assertion(self):
        retained = 'o(17, 47, 17, p("तुम तो बस", "बस"))'.encode()
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(retained, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed beyond'):
                review.verify_retained_native_literal()

    def test_reviewed_fixture_successor_cannot_be_omitted(self):
        def omit(raw):
            data = json.loads(raw)
            data['replacements'].pop()
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.FIXTURE_SUCCESSORS, omit):
            with self.assertRaisesRegex(ValueError, 'fixture successor counts changed'):
                review.verify_fixture_successors()

    def test_retained_fixture_cannot_be_deleted(self):
        def omit(raw):
            data = json.loads(raw)
            data.pop(0)
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.DIRECTORY + '/literal-cases.json', omit):
            with self.assertRaisesRegex(ValueError, 'Current fixtures differ from retained'):
                review.verify_fixture_successors()

    def test_historical_workflow_arguments_cannot_be_dropped(self):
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
            if Path(root).resolve() == self.snapshot.resolve() and path == 'source-vault/easy-hindi/surah-017.json':
                return raw + b'\n'
            return raw

        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def test_historical_flags_are_forwarded_without_reinterpretation(self):
        forwarded = ['--replay-accepted', '/tmp/example-accepted', '--prior-accepted-snapshot',
                     '/tmp/example-prior', '--replay-parent', 'para26', '--main-snapshot', '/tmp/example-main']
        args = ['integration.py', '--baseline-snapshot', str(self.snapshot), *forwarded]
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        command = run.call_args.args[0]
        self.assertEqual(command, [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)

    def test_parent_test_flag_stays_with_accepted_parent(self):
        args = ['integration.py', '--baseline-snapshot', str(self.snapshot), '--parent-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}), \
                patch.object(review, 'authenticate_snapshot'), patch.object(subprocess, 'run') as run, \
                contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(run.call_args.args[0][-2:], ['--parent-test', 'test_integration.py'])

    def test_parent_review_flag_stays_with_accepted_para16(self):
        args = ['integration.py', '--baseline-snapshot', str(self.snapshot), '--parent-review-test']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}), \
                patch.object(review, 'authenticate_snapshot'), patch.object(subprocess, 'run') as run, \
                contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(run.call_args.args[0],
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'),
                          '--parent-review-test'])

    def test_accepted_publication_tests_use_exact_para16_snapshot(self):
        args = ['integration.py', '--baseline-snapshot', str(self.snapshot),
                '--accepted-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}), \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(run.call_args.args[0],
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'test_integration.py')])
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertEqual(authenticate.call_count, 2)

    def test_failed_accepted_replay_still_reauthenticates_both_trees(self):
        args = ['integration.py', '--baseline-snapshot', str(self.snapshot), '--accepted-test', 'test_review.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'parent')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)

    def test_current_only_cannot_skip_requested_historical_replay(self):
        args = ['integration.py', '--current-only', '--parent-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'Current-only cannot skip'):
                review.main()
        verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
