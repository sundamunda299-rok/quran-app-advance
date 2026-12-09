#!/usr/bin/env python3
"""Mutation and forwarding controls for the Para 14 publication boundary."""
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


class Para14Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para14_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para14-baseline'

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
                         (3553, 12, 291, 299))
        self.assertEqual(result['semanticAudit']['status'], 'passed')
        self.assertEqual(result['fixturePreservation']['embeddedNativeSuccessors'], 14)

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_duplicate_receipt_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json('{"schema":1,"schema":1}')

    def test_unrelated_source_change_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('source-vault/easy-hindi/surah-019.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_unapproved_reviewed_successor_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/015.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)

    def test_previous_para15_fixture_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/literal-cases.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para12_evidence_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09/corrections.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_surah12_runtime_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/012.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para13_native_fixture_dependency_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para13_runtime_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/013.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para13_workflow_transition_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/workflow_transition.py', lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_semantic_negative_control_keeps_original_reading_baseline(self):
        semantics = review.module('para14_composed_semantic_baselines', review.ROOT / review.DIRECTORY / 'verify.py')
        self.assertEqual(semantics.BASELINE, '3494c42760bf614c649965ddd54f609eb302202b')
        self.assertEqual(semantics.SCOPE_BASELINE, review.BASELINE)
        self.assertNotEqual(semantics.BASELINE, semantics.SCOPE_BASELINE)

    def test_changed_reading_evidence_is_rejected(self):
        receipt = review.load_contract()
        with self.altered_bytes(review.DIRECTORY + '/readings/s16-001-064-primary.json', lambda raw: raw + b'\n'):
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

    def test_accepted_para12_metadata_cannot_change(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'):
                data = json.loads(raw)
                data['paraTwelveFreshReview']['wordCardChanges'] += 1
                return json.dumps(data, ensure_ascii=False).encode()
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Unrelated metadata changed: paraTwelveFreshReview'):
                review.verify_metadata(self.helper)

    def test_accepted_para13_metadata_cannot_change(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'):
                data = json.loads(raw)
                data['paraThirteenFreshReview']['completeIndependentReadingsPerAyah'] += 1
                return json.dumps(data, ensure_ascii=False).encode()
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Unrelated metadata changed: paraThirteenFreshReview'):
                review.verify_metadata(self.helper)

    def test_builder_logic_cannot_change_with_metadata(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_accepted_native_test_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values()))
        changed = body.replace('{', '{\n        // Unreviewed retained assertion change.\n', 1)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_accepted_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values()))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                review.verify_native(self.helper)

    def test_incoming_para15_native_body_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['productionTapsForEveryJuzFifteenWordAtBothWidthsAndLayouts']
        changed = body.replace('verifyTraversal(', '// dropped traversal\n            skippedTraversal(')
        self.assertNotEqual(body, changed)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_accepted_para12_native_method_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners']
        changed = body.replace('"वे चाल चलेंगे"', '"वे जाएंगे"')
        self.assertNotEqual(body, changed)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_retained_para14_verb_subject_successor_cannot_be_undone(self):
        current = 'o(16,114,13,p("तुम उसी की", "तुम"),p("इबादत करते हो"))'.encode()
        omitted_subject = 'o(16,114,13,p("इबादत करते हो"))'.encode()
        self.assertIn(current, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(current, omitted_subject, 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_retained_native_helper_cannot_drop_adjacent_assertion(self):
        retained = 'verifyParaThreeFourReverseCase(16, 50, 3, "उनसे ऊपर", "से");'.encode()
        self.assertIn(retained, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(retained, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed beyond'):
                review.verify_native(self.helper)

    def test_retained_traversal_cannot_change_another_para_count(self):
        retained = 'if (thirteenthJuzOnly) assertEquals("5,831 reviewed body runs and two openings", 5855, hindiTouches);'.encode()
        self.assertIn(retained, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(retained, retained.replace(b'5855', b'5854'), 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed beyond'):
                review.verify_native(self.helper)

    def test_fresh_gestures_strengthening_cannot_be_undone(self):
        current = b'boolean completeFreshGestures = paraTen || paraEleven || paraFourteen || paraFifteen'
        self.assertIn(current, review.safe_bytes(review.ROOT, review.NATIVE))
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(current, b'boolean completeFreshGestures = paraTen || paraEleven || paraFifteen', 1)):
            with self.assertRaisesRegex(ValueError, 'Retained native helper changed beyond'):
                review.verify_native(self.helper)

    def test_reviewed_native_successor_cannot_be_omitted(self):
        def omit(raw):
            data = json.loads(raw)
            data['replacements'].pop()
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.FIXTURE_SUCCESSORS, omit):
            with self.assertRaisesRegex(ValueError, 'successor count changed'):
                review.verify_fixture_successors()

    def test_native_successor_cannot_target_other_para(self):
        def move(raw):
            data = json.loads(raw)
            entry = next(e for e in data['replacements'] if e['ref'] is not None)
            entry['ref'] = '17:1'
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes(review.FIXTURE_SUCCESSORS, move):
            with self.assertRaisesRegex(ValueError, 'escaped Para 14'):
                review.verify_fixture_successors()

    def test_historical_workflow_arguments_cannot_be_dropped(self):
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_inherited_para15_verifier_route_cannot_be_dropped(self):
        marker = f'          python3 {review.DIRECTORY}/integration.py --previous-script verify.py\n'.encode()
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_inherited_para12_direct_review_route_cannot_be_dropped(self):
        marker = f'          python3 {review.DIRECTORY}/integration.py --accepted-check test_review.py\n'.encode()
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_accepted_para13_direct_routes_cannot_be_dropped(self):
        markers = [b'          python3 docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/verify.py\n',
                   f'          python3 {review.DIRECTORY}/integration.py --main13-script test_review.py\n'.encode()]
        for marker in markers:
            with self.subTest(marker=marker):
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
            if Path(root).resolve() == self.snapshot.resolve() and path == 'source-vault/easy-hindi/surah-015.json':
                return raw + b'\n'
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)

    def invoke_stubbed(self, extra):
        args = ['integration.py', '--para14-baseline-snapshot', str(self.snapshot), *extra]
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)
        self.assertEqual(run.call_args.kwargs['cwd'], self.snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        return run.call_args.args[0]

    def test_historical_flags_are_forwarded_without_reinterpretation(self):
        forwarded = ['--replay-accepted', '/tmp/example-accepted', '--prior-accepted-snapshot',
                     '/tmp/example-prior', '--replay-parent', 'para26', '--main-snapshot', '/tmp/example-main']
        self.assertEqual(self.invoke_stubbed(forwarded),
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_inherited_accepted_test_flag_stays_with_earlier_chain(self):
        forwarded = ['--accepted-test', 'test_integration.py']
        self.assertEqual(self.invoke_stubbed(forwarded),
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_inherited_baseline_flag_stays_with_earlier_chain(self):
        forwarded = ['--baseline-snapshot', '/tmp/accepted-para15-custom']
        self.assertEqual(self.invoke_stubbed(forwarded),
                         [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_incoming_para12_flags_are_forwarded_without_reinterpretation(self):
        for forwarded in (['--previous-script', 'test_integration.py'],
                          ['--accepted-current-snapshot', '/tmp/accepted-para12-custom']):
            with self.subTest(forwarded=forwarded):
                self.assertEqual(self.invoke_stubbed(forwarded),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_incoming_para13_flags_are_forwarded_without_reinterpretation(self):
        for forwarded in (['--accepted-check', 'test_review.py'],
                          ['--snapshot', '/tmp/accepted-para13-custom'],
                          ['--para12-test', 'verify.py']):
            with self.subTest(forwarded=forwarded):
                self.assertEqual(self.invoke_stubbed(forwarded),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_earlier_parent_flags_stay_with_accepted_parent(self):
        for forwarded in (['--parent-test', 'test_integration.py'], ['--parent-review-test']):
            with self.subTest(forwarded=forwarded):
                self.assertEqual(self.invoke_stubbed(forwarded),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_direct_para11_tests_use_exact_baseline_snapshot(self):
        for name in ('verify.py', 'test_review.py', 'test_integration.py'):
            with self.subTest(name=name):
                self.assertEqual(self.invoke_stubbed(['--para11-test', name]),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / name)])

    def test_failed_replay_reauthenticates_both_trees(self):
        args = ['integration.py', '--para14-baseline-snapshot', str(self.snapshot), '--para11-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify', return_value={'status': 'PASS'}) as verify, \
                patch.object(review, 'authenticate_snapshot') as authenticate, \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'parent')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(authenticate.call_count, 2)

    def test_current_only_cannot_skip_requested_historical_replay(self):
        args = ['integration.py', '--current-only', '--accepted-test', 'test_integration.py']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'Current-only cannot skip'):
                review.main()
        verify.assert_not_called()

    def test_direct_parent_test_cannot_replace_historical_flags(self):
        args = ['integration.py', '--para11-test', 'test_integration.py', '--replay-parent', 'para26']
        with patch.object(sys, 'argv', args), patch.object(review, 'verify') as verify:
            with self.assertRaisesRegex(ValueError, 'cannot replace a historical replay'):
                review.main()
        verify.assert_not_called()


    def test_accepted_para10_runtime_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/008.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para10_native_fixture_remains_exact(self):
        receipt = review.load_contract()
        path = 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09/native-inline-transition-cases.json'
        with self.altered_bytes(path, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para10_runner_inventory_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('docs/easy-hindi-reviews/native-reader/run_all.py', lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para10_metadata_cannot_change(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'):
                data = json.loads(raw)
                data['paraTenFreshReview']['wordCount'] += 1
                return json.dumps(data, ensure_ascii=False).encode()
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Unrelated metadata changed: paraTenFreshReview'):
                review.verify_metadata(self.helper)

    def test_accepted_para10_native_method_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzTenFreshReviewedWordCardsAtBothWidths']
        changed = body.replace('verifyReviewedWordMeanings(', 'skippedWordMeanings(')
        self.assertNotEqual(body, changed)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_incoming_dual_lineage_flags_are_forwarded_without_reinterpretation(self):
        variants = [
            ['--main13-current-only'],
            ['--main13-lineage', 'combined'],
            ['--main13-snapshot', '/tmp/accepted-main13-custom'],
            ['--main13-script', 'test_review.py'],
            ['--main13-lineage', 'combined', '--main13-lineage-current-only'],
            ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-current-only'],
            ['--main13-lineage', 'combined', '--accepted-lineage', 'para10', '--lineage-script', 'test_integration.py'],
            ['--main13-lineage', 'combined', '--lineage-snapshot', '/tmp/accepted-main12-custom'],
            ['--main13-lineage', 'combined', '--combined-current-only'],
            ['--para10-baseline-snapshot', '/tmp/accepted-para10-custom'],
            ['--accepted-para15-test', 'test_integration.py'],
            ['--para13-test', 'verify.py'],
        ]
        for forwarded in variants:
            with self.subTest(forwarded=forwarded):
                self.assertEqual(self.invoke_stubbed(forwarded),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_accepted_dual_lineage_workflow_routes_cannot_be_dropped(self):
        tails = [
            '--main13-script test_review.py',
            '--main13-lineage combined --lineage-script test_review.py',
            '--main13-lineage combined --accepted-lineage para10 --lineage-current-only',
            '--main13-lineage combined --accepted-lineage para10 --lineage-script test_integration.py',
            '--main13-lineage combined --main13-lineage-current-only',
            '--main13-lineage combined --main13-script test_integration.py',
        ]
        for tail in tails:
            with self.subTest(tail=tail):
                marker = f'          python3 {review.DIRECTORY}/integration.py {tail}\n'.encode()
                self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
                with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
                    with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                        review.verify_workflow()

    def test_accepted_para10_direct_control_route_cannot_be_dropped(self):
        marker = f'          python3 {review.DIRECTORY}/integration.py --accepted-script docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py\n'.encode()
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()



    def test_accepted_para11_runtime_remains_exact(self):
        receipt = review.load_contract()
        with self.altered_bytes('app/src/main/assets/easy-hindi/010.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para11_native_transition_remains_exact(self):
        receipt = review.load_contract()
        path = 'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json'
        with self.altered_bytes(path, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_accepted_para11_metadata_cannot_change(self):
        original = review.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            if path in (review.MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'):
                data = json.loads(raw)
                data['paraElevenFreshReview']['wordCount'] += 1
                return json.dumps(data, ensure_ascii=False).encode()
            return raw
        with patch.object(review, 'safe_bytes', side_effect=read):
            with self.assertRaisesRegex(ValueError, 'Unrelated metadata changed: paraElevenFreshReview'):
                review.verify_metadata(self.helper)

    def test_accepted_para11_native_method_cannot_change(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['paraElevenFreshIndividualMeaningsAndNotesAtBothWidths']
        changed = body.replace('verifyReviewedWordMeanings(', 'skippedWordMeanings(')
        self.assertNotEqual(body, changed)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body.encode(), changed.encode(), 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native(self.helper)

    def test_incoming_para11_flags_are_forwarded_without_reinterpretation(self):
        variants = [
            ['--verify-current-only'],
            ['--accepted-baseline', '/tmp/accepted-para11-custom'],
            ['--accepted-script', 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09/test_integration.py'],
            ['--para10-test', 'test_integration.py'],
        ]
        for forwarded in variants:
            with self.subTest(forwarded=forwarded):
                self.assertEqual(self.invoke_stubbed(forwarded),
                                 [sys.executable, '-B', str(self.snapshot / review.PREVIOUS / 'integration.py'), *forwarded])

    def test_accepted_para11_direct_routes_cannot_be_dropped(self):
        for name in ('verify.py', 'test_review.py', 'test_integration.py'):
            with self.subTest(name=name):
                marker = f'          python3 {review.DIRECTORY}/integration.py --para11-test {name}\n'.encode()
                self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
                with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
                    with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                        review.verify_workflow()

    def test_accepted_live_para10_semantic_route_cannot_be_dropped(self):
        marker = b'          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs beyond exact'):
                review.verify_workflow()

    def test_accepted_para11_production_continuation_cannot_be_removed(self):
        receipt = review.load_contract()
        marker = b'|| surah == 9 && ayah == 118 || surah == 10 && ayah == 105'
        self.assertEqual(review.safe_bytes(review.ROOT, review.LINKED_READER).count(marker), 1)
        with self.altered_bytes(review.LINKED_READER, lambda raw: raw.replace(marker, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                review.verify_files(receipt)



if __name__ == '__main__':
    unittest.main()
