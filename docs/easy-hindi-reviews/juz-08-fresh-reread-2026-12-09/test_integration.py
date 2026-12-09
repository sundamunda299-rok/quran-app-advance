#!/usr/bin/env python3
"""Tamper and routing controls for the fresh Para 8 publication boundary."""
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


class Para8Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para8_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para8-baseline'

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
                          result['preservedNativeMethods'], result['currentNativeMethods']), (3667, 15, 303, 309))
        self.assertEqual(result['scope'], {'reviewedLayerRows': 426, 'preservedNeighbourLayerRows': 687})
        self.assertEqual(result['semanticAudit']['status'], 'passed')
        self.assertEqual({key: value['status'] for key, value in result['retainedLiveSemantics'].items()},
                         {'para9': 'PASS', 'para11': 'PASS', 'para14': 'PASS'})

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_all_accepted_files_outside_explicit_successors_stay_exact(self):
        receipt = review.load_contract()
        for path in ('source-vault/tanzil/quran-uthmani.txt', 'source-vault/easy-hindi/surah-015.json',
                     'app/src/main/assets/easy-hindi/016.json', review.PREVIOUS + '/integration.py',
                     'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/fixture-successors.json',
                     review.PARA_NINE + '/verification.json',
                     'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/integration.py'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_reviewed_runtime_requires_accepted_successor(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/006.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_reading_evidence_is_sealed(self):
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/anam-first-reading.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(receipt)

    def test_precise_para_boundaries(self):
        self.assertTrue(all(map(review.in_scope, ['6:111', '6:165', '7:1', '7:87'])))
        self.assertFalse(any(map(review.in_scope, ['6:110', '6:166', '7:0', '7:88', '5:111', '8:1'])))

    def test_neighboring_rows_cannot_change_in_any_representation(self):
        for path, ref in [('source-vault/easy-hindi/surah-006.json', '6:110'),
                          ('source-vault/easy-hindi/surah-007.json', '7:88'),
                          ('data/easy-hindi/006.json', '6:110'), ('data/easy-hindi/007.json', '7:88'),
                          ('app/src/main/assets/easy-hindi/006.json', '6:110'),
                          ('app/src/main/assets/easy-hindi/007.json', '7:88')]:
            def mutate(raw):
                data = json.loads(raw)
                row = data['verses'][ref.split(':')[1]] if isinstance(data, dict) else next(row for row in data if row['ref'] == ref)
                row['fullAyahEasy'] += ' बदला'
                if path.startswith('source-vault/'):
                    lines = raw.splitlines(keepends=True)
                    number = int(ref.split(':')[1])
                    lines[number] = json.dumps(row, ensure_ascii=False, separators=(',', ':')).encode() + b',\n'
                    return b''.join(lines)
                return json.dumps(data, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope (ayah|authored ayah bytes) changed'):
                    review.verify_scope()

    def test_neighboring_source_bytes_cannot_change_while_json_value_stays_equal(self):
        def mutate(raw):
            lines = raw.splitlines(keepends=True)
            lines[88] = b' ' + lines[88]
            changed = b''.join(lines)
            self.assertEqual(json.loads(raw), json.loads(changed))
            return changed
        with self.altered_bytes('source-vault/easy-hindi/surah-007.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope authored ayah bytes changed'):
                review.verify_scope()

    def test_reviewed_verse_cannot_be_omitted(self):
        def mutate(raw):
            rows = json.loads(raw); rows.pop(111)
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-006.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Verse inventory changed'):
                review.verify_scope()

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json(b'{"before":1,"before":2}')

    def test_accepted_review_history_cannot_be_removed_or_relabelled(self):
        original = review.safe_bytes
        for key in ('paraNineFreshReview', 'paraFourteenFreshReview', 'paraElevenFreshReview', 'paraThirteenFreshReview'):
            def read(root, path, mode=None):
                raw = original(root, path, mode)
                if path in (review.MANIFEST, review.ASSET_MANIFEST):
                    data = json.loads(raw); data[key]['edition'] = review.EDITION
                    return json.dumps(data, ensure_ascii=False).encode()
                return raw
            with self.subTest(key=key), patch.object(review, 'safe_bytes', side_effect=read):
                with self.assertRaisesRegex(ValueError, 'Unrelated metadata changed'):
                    review.verify_metadata(self.helper)

    def test_builder_logic_cannot_change_with_metadata(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        for name in (next(iter(methods)), 'juzFourteenDisplayedContinuationsShareExactSourcesAcrossAyahs', 'juzNinePublishedCardsMatchActualAndroidRuntime'):
            body = methods[name]
            replacement = body.replace('{', '{\n        // Unapproved retained assertion change.\n', 1)
            with self.subTest(name=name), self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), replacement.encode(), 1)):
                with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                    review.verify_native(self.helper)

    def test_accepted_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE)); body = next(iter(methods.values()))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                review.verify_native(self.helper)

    def test_old_helper_cannot_change_outside_reviewed_para8_additions(self):
        marker = b'if (seventhJuzOnly) assertEquals("Linked Hindi words in the seventh juz", 6084, hindiTouches);'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(marker, marker.replace(b'6084', b'6085'), 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed'):
                review.verify_native(self.helper)

    def test_incoming_para9_native_hindi_inventory_cannot_revert(self):
        marker = b'if (ninthJuzOnly) assertEquals("Linked Hindi words in the ninth juz", 5514, hindiTouches);'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(marker, marker.replace(b'5514', b'5505'), 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed'):
                review.verify_native(self.helper)

    def test_approved_inline_successor_cannot_change_selected_word(self):
        before = 'verifyParaThreeFourReverseCase(6, 124, 16, "अपना संदेश किसे सौंपना है", "किसे");'.encode()
        after = before.replace(b'124, 16,', b'124, 17,')
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(before, after, 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_historical_fixture_files_and_indices_are_pinned(self):
        path = 'docs/easy-hindi-reviews/juz-08-10-final-audit-2026-12-07/literal-cases.json'
        with self.altered_bytes(path, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Historical fixture bytes'):
                review.verify_fixture_successors()
        def mutate(raw):
            data = json.loads(raw)
            data['files'][path]['replacements'][0]['index'] = 14
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.TRANSITIONS, mutate):
            with self.assertRaisesRegex(ValueError, 'successor indices changed'):
                review.verify_fixture_successors()

    def test_historical_fixture_successor_cannot_change_arabic_identity(self):
        def mutate(raw):
            data = json.loads(raw); next(iter(data['files'].values()))['replacements'][0]['after']['word'] += 1
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.TRANSITIONS, mutate):
            with self.assertRaisesRegex(ValueError, 'changed its ayah, word or assertion type'):
                review.verify_fixture_successors()

    def test_production_continuation_destinations_cannot_expand(self):
        for old, new in ((b'surah == 6 && ayah == 157', b'surah == 6'),
                         (b'ayah == 65 || ayah == 73 || ayah == 80 || ayah == 85', b'ayah >= 65'),
                         (b'if (paraFourteen || paraFifteen || paraEightSending)', b'if (paraFifteen || paraEightSending)')):
            with self.subTest(fragment=old), self.altered_bytes(review.LINKED_READER, lambda raw: raw.replace(old, new, 1)):
                with self.assertRaisesRegex(ValueError, 'Reader changed beyond the five exact'):
                    review.verify_reader_scope()

    def test_runner_must_hash_each_new_source_export_and_transition(self):
        for path in review.NATIVE_INPUT_ADDITIONS:
            marker = f"        Path('{path}'),\n".encode()
            self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE_RUNNER))
            with self.subTest(path=path), self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw.replace(marker, b'', 1)):
                with self.assertRaisesRegex(ValueError, 'runner omitted'):
                    review.verify_reader_scope()

    def test_parallel_reader_assertions_stay_exact(self):
        review.verify_parallel_reader_scope()
        old = b'self.assertEqual(code, 0, result)'
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(old, b'self.assertEqual(code, 1, result)', 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond the three'):
                review.verify_parallel_reader_scope()

    def test_retained_live_para9_11_14_semantics_stay_active(self):
        result = review.verify_retained_live_semantics()
        self.assertEqual({key: value['status'] for key, value in result.items()},
                         {'para9': 'PASS', 'para11': 'PASS', 'para14': 'PASS'})
        self.assertEqual((result['para9']['counts']['ayahs'], result['para9']['counts']['cardsPassed']), (159, 2487))
        self.assertEqual(set(result['para9']['negativeControl']['failuresByKind']), {'literal', 'reverse', 'note'})
        self.assertEqual(result['para11']['counts']['cardsPassed'], 2657)
        self.assertEqual(result['para14']['counts']['cardsPassed'], 2499)

    def test_retained_live_para9_card_corruption_is_rejected(self):
        def mutate(raw):
            data = json.loads(raw)
            data['verses']['88']['clauses'][0]['links'][0][4] = 'गलत अर्थ'
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/007.json', mutate):
            with self.assertRaises(ValueError):
                review.verify_retained_live_semantics()

    def test_shared_validation_preserves_all_tests_and_assertions(self):
        self.assertEqual(review.verify_validation_scope(), {'definedMethods': 90, 'inheritedSuiteInstances': 117})

    def test_shared_validation_cannot_weaken_an_unrelated_old_assertion(self):
        marker = b"self.assertEqual(starts[7:11], self.BOUNDARIES)"
        with self.altered_bytes(review.VALIDATION_TESTS, lambda raw: raw.replace(marker, b'self.assertTrue(starts[7:11])', 1)):
            with self.assertRaisesRegex(ValueError, 'Live validation code changed beyond exact'):
                review.verify_validation_scope()

    def test_shared_validation_receipt_cannot_authorize_a_weaker_old_assertion(self):
        path = review.DIRECTORY + '/validation-successors.json'
        def weaken(raw):
            data = json.loads(raw)
            target = next(entry for entry in data['replacements'] if entry['name'].startswith('JuzEightNineTenGate.'))
            target['after'] = target['after'].replace('self.assertEqual(starts[7:11], self.BOUNDARIES)', 'self.assertTrue(starts[7:11])', 1)
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(path, weaken):
            with self.assertRaisesRegex(ValueError, 'assertion was removed or weakened'):
                review.verify_validation_scope()

    def test_shared_validation_cannot_drop_or_reorder_a_prior_overlay(self):
        path = review.DIRECTORY + '/validation-successors.json'
        def weaken(raw):
            data = json.loads(raw)
            target = next(entry for entry in data['replacements'] if entry['name'] == 'reviewed_fixture_rows')
            target['after'] = target['after'].replace('para10_reviewed_fixture_rows(path, raw,', 'para23_fresh_reviewed_fixture_rows(path, raw,', 1)
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(path, weaken):
            with self.assertRaisesRegex(ValueError, 'overlay order or assertions changed'):
                review.verify_validation_scope()

    def test_workflow_preserves_all_old_routes_and_snapshot_preparations(self):
        before = review.original(review.WORKFLOW).decode(); after = review.expected_workflow().decode()
        old = f'python3 {review.PREVIOUS}/integration.py'; new = f'python3 {review.DIRECTORY}/integration.py'
        inherited = [line for line in before.splitlines() if old in line]
        self.assertEqual(len(inherited), 28)
        for line in inherited:
            self.assertIn(line.replace(old, new, 1), after)
        for script, arguments in review.ACCEPTED_SCRIPT_ARGUMENTS.items():
            suffix = ''.join(' ' + value for value in arguments)
            self.assertIn(f'{new} --para8-accepted-script {script}{suffix}', after)
        self.assertEqual(after.count('name: Prepare accepted main before the Para 8 reread'), 2)
        self.assertEqual(after.count('name: Prepare accepted main before the Para 14 reread'), 2)
        self.assertEqual(after.count('name: Prepare accepted main before the Para 9 reread'), 2)
        review.verify_workflow()

    def test_only_verify_job_has_the_exact_extended_budget(self):
        before = review.original(review.WORKFLOW).decode()
        after = review.expected_workflow().decode()
        def budgets(text):
            result = {}; job = None
            for line in text.splitlines():
                if line.startswith('  ') and not line.startswith('   ') and line.endswith(':'):
                    job = line.strip()[:-1]
                elif line.startswith('    timeout-minutes:'):
                    result[job] = int(line.split(':', 1)[1])
            return result
        self.assertEqual(budgets(before), {'reader-taps': 60, 'verify': 35, 'historical-replays': 60})
        self.assertEqual(budgets(after), {'reader-taps': 60, 'verify': 60, 'historical-replays': 60})
        review.verify_workflow()
        for job, minutes in [('verify', 35), ('verify', 61), ('reader-taps', 59),
                             ('historical-replays', 61)]:
            def change_budget(raw):
                marker = f'  {job}:\n'.encode()
                self.assertEqual(raw.count(marker), 1)
                prefix, suffix = raw.split(marker, 1)
                old = b'    timeout-minutes: 60\n'
                self.assertIn(old, suffix)
                return prefix + marker + suffix.replace(old, f'    timeout-minutes: {minutes}\n'.encode(), 1)
            with self.subTest(job=job, minutes=minutes), self.altered_bytes(review.WORKFLOW, change_budget):
                with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                    review.verify_workflow()
        original = review.original
        wrong_budget = before.replace('    timeout-minutes: 35\n', '    timeout-minutes: 36\n', 1).encode()
        with patch.object(review, 'original', side_effect=lambda path: wrong_budget if path == review.WORKFLOW else original(path)):
            with self.assertRaisesRegex(ValueError, 'Accepted verify job budget differs'):
                review.expected_workflow()

    def test_historical_workflow_argument_cannot_disappear(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_current_checkout_cannot_be_accepted_snapshot(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            review.authenticate_snapshot(review.ROOT)

    def test_wrong_snapshot_commit_is_rejected(self):
        with patch.object(review, 'git', side_effect=[str(self.snapshot).encode(), b'0' * 40]):
            with self.assertRaisesRegex(ValueError, 'Wrong accepted replay commit'):
                review.authenticate_snapshot(self.snapshot)

    def test_dirty_snapshot_is_rejected_before_execution(self):
        responses = [str(self.snapshot).encode(), review.BASELINE.encode(), review.BASELINE_TREE.encode()]
        with patch.object(review, 'git', side_effect=responses), \
                patch.object(review, 'entries', return_value={'input.json': ('100644', review.blob(b'accepted'))}), \
                patch.object(review, 'safe_bytes', return_value=b'changed'):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def run_route(self, arguments, failure=None):
        argv = ['integration.py', '--para8-accepted-baseline', str(self.snapshot), *arguments]
        with patch.object(sys, 'argv', argv), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, patch.object(subprocess, 'run', side_effect=failure) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            if failure:
                with self.assertRaises(type(failure)): review.main()
            else: review.main()
        return verify, authenticate, run

    def test_every_prior_option_is_forwarded_unchanged_once(self):
        cases = [['--para9-accepted-script', 'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py'],
                 ['--para9-current-only'], ['--para9-baseline', '/tmp/accepted9', '--verify-current-only'],
                 ['--accepted-script', 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py'],
                 ['--para11-test', 'test_review.py'], ['--current-only'], ['--verify-current-only'],
                 ['--para14-baseline-snapshot', '/tmp/prior14', '--parent-review-test'],
                 ['--accepted-baseline', '/tmp/prior11', '--parent-test', 'test_integration.py'],
                 ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-script', 'test_review.py'],
                 ['--replay-accepted', '/tmp/accepted19', '--prior-accepted-snapshot', '/tmp/accepted23',
                  '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main']]
        for forwarded in cases:
            with self.subTest(arguments=forwarded):
                verify, authenticate, run = self.run_route(forwarded)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
                self.assertTrue(run.call_args.kwargs['check'])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_direct_accepted_script_runs_exactly_once(self):
        for name in sorted(review.ACCEPTED_SCRIPTS):
            with self.subTest(script=name):
                verify, authenticate, run = self.run_route(['--para8-accepted-script', name, *review.ACCEPTED_SCRIPT_ARGUMENTS[name]])
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0], [sys.executable, '-B', str(self.snapshot / name), *review.ACCEPTED_SCRIPT_ARGUMENTS[name]])
                self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_accepted_para9_verify_must_keep_its_exact_json_argument(self):
        for arguments in ([], ['--skip-negative-control'], ['--json', '--parent-review-test']):
            with self.subTest(arguments=arguments), patch.object(sys, 'argv',
                    ['integration.py', '--para8-accepted-script', review.PARA_NINE + '/verify.py', *arguments]), \
                    patch.object(review, 'verify') as verify:
                with self.assertRaisesRegex(ValueError, 'alter its exact arguments'):
                    review.main()
                verify.assert_not_called()

    def test_replay_failure_still_reauthenticates_both_trees(self):
        verify, authenticate, run = self.run_route(['--parent-review-test'], subprocess.CalledProcessError(1, ['accepted']))
        self.assertEqual(run.call_count, 1)
        self.assertEqual((verify.call_count, authenticate.call_count), (2, 2))

    def test_current_only_cannot_drop_a_requested_replay(self):
        with patch.object(sys, 'argv', ['integration.py', '--para8-verify-current-only', '--parent-review-test']), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot skip a requested replay'): review.main()
            verify.assert_not_called()

    def test_direct_script_cannot_replace_historical_arguments(self):
        with patch.object(sys, 'argv', ['integration.py', '--para8-accepted-script', review.PREVIOUS + '/test_integration.py', '--para11-test', 'test_review.py']), \
                patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'): review.main()
            verify.assert_not_called()

    def test_new_current_only_starts_no_replay(self):
        verify, authenticate, run = self.run_route(['--para8-verify-current-only'])
        self.assertEqual(verify.call_count, 1); authenticate.assert_not_called(); run.assert_not_called()

    def test_replay_environment_cannot_redirect_python_or_git(self):
        names = ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')
        with patch.dict(os.environ, dict.fromkeys(names, '/tmp/wrong')):
            _, _, run = self.run_route(['--current-only'])
        environment = run.call_args.kwargs['env']
        for name in names: self.assertNotIn(name, environment)
        self.assertEqual(environment['PYTHONDONTWRITEBYTECODE'], '1')


if __name__ == '__main__':
    unittest.main()
