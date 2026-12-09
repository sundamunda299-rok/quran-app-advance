#!/usr/bin/env python3
"""Wrong-owner/card/scope mutations must be rejected by the Para 26 gate."""
import copy
import unittest

import verify_semantics as S


class ParaTwentySixMeaningMutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = S.load_data()
        cls.cases = S.load_cases()

    def setUp(self):
        self.data = copy.deepcopy(self.original)

    def rejected(self, callback):
        with self.assertRaises((ValueError, AssertionError, KeyError)):
            callback()

    def test_accepted_review_passes(self):
        self.assertEqual(S.verify(self.data, self.cases)['ayahs'], 195)

    def test_missing_last_ayah_is_rejected(self):
        del self.data['rows']['51:30']
        self.rejected(lambda: S.verify_structure(self.data))

    def test_shifted_arabic_word_link_is_rejected(self):
        self.data['rows']['50:3']['clauses'][0]['links'][1][0] = 3
        self.rejected(lambda: S.verify_structure(self.data))

    def test_changed_canonical_spelling_in_export_is_rejected(self):
        self.data['exports']['50:3']['clauses'][0]['arTokens'][0]['text'] = 'خطأ'
        self.rejected(lambda: S.verify_structure(self.data))

    def test_stale_shipped_card_is_rejected(self):
        self.data['runtime']['50:3']['clauses'][0]['links'][0][4] = 'गलत कार्ड'
        self.rejected(lambda: S.verify_structure(self.data))

    def test_wrong_reverse_primary_even_with_same_shared_membership_is_rejected(self):
        row = self.data['rows']['48:1']
        changed = False
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[1].strip() == 'हमने' and part[0] == 1 and part[2] == [2]:
                    part[0], part[2] = 2, [1]
                    changed = True
        self.assertTrue(changed)
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_missing_shared_hindi_highlight_is_rejected(self):
        row = self.data['rows']['48:1']
        changed = False
        for clause in row['clauses']:
            for part in clause['hindi']:
                if len(part) == 3 and isinstance(part[2], list) and 2 in part[2]:
                    part.pop()
                    changed = True
        self.assertTrue(changed)
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_lost_literal_piece_is_rejected(self):
        row = self.data['rows']['50:3']
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 6:
                    part[0] = 7
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_false_arabic_owner_for_supplied_predicate_is_rejected(self):
        for clause in self.data['rows']['50:3']['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and 'जी उठेंगे' in part[1]:
                    part[0] = 4
        self.rejected(lambda: S.verify_nonlocal(self.data['rows'], self.cases['neutral']))

    def test_unexplained_supplied_predicate_is_rejected(self):
        for clause in self.data['rows']['50:3']['clauses']:
            clause['note'] = 'इस वाक्य को पढ़ें।'
        self.rejected(lambda: S.verify_nonlocal(self.data['rows'], self.cases['neutral']))

    def test_wrong_cross_ayah_target_is_rejected(self):
        for clause in self.data['rows']['51:21']['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and len(part) == 3:
                    part[2] = 'Q:51:20:W:2'
        self.rejected(lambda: S.verify_nonlocal(self.data['rows'], self.cases['neutral']))

    def test_continuation_cannot_be_silently_made_neutral(self):
        for clause in self.data['rows']['51:21']['clauses']:
            for part in clause['hindi']:
                if part[0] == 0 and len(part) == 3:
                    part.pop()
        self.rejected(lambda: S.verify_nonlocal(self.data['rows'], self.cases['neutral']))

    def test_old_misleading_word_meaning_is_rejected(self):
        token = next(t for c in self.data['exports']['50:16']['clauses'] for t in c['arTokens'] if t['id'] == 'w13')
        token['baseMeaning'] = 'गर्दन की नस का संबंध'
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_changed_complete_hindi_paragraph_is_rejected(self):
        self.data['rows']['50:7']['fullAyahEasy'] += ' गलत।'
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_reviewed_speaker_and_defense_clause_cannot_split(self):
        self.data['rows']['50:27']['clauses'][0]['endWord'] -= 1
        self.rejected(lambda: S.verify_cases(self.data, self.cases))

    def test_neutral_case_cannot_drop_actual_fragment(self):
        cases = copy.deepcopy(self.cases)
        cases['neutral'] = [c for c in cases['neutral'] if c['ref'] != '50:3']
        self.rejected(lambda: S.verify_cases(self.data, cases))


if __name__ == '__main__':
    unittest.main()
