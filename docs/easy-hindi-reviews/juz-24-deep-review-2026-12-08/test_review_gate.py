#!/usr/bin/env python3
"""Adversarial controls mutate memory only; no Quran files are modified."""
import copy
import sys
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_review as V


class ParaTwentyFourGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = V.read_layers()
        cls.cases = V.read_cases()
        cls.canonical = V.canonical_words(V.ROOT)

    def test_published_data_and_independent_oracles_pass(self):
        result = V.verify_cards_and_targets(self.layers, self.canonical)
        self.assertEqual(result['arabicBodyWords'], 2520)
        self.assertEqual(result['ayahs'], 175)
        V.verify_oracles(self.layers, self.cases)
        V.verify_clauses_and_continuity(self.layers, self.cases)
        V.verify_regressions(self.layers)
        self.assertEqual(V.verify_opening_scope()['openingArabicWords'], 8)

    def test_runtime_context_cannot_silently_differ_from_export(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['39:32']['clauses'][0]['links'][0][2] = 'गलत संदर्भ'
        with self.assertRaisesRegex(ValueError, 'Runtime card differs.*contextMeaning'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_runtime_note_cannot_silently_differ_from_export(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['41:31']['clauses'][0]['links'][0][3] = 'गलत वक्ता'
        with self.assertRaisesRegex(ValueError, 'Runtime card differs.*teacherNote'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_source_link_note_cannot_silently_differ_from_runtime(self):
        layers = copy.deepcopy(self.layers)
        layers['source']['41:4']['clauses'][0]['links'][0][3] = 'स्रोत लिंक की असंबंधित टिप्पणी'
        with self.assertRaisesRegex(ValueError, 'Authored link note differs'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_arabic_neighbours_cannot_be_regrouped(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['40:3']['clauses'][0]['links'][0][1] = 2
        with self.assertRaisesRegex(ValueError, 'Neighbouring Arabic words still grouped'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_short_hindi_particle_cannot_become_unlinked(self):
        layers = copy.deepcopy(self.layers)
        for clause in layers['runtime']['39:38']['clauses']:
            target = next((p for p in clause['hindi'] if p[1].strip() == 'के'), None)
            if target is not None:
                target[:] = [0, target[1]]
                break
        else:
            self.fail('The independently reviewed के target is absent')
        with self.assertRaisesRegex(ValueError, 'Unlinked lexical Hindi'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_literal_highlight_cannot_absorb_an_extra_neighbour(self):
        for case in self.cases['literal']:
            layers = copy.deepcopy(self.layers)
            for clause in layers['runtime'][case['ref']]['clauses']:
                if not any(link[0] == case['word'] for link in clause['links']):
                    continue
                for part in clause['hindi']:
                    shared = part[2] if len(part) == 3 else []
                    if not part[0] or part[0] == case['word'] or case['word'] in shared or not any(map(V.lexical, part[1])):
                        continue
                    if len(part) == 2:
                        part.append(shared)
                    shared.append(case['word'])
                    with self.assertRaisesRegex(ValueError, 'Wrong runtime literal'):
                        V.verify_oracles(layers, self.cases)
                    return
        self.fail('No literal case with a separate adjacent target')

    def test_changed_literal_fixture_is_not_accepted_by_coincidence(self):
        cases = copy.deepcopy(self.cases)
        case = cases['literal'][0]
        original = case['pieces'][0]
        row = self.layers['source'][case['ref']]
        start, stop = V.locate(row['fullAyahEasy'], original['anchor'], original['text'])
        selected = {i for left, right, _, owners, _ in V.ranges(row) if case['word'] in owners
                    for i in range(left, right) if V.lexical(row['fullAyahEasy'][i])}
        other = next(i for i, char in enumerate(row['fullAyahEasy']) if V.lexical(char) and i not in selected)
        first, last = min(start, other), max(stop, other + 1)
        case['pieces'] = [{'anchor': row['fullAyahEasy'], 'text': row['fullAyahEasy'][first:last]}]
        with self.assertRaisesRegex(ValueError, 'Wrong source literal'):
            V.verify_oracles(self.layers, cases)

    def test_reverse_primary_cannot_hide_in_shared_membership(self):
        for case in self.cases['reverse']:
            layers = copy.deepcopy(self.layers)
            row = layers['runtime'][case['ref']]
            first, last = V.locate(row['fullAyahEasy'], case['anchor'], case['text'])
            for left, right, primary, _, part in V.ranges(row):
                if not primary or left >= last or first >= right:
                    continue
                if not any(map(V.lexical, row['fullAyahEasy'][max(first, left):min(last, right)])):
                    continue
                clause = next(c for c in row['clauses'] if any(candidate is part for candidate in c['hindi']))
                other = next((link[0] for link in clause['links'] if link[0] != part[0]), None)
                if other is None:
                    continue
                old = part[0]
                part[:] = [other, part[1], [old]]
                only_reverse = copy.deepcopy(self.cases)
                only_reverse['literal'] = [item for item in only_reverse['literal'] if item['ref'] != case['ref']]
                self.assertTrue(only_reverse['literal'])
                with self.assertRaisesRegex(ValueError, 'Wrong runtime reverse owner'):
                    V.verify_oracles(layers, only_reverse)
                return
        self.fail('No reverse target with a separate Arabic primary')

    def test_matching_wrong_cards_still_fail_the_authored_note_oracle(self):
        layers = copy.deepcopy(self.layers)
        case = self.cases['note'][0]
        word = V.word_map(layers)[case['ref'], case['word']]
        word['contextMeaning'] = 'अस्वीकृत नया अर्थ'
        for clause in layers['runtime'][case['ref']]['clauses']:
            for link in clause['links']:
                if link[0] == case['word']:
                    link[2] = word['contextMeaning']
        with self.assertRaisesRegex(ValueError, 'Wrong context'):
            V.verify_oracles(layers, self.cases)

    def test_canonical_arabic_cannot_change_with_hindi(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['39:32']['clauses'][0]['arTokens'][0]['text'] = 'تغيير'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic differs'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_an_ayah_cannot_be_omitted(self):
        layers = copy.deepcopy(self.layers)
        del layers['source']['41:46']
        with self.assertRaisesRegex(ValueError, 'Exactly 175 ordered Para 24 ayahs'):
            V.verify_cards_and_targets(layers, self.canonical)

    def test_short_particle_anchor_cannot_match_inside_another_word(self):
        with self.assertRaisesRegex(ValueError, 'Missing or ambiguous fragment'):
            V.locate('सेना से लड़ने की', 'सेना से लड़ने की', 'से')
        self.assertEqual(V.locate('सेना से लड़ने की', ' से ', 'से'), (5, 7))

    def test_vocative_cannot_be_detached_from_its_reviewed_request(self):
        layers = copy.deepcopy(self.layers)
        case = next(case for case in self.cases['clause'] if 'joinedRange' in case)
        row = layers['source'][case['ref']]
        clause = next(c for c in row['clauses']
                      if [c['startWord'], c['endWord']] == case['joinedRange'])
        clause.pop('keepTogether', None)
        with self.assertRaisesRegex(ValueError, 'Reviewed source joined clause was split'):
            V.verify_clauses_and_continuity(layers, self.cases)

    def test_visible_continuation_note_cannot_disappear(self):
        layers = copy.deepcopy(self.layers)
        case = self.cases['continuation-notes'][0]
        for clause in layers['runtime'][case['ref']]['clauses']:
            for link in clause['links']:
                if link[0] == case['word']:
                    link[3] = 'बिना अगले वाक्य का संबंध बताए सामान्य टिप्पणी'
        with self.assertRaisesRegex(ValueError, 'Missing runtime continuation note'):
            V.verify_clauses_and_continuity(layers, self.cases)

    def test_reviewed_complete_sentence_cannot_silently_change(self):
        layers = copy.deepcopy(self.layers)
        case = next(case for case in self.cases['full-text'] if 'text' in case)
        layers['expanded'][case['ref']]['fullAyahEasy'] += ' अतिरिक्त अस्वीकृत कथन।'
        with self.assertRaisesRegex(ValueError, 'Wrong expanded reviewed full text'):
            V.verify_clauses_and_continuity(layers, self.cases)


if __name__ == '__main__':
    unittest.main()
