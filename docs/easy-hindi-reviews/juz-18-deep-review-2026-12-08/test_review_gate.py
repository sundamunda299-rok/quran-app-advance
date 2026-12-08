#!/usr/bin/env python3
"""Mutation controls for real Para 18 ownership, card and boundary regressions.

All mutations are in memory. Authored readings and independent expectations are
never rewritten to make a failing test pass.
"""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = importlib.util.spec_from_file_location('para18_review', HERE / 'verify.py')
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
        for surah in (23, 24, 25):
            for kind, path in (
                    ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                    ('expanded', f'data/easy-hindi/{surah:03}.json'),
                    ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
                cls.layers[kind].update((ref, row) for ref, row in
                    V.rows_by_ref((ROOT / path).read_bytes(), path).items() if ref in V.REFS)
        cls.cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
                     for kind in ('literal', 'reverse', 'note', 'clause')}
        cls.canonical = V.canonical_words(ROOT)

    def oracles(self, layers=None, cases=None):
        rows = layers or self.layers
        return V.verify_oracles(rows['source'], rows['runtime'], rows['expanded'], cases or self.cases)

    def test_real_independent_expectations_pass(self):
        self.oracles()

    def test_arabic_neighbor_cannot_share_the_selection(self):
        rows = copy.deepcopy(self.layers)
        case = self.cases['literal'][0]
        clause = next(c for c in rows['source'][case['ref']]['clauses']
                      if c['startWord'] <= case['word'] <= c['endWord'])
        part = next(p for p in clause['hindi'] if p[0] and p[0] != case['word']
                    and any(map(V.lexical, p[1])) and (len(p) < 3 or case['word'] not in p[2]))
        if len(part) == 2:
            part.append([])
        part[2].append(case['word'])
        with self.assertRaisesRegex(ValueError, 'Wrong source complete highlight'):
            self.oracles(rows)

    def test_reverse_owner_is_independent_of_the_highlight(self):
        cases = copy.deepcopy(self.cases)
        cases['reverse'][0]['word'] += 1
        with self.assertRaisesRegex(ValueError, 'Hindi primary owner'):
            self.oracles(cases=cases)

    def test_base_cannot_be_replaced_by_the_whole_clause(self):
        cases = copy.deepcopy(self.cases)
        cases['note'][0]['base'] += ' बदला हुआ अर्थ'
        with self.assertRaisesRegex(ValueError, 'Wrong base'):
            self.oracles(cases=cases)

    def test_context_is_not_interchangeable_with_base(self):
        cases = copy.deepcopy(self.cases)
        cases['note'][0]['context'] += ' अतिरिक्त पड़ोसी शब्द'
        with self.assertRaisesRegex(ValueError, 'Wrong context'):
            self.oracles(cases=cases)

    def test_required_visible_explanation_cannot_disappear(self):
        cases = copy.deepcopy(self.cases)
        cases['note'][0]['noteContains'] = 'अनुपस्थित अनिवार्य स्पष्टीकरण'
        with self.assertRaisesRegex(ValueError, 'Missing explanation'):
            self.oracles(cases=cases)

    def test_wrong_clause_boundary_is_rejected(self):
        cases = copy.deepcopy(self.cases)
        cases['clause'][0]['ranges'][0][1] += 1
        with self.assertRaisesRegex(ValueError, 'clause boundaries'):
            self.oracles(cases=cases)

    def test_multiword_arabic_group_is_rejected(self):
        rows = copy.deepcopy(self.layers['source'])
        rows['23:1']['clauses'][0]['links'][0][1] += 1
        with self.assertRaisesRegex(ValueError, 'Every Arabic word needs its own link'):
            V.verify_word_links(rows, self.canonical)

    def test_unlinked_hindi_particle_is_rejected(self):
        rows = copy.deepcopy(self.layers['source'])
        part = next(p for p in rows['23:1']['clauses'][0]['hindi'] if any(map(V.lexical, p[1])))
        part[:] = [0, part[1]]
        with self.assertRaisesRegex(ValueError, 'Unlinked Hindi lexical fragment'):
            V.verify_word_links(rows, self.canonical)

    def test_wrong_previous_ayah_word_is_rejected(self):
        cases = json.loads((HERE / 'continuation-cases.json').read_text())
        cases[0]['continuedFrom'] = 'Q:23:19:W:2'
        with self.assertRaisesRegex(ValueError, 'continued-verb owner'):
            V.verify_continuations(self.layers['source'], self.layers['runtime'], cases)

    def test_para_nineteen_survives_in_all_three_layers(self):
        for path in ('source-vault/easy-hindi/surah-025.json',
                     'data/easy-hindi/025.json', 'app/src/main/assets/easy-hindi/025.json'):
            with self.subTest(path=path):
                raw = (ROOT / path).read_bytes()
                value = json.loads(raw)
                row = value['verses']['21'] if isinstance(value, dict) else next(r for r in value if r['ref'] == '25:21')
                row['teacherSummary'] += ' दायरे के बाहर बदलाव'
                with self.assertRaisesRegex(ValueError, 'Outside-Para-18 row changed'):
                    V.verify_scope(raw, encoded(value), path)

    def test_short_particle_needs_an_unambiguous_anchor(self):
        with self.assertRaisesRegex(ValueError, 'Missing/ambiguous fragment'):
            V.locate('सेना से लड़ने की', 'सेना से लड़ने की', 'से')
        self.assertEqual(V.locate('सेना से लड़ने की', ' से ', 'से'), (5, 7))

    def test_historical_case_outside_this_para_cannot_change(self):
        raw = (ROOT / 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json').read_bytes()
        changed = json.loads(raw)
        changed[0]['hindi'] += ' अनधिकृत'
        with self.assertRaisesRegex(ValueError, 'outside Para 18 changed'):
            V.verify_legacy_case_scope(raw, encoded(changed))

    def test_unknown_predecessor_cannot_inherit_publication(self):
        from para18_publication import published_digest
        for path in V.TRANSITIONS:
            self.assertEqual(published_digest(path, '0' * 64), '0' * 64)

    def test_embedded_speech_cannot_swallow_the_next_speaker(self):
        cases = json.loads((HERE / 'quotation-cases.json').read_text())
        case = next(c for c in cases if c['firstRef'] == '25:7')
        rows = copy.deepcopy(self.layers)
        for layer in rows.values():
            layer['25:8']['fullAyahEasy'] = layer['25:8']['fullAyahEasy'].replace('खाता।”', 'खाता।')
        with self.assertRaisesRegex(ValueError, 'quotation boundary'):
            V.verify_quotation_continuity(rows, [case])


if __name__ == '__main__':
    unittest.main()
