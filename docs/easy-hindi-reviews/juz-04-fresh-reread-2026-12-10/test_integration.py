#!/usr/bin/env python3
"""Fail-closed controls for the scoped publication and exact historical replay."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para4_publication_controls', HERE / 'integration.py')
I = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = I
spec.loader.exec_module(I)


class ParaFourPublicationControls(unittest.TestCase):
    def test_current_review_and_all_unrelated_files_pass(self):
        result = I.verify()
        self.assertEqual(result['retainedNativeMethods'], 325)
        self.assertEqual(result['currentNativeMethods'], 331)
        self.assertEqual(result['retainedParaSix']['coverage']['cardTripletsCompared'], 2503)
        self.assertEqual(result['audit']['content']['cardTripletsCompared'], 2506)
        self.assertEqual(result['retainedParaTwo']['verification']['coverage']['cardTripletsCompared'], 2579)

    def test_changed_arabic_is_rejected(self):
        real = I.safe_bytes
        def changed(root, path, mode=None):
            raw = real(root, path, mode)
            return raw + b'\n' if path == 'source-vault/tanzil/quran-uthmani.txt' else raw
        with mock.patch.object(I, 'safe_bytes', side_effect=changed):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify()

    def test_historical_evidence_is_not_resealed_in_place(self):
        real = I.safe_bytes
        path_to_change = 'docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/literal-cases.json'
        def changed(root, path, mode=None):
            raw = real(root, path, mode)
            return raw + b' ' if path == path_to_change else raw
        with mock.patch.object(I, 'safe_bytes', side_effect=changed):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify()

    def test_mutating_receipt_cannot_authorize_a_new_successor(self):
        real = I.safe_bytes
        def changed(root, path, mode=None):
            raw = real(root, path, mode)
            return raw + b'\n' if path == I.CONTRACT else raw
        with mock.patch.object(I, 'safe_bytes', side_effect=changed):
            with self.assertRaisesRegex(ValueError, 'receipt is unsealed or changed'):
                I.load_contract()

    def test_historical_matrix_parent_is_closed(self):
        with self.assertRaisesRegex(ValueError, 'matrix expression differs'):
            I.replay('historical', 'main; false', Path('/unneeded'))
        with self.assertRaisesRegex(ValueError, 'requires exactly one matrix parent'):
            I.replay('verify', 'main', Path('/unneeded'))

    def test_replay_propagates_failure_and_authenticates_afterward(self):
        snapshot = Path('/accepted-snapshot')
        with mock.patch.object(I, 'authenticate_snapshot') as auth:
            with mock.patch.object(I.subprocess, 'run', side_effect=RuntimeError('gate failed')) as run:
                with self.assertRaisesRegex(RuntimeError, 'gate failed'):
                    I.replay('verify', None, snapshot)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.kwargs['input'], I.workflow_script('verify').encode())
                self.assertEqual(run.call_args.kwargs['cwd'], snapshot)
                self.assertTrue(run.call_args.kwargs['check'])
            self.assertEqual(auth.call_args_list, [mock.call(snapshot), mock.call(snapshot)])


if __name__ == '__main__':
    unittest.main()
