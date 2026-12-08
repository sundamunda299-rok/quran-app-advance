#!/usr/bin/env python3
"""Four focused controls mutate memory only; frozen Quran files are not written."""
import copy
import unittest

import verify_review as V


class ParaTwentyEightGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = V.read_layers()
        cls.canonical = V.canonical_words(V.ROOT)
        # Establish that the current publication and every authored case pass
        # before requiring the corresponding corrupted copies to fail.
        _, cls.cards = V.verify_layers(cls.layers, cls.canonical)
        V.verify_cases(cls.layers, cls.cards)
        V.verify_extra_cases(cls.layers)

    def rebuild(self, layers, ref):
        """Keep all three layers coherent, so stale output is not the rejection."""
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

    def test_coherent_rebuild_cannot_hide_divergent_context_override(self):
        layers = copy.deepcopy(self.layers)
        layers['source']['58:1']['wordMeanings']['1']['contextMeaning'] = 'नहीं'
        self.rebuild(layers, '58:1')
        self.assertEqual(layers['expanded']['58:1']['clauses'][0]['arTokens'][0]['contextMeaning'], 'नहीं')
        self.assertEqual(layers['runtime']['58:1']['clauses'][0]['links'][0][2], 'यक़ीनन')
        with self.assertRaisesRegex(ValueError, 'Runtime/export contextMeaning differs: 58:1 w1'):
            V.verify_layers(layers, self.canonical)

    def test_coherently_rebuilt_continuation_cannot_open_another_earlier_word(self):
        # The object pronoun must open rasulan, while the verb opens ba'atha.
        # Both swaps remain well-formed previous-ayah references, so structural
        # validation alone cannot establish the right Arabic contribution.
        for fragment, correct, wrong in (('उसे ', 'Q:62:2:W:6', 'Q:62:2:W:3'),
                                         ('भेजा है, ', 'Q:62:2:W:3', 'Q:62:2:W:6')):
            with self.subTest(fragment=fragment):
                layers = copy.deepcopy(self.layers)
                part = next(part for clause in layers['source']['62:3']['clauses']
                            for part in clause['hindi'] if part == [0, fragment, correct])
                part[2] = wrong
                self.rebuild(layers, '62:3')
                with self.assertRaisesRegex(ValueError, 'Unexpected continuation'):
                    V.verify_layers(layers, self.canonical)
                with self.assertRaisesRegex(ValueError, 'Exact previous-ayah target differs: 62:3'):
                    V.verify_extra_cases(layers)

    def test_neutral_consequent_keeps_no_owner_and_its_visible_explanation(self):
        case = V.load_json(V.HERE / 'neutral-cases.json')[0]
        for attach_neighbor in (True, False):
            with self.subTest(attach_neighbor=attach_neighbor):
                layers = copy.deepcopy(self.layers)
                clause = next(clause for clause in layers['source']['66:4']['clauses']
                              if clause['startWord'] == 1 and clause['endWord'] == 7)
                if attach_neighbor:
                    part = next(part for part in clause['hindi'] if part == [0, 'तो बेहतर है, '])
                    part[0] = 2
                    expected = 'Exact neutral fragment differs: 66:4'
                else:
                    clause['note'] = 'दोनों से तौबा की बात है।'
                    expected = 'Neutral explanation differs: 66:4'
                self.rebuild(layers, '66:4')
                with self.assertRaisesRegex(ValueError, expected):
                    V.verify_neutral_case(layers['runtime']['66:4'], case)

    def test_shared_postposition_loss_fails_the_independently_authored_case(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['source']['61:9']['clauses']
                    for part in clause['hindi'] if part == [5, 'के साथ ', [6]])
        del part[2]
        self.rebuild(layers, '61:9')
        # The resulting coordinates remain structurally valid. Only the authored
        # Arabic/Hindi expectation establishes the omitted coordinated meaning.
        _, cards = V.verify_layers(layers, self.canonical)
        with self.assertRaisesRegex(ValueError, 'Exact forward highlight differs: 61:9 w6'):
            V.verify_cases(layers, cards)


if __name__ == '__main__':
    unittest.main()
