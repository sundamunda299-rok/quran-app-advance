#!/usr/bin/env python3
"""Exercise scope, frozen history, native assertions and exact replay routing."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import integration as review


class ParaFiveIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para5_integration_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para5-baseline'

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == relative else raw

        return patch.object(review, 'safe_bytes', side_effect=read)

    def altered_manifests(self, transform):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, review.ASSET_MANIFEST):
                value = json.loads(raw)
                transform(value)
                return json.dumps(value, ensure_ascii=False).encode()
            return raw

        return patch.object(review, 'safe_bytes', side_effect=read)

    def test_current_publication_and_retained_live_gates(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['preservedAcceptedFiles'], 3707)
        self.assertEqual(result['nativeMethods'], 313)
        self.assertEqual(result['scope'], {'reviewedLayerRows': 372, 'preservedNeighbourLayerRows': 156})
        self.assertEqual(result['semanticAudit']['ayahCount'], 124)
        self.assertEqual(result['semanticAudit']['wordCardCount'], 2579)
        self.assertEqual((result['retainedLivePara9'], result['retainedLivePara11'], result['retainedLivePara14']),
                         ('PASS', 'PASS', 'PASS'))
        self.assertEqual(result['retainedLivePara8'], 'PASS')
        self.assertEqual(result['para8PreservationBaseline'], '2ea5f8b9dfca4bc44a9324e7b40d5ee6db825984')
        self.assertEqual((result['retainedLivePara8Counts']['ayahs'], result['retainedLivePara8Counts']['bodyWords']),
                         (142, 2566))

    def test_precise_para_boundaries(self):
        self.assertTrue(all(map(review.in_scope, ('4:24', '4:91', '4:147'))))
        self.assertFalse(any(map(review.in_scope, ('4:23', '4:148', '3:24', '5:24'))))

    def test_outside_para_source_and_export_rows_are_rejected(self):
        for path in (review.SOURCE, review.EXPORT):
            for ref in ('4:23', '4:148'):
                def mutate(raw):
                    rows = json.loads(raw)
                    next(row for row in rows if row['ref'] == ref)['fullAyahEasy'] += ' बदला'
                    return json.dumps(rows, ensure_ascii=False).encode()
                with self.subTest(path=path, ref=ref), self.altered_bytes(path, mutate):
                    with self.assertRaisesRegex(ValueError, 'Out-of-Para5 ayah changed'):
                        review.verify_scope()

    def test_outside_para_runtime_row_is_rejected(self):
        def mutate(raw):
            rows = json.loads(raw)
            rows['verses']['148']['teacherSummary'] += ' बदला'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes(review.RUNTIME, mutate):
            with self.assertRaisesRegex(ValueError, 'Out-of-Para5 ayah changed'):
                review.verify_scope()

    def test_ayah_cannot_be_omitted_or_reordered(self):
        for reorder in (False, True):
            def mutate(raw):
                rows = json.loads(raw)
                if reorder:
                    rows[23], rows[24] = rows[24], rows[23]
                else:
                    rows.pop(23)
                return json.dumps(rows, ensure_ascii=False).encode()
            with self.subTest(reorder=reorder), self.altered_bytes(review.SOURCE, mutate):
                with self.assertRaisesRegex(ValueError, 'Verse inventory changed'):
                    review.verify_scope()

    def test_unrelated_java_is_rejected(self):
        path = 'app/src/main/java/com/aaris/quran/QuranText.java'
        with self.altered_bytes(path, lambda raw: raw + b'\n// unrelated edit\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files()

    def test_canonical_arabic_and_other_para_data_remain_immutable(self):
        for path in ('source-vault/tanzil/quran-uthmani.txt',
                     'source-vault/easy-hindi/surah-007.json',
                     'app/src/main/assets/easy-hindi/010.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files()

    def test_old_gates_and_original_native_fixtures_are_immutable(self):
        for path in (review.PREVIOUS + '/integration.py', review.PREVIOUS + '/test_integration.py',
                     'docs/easy-hindi-reviews/juz-05-final-audit-2026-12-06/literal-cases.json',
                     'docs/easy-hindi-reviews/juz-05-focused-audit-2026-12-05/meaning-cases.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files()

    def test_accepted_para8_assets_runners_and_validation_remain_immutable(self):
        for path in ('app/src/main/assets/easy-hindi/006.json',
                     'docs/easy-hindi-reviews/native-reader/run_all.py',
                     'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py',
                     'tools/test_easy_hindi_validation.py',
                     review.PREVIOUS + '/native-fixture-transitions.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files()

    def test_live_para8_preservation_baseline_must_be_the_published_tree(self):
        with patch.object(review, 'PARA_FIVE_REVIEW_TREE', '0' * 40):
            with self.assertRaisesRegex(ValueError, 'Published Para 5 preservation tree differs'):
                review.verify_live_para8()

    def test_existing_metadata_and_review_history_cannot_change(self):
        for key in ('reviewStatus', 'paraEightFreshReview', 'paraNineFreshReview', 'paraElevenFreshReview'):
            def mutate(value):
                del value[key]
            with self.subTest(key=key), self.altered_manifests(mutate):
                with self.assertRaisesRegex(ValueError, 'Manifest metadata inventory changed'):
                    review.verify_metadata(self.helper)
        with self.altered_manifests(lambda value: value.update(reviewStatus='changed')):
            with self.assertRaisesRegex(ValueError, 'Accepted audit metadata changed'):
                review.verify_metadata(self.helper)

    def test_new_metadata_cannot_claim_a_different_para(self):
        with self.altered_manifests(lambda value: value[review.METADATA_KEY].update(firstRef='4:23')):
            with self.assertRaisesRegex(ValueError, 'Para 5 metadata scope differs'):
                review.verify_metadata(self.helper)

    def test_builder_logic_cannot_change_with_metadata(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_builder_metadata_cannot_disagree_with_the_manifest(self):
        marker = b"'version': '1.3.92'"
        self.assertEqual(review.safe_bytes(review.ROOT, review.BUILDER).count(marker), 1)
        with self.altered_bytes(review.BUILDER, lambda raw: raw.replace(marker, b"'version': '9.9.9'", 1)):
            with self.assertRaisesRegex(ValueError, 'Builder Para 5 metadata differs'):
                review.verify_metadata(self.helper)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json(b'{"ref":"4:24","ref":"4:23"}')

    def test_renderer_has_only_the_exact_continuation_binding(self):
        self.assertEqual(review.safe_bytes(review.ROOT, review.RENDERER), review.expected_renderer())
        marker = b'|| surah == 4 && ayah == 24'
        self.assertEqual(review.expected_renderer().count(marker), 1)
        with self.altered_bytes(review.RENDERER, lambda raw: raw.replace(marker, b'|| surah == 4', 1)), \
                patch.object(review, 'verify_files', return_value=self.helper), \
                patch.object(review, 'verify_scope', return_value={}), \
                patch.object(review, 'verify_metadata'):
            with self.assertRaisesRegex(ValueError, 'Renderer changed outside exact 4:24 binding'):
                review.verify()

    def test_native_contract_and_literal_successors_are_sealed(self):
        for path in (review.NATIVE_CONTRACT, review.NATIVE_TRANSITIONS):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b' '):
                with self.assertRaisesRegex(ValueError, 'Native .* changed or (are|is) not sealed'):
                    review.verify_native(self.helper)

    def test_accepted_native_assertion_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['productionTapsForEveryJuzFiveWord']
        wrong = body.replace('2579', '2578', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), wrong.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'Accepted native method changed'):
                review.verify_native(self.helper)

    def test_accepted_para8_native_assertions_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        names = ('juzEightFreshLiteralSelectionsAtBothWidths',
                 'juzEightFreshExactReverseTargetsAtBothWidthsAndLayouts',
                 'juzEightFreshIndividualMeaningsAndNotesAtBothWidths',
                 'juzEightPublishedCardsMatchActualAndroidRuntime',
                 'juzEightDisplayedContinuationsSelectOnlyExactEarlierWords',
                 'juzEightDisplayedContinuationsKeepMissingSourceFallback')
        for name in names:
            body = methods[name]
            wrong = body.replace('{', '{\n        // unreviewed accepted assertion change\n', 1)
            with self.subTest(method=name), self.altered_bytes(
                    review.NATIVE, lambda raw: raw.replace(body.encode(), wrong.encode(), 1)):
                with self.assertRaisesRegex(ValueError, 'Accepted native method changed'):
                    review.verify_native(self.helper)

    def test_accepted_native_method_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['productionTapsForEveryJuzFiveWord']
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native method inventory differs'):
                review.verify_native(self.helper)

    def test_new_continuation_assertion_cannot_change(self):
        methods, _ = self.helper.native_methods(review.safe_bytes(review.ROOT, review.NATIVE))
        body = methods['paraFiveDisplayedContinuationSelectsExactPriorPredicateBothWays']
        wrong = body.replace('{', '{\n        // unreviewed assertion change\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), wrong.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'Reviewed new native method changed'):
                review.verify_native(self.helper)

    def test_complete_hindi_gestures_and_exact_count_cannot_be_relaxed(self):
        for before, after in ((b'completeFreshGestures = paraFive ||', b'completeFreshGestures = false ||'),
                              (b'paraFive || paraEight ||', b'paraFive || false ||'),
                              (b'5447, hindiTouches', b'5444, hindiTouches')):
            self.assertIn(before, review.safe_bytes(review.ROOT, review.NATIVE))
            with self.subTest(before=before), self.altered_bytes(
                    review.NATIVE, lambda raw: raw.replace(before, after, 1)):
                with self.assertRaisesRegex(ValueError, 'Reviewed native helpers changed'):
                    review.verify_native(self.helper)

    def test_all_inherited_workflow_arguments_and_live_commands_remain(self):
        before, after = review.original(review.WORKFLOW).decode(), review.expected_workflow().decode()
        old = f'python3 {review.PREVIOUS}/integration.py'
        new = f'python3 {review.DIRECTORY}/integration.py'
        inherited = [line for line in before.splitlines() if old in line]
        self.assertEqual(len(inherited), 31)
        for line in inherited:
            self.assertIn(line.replace(old, new), after)
        for marker in ('--prior-accepted-snapshot', '--para9-accepted-script', '--para8-accepted-script', '--main13-lineage',
                       'docs/easy-hindi-reviews/native-reader/prepare.py',
                       'tools/test_easy_hindi_validation.py', 'tools/check.py',
                       ':app:assembleDebug', ':app:assembleRelease', ':app:bundleRelease'):
            self.assertGreater(before.count(marker), 0)
            self.assertEqual(before.count(marker), after.count(marker))
        for target in sorted(review.ACCEPTED_SCRIPTS):
            self.assertNotIn(f'python3 {target}\n', after)
            self.assertIn(f'{new} --para5-accepted-script {target}', after)
        budget = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
        self.assertEqual(before.count(budget), 1)
        self.assertEqual(after.count(budget), 1)
        self.assertEqual(after.count('snapshot="$RUNNER_TEMP/accepted-para8-baseline"'), 2)
        self.assertEqual(after.count('reviewed_para5=' + review.PARA_FIVE_REVIEW), 2)
        self.assertEqual(after.count('"$reviewed_para5^{tree}")" = ' + review.PARA_FIVE_REVIEW_TREE), 2)
        self.assertEqual(review.safe_bytes(review.ROOT, review.WORKFLOW), review.expected_workflow())

    def test_dropped_historical_workflow_argument_is_rejected(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)), \
                patch.object(review, 'verify_files', return_value=self.helper), \
                patch.object(review, 'verify_scope', return_value={}), \
                patch.object(review, 'verify_metadata'), patch.object(review, 'verify_native'):
            with self.assertRaisesRegex(ValueError, 'Workflow changed outside exact Para 5 replay routing'):
                review.verify()

    def test_current_checkout_cannot_be_a_historical_archive(self):
        with self.assertRaisesRegex(ValueError, 'separate archive'):
            review.authenticate_snapshot(review.ROOT)
        with self.assertRaisesRegex(ValueError, 'over the current checkout'):
            review.prepare_snapshot(review.ROOT)

    def test_wrong_historical_commit_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para5-wrong-snapshot-') as folder:
            snapshot = Path(folder)
            (snapshot / '.git').mkdir()
            with patch.object(review, 'git', side_effect=[str(snapshot).encode(), b'0' * 40]):
                with self.assertRaisesRegex(ValueError, 'Wrong accepted replay commit'):
                    review.authenticate_snapshot(snapshot)

    def test_tampered_historical_file_is_rejected_before_replay(self):
        with tempfile.TemporaryDirectory(prefix='para5-tampered-snapshot-') as folder:
            snapshot = Path(folder)
            (snapshot / '.git').mkdir()
            (snapshot / 'input.json').write_bytes(b'changed')
            responses = [str(snapshot).encode(), review.BASELINE.encode(), review.BASELINE_TREE.encode()]
            with patch.object(review, 'git', side_effect=responses), \
                    patch.object(review, 'entries', return_value={'input.json': ('100644', review.blob(b'accepted'))}), \
                    patch.object(subprocess, 'run') as run:
                with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                    review.authenticate_snapshot(snapshot)
                run.assert_not_called()

    def test_symlinked_historical_input_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para5-snapshot-link-') as folder:
            root = Path(folder)
            (root / 'target').write_bytes(b'accepted')
            (root / 'input').symlink_to(root / 'target')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected review input'):
                review.safe_bytes(root, 'input')

    def run_route(self, arguments, failure=None):
        argv = ['integration.py', '--para5-baseline', str(self.snapshot), *arguments]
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

    def test_all_historical_option_names_and_order_are_forwarded_once(self):
        cases = [
            ['--para8-verify-current-only'],
            ['--para8-accepted-script', 'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/verify.py', '--json'],
            ['--para9-current-only'],
            ['--para9-accepted-script', 'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py'],
            ['--para14-baseline-snapshot', '/tmp/accepted14'],
            ['--para11-test', 'test_review.py'],
            ['--accepted-baseline', '/tmp/accepted11'],
            ['--accepted-script', 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py'],
            ['--main13-lineage', 'combined', '--main13-script', 'test_integration.py'],
            ['--parent-test', 'test_integration.py'],
            ['--parent-review-test'],
            ['--replay-accepted', '/tmp/accepted19', '--prior-accepted-snapshot', '/tmp/accepted23',
             '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main'],
            ['--previous-script', 'test_review.py'], ['--accepted-check', 'test_review.py'],
            ['--verify-current-only'], ['--current-only'],
        ]
        for arguments in cases:
            with self.subTest(arguments=arguments):
                verify, authenticate, run = self.run_route(arguments)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0],
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *arguments])
                self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
                self.assertTrue(run.call_args.kwargs['check'])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_direct_old_tests_run_on_accepted_archive(self):
        for target in sorted(review.ACCEPTED_SCRIPTS):
            with self.subTest(target=target):
                verify, authenticate, run = self.run_route(['--para5-accepted-script', target])
                self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / target)])
                self.assertEqual((verify.call_count, authenticate.call_count, run.call_count), (2, 2, 1))

    def test_failed_replay_still_authenticates_both_trees(self):
        failure = subprocess.CalledProcessError(1, ['accepted'])
        verify, authenticate, run = self.run_route(['--parent-review-test'], failure)
        self.assertEqual((verify.call_count, authenticate.call_count, run.call_count), (2, 2, 1))

    def test_current_only_cannot_drop_requested_replay(self):
        with patch.object(sys, 'argv', ['integration.py', '--para5-current-only', '--parent-review-test']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'Current-only cannot skip a requested historical replay'):
                review.main()
            verify.assert_not_called()

    def test_direct_script_cannot_replace_forwarded_arguments(self):
        with patch.object(sys, 'argv', ['integration.py', '--para5-accepted-script',
                                       review.PREVIOUS + '/test_integration.py', '--parent-review-test']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'Accepted script cannot replace historical arguments'):
                review.main()
            verify.assert_not_called()

    def test_current_only_executes_current_checks(self):
        verify, authenticate, run = self.run_route(['--para5-current-only'])
        self.assertEqual(verify.call_count, 1)
        authenticate.assert_not_called()
        run.assert_not_called()

    def test_replay_environment_cannot_redirect_python_or_git(self):
        names = ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')
        with patch.dict(os.environ, {name: '/tmp/wrong' for name in names}):
            _, _, run = self.run_route(['--verify-current-only'])
        env = run.call_args.kwargs['env']
        for name in names:
            self.assertNotIn(name, env)
        self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')


if __name__ == '__main__':
    unittest.main()
