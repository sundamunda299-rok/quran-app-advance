#!/usr/bin/env python3
"""Fail-closed controls for Para 1 publication and authenticated replay."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para1_publication_controls', HERE / 'integration.py')
I = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = I
spec.loader.exec_module(I)


class ParaOnePublicationControls(unittest.TestCase):
    def changed_bytes(self, changed_path, mutate):
        original = I.safe_bytes
        def changed(root, path, mode=None):
            raw = original(root, path, mode)
            return mutate(raw) if path == changed_path else raw
        return mock.patch.object(I, 'safe_bytes', side_effect=changed)

    def test_complete_current_publication_and_retained_checks_pass(self):
        result = I.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['baselineFilesPreservedOrExplicitlySucceeded'], len(I.entries()))
        self.assertEqual(result['currentNativeMethods'], result['retainedNativeMethods'])
        self.assertEqual(result['retainedNativeMethods'], 336)
        self.assertEqual(result['dedicatedParaOneMethods'], 10)
        self.assertEqual((result['retainedValidationCases'], result['currentValidationCases']), (117, 118))
        self.assertTrue(result['audit']['passed'])
        self.assertEqual((result['audit']['ayahs'], result['audit']['bodyWords']), (148, 2522))
        for key in ('retainedParaTwo', 'retainedParaThree', 'retainedParaFour'):
            self.assertEqual(result[key]['freshReadingCredit'], 0)
        self.assertEqual(result['retainedParaThree']['preservation'],
                         {'acceptedBaseline': I.BASELINE, 'ayahs': 126, 'identicalLayerRows': 378})
        self.assertEqual(result['retainedParaThree']['readings'],
                         {'ayahsWithTwoIndependentRecordedReadings': 126, 'wordsInEachReading': 2622})

    def test_incoming_para_three_keeps_every_layer_and_original_reading(self):
        result = I.verify_retained_para_three(I.ROOT)
        self.assertEqual(result['freshReadingCredit'], 0)
        self.assertEqual(result['preservation'],
                         {'acceptedBaseline': I.BASELINE, 'ayahs': 126, 'identicalLayerRows': 378})
        self.assertEqual(result['readings'],
                         {'ayahsWithTwoIndependentRecordedReadings': 126, 'wordsInEachReading': 2622})
        self.assertEqual(result['independentFixtures'],
                         {'literalCompared': 144, 'literalPassed': 144,
                          'reverseCompared': 167, 'reversePassed': 167,
                          'noteCompared': 139, 'notePassed': 139,
                          'exactClauseCases': 35, 'exactTextCases': 3})

    def test_incoming_para_three_row_cannot_change_inside_shared_baqarah_file(self):
        def changed(raw):
            value = json.loads(raw)
            value['verses']['253']['teacherSummary'] += ' बदला हुआ'
            return json.dumps(value, ensure_ascii=False).encode()
        with self.changed_bytes('app/src/main/assets/easy-hindi/002.json', changed):
            with self.assertRaisesRegex(ValueError, 'Accepted neighboring row changed'):
                I.verify_retained_para_three(I.ROOT)

    def test_changed_canonical_arabic_is_rejected(self):
        with self.changed_bytes('source-vault/tanzil/quran-uthmani.txt', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify()

    def test_historical_fixture_cannot_be_resealed_in_place(self):
        path = 'docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/literal-cases.json'
        # Select an actual accepted archived fixture; no new input is invented.
        if path not in I.entries():
            path = 'docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/literal-cases.json'
        self.assertIn(path, I.entries())
        with self.changed_bytes(path, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify()

    def test_sealed_current_evidence_cannot_change(self):
        with self.changed_bytes(I.DIRECTORY + '/literal-cases.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                I.load_contract()

    def test_receipt_mutation_cannot_authorize_another_successor(self):
        with self.changed_bytes(I.CONTRACT, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'receipt is unsealed or changed'):
                I.load_contract()

    def test_unsealed_publication_cannot_pass(self):
        with mock.patch.object(I, 'CONTRACT_SHA256', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'receipt is unsealed or changed'):
                I.load_contract()

    def test_removing_an_accepted_native_method_is_rejected(self):
        helper = I.module('para1_inventory_control_helper', I.ROOT / I.HELPER)
        raw = I.safe_bytes(I.ROOT, I.NATIVE)
        methods, _ = helper.native_methods(raw)
        name = sorted(methods)[0]
        changed = raw.replace(methods[name].encode(), b'', 1)
        self.assertNotEqual(changed, raw)
        with self.changed_bytes(I.NATIVE, lambda _: changed):
            with self.assertRaisesRegex(ValueError, 'method inventory differs'):
                I.verify_test_inventories(I.ROOT, helper)

    def test_unreviewed_change_to_native_helper_is_rejected(self):
        helper = I.module('para1_helper_control_helper', I.ROOT / I.HELPER)
        with self.changed_bytes(I.NATIVE, lambda raw: raw + b'\n// unreviewed helper change\n'):
            with self.assertRaisesRegex(ValueError, 'helpers changed'):
                I.verify_test_inventories(I.ROOT, helper)

    def test_historical_matrix_accepts_only_exact_known_values(self):
        with self.assertRaisesRegex(ValueError, 'matrix expression differs'):
            I.replay('historical', 'main; false', Path('/unneeded'))
        with self.assertRaisesRegex(ValueError, 'requires exactly one matrix parent'):
            I.replay('verify', 'main', Path('/unneeded'))
        with self.assertRaisesRegex(ValueError, 'requires exactly one matrix parent'):
            I.replay('historical', None, Path('/unneeded'))

    def test_replay_propagates_failure_and_authenticates_afterward(self):
        snapshot = Path('/accepted-para1-control-snapshot')
        with mock.patch.object(I, 'authenticate_snapshot') as authenticate:
            with mock.patch.object(I.subprocess, 'run', side_effect=RuntimeError('inherited gate failed')) as run:
                with self.assertRaisesRegex(RuntimeError, 'inherited gate failed'):
                    I.replay('verify', None, snapshot)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.kwargs['input'], I.workflow_script('verify').encode())
                self.assertEqual(run.call_args.kwargs['cwd'], snapshot)
                self.assertTrue(run.call_args.kwargs['check'])
                self.assertEqual(run.call_args.args[0], ['bash', '-euo', 'pipefail'])
                self.assertEqual(run.call_args.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')
                for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
                    self.assertNotIn(name, run.call_args.kwargs['env'])
            self.assertEqual(authenticate.call_args_list, [mock.call(snapshot), mock.call(snapshot)])

    def test_path_traversal_and_redirected_files_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para1-gate-control-') as directory:
            root = Path(directory)
            (root / 'accepted').write_text('accepted', encoding='utf-8')
            (root / 'redirected').symlink_to(root / 'accepted')
            with self.assertRaisesRegex(ValueError, 'Unsafe publication path'):
                I.safe_bytes(root, '../accepted')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected file'):
                I.safe_bytes(root, 'redirected')
            self.assertEqual(I.safe_bytes(root, 'accepted', '100644'), b'accepted')


if __name__ == '__main__':
    unittest.main()
