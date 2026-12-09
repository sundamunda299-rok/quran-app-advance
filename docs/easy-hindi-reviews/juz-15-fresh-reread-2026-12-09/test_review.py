#!/usr/bin/env python3
"""Negative controls for the actual Para 15 ownership and publication defects."""
import copy
import json
import unittest
from unittest.mock import patch

import integration as review
import verify_review as audit


class Para15Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {row['ref']: row for number in (17, 18)
                    for row in json.loads((review.ROOT / f'data/easy-hindi/{number:03}.json').read_text())}
        cls.source = {row['ref']: row for number in (17, 18)
                      for row in json.loads((review.ROOT / f'source-vault/easy-hindi/surah-{number:03}.json').read_text())}
        cls.runtime = {f'{number}:{ayah}': row for number in (17, 18)
                       for ayah, row in json.loads((review.ROOT / f'app/src/main/assets/easy-hindi/{number:03}.json').read_text())['verses'].items()}
        cls.cases = {kind: json.loads((review.HERE / f'{kind}-cases.json').read_text())
                     for kind in ('literal', 'reverse', 'base', 'continuation', 'neutral', 'paired-continuation')}

    def external(self, rows):
        audit.verify_external_cases(rows, self.source, self.runtime, self.cases['continuation'],
                                    self.cases['neutral'], self.cases['paired-continuation'])

    def test_final_publication_and_all_2684_cards(self):
        result = review.verify()
        self.assertEqual((result['ayahs'], result['bodyWords'], result['openingWords']), (185, 2684, 8))
        self.assertEqual((result['hindiTargets'], result['continuedTargets'], result['neutralTargets']), (5751, 8, 8))
        self.assertEqual(len(result['changedAyahs']), 106)
        self.assertEqual((result['preservedNativeMethods'], result['currentNativeMethods']), (266, 273))

    def test_min_duni_lost_preposition_share_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:2']['clauses'] for t in c['hiTokens'] if t['text'] == 'सिवा ')
        token.pop('sharedLinkIds')
        token.pop('sharedWordIds')
        with self.assertRaisesRegex(ValueError, '17:2 word 10'):
            audit.verify_literal_cases(rows, [c for c in self.cases['literal'] if c['ref'] == '17:2' and c['word'] == 10])

    def test_duni_cannot_return_to_the_preposition_on_hindi_tap(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:2']['clauses'] for t in c['hiTokens'] if t['text'] == 'सिवा ')
        token['linkId'], token['sharedLinkIds'], token['sharedWordIds'] = 'w10', ['w11'], ['w11']
        with self.assertRaisesRegex(ValueError, '17:2 word 11'):
            audit.verify_reverse_cases(rows, [c for c in self.cases['reverse'] if c['ref'] == '17:2'])

    def test_people_relative_cannot_belong_to_offspring(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:3']['clauses'] for t in c['hiTokens'] if t['text'] == 'उन लोगों की ')
        token['linkId'] = 'w1'
        with self.assertRaisesRegex(ValueError, '17:3 word 1'):
            audit.verify_literal_cases(rows, [c for c in self.cases['literal'] if c['ref'] == '17:3' and c['word'] == 1])

    def test_supplied_sending_predicate_cannot_own_the_purpose_word(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:7']['clauses'] for t in c['hiTokens'] if t['text'] == 'हमने उन्हें भेजा ')
        token['linkId'], token['color'] = 'w12', '#597D3E'
        with self.assertRaisesRegex(ValueError, 'Supplied fragment has acquired a false Arabic owner: 17:7'):
            self.external(rows)

    def test_negative_exception_share_cannot_drop_in(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:47']['clauses'] for t in c['hiTokens'] if t['text'].strip() == 'बस')
        token.pop('sharedLinkIds')
        token.pop('sharedWordIds')
        with self.assertRaisesRegex(ValueError, '17:47 word 15'):
            audit.verify_literal_cases(rows, [c for c in self.cases['literal'] if c['ref'] == '17:47' and c['word'] == 15])

    def test_negative_particle_base_cannot_be_replaced_by_positive_context(self):
        rows = copy.deepcopy(self.rows)
        audit.word_token(rows['17:52'], 6)['baseMeaning'] = 'कि बस … ही'
        with self.assertRaisesRegex(ValueError, '17:52 word 6'):
            audit.verify_base_cases(rows, [c for c in self.cases['base'] if c['ref'] == '17:52'])

    def test_runtime_context_cannot_silently_differ_from_export(self):
        original_read = audit.read
        def altered(path):
            data = original_read(path)
            if path == review.ROOT / 'app/src/main/assets/easy-hindi/017.json':
                for clause in data['verses']['19']['clauses']:
                    for link in clause['links']:
                        if link[0] == link[1] == 12:
                            link[2] = 'जिसकी क़द्र हो'
            return data
        with patch.object(audit, 'read', side_effect=altered):
            with self.assertRaisesRegex(ValueError, '17:19: word 12 contextMeaning parity'):
                audit.audit(review.ROOT)

    def test_continued_imperative_cannot_point_to_a_current_ayah_word(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['17:51']['clauses'] for t in c['hiTokens'] if t.get('continuedFrom') == 'Q:17:50:W:2')
        token['continuedFrom'] = 'Q:17:51:W:2'
        with self.assertRaisesRegex(ValueError, 'Continuation target inventory'):
            self.external(rows)

    def test_para_sixteen_source_inside_same_file_is_preserved(self):
        original_bytes = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original_bytes(root, relative, mode)
            if relative == 'source-vault/easy-hindi/surah-018.json':
                rows = json.loads(raw)
                rows[74]['fullAyahEasy'] += ' बदल दिया।'
                return json.dumps(rows, ensure_ascii=False).encode()
            return raw
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Source change escaped Para 15: 18:75'):
                review.verify_readings_and_changes()

    def test_unrelated_accepted_receipt_remains_byte_exact(self):
        receipt = review.load_contract()
        original_bytes = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original_bytes(root, relative, mode)
            return raw + b'\n' if relative == review.PREVIOUS + '/publication.json' else raw
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_changed_current_receipt_is_rejected(self):
        original_bytes = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original_bytes(root, relative, mode)
            return raw + b' ' if relative == review.CONTRACT else raw
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_runtime_continuation_cannot_be_enabled_for_unreviewed_ayah(self):
        original_bytes = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original_bytes(root, relative, mode)
            return raw.replace(b'a.number == 51', b'a.number == 52') if relative == review.ACTIVITY else raw
        helper = review.module('para15_test_helpers', review.ROOT / review.HELPER)
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'MainActivity differs'):
                review.verify_code_transitions(helper)


if __name__ == '__main__':
    unittest.main()
