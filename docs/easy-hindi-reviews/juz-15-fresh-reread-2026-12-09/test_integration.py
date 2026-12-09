#!/usr/bin/env python3
"""Corruption and routing controls for the fresh Para 15 publication boundary."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import integration as review


class ReplayRouting(unittest.TestCase):
    def test_existing_parent_test_option_is_forwarded_without_interception(self):
        args, forwarded = review.parse_arguments(['--parent-test', 'test_integration.py'])
        self.assertFalse(args.accepted_review_test)
        self.assertFalse(args.accepted_integration_test)
        self.assertEqual(forwarded, ['--parent-test', 'test_integration.py'])
        command = review.replay_command(Path('/tmp/exact-accepted'), forwarded)
        self.assertEqual(command[-2:], forwarded)
        self.assertEqual(command[2], '/tmp/exact-accepted/' + review.PREVIOUS + '/integration.py')

    def test_existing_parent_review_test_is_not_replaced_by_the_new_parent(self):
        args, forwarded = review.parse_arguments(['--parent-review-test'])
        self.assertFalse(args.accepted_review_test)
        self.assertEqual(forwarded, ['--parent-review-test'])
        self.assertEqual(review.replay_command('/tmp/exact-accepted', forwarded)[3:], forwarded)

    def test_existing_baseline_snapshot_keeps_its_original_owner(self):
        args, forwarded = review.parse_arguments(['--baseline-snapshot', '/tmp/para16-parent'])
        self.assertNotEqual(args.para15_fresh_baseline_snapshot, Path('/tmp/para16-parent'))
        self.assertEqual(forwarded, ['--baseline-snapshot', '/tmp/para16-parent'])

    def test_existing_accepted_test_keeps_its_immediate_predecessor(self):
        _, forwarded = review.parse_arguments(['--accepted-test', 'test_review.py'])
        self.assertEqual(forwarded, ['--accepted-test', 'test_review.py'])
        self.assertEqual(review.replay_command('/tmp/exact-accepted', forwarded)[3:], forwarded)

    def test_all_historical_snapshot_parameters_are_forwarded_verbatim(self):
        original = ['--replay-accepted', '/tmp/old19', '--prior-accepted-snapshot', '/tmp/old23',
                    '--accepted-publication-snapshot', '/tmp/old24', '--publication-checks',
                    '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main']
        _, forwarded = review.parse_arguments(original)
        self.assertEqual(review.replay_command('/tmp/exact-accepted', forwarded)[3:], original)

    def test_dedicated_parent_scripts_run_in_the_accepted_snapshot(self):
        review_command = review.replay_command('/tmp/exact-accepted', [], accepted_review_test=True)
        integration_command = review.replay_command('/tmp/exact-accepted', [], accepted_integration_test=True)
        verification_command = review.replay_command('/tmp/exact-accepted', [], accepted_verify=True)
        self.assertEqual(review_command[2], '/tmp/exact-accepted/' + review.PREVIOUS + '/test_review.py')
        self.assertEqual(integration_command[2], '/tmp/exact-accepted/' + review.PREVIOUS + '/test_integration.py')
        self.assertEqual(verification_command[2], '/tmp/exact-accepted/' + review.PREVIOUS + '/verify.py')
        self.assertEqual(len(review_command), 3)
        self.assertEqual(len(integration_command), 3)

    def test_current_only_cannot_discard_a_requested_parent_gate(self):
        for option in ('--parent-review-test', '--accepted-review-test', '--accepted-integration-test', '--accepted-verify'):
            with self.subTest(option=option), self.assertRaisesRegex(ValueError, 'cannot skip'):
                review.parse_arguments(['--current-only', option])

    def test_accepted_tests_cannot_swallow_a_historical_replay(self):
        for option in ('--accepted-review-test', '--accepted-integration-test', '--accepted-verify'):
            with self.subTest(option=option), self.assertRaisesRegex(ValueError, 'cannot replace'):
                review.parse_arguments([option, '--replay-parent', 'main'])

    def test_only_one_immediate_parent_test_can_be_selected(self):
        with self.assertRaisesRegex(ValueError, 'Select one'):
            review.parse_arguments(['--accepted-review-test', '--accepted-integration-test'])

    def test_refresh_cannot_replace_a_requested_replay(self):
        with self.assertRaisesRegex(ValueError, 'cannot replace'):
            review.parse_arguments(['--refresh-publication', '--replay-parent', 'main'])

    def test_workflow_derivation_retains_every_existing_route(self):
        before = review.original(review.WORKFLOW).decode()
        after = review.expected_workflow().decode()
        old_prefix = 'python3 ' + review.PREVIOUS + '/integration.py'
        new_prefix = 'python3 ' + review.DIRECTORY + '/integration.py'
        old_routes = [line.split(old_prefix, 1)[1] for line in before.splitlines() if old_prefix in line]
        new_routes = [line.split(new_prefix, 1)[1] for line in after.splitlines()
                      if new_prefix in line and '--accepted-review-test' not in line
                      and '--accepted-integration-test' not in line and '--accepted-verify' not in line]
        self.assertEqual(new_routes, old_routes)
        self.assertEqual(len(new_routes), 11)
        self.assertIn(' --parent-review-test', new_routes)
        self.assertIn('parent: [main, para26]', after)
        self.assertEqual(after.count('Prepare accepted main before the fresh Para 15 rereview'), 2)
        self.assertEqual(after.count('Prepare accepted main before the Para 15 reread'), 2)
        self.assertEqual(after.count('Prepare accepted main before fresh Para 16'), 2)
        self.assertEqual(after.count(new_prefix + ' --accepted-review-test'), 1)
        self.assertEqual(after.count(new_prefix + ' --accepted-integration-test'), 1)
        self.assertEqual(after.count(new_prefix + ' --accepted-verify'), 1)
        current_verifier = f'          python3 {review.DIRECTORY}/verify.py\n'
        current_semantic_tests = f'          python3 {review.DIRECTORY}/test_review.py\n'
        current_boundary_tests = f'          python3 {review.DIRECTORY}/test_integration.py\n'
        self.assertIn(current_verifier + current_semantic_tests + current_boundary_tests, after)


class PublicationBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = review.load_contract()
        cls.helper = review.accepted_helper()

    def patched_bytes(self, relative, transform):
        original = review.safe_bytes
        def altered(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == relative else raw
        return patch.object(review, 'safe_bytes', side_effect=altered)

    def test_final_publication_and_live_semantics(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['preservedOutsideScopeRows'], 108)
        self.assertEqual(result['preservedAcceptedFiles'], review.BASELINE_FILE_COUNT)
        self.assertEqual(result['baselineNativeMethods'], 280)
        self.assertEqual(result['preservedNativeMethods'], 279)
        self.assertEqual(result['reviewedNativeMethodSuccessors'], ['juzFifteenExactSuppliedTextKeepsSelectionAndPinState'])
        self.assertEqual(result['liveSemanticVerification'], 'PASS')

    def test_unrelated_accepted_source_cannot_change(self):
        with self.patched_bytes('source-vault/easy-hindi/surah-023.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(self.receipt)

    def test_previous_publication_control_cannot_change(self):
        with self.patched_bytes(review.PREVIOUS + '/integration.py', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(self.receipt)

    def test_first_para16_kahf_source_row_cannot_change_inside_allowed_file(self):
        def altered(raw):
            rows = json.loads(raw)
            rows[74]['teacherSummary'] += ' OUTSIDE PARA 15'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('source-vault/easy-hindi/surah-018.json', altered):
            with self.assertRaisesRegex(ValueError, 'Outside Para 15 row changed'):
                review.verify_scoped_rows()

    def test_final_kahf_runtime_row_is_also_preserved(self):
        def altered(raw):
            rows = json.loads(raw)
            rows['verses']['110']['teacherSummary'] += ' OUTSIDE PARA 15'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('app/src/main/assets/easy-hindi/018.json', altered):
            with self.assertRaisesRegex(ValueError, 'Outside Para 15 row changed'):
                review.verify_scoped_rows()

    def test_para16_kahf_export_row_is_also_preserved(self):
        def altered(raw):
            rows = json.loads(raw)
            rows[85]['teacherSummary'] += ' OUTSIDE PARA 15'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('data/easy-hindi/018.json', altered):
            with self.assertRaisesRegex(ValueError, 'Outside Para 15 row changed'):
                review.verify_scoped_rows()

    def test_runtime_header_cannot_be_changed_by_a_scoped_edit(self):
        def altered(raw):
            rows = json.loads(raw)
            rows['format'] += 1
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('app/src/main/assets/easy-hindi/017.json', altered):
            with self.assertRaisesRegex(ValueError, 'runtime format metadata changed'):
                review.verify_scoped_rows()

    def test_tampered_receipt_is_rejected(self):
        with self.patched_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_sealed_neutral_exception_evidence_cannot_change(self):
        with self.patched_bytes(review.NEUTRAL_CASES, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'Review evidence changed'):
                review.verify_files(self.receipt)

    def test_builder_logic_cannot_hide_in_a_metadata_publication(self):
        def altered(raw):
            old = b'def expanded(row, arabic):'
            self.assertIn(old, raw)
            return raw.replace(old, b'def expanded(row, arabic, changed=False):', 1)
        with self.patched_bytes(review.BUILDER, altered):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed'):
                review.verify_metadata(self.helper)

    def test_an_existing_native_test_cannot_be_removed(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values())).encode()
        with self.patched_bytes(review.NATIVE, lambda raw: raw.replace(body, b'', 1)):
            with self.assertRaisesRegex(ValueError, 'retain every accepted native method'):
                review.verify_native_preservation(self.helper)

    def test_an_existing_native_test_cannot_be_rewritten(self):
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = next(iter(methods.values())).encode()
        changed = body.replace(b'{', b'{ throw new AssertionError("changed accepted test");', 1)
        with self.patched_bytes(review.NATIVE, lambda raw: raw.replace(body, changed, 1)):
            with self.assertRaisesRegex(ValueError, 'accepted native test body changed'):
                review.verify_native_preservation(self.helper)

    def test_neutral_count_successor_cannot_change_other_statements(self):
        methods, _ = self.helper.native_methods(review.safe_bytes(review.ROOT, review.NATIVE))
        body = methods[review.NATIVE_COUNT_METHOD].encode()
        changed = body.replace(b'{', b'{ throw new AssertionError("unreviewed successor");', 1)
        with self.patched_bytes(review.NATIVE, lambda raw: raw.replace(body, changed, 1)):
            with self.assertRaisesRegex(ValueError, 'beyond the exact reviewed neutral count'):
                review.verify_native_preservation(self.helper)

    def test_neutral_count_successor_cannot_claim_another_predecessor(self):
        def altered(raw):
            record = json.loads(raw)
            record['methodSuccessors'][0]['beforeSha256'] = '0' * 64
            return json.dumps(record).encode()
        with self.patched_bytes(review.NATIVE_TRANSITIONS, altered):
            with self.assertRaisesRegex(ValueError, 'Native count predecessor differs'):
                review.verify_native_preservation(self.helper)

    def test_new_recorded_source_input_cannot_be_omitted(self):
        with self.patched_bytes(review.RUNNER, lambda raw: raw.replace(b'source-vault/easy-hindi/surah-017.json', b'unrecorded-source.json')):
            with self.assertRaisesRegex(ValueError, 'recording is incomplete'):
                review.verify_input_recording()

    def test_runner_control_change_cannot_hide_as_a_new_input(self):
        with self.patched_bytes(review.RUNNER, lambda raw: raw.replace(b'def input_hashes(repo, work):', b'def input_hashes(repo, work, unchecked=False):')):
            with self.assertRaisesRegex(ValueError, 'beyond new required inputs'):
                review.verify_input_recording()

    def test_unrelated_progress_entry_cannot_be_rewritten(self):
        def altered(raw):
            progress = json.loads(raw)
            progress['surahs'][0]['alignmentGroups'] += 1
            return json.dumps(progress).encode()
        with self.patched_bytes(review.PROGRESS, altered):
            with self.assertRaisesRegex(ValueError, 'Progress changed beyond'):
                review.verify_progress()

    def test_legacy_workflow_route_cannot_be_removed(self):
        with self.patched_bytes(review.WORKFLOW, lambda raw: raw.replace(b'--replay-parent', b'--removed-parent', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs'):
                review.verify_workflow()

    def test_failing_live_semantics_cannot_pass_through_publication(self):
        with patch.object(review, 'run_live_semantics', side_effect=ValueError('live semantic failure')):
            with self.assertRaisesRegex(ValueError, 'live semantic failure'):
                review.verify()


if __name__ == '__main__':
    unittest.main()
