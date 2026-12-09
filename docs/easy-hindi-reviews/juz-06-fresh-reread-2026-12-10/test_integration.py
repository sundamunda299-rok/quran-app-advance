#!/usr/bin/env python3
"""Negative controls for exact scope, immutable history and parent replay."""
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


class ParaSixPublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para6_controls_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para6-parent'

    @contextlib.contextmanager
    def altered_bytes(self, target, transform):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if Path(root).resolve() == review.ROOT and path == target else raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            yield

    def test_current_publication_passes(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['scope']['preservedOtherRows'], 558)
        self.assertEqual(result['nativeInventory']['preservedMethods'], 317)
        self.assertEqual(result['nativeInventory']['currentMethods'], 321)

    def test_canonical_arabic_and_archived_receipts_cannot_change(self):
        receipt = review.load_contract()
        for path in ('source-vault/tanzil/quran-uthmani.txt',
                     review.PREVIOUS + '/publication.json',
                     'docs/easy-hindi-reviews/juz-06-complete-audit-2026-12-07/literal-cases.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_changed_receipt_or_review_evidence_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/manual-review-ledger.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_unapproved_runtime_successor_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/005.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_adjacent_rows_are_exact_in_all_three_layers(self):
        for path in sorted(review.SOURCES | review.GENERATED):
            def mutate(raw):
                value = json.loads(raw)
                ref = '4:147' if '004' in path else '5:82'
                if path.startswith('app/'):
                    value['verses'][ref.split(':')[1]]['fullAyahEasy'] += ' गलत'
                else:
                    next(row for row in value if row['ref'] == ref)['fullAyahEasy'] += ' गलत'
                return json.dumps(value, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                    review.verify_scope()

    def test_missing_ayah_cannot_shrink_the_review(self):
        def omit(raw):
            value = json.loads(raw)
            value.pop(147)
            return json.dumps(value, ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-004.json', omit):
            with self.assertRaisesRegex(ValueError, 'inventory changed'):
                review.verify_scope()

    def test_authored_adjacent_line_bytes_are_preserved(self):
        target = 'source-vault/easy-hindi/surah-004.json'
        line = review.source_lines(review.safe_bytes(review.ROOT, target))['4:147']
        with self.altered_bytes(target, lambda raw: raw.replace(line, b' ' + line, 1)):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope source bytes changed'):
                review.verify_scope()

    def test_older_metadata_and_history_cannot_be_replaced(self):
        original = review.safe_bytes
        for key in ('paraFiveFreshReview', 'paraSevenFreshReview', 'reviewStatus'):
            def read(root, path, mode=None):
                raw = original(root, path, mode)
                if path in (review.MANIFEST, review.ASSET_MANIFEST):
                    value = json.loads(raw)
                    value[key] = 'changed accepted evidence'
                    return json.dumps(value, ensure_ascii=False).encode()
                return raw
            with self.subTest(key=key), patch.object(review, 'safe_bytes', side_effect=read):
                with self.assertRaisesRegex(ValueError, 'Unrelated metadata|Accepted review history'):
                    review.verify_metadata(self.helper)

    def test_builder_metadata_cannot_hide_logic_changes(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_test_cannot_disappear_or_change(self):
        old, _ = self.helper.native_methods(review.original(review.NATIVE))
        for name in ('juzNinePublishedCardsMatchActualAndroidRuntime',
                     'paraFiveDisplayedContinuationSelectsExactPriorPredicateBothWays'):
            before = old[name].encode()
            for replacement in (b'', before.replace(b'{', b'{\n        // unreviewed body\n', 1)):
                with self.subTest(name=name, removed=not replacement), self.altered_bytes(
                        review.NATIVE, lambda raw: raw.replace(before, replacement, 1)):
                    with self.assertRaisesRegex(ValueError, 'Native test inventory|accepted native test body'):
                        review.verify_native(self.helper)

    def test_native_successors_keep_the_exact_reviewed_bodies(self):
        record = review.read_json(review.safe_bytes(review.ROOT, review.NATIVE_SUCCESSORS))
        entry = next(item for item in record['replacements'] if item['name'] == 'reviewedCases')
        before = entry['after'].encode()
        after = before.replace(b'{', b'{\n        // unreviewed helper\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(before, after, 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native body changed'):
                review.verify_native(self.helper)

    def test_runner_logic_is_unchanged_outside_input_additions(self):
        with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond'):
                review.verify_runner_scope()

    def test_parallel_reader_cannot_lose_an_old_input(self):
        marker = b"                         'docs/easy-hindi-reviews/juz-07-reread-2026-12-09/native-fixture-transitions.json',\n"
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.PARALLEL_TESTS))
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond'):
                review.verify_runner_scope()

    def test_every_accepted_gate_keeps_all_historical_arguments(self):
        old = review.original(review.WORKFLOW).decode()
        current = review.safe_bytes(review.ROOT, review.WORKFLOW).decode()
        old_prefix = f'python3 {review.PREVIOUS}/integration.py'
        new_prefix = f'python3 {review.DIRECTORY}/integration.py'
        expected = [line.replace(old_prefix, new_prefix, 1) for line in old.splitlines() if old_prefix in line]
        actual = [line for line in current.splitlines() if new_prefix in line
                  and ' --para6-parent-script ' not in line and ' --para6-prepare-parent ' not in line]
        self.assertEqual(len(expected), review.PARENT_GATE_ROUTES)
        self.assertEqual(actual, expected)
        for path in review.PARENT_SCRIPTS:
            self.assertEqual(current.count(f'{new_prefix} --para6-parent-script {path}\n'), 1)
        self.assertEqual(current.count('--para6-prepare-parent "$RUNNER_TEMP/accepted-para6-parent"'), 2)
        review.verify_workflow()

    def test_an_accepted_current_route_cannot_be_dropped(self):
        marker = b'          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_complete_native_job_and_job_budget_are_unchanged(self):
        old = review.original(review.WORKFLOW).decode()
        current = review.safe_bytes(review.ROOT, review.WORKFLOW).decode()
        self.assertEqual(old.split('  reader-taps:\n', 1)[1].split('  verify:\n', 1)[0],
                         current.split('  reader-taps:\n', 1)[1].split('  verify:\n', 1)[0])
        budget = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
        self.assertEqual(old.count(budget), 1)
        self.assertEqual(current.count(budget), 1)

    def test_parent_snapshot_authenticates_every_file(self):
        review.authenticate_snapshot(self.snapshot)

    def test_parent_replay_evidence_cannot_name_another_tree(self):
        target = review.DIRECTORY + '/parent-replay-results.json'
        def mutate(raw):
            value = json.loads(raw)
            value['acceptedParentCommit'] = '0' * 40
            return json.dumps(value).encode()
        with self.altered_bytes(target, mutate):
            with self.assertRaisesRegex(ValueError, 'Parent replay receipt identity changed'):
                review.verify_parent_receipt()

    def test_dirty_parent_is_rejected(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if Path(root).resolve() == self.snapshot.resolve() and path == 'source-vault/easy-hindi/surah-005.json':
                return raw + b'\n'
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def test_current_checkout_and_wrong_parent_cannot_replace_the_snapshot(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            review.authenticate_snapshot(review.ROOT)
        original = review.git
        def git(*args, root=review.ROOT):
            if Path(root).resolve() == self.snapshot.resolve() and args == ('rev-parse', 'HEAD'):
                return b'0' * 40 + b'\n'
            return original(*args, root=root)
        with patch.object(review, 'git', side_effect=git):
            with self.assertRaisesRegex(ValueError, 'Wrong accepted replay commit'):
                review.authenticate_snapshot(self.snapshot)

    def invoke_stubbed(self, extra):
        args = ['integration.py', '--para6-parent-snapshot', str(self.snapshot), *extra]
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        return run.call_args

    def test_inherited_flags_are_forwarded_without_reinterpretation(self):
        variants = [[], ['--current-only'], ['--verify-current-only'], ['--para7-current-only'],
                    ['--para5-test', 'test_integration.py'], ['--parent-test', 'test_verification.py'],
                    ['--para7-baseline-snapshot', '/tmp/accepted-para7-custom'],
                    ['--para8-accepted-script', 'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/verify.py', '--json'],
                    ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-script', 'test_integration.py'],
                    ['--replay-accepted', '/tmp/accepted', '--prior-accepted-snapshot', '/tmp/prior',
                     '--replay-parent', 'para26', '--main-snapshot', '/tmp/main', '--para26-snapshot', '/tmp/para26']]
        for forwarded in variants:
            with self.subTest(forwarded=forwarded):
                call = self.invoke_stubbed(forwarded)
                self.assertEqual(call.args[0], [sys.executable, '-B',
                                 str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_direct_old_gates_only_run_in_the_exact_parent(self):
        for path in review.PARENT_SCRIPTS:
            with self.subTest(path=path):
                call = self.invoke_stubbed(['--para6-parent-script', path])
                self.assertEqual(call.args[0], [sys.executable, '-B', str(self.snapshot / path)])

    def test_environment_cannot_redirect_imports_or_git(self):
        names = ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')
        with patch.dict(os.environ, {name: '/tmp/untrusted' for name in names}):
            call = self.invoke_stubbed(['--current-only'])
        self.assertTrue(all(name not in call.kwargs['env'] for name in names))
        self.assertEqual(call.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')

    def test_failed_replay_still_reauthenticates_both_trees(self):
        args = ['integration.py', '--para6-parent-snapshot', str(self.snapshot), '--para7-current-only']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'parent')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)

    def test_private_current_only_cannot_skip_a_requested_replay(self):
        for tail in (['--current-only'], ['--para6-parent-script', review.PARENT_SCRIPTS[0]]):
            with self.subTest(tail=tail), patch.object(sys, 'argv', ['integration.py', '--para6-current-only', *tail]), \
                    patch.object(review, 'verify') as verify:
                with self.assertRaisesRegex(ValueError, 'Current-only cannot skip'):
                    review.main()
                verify.assert_not_called()

    def test_direct_script_cannot_consume_historical_arguments(self):
        args = ['integration.py', '--para6-parent-script', review.PARENT_SCRIPTS[0], '--replay-parent', 'para26']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'):
                review.main()
        verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
