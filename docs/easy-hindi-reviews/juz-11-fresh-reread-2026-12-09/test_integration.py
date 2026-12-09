#!/usr/bin/env python3
"""Tamper and routing controls for the Para 11 publication boundary."""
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


class Para11Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para11_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para11-baseline'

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
                         (3520, 17, 285, 291))
        self.assertEqual(result['scope']['reviewedLayerRows'], 453)
        self.assertEqual(result['semanticAudit']['status'], 'passed')

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_canonical_arabic_cannot_change(self):
        receipt = review.load_contract()
        with self.altered_bytes('source-vault/tanzil/quran-uthmani.txt', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_unrelated_para_cannot_change(self):
        receipt = review.load_contract()
        with self.altered_bytes('source-vault/easy-hindi/surah-012.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_reviewed_runtime_requires_accepted_successor(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/010.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_reading_evidence_is_sealed(self):
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/README.md', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_precise_para_boundaries(self):
        accepted = ['9:93', '9:129', '10:1', '10:109', '11:1', '11:5']
        rejected = ['9:92', '9:130', '10:0', '10:110', '11:0', '11:6', '12:1']
        self.assertTrue(all(map(review.in_scope, accepted)))
        self.assertFalse(any(map(review.in_scope, rejected)))

    def test_adjacent_source_rows_cannot_change(self):
        for path, ref in [('source-vault/easy-hindi/surah-009.json', '9:92'),
                          ('source-vault/easy-hindi/surah-011.json', '11:6'),
                          ('data/easy-hindi/009.json', '9:92')]:
            def mutate(raw):
                rows = json.loads(raw)
                next(row for row in rows if row['ref'] == ref)['fullAyahEasy'] += ' बदला'
                return json.dumps(rows, ensure_ascii=False).encode()
            with self.subTest(path=path, ref=ref), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                    review.verify_scope()

    def test_adjacent_compact_row_cannot_change(self):
        def mutate(raw):
            data = json.loads(raw)
            data['verses']['6']['teacherSummary'] += ' बदला'
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/011.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                review.verify_scope()

    def test_reviewed_verse_cannot_be_omitted(self):
        def mutate(raw):
            rows = json.loads(raw)
            rows.pop(55)
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-010.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Verse inventory changed'):
                review.verify_scope()

    def test_duplicate_json_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json(b'{"before":1,"before":2}')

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
        body = next(iter(methods.values()))
        replacement = body.replace('{', '{\n        // Unapproved retained assertion change.\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), replacement.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_accepted_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values()))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                review.verify_native(self.helper)

    def test_adjacent_continuation_policy_cannot_expand_to_whole_surah(self):
        with self.altered_bytes(review.LINKED_READER,
                                lambda raw: raw.replace(b'surah == 9 && ayah == 118', b'surah == 9', 1)):
            with self.assertRaisesRegex(ValueError, 'Reader changed beyond the two reviewed'):
                review.verify_reader_scope()

    def test_runner_must_hash_fresh_transition_receipt(self):
        for path in review.NATIVE_INPUT_ADDITIONS:
            with self.subTest(input=path):
                marker = f"        Path('{path}'),\n".encode()
                self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE_RUNNER))
                with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw.replace(marker, b'', 1)):
                    with self.assertRaisesRegex(ValueError, 'runner omitted'):
                        review.verify_reader_scope()

    def test_historical_workflow_argument_cannot_disappear(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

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
        argv = ['integration.py', '--accepted-baseline', str(self.snapshot), *arguments]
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

    def test_every_historical_option_is_forwarded_once(self):
        forwarded = ['--baseline-snapshot', '/tmp/prior15', '--accepted-test', 'test_review.py']
        verify, authenticate, run = self.run_route(forwarded)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0],
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_parent_and_long_replay_flags_keep_their_order(self):
        for flags in (['--parent-test', 'test_integration.py'], ['--parent-review-test'],
                      ['--replay-accepted', '/tmp/accepted19', '--prior-accepted-snapshot', '/tmp/accepted23',
                       '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main'],
                      ['--current-only']):
            with self.subTest(flags=flags):
                _, _, run = self.run_route(flags)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0][3:], flags)

    def test_direct_accepted_script_does_not_trigger_another_wrapper(self):
        for name in sorted(review.ACCEPTED_SCRIPTS):
            with self.subTest(script=name):
                verify, authenticate, run = self.run_route(['--accepted-script', name])
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / name)])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_replay_failure_still_reauthenticates_both_trees(self):
        failure = subprocess.CalledProcessError(1, ['accepted'])
        verify, authenticate, run = self.run_route(['--parent-review-test'], failure)
        self.assertEqual(run.call_count, 1)
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_current_only_cannot_drop_requested_replay(self):
        with patch.object(sys, 'argv', ['integration.py', '--verify-current-only', '--parent-review-test']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot skip a requested replay'):
                review.main()
            verify.assert_not_called()

    def test_direct_script_cannot_replace_historical_arguments(self):
        with patch.object(sys, 'argv', ['integration.py', '--accepted-script', review.PREVIOUS + '/test_integration.py',
                                       '--parent-review-test']), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'):
                review.main()
            verify.assert_not_called()

    def test_new_current_only_does_not_start_replay(self):
        verify, authenticate, run = self.run_route(['--verify-current-only'])
        self.assertEqual(verify.call_count, 1)
        authenticate.assert_not_called()
        run.assert_not_called()

    def test_replay_environment_cannot_redirect_python_or_git(self):
        with patch.dict(os.environ, {'PYTHONPATH': '/tmp/wrong', 'PYTHONHOME': '/tmp/wrong',
                                     'GIT_DIR': '/tmp/wrong', 'GIT_WORK_TREE': '/tmp/wrong',
                                     'GIT_INDEX_FILE': '/tmp/wrong'}):
            _, _, run = self.run_route(['--current-only'])
        env = run.call_args.kwargs['env']
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            self.assertNotIn(name, env)
        self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')

    def test_parallel_reader_accepts_only_the_reviewed_setup_insertion(self):
        current = review.safe_bytes(review.ROOT, review.PARALLEL_TESTS)
        for path in review.NATIVE_INPUT_ADDITIONS:
            addition = f"                         '{path}',\n".encode()
            self.assertNotIn(addition, review.original(review.PARALLEL_TESTS))
            self.assertEqual(current.count(addition), 1)
        self.assertEqual(current, review.expected_parallel_reader_tests())
        review.verify_parallel_reader_scope()

    def test_parallel_reader_cannot_omit_its_required_synthetic_input(self):
        for path in review.NATIVE_INPUT_ADDITIONS:
            with self.subTest(input=path):
                addition = f"                         '{path}',\n".encode()
                with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(addition, b'', 1)):
                    with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond the two'):
                        review.verify_parallel_reader_scope()

    def test_parallel_reader_assertions_and_other_setup_remain_unchanged(self):
        for before, after in ((b'self.assertEqual(code, 0, result)', b'self.assertEqual(code, 1, result)'),
                              (b"self.mode = 'pass'", b"self.mode = 'failure'")):
            with self.subTest(fragment=before):
                self.assertIn(before, review.safe_bytes(review.ROOT, review.PARALLEL_TESTS))
                with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(before, after, 1)):
                    with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond the two'):
                        review.verify_parallel_reader_scope()

    def test_incoming_para_twelve_options_are_forwarded_unchanged(self):
        for forwarded in (['--previous-script', 'test_review.py'],
                          ['--accepted-current-snapshot', '/tmp/prior12', '--parent-review-test']):
            with self.subTest(arguments=forwarded):
                verify, authenticate, run = self.run_route(forwarded)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0],
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_incoming_para_twelve_metadata_is_not_reversioned_or_removed(self):
        original = review.safe_bytes
        for key, remove in ((key, remove) for key in ('paraTenFreshReview', 'paraTwelveFreshReview', 'paraThirteenFreshReview')
                            for remove in (False, True)):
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

    def test_incoming_para_twelve_native_test_cannot_be_weakened(self):
        name = 'juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners'
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods[name]
        self.assertIn('वरना वे चाल चलेंगे', body)
        wrong = body.replace('वरना वे चाल चलेंगे', 'वरना वे चलेंगे')
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), wrong.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_incoming_para_twelve_validator_remains_immutable(self):
        receipt = review.load_contract()
        for path in (review.PARA_TWELVE + '/verify.py', review.PARA_THIRTEEN + '/verify.py',
                     review.PARA_TEN + '/integration.py', review.PREVIOUS + '/integration.py'):
            with self.subTest(review=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_incoming_workflow_keeps_every_route_and_both_snapshot_preparations(self):
        before = review.original(review.WORKFLOW).decode()
        after = review.expected_workflow().decode()
        old_command = f'python3 {review.PREVIOUS}/integration.py'
        new_command = f'python3 {review.DIRECTORY}/integration.py'
        inherited = [line for line in before.splitlines() if old_command in line]
        self.assertEqual(len(inherited), 21)
        for line in inherited:
            self.assertIn(line.replace(old_command, new_command), after)
        preparation = '      - name: Prepare accepted main before the fresh Para 12 reread\n'
        self.assertEqual(before.count(preparation), 2)
        self.assertEqual(after.count(preparation), 2)
        self.assertEqual(after.count('snapshot="$RUNNER_TEMP/accepted-para12-baseline"'), 2)
        self.assertEqual(after.count('snapshot="$RUNNER_TEMP/accepted-para13-baseline"'), 2)
        self.assertEqual(after.count('snapshot="$RUNNER_TEMP/accepted-para11-baseline"'), 2)
        for snapshot in ('accepted-para10', 'accepted-main12', 'accepted-para10-baseline',
                         'accepted-para10-main12', 'accepted-main13'):
            line = f'git worktree add --detach "$RUNNER_TEMP/{snapshot}"'
            self.assertEqual(before.count(line), 2, snapshot)
            self.assertEqual(after.count(line), 2, snapshot)
        self.assertIn(f'{new_command} --accepted-script {review.PREVIOUS}/test_integration.py', after)
        self.assertEqual(after.count(f'          python3 {review.PARA_THIRTEEN}/verify.py\n'), 1)
        self.assertEqual(after.count('          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'), 1)

    def test_incoming_para_thirteen_options_are_forwarded_unchanged(self):
        for forwarded in (['--accepted-check', 'test_review.py'],
                          ['--snapshot', '/tmp/prior13', '--previous-script', 'test_review.py']):
            with self.subTest(arguments=forwarded):
                verify, authenticate, run = self.run_route(forwarded)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0],
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_native_inputs_cannot_gain_an_unreviewed_path(self):
        marker = f"        Path('{review.NATIVE_INPUT_ADDITIONS[0]}'),\n".encode()
        extra = b"        Path('docs/unreviewed-input.json'),\n"
        with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw.replace(marker, extra + marker, 1)):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond the two'):
                review.verify_reader_scope()
        marker = f"                         '{review.NATIVE_INPUT_ADDITIONS[0]}',\n".encode()
        extra = b"                         'docs/unreviewed-input.json',\n"
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(marker, extra + marker, 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond the two'):
                review.verify_parallel_reader_scope()

    def test_incoming_para_ten_lineage_options_are_forwarded_unchanged(self):
        for forwarded in (
                ['--main13-current-only'],
                ['--main13-script', 'test_review.py'],
                ['--main13-lineage', 'combined', '--main13-snapshot', '/tmp/prior10main12',
                 '--main13-lineage-current-only'],
                ['--main13-lineage', 'combined', '--main13-script', 'test_integration.py'],
                ['--main13-lineage', 'combined', '--lineage-script', 'test_review.py'],
                ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-current-only'],
                ['--main13-lineage', 'combined', '--accepted-lineage', 'para10',
                 '--lineage-snapshot', '/tmp/prior10', '--lineage-script', 'test_integration.py'],
                ['--main13-lineage', 'combined', '--accepted-lineage', 'para10',
                 '--para10-baseline-snapshot', '/tmp/prior10baseline', '--accepted-para15-test', 'test_review.py']):
            with self.subTest(arguments=forwarded):
                verify, authenticate, run = self.run_route(forwarded)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0],
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))


if __name__ == '__main__':
    unittest.main()
