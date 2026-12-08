#!/usr/bin/env python3
"""In-memory negative controls for the two authenticated publication trees."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import verify_integration as V


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = V.verify()
        cls.native = (V.ROOT / V.NATIVE).read_bytes()
        cls.methods, _ = V.native_methods(cls.native)
        cls.manifest = V.load_json((V.ROOT / 'data/easy-hindi/manifest.json').read_bytes())

    def rejects(self, path, raw, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            V.verify_file(path, raw)

    def rejects_metadata(self, metadata):
        self.rejects('data/easy-hindi/manifest.json', json.dumps(metadata).encode(), 'Integrated manifest')

    def test_complete_integrated_publication(self):
        self.assertEqual((self.report['nativeMethods'], self.report['exactChangedPara28Ayahs']), (211, 16))

    def test_wrong_authenticated_tree_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Authenticated Git tree'):
            V.authenticate(V.MAIN, V.TREES[V.REVIEW])

    def test_para29_source_runtime_export_cannot_roll_back(self):
        for path in ('source-vault/easy-hindi/surah-074.json', 'data/easy-hindi/074.json',
                     'app/src/main/assets/easy-hindi/074.json'):
            with self.subTest(path=path):
                self.rejects(path, V.original(V.BASE, path), 'Authenticated publication')

    def test_para28_source_cannot_roll_back(self):
        path = 'source-vault/easy-hindi/surah-062.json'
        self.rejects(path, V.original(V.BASE, path), 'Authenticated publication')

    def test_para29_fixtures_and_reports_stay_exact(self):
        for path in ('docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json',
                     'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/reading-ledger.json'):
            with self.subTest(path=path):
                self.rejects(path, b'[]\n', 'Authenticated publication')

    def test_canonical_arabic_cannot_change(self):
        path = 'source-vault/tanzil/quran-uthmani.txt'
        original = V.original(V.MAIN, path)
        altered = original.replace('ب'.encode(), 'ت'.encode(), 1)
        self.assertNotEqual(original, altered)
        self.rejects(path, altered, 'Authenticated publication')

    def test_accepted_para29_native_method_cannot_disappear(self):
        name = 'paraTwentyNineLineReviewClausesKeepBoundariesAndVisibleNotes'
        self.rejects(V.NATIVE, self.native.replace(self.methods[name].encode(), b'', 1), 'Accepted native methods')

    def test_accepted_native_assertion_cannot_weaken(self):
        name = 'paraTwentyNineLineReviewLiteralTargetsAtBothWidths'
        replacement = self.methods[name].replace('29, 29', '28, 29')
        self.assertNotEqual(replacement, self.methods[name])
        self.rejects(V.NATIVE, self.native.replace(self.methods[name].encode(), replacement.encode(), 1),
                     'Accepted native methods')

    def test_native_shared_helpers_cannot_lose_para29_improvements(self):
        replacement = self.native.replace(b'paraTwentyFour || paraTwentyEight || paraTwentyNine',
                                          b'paraTwentyFour || paraTwentyEight', 1)
        self.assertNotEqual(replacement, self.native)
        self.rejects(V.NATIVE, replacement, 'combined native helpers')

    def test_continuation_cannot_revert_to_four_fragments(self):
        accepted, _ = V.native_methods(V.original(V.MAIN, V.NATIVE))
        replacement = self.native.replace(self.methods[V.NEW_CONTINUATION].encode(),
                                          accepted[V.OLD_CONTINUATION].encode(), 1)
        self.rejects(V.NATIVE, replacement, 'Accepted native methods')

    def test_para29_receipt_status_and_latest_history_cannot_disappear(self):
        for key in ('paraTwentyNineLineReview', 'priorJuzTwentyNineLineReviewAudit', 'reviewStatus'):
            with self.subTest(key=key):
                metadata = copy.deepcopy(self.manifest)
                del metadata[key]
                self.rejects_metadata(metadata)

    def test_duplicate_metadata_keys_are_rejected(self):
        raw = json.dumps(self.manifest).encode().replace(b'{', b'{"version":"1.3.68",', 1)
        self.rejects('data/easy-hindi/manifest.json', raw, 'Duplicate JSON metadata key')
        raw = (V.ROOT / V.BUILDER).read_bytes()
        raw = raw.replace(b"'version': '1.3.68',", b"'version': '1.3.68', 'version': '1.3.68',", 1)
        self.rejects(V.BUILDER, raw, 'Duplicate Python metadata key')

    def test_builder_logic_cannot_change(self):
        self.rejects(V.BUILDER, (V.ROOT / V.BUILDER).read_bytes() + b'\nUNREVIEWED = True\n',
                     'builder logic')

    def test_old_workflow_gate_cannot_be_removed(self):
        raw = (V.ROOT / V.WORKFLOW).read_bytes()
        replacement = raw.replace(b'          python3 tools/test_easy_hindi_validation.py\n', b'', 1)
        self.assertNotEqual(raw, replacement)
        self.rejects(V.WORKFLOW, replacement, 'workflow or inherited gates')

    def test_semantic_gate_cannot_change_with_the_edition(self):
        raw = (V.ROOT / V.VERIFY_REVIEW).read_bytes()
        self.rejects(V.VERIFY_REVIEW, raw.replace(b"'literal': 27", b"'literal': 26", 1),
                     'semantic gate changed')

    def test_generated_sqlite_exception_requires_real_digest(self):
        metadata = V.load_json(V.original(V.MAIN, V.CONTENT_MANIFEST))
        with tempfile.TemporaryDirectory() as temporary:
            database = Path(temporary) / 'app/src/main/assets/quran.sqlite'
            database.parent.mkdir(parents=True)
            database.write_bytes(b'isolated SQLite digest control\n')
            metadata['sqlite_sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'generated Quran SQLite manifest'):
                V.verify_file(V.CONTENT_MANIFEST, json.dumps(metadata).encode(), root=temporary)
            metadata['sqlite_sha256'] = hashlib.sha256(database.read_bytes()).hexdigest()
            V.verify_file(V.CONTENT_MANIFEST, json.dumps(metadata).encode(), root=temporary)
            key = next(key for key in metadata if key != 'sqlite_sha256')
            metadata[key] = 'unreviewed metadata change'
            with self.assertRaisesRegex(ValueError, 'generated Quran SQLite manifest'):
                V.verify_file(V.CONTENT_MANIFEST, json.dumps(metadata).encode(), root=temporary)


if __name__ == '__main__':
    unittest.main()
