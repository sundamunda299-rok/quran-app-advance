#!/usr/bin/env python3
"""Adversarial checks for the Para 19 ownership and preservation gate."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para19_review', HERE / 'verify.py')
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers, _ = review.compile_and_count()
        cls.literals = json.loads((HERE / 'native-literal-cases.json').read_text())
        cls.reverse = json.loads((HERE / 'native-reverse-cases.json').read_text())
        cls.cards = json.loads((HERE / 'native-card-cases.json').read_text())

    def test_adjacent_word_cannot_join_an_arabic_selection(self):
        case = self.literals[0]
        row = copy.deepcopy(self.layers[case['ref']]['export'])
        owner = 'w' + str(case['word'])
        target = next(t for c in row['clauses'] for t in c['hiTokens']
                      if review.runs(t['text']) and t.get('linkId')
                      and owner not in [t['linkId'], *t.get('sharedLinkIds', [])])
        target.setdefault('sharedLinkIds', []).append(owner)
        with self.assertRaisesRegex(ValueError, 'complete Arabic-to-Hindi'):
            review.verify_literal(row, case)

    def test_lost_shared_pronoun_or_case_marker_is_rejected(self):
        for case in self.literals:
            row = copy.deepcopy(self.layers[case['ref']]['export'])
            owner = 'w' + str(case['word'])
            target = next((t for c in row['clauses'] for t in c['hiTokens']
                           if review.runs(t['text']) and owner in t.get('sharedLinkIds', [])), None)
            if target is not None:
                target['sharedLinkIds'].remove(owner)
                with self.assertRaisesRegex(ValueError, 'complete Arabic-to-Hindi'):
                    review.verify_literal(row, case)
                return
        self.fail('The changed shared fragments need an independent literal fixture')

    def test_forward_membership_does_not_hide_wrong_hindi_primary_owner(self):
        case = self.reverse[0]
        row = copy.deepcopy(self.layers[case['ref']]['export'])
        text, _, _ = review.character_owners(row)
        positions = review.exact_piece(text, case['anchor'], case['text'])
        owner = 'w' + str(case['word'])
        other = next(t['id'] for c in row['clauses'] for t in c['arTokens'] if t['id'] != owner)
        offset = 0
        changed = False
        for index, clause in enumerate(row['clauses']):
            if index:
                offset += 1
            for target in clause['hiTokens']:
                end = offset + len(target['text'])
                if positions.intersection(range(offset, end)):
                    target['linkId'] = other
                    target['sharedLinkIds'] = [owner]
                    changed = True
                offset = end
        self.assertTrue(changed)
        with self.assertRaisesRegex(ValueError, 'primary target differs'):
            review.verify_reverse(row, case)

    def test_outside_para_and_missing_final_ayah_are_rejected(self):
        original = {'25:20': {'ref': '25:20', 'fullAyahEasy': 'पहले का पाठ'},
                    '27:55': {'ref': '27:55', 'fullAyahEasy': 'अंत का पाठ'}}
        changed = copy.deepcopy(original)
        changed['25:20']['fullAyahEasy'] = 'अनचाहा बदलाव'
        with self.assertRaisesRegex(ValueError, 'outside Para 19'):
            review.changed_rows(original, changed)
        del changed['27:55']
        with self.assertRaisesRegex(ValueError, 'inventory or order'):
            review.changed_rows(original, changed)

    def test_visible_card_note_cannot_be_removed(self):
        case = self.cards[0]
        layer = copy.deepcopy(self.layers[case['ref']])
        for clause in layer['export']['clauses']:
            for token in clause['arTokens']:
                token['teacherNote'] = ''
        for clause in layer['runtime']['clauses']:
            clause['note'] = ''
        with self.assertRaisesRegex(ValueError, 'visible note excerpt differs'):
            review.verify_card(layer, case)

    def test_closing_quote_cannot_disappear_from_all_three_layers(self):
        case = next(c for c in json.loads((HERE / 'text-cases.json').read_text()) if c['ref'] == '26:110')
        self.assertTrue(case['text'].endswith('”'))

        def remove_quote(value):
            if isinstance(value, str):
                return value.replace('”', '')
            if isinstance(value, list):
                return [remove_quote(v) for v in value]
            if isinstance(value, dict):
                return {key: remove_quote(v) for key, v in value.items()}
            return value

        layers = {'26:110': remove_quote(copy.deepcopy(self.layers['26:110']))}
        with self.assertRaisesRegex(ValueError, 'Exact whole Hindi paragraph differs'):
            review.verify_text(layers, [case], {'26:110'})

    def test_corrected_custom_and_passive_meanings_reject_the_previous_errors(self):
        cases = {(c['ref'], c['word']): c for c in self.cards}
        previous = {r['ref']: r for r in json.loads(review.original('data/easy-hindi/026.json'))}
        old_custom_note = next(t['teacherNote'] for c in previous['26:137']['clauses']
                               for t in c['arTokens'] if t['id'] == 'w4')
        mutations = [
            ('26:137', 4, 'teacherNote', old_custom_note),
            ('26:227', 13, 'baseMeaning', 'उन्होंने ज़ुल्म किया'),
            ('26:227', 13, 'teacherNote', 'ये ज़ुल्म करने वाले थे, ज़ुल्म सहने वाले नहीं।'),
        ]
        for ref, word, field, wrong in mutations:
            with self.subTest(ref=ref, field=field):
                layer = copy.deepcopy(self.layers[ref])
                token = next(t for c in layer['export']['clauses'] for t in c['arTokens']
                             if t['id'] == 'w' + str(word))
                token[field] = wrong
                with self.assertRaises(ValueError):
                    review.verify_card(layer, cases[ref, word])

    def test_passive_completion_keeps_both_forward_owners_and_its_exact_primary(self):
        forward = next(c for c in self.literals if c['ref'] == '26:227' and c['word'] == 13)
        reverse = next(c for c in self.reverse if c['ref'] == '26:227' and c['text'] == 'होने')
        row = copy.deepcopy(self.layers['26:227']['export'])
        segment = next(t for c in row['clauses'] for t in c['hiTokens'] if t['text'].strip() == 'होने')
        self.assertEqual(segment['linkId'], 'w12')
        self.assertIn('w13', segment['sharedLinkIds'])
        segment['sharedLinkIds'].remove('w13')
        with self.assertRaisesRegex(ValueError, 'complete Arabic-to-Hindi'):
            review.verify_literal(row, forward)
        segment['linkId'] = 'w13'
        segment['sharedLinkIds'] = ['w12']
        review.verify_literal(row, forward)
        with self.assertRaisesRegex(ValueError, 'primary target differs'):
            review.verify_reverse(row, reverse)


if __name__ == '__main__':
    unittest.main()
