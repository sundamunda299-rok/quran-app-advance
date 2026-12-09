#!/usr/bin/env python3
"""Mutation controls for the Para 21 semantic and preservation gate."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para21_review_gate', HERE / 'verify_review.py')
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers, cls.canonical = V.compile_layers()
        cls.contract = json.loads((HERE / 'review-contract.json').read_text())
        cls.cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
                     for kind in ('literal', 'reverse', 'continuation', 'neutral')}

    def test_current_recorded_review_passes(self):
        report = V.verify()
        self.assertEqual((report['ayahs'], report['bodyWords']), (178, 2582))
        self.assertEqual(report['groupedArabicLinks'], [['30:38', 2, 3], ['30:38', 6, 7]])

    def test_missing_ayah_cannot_shrink_review(self):
        before = V.read_json(V.original('source-vault/easy-hindi/surah-029.json'))
        after = copy.deepcopy(before[:-1])
        with self.assertRaisesRegex(ValueError, 'inventory'):
            V.check_source_rows(before, after, self.contract['sourceRows'])

    def test_outside_juz_boundary_is_preserved(self):
        before = V.read_json(V.original('source-vault/easy-hindi/surah-029.json'))
        after = copy.deepcopy(before)
        after[44]['fullAyahEasy'] += ' गलत'
        with self.assertRaisesRegex(ValueError, 'Out-of-scope'):
            V.check_source_rows(before, after, self.contract['sourceRows'])

    def test_changed_meaning_requires_actual_reviewed_successor(self):
        rows = [copy.deepcopy(self.layers['source']['33:30'])]
        changed = copy.deepcopy(rows)
        changed[0]['fullAyahEasy'] = changed[0]['fullAyahEasy'].replace('दोगुनी', 'आधी')
        with self.assertRaisesRegex(ValueError, 'independently read source'):
            V.check_source_rows(rows, changed, self.contract['sourceRows'])

    def test_shared_reverse_owner_cannot_shift_to_neighbor(self):
        row = copy.deepcopy(self.layers['runtime']['31:11'])
        case = next(c for c in self.cases['reverse'] if c['ref'] == '31:11' and c['text'] == 'सिवा')
        changed = 0
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[1].strip() == 'सिवा':
                    part[0], part[2] = 8, [9]
                    changed += 1
        self.assertEqual(changed, 1)
        with self.assertRaisesRegex(ValueError, 'primary owner'):
            V.verify_reverse(row, case)

    def test_extra_negative_paint_is_not_accepted(self):
        row = copy.deepcopy(self.layers['runtime']['29:48'])
        case = next(c for c in self.cases['literal'] if c['ref'] == '29:48' and c['word'] == 3)
        changed = 0
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[1].strip() == 'नहीं':
                    if len(part) == 2:
                        part.append([])
                    part[2].append(3)
                    changed += 1
        self.assertGreater(changed, 0)
        with self.assertRaisesRegex(ValueError, 'Hindi selection'):
            V.verify_literal(row, case)

    def test_continued_praise_cannot_attach_to_local_when(self):
        row = copy.deepcopy(self.layers['runtime']['30:18'])
        case = self.cases['continuation'][0]
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and len(part) == 3 and part[2] == case['continuedFrom']:
                    part[:] = [7, part[1]]
        with self.assertRaisesRegex(ValueError, 'previous-ayah'):
            V.verify_reverse(row, case, 'continuation')

    def test_continuation_cannot_open_a_neighboring_earlier_word(self):
        row = copy.deepcopy(self.layers['runtime']['30:18'])
        case = self.cases['continuation'][1]
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and len(part) == 3 and part[2] == case['continuedFrom']:
                    part[2] = 'Q:30:17:W:3'
        with self.assertRaisesRegex(ValueError, 'previous-ayah'):
            V.verify_reverse(row, case, 'continuation')

    def test_supplied_imperative_cannot_claim_a_word(self):
        row = copy.deepcopy(self.layers['runtime']['30:30'])
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and part[1].strip() == 'रहो':
                    part[0] = 5
        with self.assertRaisesRegex(ValueError, 'false Arabic owner'):
            V.verify_reverse(row, self.cases['neutral'][0], 'neutral')

    def test_supplied_imperative_needs_visible_explanation(self):
        row = copy.deepcopy(self.layers['runtime']['30:30'])
        for clause in row['clauses']:
            for link in clause['links']:
                if link[:2] == [5, 5]:
                    link[3] = 'कोई स्पष्टीकरण नहीं।'
        with self.assertRaisesRegex(ValueError, 'explanation'):
            V.verify_reverse(row, self.cases['neutral'][0], 'neutral')

    def test_canonical_arabic_is_preserved(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['30:1']['clauses'][0]['arTokens'][0]['text'] = 'गलत'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic'):
            V.verify_semantics(layers, self.canonical)

    def test_even_matching_publications_must_recompile(self):
        read = V.safe_bytes
        def stale(root, path, mode=None):
            raw = read(root, path, mode)
            if path in {'app/src/main/assets/easy-hindi/029.json', 'data/easy-hindi/029.json'}:
                return raw.replace('बसाएँगे'.encode(), 'निकालेंगे'.encode())
            return raw
        with patch.object(V, 'safe_bytes', side_effect=stale):
            with self.assertRaisesRegex(ValueError, 'Stale generated'):
                V.compile_layers()

    def test_original_reference_translation_cannot_change(self):
        read = V.safe_bytes
        target = 'source-vault/translations/hindi_omari.json'
        def altered(root, path, mode=None):
            raw = read(root, path, mode)
            return raw + b' ' if path == target else raw
        with patch.object(V, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Unreviewed accepted file change'):
                V.preserve_files()

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            V.read_json('{"ref":"30:18","ref":"30:17"}')

    def test_redirected_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'data').write_text('{}')
            (path / 'receipt.json').symlink_to(path / 'data')
            with self.assertRaisesRegex(ValueError, 'Redirected'):
                V.safe_bytes(path, 'receipt.json')

    def test_idiom_cannot_include_a_neighboring_arabic_word(self):
        case = {'ref': '30:38', 'word': 6, 'expectedWords': [6, 8],
                'anchor': 'और मुसाफ़िर को भी', 'text': 'मुसाफ़िर'}
        with self.assertRaisesRegex(ValueError, 'primary owner'):
            V.verify_reverse(self.layers['runtime']['30:38'], case)


if __name__ == '__main__':
    unittest.main()
