#!/usr/bin/env python3
"""Independent regressions that fail on the recorded pre-review publication."""
import copy
import unittest

import verify_review as V


# These expected meanings and owners were written from the Arabic/Hindi review,
# not copied from the compiler's output or inferred from its current link arrays.
CASES = [
    ('full-text', {'ref': '80:41', 'text': 'कालापन उन्हें ढक रहा होगा।'}),
    ('full-text', {'ref': '111:2', 'text': 'उसका माल और जो उसने कमाया, उसके काम नहीं आए।'}),
    ('literal', {'ref': '89:26', 'word': 3, 'pieces': [
        {'anchor': 'उसकी तरह', 'text': 'उसकी तरह'}, {'anchor': 'जकड़ेगा', 'text': 'जकड़ेगा'}]}),
    ('literal', {'ref': '95:1', 'word': 2, 'pieces': [
        {'anchor': 'क़सम', 'text': 'क़सम'}, {'anchor': 'और ज़ैतून की', 'text': 'और ज़ैतून की'}]}),
    ('reverse', {'ref': '96:5', 'anchor': 'जानता था', 'text': 'था', 'word': 4}),
    ('reverse', {'ref': '106:2', 'anchor': 'गर्मी के सफ़र', 'text': 'के', 'word': 4}),
    ('reverse', {'ref': '108:1', 'anchor': 'हमने', 'text': 'ने', 'word': 2}),
    ('reverse', {'ref': '78:40', 'anchor': 'हमने', 'text': 'ने', 'word': 2}),
    ('reverse', {'ref': '80:25', 'anchor': 'हमने', 'text': 'ने', 'word': 2}),
    ('note', {'ref': '82:5', 'word': 3, 'base': 'जो कुछ', 'context': 'कि क्या … क्या',
              'noteContains': 'कोई अलग सवाल नहीं पूछता'}),
]


def cards(layers):
    return {(ref, int(w['id'][1:])): w for ref, row in layers['expanded'].items()
            for clause in row['clauses'] for w in clause['arTokens']}


class ParaThirtyRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.current = V.read_layers()
        cls.before = V.load(V.HERE / 'regression-before.json')['layers']

    def test_all_ten_actual_baseline_defects_are_reproduced(self):
        for kind, case in CASES:
            with self.subTest(kind=kind, ref=case['ref']), self.assertRaises(ValueError):
                V.verify_case(kind, case, self.before, cards(self.before))

    def test_all_ten_corrected_expectations_pass(self):
        for kind, case in CASES:
            with self.subTest(kind=kind, ref=case['ref']):
                V.verify_case(kind, case, self.current, cards(self.current))

    def test_an_added_neighbor_cannot_pass_the_exact_forward_oracle(self):
        changed = copy.deepcopy(self.current)
        # A coherent-looking shared span must still not give कौसर to إنّا.
        clause = changed['runtime']['108:1']['clauses'][0]
        part = next(p for p in clause['hindi'] if 'कौसर' in p[1])
        part.append([1])
        case = {'ref': '108:1', 'word': 1, 'pieces': [
            {'anchor': 'बेशक', 'text': 'बेशक'}, {'anchor': 'हमने', 'text': 'हम'}]}
        with self.assertRaisesRegex(ValueError, 'Forward highlight differs'):
            V.verify_case('literal', case, changed, cards(changed))

    def test_reverse_primary_cannot_hide_behind_a_shared_alias(self):
        changed = copy.deepcopy(self.current)
        clause = changed['runtime']['96:5']['clauses'][0]
        part = next(p for p in clause['hindi'] if p[1].strip() == 'था।')
        part[0], part[2] = 5, [4]
        # Arabic membership stays the same; the Hindi primary is independently wrong.
        with self.assertRaisesRegex(ValueError, 'Reverse primary differs'):
            V.verify_case(*CASES[4], changed, cards(changed))


if __name__ == '__main__':
    unittest.main()
