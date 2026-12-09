#!/usr/bin/env python3
"""Negative controls for exact Para 7 scope and unchanged accepted replay."""
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import integration as review


class Para7Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para7_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para7-main5-baseline'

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
                         (3730, 14, 313, 317))
        self.assertEqual(result['scope'], {'reviewedAyahsPerLayer': 149, 'layers': 3,
                                          'preservedOtherRows': 408})
        self.assertEqual(result['historicalPreservation']['historicalReadingCreditForCurrentRows'], 0)
        self.assertEqual(result['livePara8']['status'], 'PASS')
        self.assertEqual(result['livePara8']['totals']['ayahs'], 142)
        self.assertEqual(result['livePara8']['totals']['bodyWords'], 2566)
        self.assertEqual(sum(result['livePara8']['fixtureCounts'].values()), 170)

    def test_changed_receipt_and_control_are_rejected(self):
        for path in (review.CONTRACT, review.SELF):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\npass\n'):
                with self.assertRaisesRegex(ValueError, 'receipt|control changed'):
                    review.load_contract()

    def test_duplicate_receipt_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json('{"schema":1,"schema":1}')

    def test_accepted_source_arabic_and_production_reader_are_immutable(self):
        receipt = review.load_contract()
        for path in ('source-vault/easy-hindi/surah-004.json', 'data/easy-hindi/004.json',
                     'app/src/main/assets/easy-hindi/004.json', 'source-vault/easy-hindi/surah-007.json',
                     'source-vault/tanzil/quran-uthmani.txt', review.LINKED_READER):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_old_receipts_verifiers_and_native_fixtures_remain_exact(self):
        receipt = review.load_contract()
        paths = (review.PREVIOUS + '/native-contract.json', review.PREVIOUS + '/integration.py',
                 review.PREVIOUS + '/native-transition-cases.json', review.PARA_EIGHT + '/publication.json',
                 review.PARA_FOURTEEN + '/native-full-results.json',
                 'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json',
                 'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json')
        for path in paths:
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_unapproved_current_successor_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/006.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_current_reading_evidence_cannot_change_after_sealing(self):
        receipt = review.load_contract()
        path = review.DIRECTORY + '/reviewer-6-1-55.json'
        with self.altered_bytes(path, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_adjacent_para_rows_cannot_change_in_any_layer(self):
        for path in sorted(review.SOURCES | review.GENERATED):
            def mutate(raw):
                data = json.loads(raw)
                if path.startswith('app/'):
                    number = 81 if path.endswith('005.json') else 111
                    data['verses'][str(number)]['fullAyahEasy'] += ' गलत'
                else:
                    ref = '5:81' if path.endswith('005.json') else '6:111'
                    next(row for row in data if row['ref'] == ref)['fullAyahEasy'] += ' गलत'
                return json.dumps(data, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                    review.verify_scope()

    def test_a_missing_ayah_cannot_pass_as_a_smaller_review(self):
        path = 'source-vault/easy-hindi/surah-006.json'
        def omit(raw):
            data = json.loads(raw)
            data.pop(54)
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(path, omit):
            with self.assertRaisesRegex(ValueError, 'inventory changed'):
                review.verify_scope()

    def test_accepted_metadata_and_review_history_are_retained(self):
        original = review.safe_bytes
        for key in ('paraFiveFreshReview', 'paraEightFreshReview', 'paraNineFreshReview', 'paraFourteenFreshReview', 'paraElevenFreshReview', 'reviewStatus'):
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

    def test_metadata_cannot_hide_builder_logic_change(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_methods_cannot_change_or_disappear(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        for name in ('productionTapsForEveryJuzFifteenWordAtBothWidthsAndLayouts',
                     'juzNinePublishedCardsMatchActualAndroidRuntime',
                     'juzEightPublishedCardsMatchActualAndroidRuntime',
                     'paraFiveDisplayedContinuationSelectsExactPriorPredicateBothWays'):
            body = methods[name].encode()
            for replacement in (b'', body.replace(b'{', b'{\n        // changed old assertion\n', 1)):
                with self.subTest(name=name, removed=not replacement), self.altered_bytes(
                        review.NATIVE, lambda raw: raw.replace(body, replacement, 1)):
                    with self.assertRaisesRegex(ValueError, 'Native test inventory|accepted native test body'):
                        review.verify_native(self.helper)

    def test_retained_native_helper_successors_have_exact_bodies(self):
        cases = review.read_json(review.safe_bytes(review.ROOT, review.NATIVE_SUCCESSORS))['replacements']
        entry = next(item for item in cases if item['kind'] == 'helper' and item['name'] == 'reviewedCases')
        current = entry['after'].encode()
        self.assertIn(current, review.safe_bytes(review.ROOT, review.NATIVE))
        changed = current.replace(b'{', b'{\n        // unreviewed helper change\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(current, changed, 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native body changed'):
                review.verify_native(self.helper)

    def test_runner_logic_cannot_change_with_fixture_inventory(self):
        with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond'):
                review.verify_runner_scope()

    def test_parallel_runner_control_cannot_lose_an_existing_input(self):
        marker = b"                         'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json',\n"
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.PARALLEL_TESTS))
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond'):
                review.verify_runner_scope()

    def test_read_only_history_hook_cannot_disable_an_old_check(self):
        with self.altered_bytes(review.HISTORICAL_VERIFIER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Historical verifier changed beyond'):
                review.verify_preservation()

    def test_retained_para8_current_cards_and_runtime_are_checked(self):
        for path in ('data/easy-hindi/006.json', 'app/src/main/assets/easy-hindi/006.json'):
            def mutate(raw):
                data = json.loads(raw)
                if path.startswith('data/'):
                    row = next(row for row in data if row['ref'] == '6:111')
                    row['clauses'][0]['arTokens'][0]['baseMeaning'] = 'गलत'
                else:
                    data['verses']['111']['teacherSummary'] += ' गलत'
                return json.dumps(data, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Retained Para8 (export|runtime) differs'):
                    review.verify_live_para8()

    def test_retained_para8_current_fixtures_and_continuations_are_checked(self):
        for filename, field, error in (('base-cases.json', 'base', 'Wrong base card'),
                                       ('continuation-cases.json', 'continuedFrom', 'wrong-source continued')):
            def mutate(raw):
                data = json.loads(raw)
                data[0][field] = 'Q:6:110:W:1' if field == 'continuedFrom' else 'गलत'
                return json.dumps(data, ensure_ascii=False).encode()
            with self.subTest(filename=filename), self.altered_bytes(review.PARA_EIGHT + '/' + filename, mutate):
                with self.assertRaisesRegex(AssertionError, error):
                    review.verify_live_para8()

    def test_consistent_wrong_para8_cards_still_fail_independent_meaning(self):
        accepted = review.module('para7_para8_negative_compiler', review.ROOT / review.PARA_EIGHT / 'verify_taps.py')
        canonical = accepted.canonical_words(review.ROOT)
        source_path = 'source-vault/easy-hindi/surah-006.json'
        export_path = 'data/easy-hindi/006.json'
        runtime_path = 'app/src/main/assets/easy-hindi/006.json'
        source = review.read_json(review.safe_bytes(review.ROOT, source_path))
        row = next(row for row in source if row['ref'] == '6:111')
        row.setdefault('wordMeanings', {}).setdefault('3', {})['baseMeaning'] = 'गलत'
        compiled = accepted.enrich(accepted.refine(copy.deepcopy(row)), canonical['6:111'])
        exported = review.read_json(review.safe_bytes(review.ROOT, export_path))
        exported[110] = accepted.expanded(compiled, canonical['6:111'])
        runtime = review.read_json(review.safe_bytes(review.ROOT, runtime_path))
        runtime['verses']['111'] = {'fullAyahEasy': compiled['fullAyahEasy'],
            'teacherSummary': compiled['teacherSummary'], 'wordCount': len(canonical['6:111']),
            'clauses': [accepted.runtime_clause(clause, compiled.get('wordMeanings', {}), canonical['6:111'])
                        for clause in compiled['clauses']]}
        replacements = {source_path: source, export_path: exported, runtime_path: runtime}
        original = review.safe_bytes
        def read(root, path, mode=None):
            if path in replacements:
                return json.dumps(replacements[path], ensure_ascii=False).encode()
            return original(root, path, mode)
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(AssertionError, 'Wrong base card: 6:111:3'):
                review.verify_live_para8()

    def test_every_accepted_wrapper_route_keeps_its_arguments(self):
        old = review.original(review.WORKFLOW).decode()
        current = review.safe_bytes(review.ROOT, review.WORKFLOW).decode()
        old_prefix = f'python3 {review.PREVIOUS}/integration.py'
        new_prefix = f'python3 {review.DIRECTORY}/integration.py'
        old_routes = [line for line in old.splitlines()
                      if old_prefix in line and ' --para5-prepare-snapshot ' not in line]
        expected = [line.replace(old_prefix, new_prefix, 1) for line in old_routes]
        self.assertEqual(len(expected), 34)
        old_preparations = [line for line in old.splitlines() if ' --para5-prepare-snapshot ' in line]
        current_preparations = [line for line in current.splitlines() if ' --para5-prepare-snapshot ' in line]
        self.assertEqual(len(old_preparations), 2)
        self.assertEqual(current_preparations, old_preparations)
        self.assertEqual(current.count('snapshot="$RUNNER_TEMP/accepted-para7-main5-baseline"'), 2)
        for block in current.split('      - name: Prepare exact accepted main before Para 5\n')[1:]:
            self.assertLess(block.index(' --para5-prepare-snapshot '),
                            block.index('      - name: Prepare accepted main before the Para 7 reread'))
        actual = [line for line in current.splitlines()
                  if new_prefix in line and ' --para5-test ' not in line]
        self.assertEqual(actual, expected)
        review.verify_workflow()

    def test_historical_arguments_and_current_routes_cannot_be_dropped(self):
        budget_after = b'  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
        budget_before = b'  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 35\n'
        self.assertEqual(review.safe_bytes(review.ROOT, review.WORKFLOW).count(budget_after), 1)
        with self.subTest(budget='restored inherited 35-minute limit'), self.altered_bytes(
                review.WORKFLOW, lambda raw: raw.replace(budget_after, budget_before, 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()
        markers = [b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"',
                   b'          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n',
                   b'          python3 docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/verify.py\n']
        markers += [(f'          python3 {review.DIRECTORY}/integration.py --para8-accepted-script '
                     'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/verify.py --json\n').encode()]
        markers += [f'          python3 {review.DIRECTORY}/integration.py --para5-test {name}\n'.encode()
                    for name in review.DIRECT_TESTS]
        markers += [f'          python3 {review.DIRECTORY}/{name}\n'.encode() for name in review.CURRENT_TESTS]
        markers += [f'          python3 {review.PREVIOUS}/{name}\n'.encode() for name in review.RETAINED_LIVE_TESTS]
        for marker in markers:
            with self.subTest(marker=marker):
                self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
                with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
                    with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                        review.verify_workflow()

    def test_complete_native_job_is_unchanged(self):
        old = review.original(review.WORKFLOW).decode()
        current = review.safe_bytes(review.ROOT, review.WORKFLOW).decode()
        self.assertEqual(old.split('  reader-taps:\n', 1)[1].split('  verify:\n', 1)[0],
                         current.split('  reader-taps:\n', 1)[1].split('  verify:\n', 1)[0])

    def test_accepted_snapshot_authenticates_every_file(self):
        review.authenticate_snapshot(self.snapshot)

    def test_dirty_accepted_snapshot_is_rejected(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if Path(root).resolve() == self.snapshot.resolve() and path == 'source-vault/easy-hindi/surah-006.json':
                return raw + b'\n'
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def test_current_checkout_cannot_replace_accepted_snapshot(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            review.authenticate_snapshot(review.ROOT)

    def invoke_stubbed(self, extra):
        args = ['integration.py', '--para7-baseline-snapshot', str(self.snapshot), *extra]
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        return run.call_args

    def test_all_inherited_option_families_are_forwarded_without_reinterpretation(self):
        variants = [[], ['--current-only'], ['--verify-current-only'],
                    ['--para5-current-only'], ['--para5-baseline', '/tmp/accepted-para5-custom'],
                    ['--para5-accepted-script', review.PARA_EIGHT + '/verify_taps.py'],
                    ['--para5-prepare-snapshot', '/tmp/accepted-para5-prepared'],
                    ['--para8-verify-current-only'], ['--para8-accepted-baseline', '/tmp/accepted-para8-custom'],
                    ['--para8-accepted-script', 'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09/verify.py', '--json'],
                    ['--para9-current-only'], ['--para9-baseline', '/tmp/accepted-para9-custom'],
                    ['--para9-accepted-script', 'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/test_integration.py'],
                    ['--para14-baseline-snapshot', '/tmp/accepted-para14-custom'],
                    ['--para11-test', 'test_integration.py'],
                    ['--accepted-baseline', '/tmp/accepted-para11-custom'],
                    ['--accepted-script', 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py'],
                    ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-script', 'test_integration.py'],
                    ['--main13-lineage', 'combined', '--main13-lineage-current-only'],
                    ['--main13-script', 'test_review.py'], ['--para13-test', 'verify.py'],
                    ['--accepted-check', 'test_review.py'], ['--accepted-test', 'test_integration.py'],
                    ['--previous-script', 'test_review.py'], ['--parent-review-test'],
                    ['--replay-accepted', '/tmp/accepted', '--prior-accepted-snapshot', '/tmp/prior',
                     '--replay-parent', 'para26', '--main-snapshot', '/tmp/main', '--para26-snapshot', '/tmp/para26']]
        for forwarded in variants:
            with self.subTest(forwarded=forwarded):
                call = self.invoke_stubbed(forwarded)
                self.assertEqual(call.args[0], [sys.executable, '-B',
                                 str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_direct_accepted_tests_use_only_the_exact_snapshot(self):
        for name in review.DIRECT_TESTS:
            with self.subTest(name=name):
                call = self.invoke_stubbed(['--para5-test', name])
                self.assertEqual(call.args[0], [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / name)])

    def test_replay_environment_cannot_redirect_imports_or_git(self):
        names = ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')
        with patch.dict(os.environ, {name: '/tmp/untrusted' for name in names}):
            call = self.invoke_stubbed(['--current-only'])
        self.assertTrue(all(name not in call.kwargs['env'] for name in names))
        self.assertEqual(call.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')

    def test_failed_replay_reauthenticates_both_trees(self):
        args = ['integration.py', '--para7-baseline-snapshot', str(self.snapshot), '--para5-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'parent')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)

    def test_private_current_only_cannot_skip_requested_replay(self):
        for tail in (['--current-only'], ['--para5-test', 'test_integration.py']):
            with self.subTest(tail=tail), patch.object(sys, 'argv', ['integration.py', '--para7-current-only', *tail]), \
                    patch.object(review, 'verify') as verify:
                with self.assertRaisesRegex(ValueError, 'Current-only cannot skip'):
                    review.main()
                verify.assert_not_called()

    def test_direct_accepted_test_cannot_consume_historical_arguments(self):
        args = ['integration.py', '--para5-test', 'test_integration.py', '--replay-parent', 'para26']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'):
                review.main()
        verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
