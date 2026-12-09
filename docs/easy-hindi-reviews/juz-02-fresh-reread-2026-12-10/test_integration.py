#!/usr/bin/env python3
"""Negative controls for the current Para 2 publication/replay boundary.

Mutations are injected into reads in memory. Neither accepted history nor the
shared working tree is edited to test rejection paths.
"""
from __future__ import annotations
import copy
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('para2_integration_under_test', HERE / 'integration.py')
I = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = I
SPEC.loader.exec_module(I)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


class PublicationBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = I.load_contract()
        cls.helper = I.module('para2_negative_control_helpers', I.ROOT / I.HELPER)

    def replaced_read(self, changes):
        actual = I.safe_bytes

        def read(root, relative, mode=None):
            raw = actual(root, relative, mode)
            return changes.get(relative, raw)

        return patch.object(I, 'safe_bytes', side_effect=read)

    def test_live_publication_passes_with_all_accepted_methods(self):
        result = I.verify()
        self.assertEqual('PASS', result['status'])
        self.assertEqual(3919, result['preservedAcceptedFiles'])
        self.assertEqual(321, result['native']['preservedMethods'])
        self.assertEqual(325, result['native']['currentMethods'])
        self.assertEqual(54, result['retainedOfflineCommands'])
        self.assertEqual(525, result['scope']['preservedOtherRows'])
        self.assertEqual(0, result['historicalReadingCreditForCurrentRows'])

    def test_unrelated_accepted_bytes_cannot_change(self):
        path = 'tools/validate_easy_hindi.py'
        with self.replaced_read({path: I.safe_bytes(I.ROOT, path) + b'\n# mutation\n'}):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify_files(self.receipt)

    def test_reviewed_successor_cannot_be_silently_replaced(self):
        with self.replaced_read({I.SOURCE: I.safe_bytes(I.ROOT, I.SOURCE) + b' '}):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                I.verify_files(self.receipt)

    def test_new_semantic_evidence_is_sealed(self):
        path = I.DIRECTORY + '/native-literal-cases.json'
        with self.replaced_read({path: I.safe_bytes(I.ROOT, path) + b' '}):
            with self.assertRaisesRegex(ValueError, 'Current review evidence changed'):
                I.verify_files(self.receipt)

    def test_publication_receipt_cannot_be_rewritten(self):
        altered = copy.deepcopy(self.receipt)
        altered['successors'][I.SOURCE]['after'] = 'f' * 64
        with self.replaced_read({I.CONTRACT: encoded(altered)}):
            with self.assertRaisesRegex(ValueError, 'Publication receipt changed'):
                I.load_contract()

    def test_control_code_itself_is_sealed(self):
        raw = I.safe_bytes(I.ROOT, I.SELF)
        with self.replaced_read({I.SELF: raw + b'\n# unreviewed control change\n'}):
            with self.assertRaisesRegex(ValueError, 'Publication control changed'):
                I.load_contract()

    def test_neighboring_para_row_cannot_change(self):
        rows = I.read_json(I.safe_bytes(I.ROOT, I.SOURCE))
        rows[140]['fullAyahEasy'] += ' अतिरिक्त'
        with self.replaced_read({I.SOURCE: encoded(rows)}):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed: 2:141'):
                I.verify_scope()

    def test_missing_or_reordered_ayah_cannot_hide(self):
        rows = I.read_json(I.safe_bytes(I.ROOT, I.EXPORT))
        for changed in (rows[:-1], [rows[1], rows[0], *rows[2:]]):
            with self.subTest(kind='missing' if len(changed) != len(rows) else 'reordered'):
                with self.replaced_read({I.EXPORT: encoded(changed)}):
                    with self.assertRaisesRegex(ValueError, 'Baqarah ayah inventory changed'):
                        I.verify_scope()

    def test_existing_review_metadata_cannot_be_removed(self):
        manifest = I.read_json(I.safe_bytes(I.ROOT, I.MANIFEST))
        key = next(key for key in manifest if key.endswith('Review') and key != I.META_FIELD)
        del manifest[key]
        with self.replaced_read({I.MANIFEST: encoded(manifest), I.ASSET_MANIFEST: encoded(manifest)}):
            with self.assertRaisesRegex(ValueError, 'manifest fields added or removed'):
                I.verify_metadata(self.helper)

    def test_native_method_cannot_be_removed(self):
        raw = I.safe_bytes(I.ROOT, I.NATIVE)
        methods, _ = self.helper.native_methods(raw)
        name = 'productionTapsForEveryJuzTwoWord'
        altered = raw.replace(methods[name].encode(), b'', 1)
        with self.replaced_read({I.NATIVE: altered}):
            with self.assertRaisesRegex(ValueError, 'Native method inventory differs'):
                I.verify_native(self.helper)

    def test_old_native_assertion_cannot_be_weakened(self):
        raw = I.safe_bytes(I.ROOT, I.NATIVE)
        methods, _ = self.helper.native_methods(raw)
        name = 'paraTwoWordReviewIndependentReverseTargetsAtBothWidths'
        altered = raw.replace(methods[name].encode(),
                              methods[name].replace('verifyReviewedReverseTargets', 'verifyReviewedLiteralTargets').encode(), 1)
        with self.replaced_read({I.NATIVE: altered}):
            with self.assertRaisesRegex(ValueError, 'Accepted native method changed'):
                I.verify_native(self.helper)

    def test_all_historical_scripts_and_arguments_are_retained(self):
        text = I.expected_workflow().decode()
        observed = []
        pattern = re.compile(r'          python3 ' + re.escape(I.SELF)
                             + r' --accepted-script (docs/\S+\.py) --(.*)')
        for line in text.splitlines():
            match = pattern.fullmatch(line)
            if match:
                observed.append((match[1], match[2]))
        self.assertEqual(I.replay_commands(), observed)
        self.assertEqual(54, len(observed))
        self.assertEqual(2, text.count('name: Prepare accepted main before the fresh Para 2 reread'))
        self.assertIn('python3 tools/build_easy_hindi.py', text)
        self.assertIn('python3 tools/validate_easy_hindi.py', text)

    def test_same_live_checkout_cannot_masquerade_as_accepted_history(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            I.authenticate_snapshot(I.ROOT)

    def test_redirected_and_traversal_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para2-boundary-') as directory:
            root = Path(directory)
            (root / 'real.json').write_text('{}')
            (root / 'link.json').symlink_to(root / 'real.json')
            with self.assertRaisesRegex(ValueError, 'redirected'):
                I.safe_bytes(root, 'link.json')
            with self.assertRaisesRegex(ValueError, 'Unsafe review path'):
                I.safe_bytes(root, '../real.json')


if __name__ == '__main__':
    unittest.main(verbosity=2)
