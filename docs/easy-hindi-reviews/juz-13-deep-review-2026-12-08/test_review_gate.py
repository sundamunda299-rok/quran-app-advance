#!/usr/bin/env python3
"""Adversarial controls for the Para 13 publication and independent oracles."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import retained_identity as identity
import verify as review


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


class ParaThirteenReviewGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = identity.baseline_inputs(ROOT)
        cls.transition = review.read_json('publication-transition.json')
        cls.all_layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
        for surah in (12, 13, 14):
            for kind, path in (
                    ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                    ('expanded', f'data/easy-hindi/{surah:03}.json'),
                    ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
                cls.all_layers[kind].update(identity.rows_by_ref((ROOT / path).read_bytes(), path))
        cls.layers = {kind: {ref: row for ref, row in rows.items() if ref in review.REFS}
                      for kind, rows in cls.all_layers.items()}

    def test_exact_successor_authenticates_before_historical_replay(self):
        self.assertEqual(self.before, identity.verified_baseline_inputs(ROOT))

    def test_unrecorded_byte_cannot_inherit_a_reading_receipt(self):
        path = 'source-vault/easy-hindi/surah-013.json'
        with self.assertRaisesRegex(ValueError, 'Exact Para 13 publication identity'):
            identity.validate_current_file(path, self.before[path], (ROOT / path).read_bytes() + b' ',
                                           self.transition['files'][path])

    def reject_previous_para(self, path):
        value = json.loads((ROOT / path).read_bytes())
        row = value['verses']['52'] if isinstance(value, dict) else next(r for r in value if r['ref'] == '12:52')
        row['teacherSummary'] += ' अनुचित बदलाव'
        raw = encode(value)
        receipt = copy.deepcopy(self.transition['files'][path])
        receipt['afterSha256'] = identity.sha(raw)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-13 row changed'):
            identity.validate_current_file(path, self.before[path], raw, receipt)

    def test_para_twelve_source_survives_even_after_outer_rehash(self):
        self.reject_previous_para('source-vault/easy-hindi/surah-012.json')

    def test_para_twelve_runtime_survives_even_after_outer_rehash(self):
        self.reject_previous_para('app/src/main/assets/easy-hindi/012.json')

    def test_para_twelve_export_survives_even_after_outer_rehash(self):
        self.reject_previous_para('data/easy-hindi/012.json')

    def test_neighbour_cannot_gain_the_literal_selection(self):
        source = copy.deepcopy(self.layers['source'])
        case = review.read_json('literal-cases.json')[0]
        row = source[case['ref']]
        clause = next(c for c in row['clauses'] if c['startWord'] <= case['word'] <= c['endWord'])
        part = next(p for p in clause['hindi'] if p[0] == case['word'] and any(map(review.lexical, p[1])))
        part[0] = next(link[0] for link in clause['links'] if link[0] != case['word'])
        with self.assertRaisesRegex(ValueError, 'Wrong source literal selection'):
            review.verify_oracles(source, self.layers['runtime'], self.layers['expanded'])

    def test_broad_selection_cannot_include_an_extra_neighbour(self):
        source = copy.deepcopy(self.layers['source'])
        case = review.read_json('literal-cases.json')[0]
        row = source[case['ref']]
        clause = next(c for c in row['clauses'] if c['startWord'] <= case['word'] <= c['endWord'])
        part = next(p for p in clause['hindi'] if p[0] and p[0] != case['word']
                    and any(map(review.lexical, p[1])) and (len(p) < 3 or case['word'] not in p[2]))
        if len(part) == 2:
            part.append([])
        part[2].append(case['word'])
        with self.assertRaisesRegex(ValueError, 'Wrong source literal selection'):
            review.verify_oracles(source, self.layers['runtime'], self.layers['expanded'])

    def test_reverse_owner_is_checked_independently_of_highlight(self):
        original = review.read_json
        reverse = copy.deepcopy(original('reverse-cases.json'))
        reverse[0]['word'] += 1
        with patch.object(review, 'read_json', side_effect=lambda path: reverse if path == 'reverse-cases.json' else original(path)):
            with self.assertRaisesRegex(ValueError, 'Wrong source reverse owner'):
                review.verify_oracles(self.layers['source'], self.layers['runtime'], self.layers['expanded'])

    def test_reviewed_card_cannot_disappear_from_runtime(self):
        runtime = copy.deepcopy(self.layers['runtime'])
        case = review.read_json('note-cases.json')[0]
        clause = next(c for c in runtime[case['ref']]['clauses']
                      if c['links'][0][0] <= case['word'] <= c['links'][-1][1])
        link = next(link for link in clause['links'] if link[0] == case['word'])
        link[4] = 'गलत मूल अर्थ'
        with self.assertRaisesRegex(ValueError, 'Runtime lost reviewed baseMeaning'):
            review.verify_oracles(self.layers['source'], runtime, self.layers['expanded'])

    def test_missing_shared_owner_is_rejected(self):
        source = copy.deepcopy(self.layers['source'])
        part = next(part for row in source.values() for clause in row['clauses']
                    for part in clause['hindi'] if len(part) == 3 and isinstance(part[2], list) and part[2])
        part.pop()
        with self.assertRaisesRegex(ValueError, 'shared Hindi ownership'):
            review.verify_shared_and_complete(source, self.layers['runtime'])

    def test_additional_unreviewed_shared_owner_is_rejected(self):
        source = copy.deepcopy(self.layers['source'])
        for row in source.values():
            for clause in row['clauses']:
                candidate = next((p for p in clause['hindi'] if len(p) == 3 and isinstance(p[2], list) and p[2]), None)
                if candidate is None:
                    continue
                neighbour = next(link[0] for link in clause['links']
                                 if link[0] not in [candidate[0]] + candidate[2])
                candidate[2].append(neighbour)
                with self.assertRaisesRegex(ValueError, 'shared Hindi ownership'):
                    review.verify_shared_and_complete(source, self.layers['runtime'])
                return
        self.fail('The reviewed grammatical-sharing fixture was not exercised')

    def test_no_lexical_hindi_fragment_can_silently_lose_its_owner(self):
        source = copy.deepcopy(self.layers['source'])
        part = next(p for row in source.values() for c in row['clauses'] for p in c['hindi']
                    if p[0] and any(map(review.lexical, p[1])))
        part[:] = [0, part[1]]
        with self.assertRaisesRegex(ValueError, 'Unlinked Hindi lexical character'):
            review.verify_shared_and_complete(source, self.layers['runtime'])

    def test_speech_cannot_close_early(self):
        cases = review.read_json('quotation-cases.json')
        case = next(c for c in cases if 'ref' in c and c['ref'] in review.REFS and c['closeCount'] == 0)
        for layer in self.all_layers:
            with self.subTest(layer=layer):
                changed = copy.deepcopy(self.all_layers)
                changed[layer][case['ref']]['fullAyahEasy'] += '”'
                with self.assertRaisesRegex(ValueError, 'quotation count'):
                    review.verify_quotations(changed)

    def test_continued_speech_cannot_lose_its_close(self):
        cases = review.read_json('quotation-cases.json')
        case = next(c for c in cases if 'ref' in c and c['closeCount'] > 0)
        changed = copy.deepcopy(self.all_layers)
        changed['runtime'][case['ref']]['fullAyahEasy'] = changed['runtime'][case['ref']]['fullAyahEasy'].replace('”', '', 1)
        with self.assertRaisesRegex(ValueError, 'quotation count'):
            review.verify_quotations(changed)

    def test_explanatory_ellipsis_cannot_return_as_a_false_main_word(self):
        for layer in self.layers:
            with self.subTest(layer=layer):
                changed = copy.deepcopy(self.layers)
                changed[layer]['13:31']['fullAyahEasy'] += ' तो वह यही क़ुरआन होता।'
                with self.assertRaisesRegex(ValueError, 'ellipsis conclusion masquerades as Arabic'):
                    review.verify_ellipses(changed)

    def test_ellipsis_note_must_reach_the_displayed_runtime_card(self):
        changed = copy.deepcopy(self.layers)
        link = next(link for c in changed['runtime']['13:33']['clauses'] for link in c['links'] if link[0] == 1)
        link[3] = 'तुलना का सवाल।'
        with self.assertRaisesRegex(ValueError, 'visible ellipsis explanation'):
            review.verify_ellipses(changed)

    def test_a_single_reader_cannot_be_counted_twice(self):
        original = review.read_json
        ledger = copy.deepcopy(original('reading-ledger.json'))
        ledger[0]['independentReading'] = ledger[0]['firstReading']
        with patch.object(review, 'read_json', side_effect=lambda path: ledger if path == 'reading-ledger.json' else original(path)):
            with self.assertRaisesRegex(ValueError, 'different reviewer'):
                review.verify_readings(original('scope.json'), self.layers['source'])

    def test_content_cannot_advance_after_the_recorded_reading(self):
        source = copy.deepcopy(self.layers['source'])
        source['12:53']['teacherSummary'] += ' बदला हुआ'
        with self.assertRaisesRegex(ValueError, 'Row changed after reading'):
            review.verify_readings(review.read_json('scope.json'), source)


if __name__ == '__main__':
    unittest.main()
