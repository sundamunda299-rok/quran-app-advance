#!/usr/bin/env python3
"""Negative controls for full selections, reverse owners and word-card parity."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para3_review_controls', HERE / 'verify.py')
V = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = V
spec.loader.exec_module(V)


class ParaThreeReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = {s: [V.read(V.ROOT / p) for p in V.paths(s)] for s in (2, 3)}
        cls.views, cls.counts, cls.helper, _ = V.content_checks(cls.layers)
        cls.fixtures = {kind: V.read(HERE / name) for kind, name in V.FIXTURES.items()}

    def test_complete_current_para_passes(self):
        result = V.verify()
        self.assertEqual(result['coverage']['cardTripletsCompared'], 2622)
        self.assertEqual(result['coverage']['ayahs'], 126)

    def test_forward_case_rejects_a_neighbor_even_when_expected_text_is_present(self):
        case = self.fixtures['literal'][0]
        views = copy.deepcopy(self.views)
        view = views[case['ref']]
        extra = next(s for s in view['spans'] if case['word'] not in s['owners']
                     and any(self.helper.lexical(c) for c in s['text']))
        extra['owners'].add(case['word'])
        result = self.helper.fixture_checks(views, {'literal': [case]})
        self.assertEqual(len(result['failures']), 1)

    def test_reverse_case_rejects_wrong_primary_despite_correct_shared_owner(self):
        case = self.fixtures['reverse'][0]
        views = copy.deepcopy(self.views)
        view = views[case['ref']]
        offset = next(iter(self.helper.expected_offsets(view, case)))
        span = next(s for s in view['spans'] if s['start'] <= offset < s['end'])
        span['owners'].add(case['word'])
        span['primary'] = [next(w for w in view['cards'] if w != case['word'])]
        result = self.helper.fixture_checks(views, {'reverse': [case]})
        self.assertEqual(len(result['failures']), 1)

    def test_word_note_cannot_be_satisfied_by_a_different_card(self):
        case = self.fixtures['note'][0]
        views = copy.deepcopy(self.views)
        view = views[case['ref']]
        neighbor = next(w for w in view['cards'] if w != case['word'])
        view['cards'][neighbor]['note'] = view['cards'][case['word']]['note']
        view['cards'][case['word']]['note'] = 'यह पड़ोसी शब्द का गलत नोट है।'
        result = self.helper.fixture_checks(views, {'note': [case]})
        self.assertEqual(len(result['failures']), 1)

    def test_outside_para_row_cannot_change_with_same_file_name(self):
        layers = copy.deepcopy(self.layers)
        layers[3][0][92]['fullAyahEasy'] += ' बदला हुआ पाठ'
        with self.assertRaisesRegex(ValueError, 'Neighboring para changed'):
            V.scope_checks(layers)

    def test_stale_runtime_card_is_rejected_even_when_export_is_correct(self):
        layers = copy.deepcopy(self.layers)
        layers[2][2]['verses']['253']['clauses'][0]['links'][0][4] = 'गलत अर्थ'
        with self.assertRaisesRegex(ValueError, 'Runtime differs from compiled reviewed source'):
            V.content_checks(layers)

    def test_mixed_script_typo_inside_an_arabic_example_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers[2][0][252]['clauses'][0]['note'] += ' बَيْنَ'
        with self.assertRaisesRegex(ValueError, 'Hindi letter substituted inside an Arabic'):
            V.content_checks(layers)


if __name__ == '__main__':
    unittest.main()
