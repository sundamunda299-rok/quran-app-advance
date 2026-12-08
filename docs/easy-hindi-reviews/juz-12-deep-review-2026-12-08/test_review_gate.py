#!/usr/bin/env python3
"""Adversarial checks for scope preservation and the explicit ellipsis rule."""
import copy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import retained_identity as identity
import verify as review


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


class ParaTwelveReviewGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = identity.baseline_inputs(ROOT)
        cls.transition = json.loads((HERE / 'publication-transition.json').read_text())
        cls.layers = {'source': {}, 'runtime': {}, 'expanded': {}}
        for surah in (11, 12):
            for kind, path in (
                    ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                    ('expanded', f'data/easy-hindi/{surah:03}.json'),
                    ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
                cls.layers[kind].update({ref: row for ref, row in identity.rows_by_ref(
                    (ROOT / path).read_bytes(), path).items() if ref in review.REFS})

    def test_exact_successor_authenticates_before_historical_replay(self):
        self.assertEqual(self.before, identity.verified_baseline_inputs(ROOT))

    def test_unrecorded_byte_cannot_inherit_a_reading_receipt(self):
        path = 'source-vault/easy-hindi/surah-011.json'
        with self.assertRaisesRegex(ValueError, 'Exact Para 12 publication identity'):
            identity.validate_current_file(path, self.before[path], (ROOT / path).read_bytes() + b' ',
                                           self.transition['files'][path])

    def reject_outside_row(self, path, ref):
        value = json.loads((ROOT / path).read_bytes())
        row = value['verses'][ref.split(':')[1]] if isinstance(value, dict) else next(
            row for row in value if row['ref'] == ref)
        row['teacherSummary'] += ' अनुचित बदलाव'
        raw = encode(value)
        receipt = copy.deepcopy(self.transition['files'][path])
        # A refreshed whole-file digest must not bypass the row-scope guard.
        receipt['afterSha256'] = identity.sha(raw)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-12 row changed'):
            identity.validate_current_file(path, self.before[path], raw, receipt)

    def test_previous_para_eleven_row_stays_protected(self):
        self.reject_outside_row('source-vault/easy-hindi/surah-011.json', '11:5')

    def test_following_para_thirteen_row_stays_protected(self):
        self.reject_outside_row('source-vault/easy-hindi/surah-012.json', '12:53')

    def test_runtime_rows_stay_protected_after_outer_rehash(self):
        self.reject_outside_row('app/src/main/assets/easy-hindi/012.json', '12:53')

    def test_export_rows_stay_protected_after_outer_rehash(self):
        self.reject_outside_row('data/easy-hindi/011.json', '11:5')

    def test_reported_possessive_error_is_detected(self):
        source = copy.deepcopy(self.layers['source'])
        target = next(part for clause in source['11:6']['clauses'] for part in clause['hindi']
                      if part[1].strip() == 'जिसकी')
        target[0] = 6  # Original wrong exception-particle owner instead of رزقها.
        with self.assertRaisesRegex(ValueError, 'Wrong source literal selection'):
            review.verify_oracles(source, self.layers['runtime'], self.layers['expanded'])

    def test_elided_verb_cannot_be_falsely_owned_by_waila(self):
        source = copy.deepcopy(self.layers['source'])
        target = next(part for part in source['11:84']['clauses'][0]['hindi'] if part[1] == 'हमने ')
        target[0] = 1
        with self.assertRaisesRegex(ValueError, 'Unexpected unlinked Hindi'):
            review.verify_implied_clauses(source, self.layers['runtime'])

    def test_same_verse_cannot_gain_an_extra_unlinked_word(self):
        source = copy.deepcopy(self.layers['source'])
        target = next(part for part in source['11:50']['clauses'][0]['hindi'] if part[1] == 'आद ')
        target[0] = 0
        with self.assertRaisesRegex(ValueError, 'Unexpected unlinked Hindi'):
            review.verify_implied_clauses(source, self.layers['runtime'])

    def test_witness_statement_cannot_end_before_second_condition(self):
        for layer in self.layers:
            with self.subTest(layer=layer):
                changed = copy.deepcopy(self.layers)
                changed[layer]['12:26']['fullAyahEasy'] += '”'
                with self.assertRaisesRegex(ValueError, 'quotation'):
                    review.verify_quotations(changed['source'], changed['runtime'], changed['expanded'])

    def test_continued_speech_cannot_lose_its_final_closing_quote(self):
        changed = copy.deepcopy(self.layers)
        changed['runtime']['12:41']['fullAyahEasy'] = changed['runtime']['12:41']['fullAyahEasy'].rstrip('”')
        with self.assertRaisesRegex(ValueError, 'quotation'):
            review.verify_quotations(changed['source'], changed['runtime'], changed['expanded'])

    def test_continued_speech_cannot_close_and_reopen_midverse(self):
        changed = copy.deepcopy(self.layers)
        changed['expanded']['12:39']['fullAyahEasy'] += '” “'
        with self.assertRaisesRegex(ValueError, 'continuous quotation'):
            review.verify_quotations(changed['source'], changed['runtime'], changed['expanded'])


if __name__ == '__main__':
    unittest.main()
