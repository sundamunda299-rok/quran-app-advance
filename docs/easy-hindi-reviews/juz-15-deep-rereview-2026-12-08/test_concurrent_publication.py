#!/usr/bin/env python3
"""Negative controls for Para 15 and the exact published Para 16/17/14 succession.

All mutations exist only in private in-memory byte overlays. Republishing a
private receipt exercises structural guards without changing production pins.
"""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import para15_rereview_integration as publication


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


class ConcurrentPara15Para16PublicationTests(unittest.TestCase):
    def setUp(self):
        self.original_read = Path.read_bytes
        self.reset()

    def reset(self):
        self.overrides = {}
        self.pin = publication.TRANSITION_SHA256
        self.receipt = publication.transition(ROOT)

    def verify(self, function=None):
        def read_bytes(path):
            return self.overrides[path] if path in self.overrides else self.original_read(path)
        with patch.object(publication, 'TRANSITION_SHA256', self.pin), \
                patch.object(Path, 'read_bytes', read_bytes):
            return (function or publication.verified_publication)(ROOT)

    def repin(self):
        raw = encoded(self.receipt)
        self.overrides[ROOT / publication.DIRECTORY / 'integration-publication.json'] = raw
        self.pin = publication.sha(raw)

    def edit_file(self, path, raw, repin=False):
        self.overrides[ROOT / path] = raw
        if repin:
            self.receipt['files'][path]['afterSha256'] = publication.sha(raw)
            self.repin()

    def edit_row(self, path, ref):
        current = json.loads((ROOT / path).read_bytes())
        row = (current['verses'][ref.split(':')[1]] if isinstance(current, dict)
               else next(row for row in current if row['ref'] == ref))
        row['teacherSummary'] += ' UNREVIEWED ROW EDIT'
        self.edit_file(path, encoded(current), repin=True)

    def test_exact_live_union_succeeds(self):
        result = self.verify()
        self.assertEqual(47, len(result['files']))
        self.assertEqual(621, result['preservedInputs'])
        self.assertEqual(165, len(result['baselineNativeMethods']))
        self.assertEqual(173, len(result['nativeMethods']))

    def test_wrong_sibling_head_is_rejected_even_with_a_repinned_receipt(self):
        for key in ('para15Head', 'para16Head', 'para17Head', 'para14Head'):
            with self.subTest(key=key):
                self.reset()
                self.receipt[key] = '0' * 40
                self.repin()
                with self.assertRaisesRegex(ValueError, 'Exact concurrent publication ancestry'):
                    self.verify()

    def test_wrong_sibling_tree_or_common_parent_is_rejected(self):
        for key in ('para15Tree', 'para16Tree', 'para17Tree', 'para14Tree', 'baseCommit',
                    'para17Parent', 'para14Parent', 'priorIntegrationHead', 'priorIntegrationTree'):
            with self.subTest(key=key):
                self.reset()
                self.receipt[key] = '0' * 40
                self.repin()
                with self.assertRaisesRegex(ValueError, 'Exact concurrent publication ancestry'):
                    self.verify()

    def test_each_predecessor_digest_is_checked(self):
        for side in ('baseline', 'para15', 'para16', 'para17', 'para14'):
            with self.subTest(side=side):
                self.reset()
                self.receipt['files'][publication.READER][side + 'Sha256'] = '0' * 64
                self.repin()
                with self.assertRaisesRegex(ValueError, 'Exact concurrent predecessor'):
                    self.verify()

    def test_extra_or_missing_integration_path_is_rejected(self):
        for adding in (False, True):
            with self.subTest(adding=adding):
                self.reset()
                if adding:
                    self.receipt['files']['unrelated.json'] = {}
                else:
                    self.receipt['files'].pop(publication.READER)
                self.repin()
                with self.assertRaisesRegex(ValueError, 'Exact concurrent publication ancestry'):
                    self.verify()

    def test_all_twenty_four_current_content_files_are_authenticated(self):
        for path in publication.CONTENT_FILES:
            with self.subTest(path=path):
                self.reset()
                self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'Exact current concurrent identity'):
                    self.verify()

    def test_para15_boundary_row_cannot_change_even_with_a_repinned_receipt(self):
        for path in ('source-vault/easy-hindi/surah-018.json', 'data/easy-hindi/018.json',
                     'app/src/main/assets/easy-hindi/018.json'):
            with self.subTest(path=path):
                self.reset()
                self.edit_row(path, '18:74')
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union: 18:74'):
                    self.verify()

    def test_para16_boundary_row_cannot_change_even_with_a_repinned_receipt(self):
        for path in ('source-vault/easy-hindi/surah-018.json', 'data/easy-hindi/018.json',
                     'app/src/main/assets/easy-hindi/018.json'):
            with self.subTest(path=path):
                self.reset()
                self.edit_row(path, '18:75')
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union: 18:75'):
                    self.verify()

    def test_neither_whole_surah18_sibling_can_replace_the_required_union(self):
        path = 'source-vault/easy-hindi/surah-018.json'
        value = publication.archive(ROOT)
        for side in ('para15', 'para16'):
            with self.subTest(side=side):
                self.reset()
                self.edit_file(path, value['files'][path][side].encode(), repin=True)
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union'):
                    self.verify()

    def test_upstream_surahs19_and20_remain_exact_in_every_layer(self):
        for path in publication.CONTENT_FILES:
            surah = int(Path(path).stem.removeprefix('surah-'))
            if surah not in (19, 20):
                continue
            with self.subTest(path=path):
                self.reset()
                self.edit_row(path, f'{surah}:1')
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union'):
                    self.verify()

    def test_published_para17_rows_remain_exact_in_every_layer(self):
        for path in publication.CONTENT_FILES:
            surah = int(Path(path).stem.removeprefix('surah-'))
            if surah not in (21, 22):
                continue
            with self.subTest(path=path):
                self.reset()
                self.edit_row(path, f'{surah}:1')
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union'):
                    self.verify()

    def test_published_para14_rows_remain_exact_in_every_layer(self):
        for path in publication.CONTENT_FILES:
            surah = int(Path(path).stem.removeprefix('surah-'))
            if surah not in (15, 16):
                continue
            with self.subTest(path=path):
                self.reset()
                self.edit_row(path, f'{surah}:1')
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union'):
                    self.verify()

    def test_older_files_cannot_erase_either_later_publication(self):
        archive = publication.archive(ROOT)
        for surah in (15, 16, 21, 22):
            with self.subTest(surah=surah):
                self.reset()
                path = f'source-vault/easy-hindi/surah-{surah:03}.json'
                self.edit_file(path, archive['files'][path]['para16'].encode(), repin=True)
                with self.assertRaisesRegex(ValueError, 'Exact reviewed sibling row union'):
                    self.verify()

    def test_repinning_cannot_change_a_neighboring_para_fixture(self):
        path = publication.PARA17_FIXTURES
        current = json.loads((ROOT / path).read_bytes())
        case = next(case for case in current if not publication.in_para17(case['ref']))
        case['hindi'] += ' UNREVIEWED EXPECTATION'
        self.edit_file(path, encoded(current), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact published Para 17 fixture bytes'):
            self.verify()

    def test_repinning_cannot_weaken_the_stricter_continuation_validator(self):
        path = 'tools/validate_easy_hindi.py'
        raw = (ROOT / path).read_bytes()
        condition = b'isinstance(ref, str) and ref in canonical'
        self.assertEqual(1, raw.count(condition))
        self.edit_file(path, raw.replace(condition, b'True', 1), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact stricter reviewed continuation validator'):
            self.verify()

    def test_repinned_weakened_old_hindi_assertion_is_rejected(self):
        path = publication.HINDI_TESTS
        raw = (ROOT / path).read_bytes()
        self.assertIn(b'self.assertTrue(', raw)
        changed = raw.replace(b'self.assertTrue(', b'self.assertTrue(True or ', 1)
        self.edit_file(path, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact inherited Hindi assertions plus published test insertions'):
            self.verify()

    def test_para17_review_edition_cannot_be_relabelled_as_current_delivery(self):
        path = 'data/easy-hindi/manifest.json'
        current = json.loads((ROOT / path).read_bytes())
        current['paraSeventeenWordReview']['edition'] = current['version']
        self.edit_file(path, encoded(current), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact published Para 17 review metadata'):
            self.verify()

    def test_repinned_weakened_published_continuation_wrapper_is_rejected(self):
        raw = (ROOT / publication.READER).read_bytes()
        body = publication.native_declarations(raw)[publication.PUBLISHED_CONTINUATION_WRAPPER]
        changed = body.replace('{', '{\n        if (true) return;', 1)
        self.edit_file(publication.READER, raw.replace(body.encode(), changed.encode(), 1), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact published strengthened continuation wrapper'):
            self.verify()

    def test_repinned_weakened_para2_semantic_expectation_is_rejected(self):
        path = publication.PARA2_TEST_ADAPTER
        raw = (ROOT / path).read_bytes()
        original = b'Wrong shipped full literal selection: 2:190 w4'
        self.assertEqual(1, raw.count(original))
        changed = raw.replace(original, b'Preserved upstream/review input changed', 1)
        self.edit_file(path, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact original Para 2 controls with isolated successor authentication'):
            self.verify()

    def test_repinned_disabled_para2_live_identity_check_is_rejected(self):
        path = publication.PARA2_TEST_ADAPTER
        raw = (ROOT / path).read_bytes()
        original = b'lambda: REAL_PUBLICATION(ROOT)'
        self.assertEqual(1, raw.count(original))
        changed = raw.replace(original, b'lambda: None', 1)
        self.edit_file(path, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact original Para 2 controls with isolated successor authentication'):
            self.verify()

    def test_unrelated_content_and_both_reading_ledgers_are_preserved(self):
        for path in ('source-vault/easy-hindi/surah-023.json',
                     str(publication.DIRECTORY / 'reading-ledger.json'),
                     str(publication.DIRECTORY / 'reading-receipts/root.json'),
                     str(publication.DIRECTORY / 'reading-receipts/independent.json'),
                     str(publication.SECOND_DIRECTORY / 'reading-ledger.json')):
            with self.subTest(path=path):
                self.reset()
                self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'Preserved upstream/review input changed'):
                    self.verify()

    def test_upstream_publication_modules_cannot_be_edited(self):
        for path in ('tools/para15_publication.py', 'tools/para16_publication.py',
                     'tools/para17_publication.py', 'tools/para14_publication.py'):
            with self.subTest(path=path):
                self.reset()
                self.edit_file(path, (ROOT / path).read_bytes() + b'\n', repin=path in publication.FILES)
                with self.assertRaisesRegex(ValueError, 'Preserved upstream/review input changed|Exact published upstream publication module'):
                    self.verify()

    def test_arbitrary_reader_body_edit_is_rejected(self):
        path = publication.READER
        text = (ROOT / path).read_text()
        first = publication.native_methods(text.encode())[0]
        start = text.index('{', text.index('public void ' + first + '(')) + 1
        changed = text[:start] + '\nthrow new AssertionError("Unreviewed method body");' + text[start:]
        self.assertEqual(publication.native_methods(text.encode()), publication.native_methods(changed.encode()))
        self.edit_file(path, changed.encode())
        with self.assertRaisesRegex(ValueError, 'Exact current concurrent identity'):
            self.verify()

    def test_repinned_weakened_retained_assertion_is_rejected(self):
        raw = (ROOT / publication.READER).read_bytes()
        original = b'assertTrue("An RTL glyph has visual width", finalLetterStartX > endX);'
        self.assertEqual(1, raw.count(original))
        changed = raw.replace(original, b'assertTrue("An RTL glyph has visual width", true);', 1)
        self.edit_file(publication.READER, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact inherited native method body'):
            self.verify()

    def test_repinned_weakened_shared_traversal_helper_is_rejected(self):
        raw = (ROOT / publication.READER).read_bytes()
        body = publication.native_declarations(raw)[publication.MERGED_TRAVERSAL_SIGNATURE]
        changed_body = body.replace('{', '{\n        if (width == 510) return;', 1)
        self.assertEqual(1, raw.count(body.encode()))
        changed = raw.replace(body.encode(), changed_body.encode(), 1)
        self.edit_file(publication.READER, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact independently reviewed merged traversal helper'):
            self.verify()

    def test_repinned_android_api_configuration_change_is_rejected(self):
        raw = (ROOT / publication.READER).read_bytes()
        self.assertEqual(1, raw.count(b'@Config(sdk = 35,'))
        changed = raw.replace(b'@Config(sdk = 35,', b'@Config(sdk = 34,', 1)
        self.edit_file(publication.READER, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact inherited native imports, API configuration'):
            self.verify()

    def test_neither_old_nor_sibling_method_can_be_dropped_after_repinning(self):
        native = self.receipt['nativeMethods']
        candidates = (native['baseline'][0],
                      next(name for name in native['para15'] if name not in native['baseline']),
                      next(name for name in native['para16'] if name not in native['baseline']))
        for name in candidates:
            with self.subTest(name=name):
                self.reset()
                text = (ROOT / publication.READER).read_text()
                changed = text.replace('@Test public void ' + name + '(', 'public void ' + name + '(', 1).encode()
                after = publication.native_methods(changed)
                self.assertEqual(172, len(after))
                self.receipt['nativeMethods']['current'] = after
                self.edit_file(publication.READER, changed, repin=True)
                with self.assertRaisesRegex(ValueError, 'Exactly 165 prior methods plus both independent sets'):
                    self.verify()

    def test_duplicate_native_method_name_is_rejected(self):
        text = (ROOT / publication.READER).read_bytes()
        first = publication.native_methods(text)[0]
        changed = text + f'\n@Test public void {first}() {{}}\n'.encode()
        self.edit_file(publication.READER, changed, repin=True)
        with self.assertRaisesRegex(ValueError, 'duplicated native method'):
            self.verify()

    def test_original_para15_receipt_and_sibling_archives_are_immutable(self):
        for path in (str(publication.DIRECTORY / 'publication-transition.json'),
                     str(publication.DIRECTORY / 'baseline-inputs.json.gz'),
                     str(publication.SECOND_DIRECTORY / 'baseline.json.gz')):
            with self.subTest(path=path):
                self.reset()
                self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'Preserved upstream/review input changed'):
                    self.verify()

    def test_modified_integration_archive_is_rejected(self):
        path = str(publication.DIRECTORY / 'concurrent-publications.json.gz')
        self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'Pinned concurrent Para 15/16 archive'):
            self.verify()

    def test_modified_integration_receipt_is_rejected_without_repinning(self):
        path = str(publication.DIRECTORY / 'integration-publication.json')
        self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'Pinned concurrent Para 15/16 publication'):
            self.verify()

    def test_wrong_path_kind_and_extra_entry_fields_are_rejected(self):
        for change in ({'kind': 'reviewed_content'}, {'unreviewedField': True}):
            with self.subTest(change=change):
                self.reset()
                self.receipt['files'][publication.READER].update(change)
                self.repin()
                with self.assertRaisesRegex(ValueError, 'Exact concurrent path kind|Exact concurrent entry fields'):
                    self.verify()

    def test_para16_audit_record_cannot_be_relabeled_after_repinning(self):
        path = 'data/easy-hindi/manifest.json'
        current = json.loads((ROOT / path).read_bytes())
        current['priorJuzSixteenWordReviewAudit']['ayahCount'] = 1
        self.edit_file(path, encoded(current), repin=True)
        with self.assertRaisesRegex(ValueError, 'Both sibling audit records remain exact'):
            self.verify()

    def test_legacy_entry_point_requires_the_complete_live_union(self):
        path = 'source-vault/easy-hindi/surah-020.json'
        self.edit_file(path, (ROOT / path).read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'Exact current concurrent identity'):
            self.verify(publication.first.verified_publication)

    def test_digest_transition_accepts_only_exact_committed_identities(self):
        path = publication.READER
        self.assertEqual('0' * 64, publication.published_digest(path, '0' * 64, ROOT))
        entry = self.receipt['files'][path]
        for side in ('baseline', 'para15', 'para16', 'para17', 'para14'):
            self.assertEqual(entry['afterSha256'], publication.published_digest(path, entry[side + 'Sha256'], ROOT))
        self.assertIsNone(publication.published_digest('tools/para15_rereview_publication.py', None, ROOT))


if __name__ == '__main__':
    unittest.main()
