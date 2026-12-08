#!/usr/bin/env python3
"""Semantic regression controls: mutate coherent in-memory publications only."""
import copy
import unittest

import verify_review as F

V = F.V


class ParaTwentyEightFollowupGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = V.read_layers()
        cls.canonical = V.canonical_words(F.ROOT)
        _, cls.cards = V.verify_layers(cls.layers, cls.canonical)
        F.verify_cases(cls.layers, cls.cards)

    def rebuild(self, layers, ref):
        source = layers['source'][ref]
        reviewed = V.enrich(V.refine(copy.deepcopy(source)), self.canonical[ref])
        layers['expanded'][ref] = V.expanded(reviewed, self.canonical[ref])
        layers['runtime'][ref] = {
            'fullAyahEasy': source['fullAyahEasy'],
            'teacherSummary': source['teacherSummary'],
            'wordCount': len(self.canonical[ref]),
            'clauses': [V.runtime_clause(clause, reviewed.get('wordMeanings', {}),
                                         self.canonical[ref]) for clause in reviewed['clauses']],
        }
        # Every mutation remains structurally valid and every publication agrees.
        # Failure below must come from the authored semantic expectation.
        return V.verify_layers(layers, self.canonical)[1]

    def part(self, layers, ref, expected):
        return next(part for clause in layers['source'][ref]['clauses']
                    for part in clause['hindi'] if part == expected)

    def test_shared_pronoun_contributions_cannot_be_silently_lost(self):
        for ref, expected in (
                ('59:21', [14, 'मिसालें ', [15]]),
                ('60:2', [8, 'अपने ', [9]]),
                ('64:4', [7, 'उसे ', [9]])):
            with self.subTest(ref=ref):
                layers = copy.deepcopy(self.layers)
                del self.part(layers, ref, expected)[2]
                cards = self.rebuild(layers, ref)
                with self.assertRaisesRegex(ValueError, 'Exact forward highlight differs'):
                    F.verify_cases(layers, cards)

    def test_shared_name_cannot_change_its_reverse_primary(self):
        layers = copy.deepcopy(self.layers)
        part = self.part(layers, '64:15', [5, 'अल्लाह ', [6]])
        part[:] = [6, 'अल्लाह ', [5]]
        cards = self.rebuild(layers, '64:15')
        # Forward ownership is unchanged; the Hindi tap must still open the name.
        with self.assertRaisesRegex(ValueError, 'Exact reverse primary differs'):
            F.verify_cases(layers, cards)

    def test_explicit_spending_subject_cannot_gain_the_neighboring_verb(self):
        layers = copy.deepcopy(self.layers)
        self.part(layers, '65:7', [2, 'वह ']).append([1])
        cards = self.rebuild(layers, '65:7')
        with self.assertRaisesRegex(ValueError, 'Exact forward highlight differs: 65:7 w1'):
            F.verify_cases(layers, cards)

    def test_causative_word_cannot_revert_to_allah_forgetting_them(self):
        layers = copy.deepcopy(self.layers)
        layers['source']['59:19']['wordMeanings']['6']['baseMeaning'] = 'तो उसने उन्हें भुला दिया'
        cards = self.rebuild(layers, '59:19')
        with self.assertRaisesRegex(ValueError, 'Independent word meaning differs: 59:19 w6'):
            F.verify_cases(layers, cards)


if __name__ == '__main__':
    unittest.main()
