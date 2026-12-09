#!/usr/bin/env python3
"""Negative controls for scoped successors and exact accepted replay routing."""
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


class Para9Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para9_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para9-baseline'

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
                         (3614, 13, 299, 303))
        self.assertEqual(result['scope'], {'reviewedLayerRows': 477, 'preservedNeighbourLayerRows': 366})
        self.assertEqual(result['semanticAudit']['status'], 'PASS')
        self.assertEqual(result['retainedLivePara11']['counts'],
                         {'ayahs': 151, 'arabicWords': 2657, 'cardsPassed': 2657})
        self.assertEqual(result['retainedLivePara14']['counts'],
                         {'ayahs': 227, 'arabicWords': 2499, 'cardsPassed': 2499})

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_unsealed_receipt_is_rejected(self):
        with patch.object(review, 'CONTRACT_SHA256', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_canonical_arabic_cannot_change(self):
        receipt = review.load_contract()
        with self.altered_bytes('source-vault/tanzil/quran-uthmani.txt', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_recently_accepted_para11_and_para13_remain_immutable(self):
        receipt = review.load_contract()
        for path in ('source-vault/easy-hindi/surah-010.json',
                     review.PREVIOUS + '/integration.py',
                     review.PARA_THIRTEEN + '/verify.py',
                     'docs/easy-hindi-reviews/juz-08-10-final-audit-2026-12-07/literal-cases.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_reviewed_runtime_requires_exact_successor(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/007.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_new_review_evidence_is_sealed(self):
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/README.md', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_precise_para_boundaries(self):
        self.assertTrue(all(map(review.in_scope, ['7:88', '7:128', '7:206', '8:1', '8:40'])))
        self.assertFalse(any(map(review.in_scope, ['7:87', '7:207', '8:0', '8:41', '9:1'])))

    def test_neighbour_source_and_expanded_rows_cannot_change(self):
        for path, ref in [('source-vault/easy-hindi/surah-007.json', '7:87'),
                          ('source-vault/easy-hindi/surah-008.json', '8:41'),
                          ('data/easy-hindi/007.json', '7:87'),
                          ('data/easy-hindi/008.json', '8:41')]:
            def mutate(raw):
                rows = json.loads(raw)
                next(row for row in rows if row['ref'] == ref)['fullAyahEasy'] += ' बदला'
                return json.dumps(rows, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                    review.verify_scope()

    def test_neighbour_compact_row_cannot_change(self):
        def mutate(raw):
            rows = json.loads(raw)
            rows['verses']['41']['teacherSummary'] += ' बदला'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/008.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                review.verify_scope()

    def test_reviewed_verse_cannot_be_omitted(self):
        def mutate(raw):
            rows = json.loads(raw)
            rows.pop(88)
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-007.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Verse inventory changed'):
                review.verify_scope()

    def test_duplicate_json_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json(b'{"ref":"7:88","ref":"8:41"}')

    def test_accepted_metadata_cannot_be_removed_or_reversioned(self):
        original = review.safe_bytes
        for key in ('paraTenFreshReview', 'paraElevenFreshReview', 'paraTwelveFreshReview', 'paraThirteenFreshReview', 'paraFourteenFreshReview'):
            for remove in (False, True):
                def read(root, path, mode=None):
                    raw = original(root, path, mode)
                    if path in (review.MANIFEST, review.ASSET_MANIFEST):
                        data = json.loads(raw)
                        if remove:
                            del data[key]
                        else:
                            data[key]['edition'] = review.EDITION
                        return json.dumps(data, ensure_ascii=False).encode()
                    return raw
                with self.subTest(key=key, remove=remove), patch.object(review, 'safe_bytes', side_effect=read):
                    with self.assertRaisesRegex(ValueError, 'Unrelated (manifest fields|metadata changed)'):
                        review.verify_metadata(self.helper)

    def test_accepted_review_history_cannot_be_removed(self):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, review.ASSET_MANIFEST):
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

    def test_accepted_native_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzEightToTenReviewedLiteralTargetsAtBothWidths']
        wrong = body.replace('{', '{\n        // Unapproved accepted assertion change.\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), wrong.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_accepted_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzEightToTenReviewedLiteralTargetsAtBothWidths']
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                review.verify_native(self.helper)

    def test_hindi_count_requires_the_exact_reviewed_successor(self):
        for wrong in (review.OLD_HINDI_COUNT,
                      review.NEW_HINDI_COUNT.replace(b'5514', b'5513')):
            with self.subTest(wrong=wrong), self.altered_bytes(
                    review.NATIVE, lambda raw: raw.replace(review.NEW_HINDI_COUNT, wrong, 1)):
                with self.assertRaisesRegex(ValueError, 'Native helpers changed beyond'):
                    review.verify_native(self.helper)

    def test_unrelated_native_helper_cannot_change(self):
        with self.altered_bytes(review.NATIVE,
                                lambda raw: raw.replace(b'private static JSONArray reviewedCases(',
                                                        b'private static JSONArray changedCases(', 1)):
            with self.assertRaisesRegex(ValueError, 'Native helpers changed beyond'):
                review.verify_native(self.helper)

    def test_runner_must_hash_both_new_para9_inputs(self):
        for path in review.NATIVE_INPUT_ADDITIONS:
            marker = f"        Path('{path}'),\n".encode()
            self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE_RUNNER))
            with self.subTest(path=path), self.altered_bytes(review.NATIVE_RUNNER,
                                                            lambda raw: raw.replace(marker, b'', 1)):
                with self.assertRaisesRegex(ValueError, 'runner omitted'):
                    review.verify_runner_scope()

    def test_native_inputs_cannot_gain_an_unreviewed_path(self):
        marker = f"        Path('{review.NATIVE_INPUT_ADDITIONS[0]}'),\n".encode()
        with self.altered_bytes(review.NATIVE_RUNNER,
                                lambda raw: raw.replace(marker, marker + b"        Path('docs/wrong.json'),\n", 1)):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond'):
                review.verify_runner_scope()

    def test_parallel_fixture_allows_only_the_exact_two_input_addition(self):
        review.verify_parallel_reader_scope()
        current = review.safe_bytes(review.ROOT, review.PARALLEL_TESTS)
        self.assertEqual(current, review.expected_parallel_reader_tests())
        line = b"                         'data/easy-hindi/007.json', 'source-vault/easy-hindi/surah-007.json',\n"
        for before, after in ((line, b''), (b'self.assertEqual(code, 0, result)', b'self.assertEqual(code, 1, result)')):
            self.assertIn(before, current)
            with self.subTest(before=before), self.altered_bytes(review.PARALLEL_TESTS,
                                                               lambda raw: raw.replace(before, after, 1)):
                with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond'):
                    review.verify_parallel_reader_scope()

    def test_current_para11_semantics_reject_a_corrupt_runtime_card(self):
        def mutate(raw):
            packed = json.loads(raw)
            packed['verses']['93']['clauses'][0]['links'][0][2] += ' गलत'
            return json.dumps(packed, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/009.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Retained Para11 source/export/runtime differs'):
                review.verify_live_para11()

    def test_current_para11_semantics_reject_a_corrupt_continuation(self):
        def mutate(raw):
            packed = json.loads(raw)
            modified = False
            for clause in packed['verses']['118']['clauses']:
                for segment in clause['hindi']:
                    if segment[0] == 0 and len(segment) == 3:
                        segment[2] = 'Q:9:117:W:21'
                        modified = True
            self.assertTrue(modified)
            return json.dumps(packed, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/009.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Retained Para11 source/export/runtime differs'):
                review.verify_live_para11()

    def test_current_para14_semantics_reject_a_corrupt_runtime_card(self):
        def mutate(raw):
            packed = json.loads(raw)
            packed['verses']['1']['clauses'][0]['links'][0][2] += ' गलत'
            return json.dumps(packed, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/015.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Retained Para14 source/export/runtime differs'):
                review.verify_live_para14()

    def test_incoming_para14_reader_and_review_contract_remain_immutable(self):
        receipt = review.load_contract()
        for path in ('app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                     review.PREVIOUS + '/fixture-successors.json', review.PREVIOUS + '/publication.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_historical_workflow_argument_cannot_disappear(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_every_inherited_workflow_route_and_live_semantic_check_is_retained(self):
        before, after = review.original(review.WORKFLOW).decode(), review.expected_workflow().decode()
        old_command = f'python3 {review.PREVIOUS}/integration.py'
        new_command = f'python3 {review.DIRECTORY}/integration.py'
        inherited = [line for line in before.splitlines() if old_command in line]
        self.assertEqual(len(inherited), 25)
        for line in inherited:
            self.assertIn(line.replace(old_command, new_command), after)
        for snapshot in ('accepted-para11-baseline', 'accepted-para12-baseline', 'accepted-para13-baseline', 'accepted-para14-baseline'):
            marker = f'snapshot="$RUNNER_TEMP/{snapshot}"'
            self.assertEqual(before.count(marker), 2)
            self.assertEqual(after.count(marker), 2)
        self.assertEqual(after.count('snapshot="$RUNNER_TEMP/accepted-para9-baseline"'), 2)
        for name in ('verify.py', 'test_review.py', 'test_integration.py'):
            old = f'          python3 {review.PREVIOUS}/{name}\n'
            self.assertEqual(before.count(old), 1)
            self.assertNotIn(old, after)
            self.assertEqual(after.count(f'{new_command} --para9-accepted-script {review.PREVIOUS}/{name}'), 1)
        for command in (f'          python3 {review.PARA_THIRTEEN}/verify.py\n',
                        '          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'):
            self.assertEqual(before.count(command), 1)
            self.assertEqual(after.count(command), 1)

    def test_current_checkout_cannot_be_used_as_accepted_snapshot(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            review.authenticate_snapshot(review.ROOT)

    def test_wrong_accepted_commit_is_rejected(self):
        with patch.object(review, 'git', side_effect=[str(self.snapshot).encode(), b'0' * 40]):
            with self.assertRaisesRegex(ValueError, 'Wrong accepted replay commit'):
                review.authenticate_snapshot(self.snapshot)

    def test_dirty_accepted_snapshot_is_rejected_before_execution(self):
        responses = [str(self.snapshot).encode(), review.BASELINE.encode(), review.BASELINE_TREE.encode()]
        with patch.object(review, 'git', side_effect=responses), \
                patch.object(review, 'entries', return_value={'input.json': ('100644', review.blob(b'accepted'))}), \
                patch.object(review, 'safe_bytes', return_value=b'changed'):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def run_route(self, arguments, failure=None):
        argv = ['integration.py', '--para9-baseline', str(self.snapshot), *arguments]
        with patch.object(sys, 'argv', argv), \
                patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=failure) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            if failure:
                with self.assertRaises(type(failure)):
                    review.main()
            else:
                review.main()
        return verify, authenticate, run

    def test_all_accepted_option_names_are_forwarded_once_without_collision(self):
        cases = [
            ['--verify-current-only'],
            ['--para14-baseline-snapshot', '/tmp/accepted14'],
            ['--para11-test', 'test_review.py'],
            ['--accepted-baseline', '/tmp/accepted11'],
            ['--accepted-script', 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py'],
            ['--main13-lineage', 'combined', '--main13-script', 'test_integration.py'],
            ['--parent-test', 'test_integration.py'],
            ['--parent-review-test'],
            ['--replay-accepted', '/tmp/accepted19', '--prior-accepted-snapshot', '/tmp/accepted23',
             '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main'],
            ['--previous-script', 'test_review.py'],
            ['--accepted-check', 'test_review.py'],
            ['--current-only'],
        ]
        for forwarded in cases:
            with self.subTest(arguments=forwarded):
                verify, authenticate, run = self.run_route(forwarded)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0],
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
                self.assertTrue(run.call_args.kwargs['check'])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_direct_accepted_script_does_not_trigger_another_wrapper(self):
        for name in sorted(review.ACCEPTED_SCRIPTS):
            with self.subTest(script=name):
                verify, authenticate, run = self.run_route(['--para9-accepted-script', name])
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / name)])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_replay_failure_still_reauthenticates_both_trees(self):
        failure = subprocess.CalledProcessError(1, ['accepted'])
        verify, authenticate, run = self.run_route(['--parent-review-test'], failure)
        self.assertEqual(run.call_count, 1)
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_current_only_cannot_drop_requested_replay(self):
        with patch.object(sys, 'argv', ['integration.py', '--para9-current-only', '--parent-review-test']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot skip a requested replay'):
                review.main()
            verify.assert_not_called()

    def test_direct_script_cannot_replace_historical_arguments(self):
        with patch.object(sys, 'argv', ['integration.py', '--para9-accepted-script',
                                       review.PREVIOUS + '/test_integration.py', '--parent-review-test']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'):
                review.main()
            verify.assert_not_called()

    def test_new_current_only_does_not_start_replay(self):
        verify, authenticate, run = self.run_route(['--para9-current-only'])
        self.assertEqual(verify.call_count, 1)
        authenticate.assert_not_called()
        run.assert_not_called()

    def test_replay_environment_cannot_redirect_python_or_git(self):
        with patch.dict(os.environ, {'PYTHONPATH': '/tmp/wrong', 'PYTHONHOME': '/tmp/wrong',
                                     'GIT_DIR': '/tmp/wrong', 'GIT_WORK_TREE': '/tmp/wrong',
                                     'GIT_INDEX_FILE': '/tmp/wrong'}):
            _, _, run = self.run_route(['--verify-current-only'])
        env = run.call_args.kwargs['env']
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            self.assertNotIn(name, env)
        self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')


if __name__ == '__main__':
    unittest.main()
