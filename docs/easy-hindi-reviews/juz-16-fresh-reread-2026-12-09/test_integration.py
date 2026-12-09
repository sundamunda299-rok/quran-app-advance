#!/usr/bin/env python3
"""Corruption and routing controls for the fresh Para 16 publication boundary."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import integration as review


class ReplayRouting(unittest.TestCase):
    def test_existing_parent_test_option_is_forwarded_without_interception(self):
        args, forwarded = review.parse_arguments(['--parent-test', 'test_integration.py'])
        self.assertFalse(args.parent_review_test)
        self.assertEqual(forwarded, ['--parent-test', 'test_integration.py'])
        command = review.replay_command(Path('/tmp/exact-accepted'), forwarded)
        self.assertEqual(command[-2:], forwarded)
        self.assertEqual(command[2], '/tmp/exact-accepted/' + review.PREVIOUS + '/integration.py')

    def test_all_historical_snapshot_parameters_are_forwarded_verbatim(self):
        original = ['--replay-accepted', '/tmp/old19', '--prior-accepted-snapshot', '/tmp/old23',
                    '--accepted-publication-snapshot', '/tmp/old24', '--publication-checks',
                    '--replay-parent', 'para26', '--main-snapshot', '/tmp/accepted-main']
        _, forwarded = review.parse_arguments(original)
        self.assertEqual(review.replay_command('/tmp/exact-accepted', forwarded)[3:], original)

    def test_current_only_cannot_discard_a_requested_parent_gate(self):
        with self.assertRaisesRegex(ValueError, 'cannot skip'):
            review.parse_arguments(['--current-only', '--parent-test', 'test_verification.py'])

    def test_parent_review_test_cannot_swallow_a_historical_replay(self):
        with self.assertRaisesRegex(ValueError, 'cannot replace'):
            review.parse_arguments(['--parent-review-test', '--replay-parent', 'main'])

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
                      if new_prefix in line and '--parent-review-test' not in line]
        self.assertEqual(new_routes, old_routes)
        self.assertEqual(len(new_routes), 8)
        self.assertIn('parent: [main, para26]', after)
        self.assertIn('juz-16-fresh-reread-2026-12-09/test_review.py', after)
        self.assertEqual(after.count('Prepare accepted main before fresh Para 16'), 2)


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
        self.assertEqual(result['preservedOutsideScopeRows'], 222)
        self.assertEqual(result['preservedAcceptedFiles'], review.BASELINE_FILE_COUNT)
        self.assertEqual(result['liveSemanticVerification'], 'PASS')

    def test_unrelated_accepted_source_cannot_change(self):
        with self.patched_bytes('source-vault/easy-hindi/surah-023.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(self.receipt)

    def test_old_kahf_row_cannot_change_even_inside_an_allowed_file(self):
        def altered(raw):
            rows = json.loads(raw)
            rows[0]['teacherSummary'] += ' OUTSIDE PARA 16'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('source-vault/easy-hindi/surah-018.json', altered):
            with self.assertRaisesRegex(ValueError, 'Outside Para 16 row changed'):
                review.verify_scoped_rows()

    def test_earlier_kahf_runtime_row_is_also_preserved(self):
        def altered(raw):
            rows = json.loads(raw)
            rows['verses']['74']['teacherSummary'] += ' OUTSIDE PARA 16'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_bytes('app/src/main/assets/easy-hindi/018.json', altered):
            with self.assertRaisesRegex(ValueError, 'Outside Para 16 row changed'):
                review.verify_scoped_rows()

    def test_tampered_receipt_is_rejected(self):
        with self.patched_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_sealed_review_evidence_cannot_change(self):
        with self.patched_bytes(review.MIGRATIONS, lambda raw: raw + b' '):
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

    def test_new_fixture_input_cannot_be_omitted(self):
        with self.patched_bytes(review.RUNNER, lambda raw: raw.replace(review.MIGRATIONS.encode(), b'unrecorded-migration.json')):
            with self.assertRaisesRegex(ValueError, 'recording is incomplete'):
                review.verify_input_recording()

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
