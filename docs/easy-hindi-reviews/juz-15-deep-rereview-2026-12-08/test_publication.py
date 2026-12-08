#!/usr/bin/env python3
"""Adversarial tests for the exact original Para 15 rereview publication.

Private fixture receipts can be repinned to test scope checks independently of
their cryptographic envelope. The authenticated sibling archive supplies the
original fixture after integration; the separate concurrent tests check live data.
"""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import para15_rereview_publication as publication
from para15_rereview_integration import archive as integrated_archive, version_inputs


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


class Para15RereviewPublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_directory = tempfile.TemporaryDirectory()
        cls.fixture = Path(cls.fixture_directory.name)
        paths = set(publication.FILES + publication.IMMUTABLE_FILES)
        paths.update(str(publication.DIRECTORY / name) for name in
                     ('baseline-inputs.json.gz', 'publication-transition.json'))
        original = version_inputs(integrated_archive(ROOT), 'para15')
        for path in paths:
            destination = cls.fixture / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if path in original:
                destination.write_bytes(original[path])
            else:
                shutil.copyfile(ROOT / path, destination)

    @classmethod
    def tearDownClass(cls):
        cls.fixture_directory.cleanup()

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.repo = Path(self.directory.name)
        shutil.copytree(self.fixture, self.repo, dirs_exist_ok=True)
        self.pin = publication.TRANSITION_SHA256

    def verify(self):
        with patch.object(publication, 'TRANSITION_SHA256', self.pin):
            return publication._verified_original_publication(self.repo)

    def edit_receipt(self, edit, repin=True):
        path = self.repo / publication.DIRECTORY / 'publication-transition.json'
        receipt = json.loads(path.read_bytes())
        edit(receipt)
        raw = encoded(receipt)
        path.write_bytes(raw)
        if repin:
            self.pin = publication.sha(raw)

    def repin_content(self, path, current, changed_refs=None):
        raw = encoded(current)
        (self.repo / path).write_bytes(raw)

        def change(receipt):
            entry = receipt['files'][path]
            entry['afterSha256'] = publication.sha(raw)
            if changed_refs is not None:
                entry['changedRefs'] = changed_refs

        self.edit_receipt(change)

    def test_exact_current_publication_succeeds(self):
        result = self.verify()
        self.assertEqual(set(publication.FILES), set(result['files']))
        self.assertEqual(165, len(result['beforeNativeMethods']))
        self.assertEqual(169, len(result['nativeMethods']))
        self.assertTrue(set(result['beforeNativeMethods']).issubset(result['nativeMethods']))

    def test_changed_source_export_and_runtime_are_rejected(self):
        for path in publication.CONTENT_FILES:
            with self.subTest(path=path):
                current = self.repo / path
                current.write_bytes(current.read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'Exact current rereview identity'):
                    self.verify()
                shutil.copyfile(self.fixture / path, current)

    def test_changed_reader_body_is_rejected(self):
        path = self.repo / publication.READER
        original = path.read_text()
        first = publication.native_methods(original.encode())[0]
        opening = original.index('{', original.index('public void ' + first + '(')) + 1
        path.write_text(original[:opening] + '\nthrow new AssertionError("Unreviewed method edit");'
                        + original[opening:])
        self.assertEqual(publication.native_methods(original.encode()),
                         publication.native_methods(path.read_bytes()))
        with self.assertRaisesRegex(ValueError, 'Exact current rereview identity'):
            self.verify()

    def test_old_method_cannot_be_dropped_even_with_a_repinned_file(self):
        path = self.repo / publication.READER
        original = path.read_text()
        first = publication.native_methods(original.encode())[0]
        path.write_text(original.replace('@Test public void ' + first + '(',
                                         'public void ' + first + '(', 1))
        after = publication.native_methods(path.read_bytes())
        self.assertEqual(168, len(after))

        def change(receipt):
            receipt['files'][publication.READER]['afterSha256'] = publication.sha(path.read_bytes())
            receipt['nativeMethods']['after'] = after

        self.edit_receipt(change)
        with self.assertRaisesRegex(ValueError, 'all prior methods retained'):
            self.verify()

    def test_duplicate_method_name_is_rejected(self):
        raw = (self.repo / publication.READER).read_bytes()
        first = publication.native_methods(raw)[0]
        with self.assertRaisesRegex(ValueError, 'duplicated native method'):
            publication.native_methods(raw + f'\n@Test public void {first}() {{}}\n'.encode())

    def test_para16_source_cannot_change_even_when_receipt_is_repinned(self):
        path = 'source-vault/easy-hindi/surah-018.json'
        current = json.loads((self.repo / path).read_bytes())
        current[74]['fullAyahEasy'] += ' बदला गया'
        baseline = publication.baseline_inputs(self.repo)['files'][path].encode()
        _, old = publication.rows(baseline, path)
        changed = [row['ref'] for row in current if row != old[row['ref']]]
        self.repin_content(path, current, changed)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-15 row changed'):
            self.verify()

    def test_para16_runtime_cannot_change_even_when_receipt_is_repinned(self):
        path = 'app/src/main/assets/easy-hindi/018.json'
        current = json.loads((self.repo / path).read_bytes())
        current['verses']['75']['fullAyahEasy'] += ' बदला गया'
        _, old = publication.rows(publication.baseline_inputs(self.repo)['files'][path].encode(), path)
        changed = [f'18:{number}' for number, row in current['verses'].items()
                   if row != old[f'18:{number}']]
        self.repin_content(path, current, changed)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-15 row changed'):
            self.verify()

    def test_canonical_arabic_word_cannot_change_even_when_receipt_is_repinned(self):
        path = 'data/easy-hindi/017.json'
        current = json.loads((self.repo / path).read_bytes())
        current[0]['clauses'][0]['arTokens'][0]['text'] += 'ا'
        _, old = publication.rows(publication.baseline_inputs(self.repo)['files'][path].encode(), path)
        changed = [row['ref'] for row in current if row != old[row['ref']]]
        self.repin_content(path, current, changed)
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic word identity changed'):
            self.verify()

    def test_unreviewed_row_delta_is_rejected(self):
        path = 'source-vault/easy-hindi/surah-017.json'
        self.edit_receipt(lambda receipt: receipt['files'][path].update(changedRefs=[]))
        with self.assertRaisesRegex(ValueError, 'Exact rereview row delta'):
            self.verify()

    def test_reordered_rows_and_extra_runtime_envelope_are_rejected(self):
        path = 'app/src/main/assets/easy-hindi/018.json'
        before = (self.repo / path).read_bytes()
        current = json.loads(before)
        reordered = copy.deepcopy(current)
        reordered['verses'] = dict(reversed(list(reordered['verses'].items())))
        with self.assertRaisesRegex(ValueError, 'Unchanged canonical row order'):
            publication.validate_content(path, before, encoded(reordered), [])
        current['unreviewedFlag'] = True
        with self.assertRaisesRegex(ValueError, 'Runtime envelope changed'):
            publication.validate_content(path, before, encoded(current), [])

    def test_unrelated_path_cannot_be_added_to_repinned_receipt(self):
        self.edit_receipt(lambda receipt: receipt['files'].update({'unrelated.json': {
            'kind': 'review_integration', 'beforeSha256': '0' * 64, 'afterSha256': '0' * 64}}))
        with self.assertRaisesRegex(ValueError, 'Exact Para 15 rereview ancestry and paths'):
            self.verify()

    def test_wrong_parent_is_rejected(self):
        self.edit_receipt(lambda receipt: receipt.update(baseCommit='0' * 40))
        with self.assertRaisesRegex(ValueError, 'Exact Para 15 rereview ancestry and paths'):
            self.verify()

    def test_wrong_predecessor_is_rejected(self):
        self.edit_receipt(lambda receipt: receipt['files'][publication.READER].update(beforeSha256='0' * 64))
        with self.assertRaisesRegex(ValueError, 'Exact rereview predecessor identity'):
            self.verify()

    def test_wrong_path_kind_is_rejected(self):
        self.edit_receipt(lambda receipt: receipt['files'][publication.READER].update(kind='reviewed_content'))
        with self.assertRaisesRegex(ValueError, 'Exact permitted metadata/review kind'):
            self.verify()

    def test_modified_receipt_is_rejected_without_repinning(self):
        self.edit_receipt(lambda receipt: receipt.update(baseCommit='0' * 40), repin=False)
        with self.assertRaisesRegex(ValueError, 'Pinned Para 15 rereview publication receipt'):
            self.verify()

    def test_modified_baseline_archive_is_rejected(self):
        path = self.repo / publication.DIRECTORY / 'baseline-inputs.json.gz'
        path.write_bytes(path.read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'Pinned Para 15 rereview baseline archive'):
            self.verify()

    def test_canonical_text_and_prior_publication_module_remain_immutable(self):
        for name in publication.IMMUTABLE_FILES:
            with self.subTest(path=name):
                path = self.repo / name
                path.write_bytes(path.read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'Immutable Arabic/prior publication changed'):
                    self.verify()
                shutil.copyfile(self.fixture / name, path)

    def test_digest_transition_rejects_a_different_predecessor(self):
        path = publication.READER
        with patch.object(publication, 'TRANSITION_SHA256', self.pin):
            self.assertEqual('0' * 64, publication._original_published_digest(path, '0' * 64, self.repo))
            before = publication.transition(self.repo)['files'][path]['beforeSha256']
            self.assertEqual(publication.sha((self.repo / path).read_bytes()),
                             publication._original_published_digest(path, before, self.repo))


if __name__ == '__main__':
    unittest.main()
