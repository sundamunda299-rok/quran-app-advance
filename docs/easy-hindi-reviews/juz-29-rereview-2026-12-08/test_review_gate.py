#!/usr/bin/env python3
"""Concrete controls for Para 29 highlights and retained review evidence.

Only in-memory values and temporary copies are mutated. These controls cannot
alter Quran sources or convert an unexecuted native run into passing evidence.
"""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import verify_review as V


class ParaTwentyNineRereviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = V.load_baseline()
        cls.layers = V.read_layers()
        _, cls.cards = V.verify_layers(cls.layers, V.canonical_words(V.ROOT))
        cls.cases = {kind: V.read(V.HERE / f'{kind}-cases.json')
                     for kind in ('literal', 'reverse', 'note')}
        cls.adjustments = V.read(V.HERE / 'fixture-adjustments.json')

    def test_current_independent_expectations_pass(self):
        V.verify_cases(self.layers, self.cards, self.cases)

    def test_fortune_teller_phrase_cannot_highlight_neighboring_qawl(self):
        changed = copy.deepcopy(self.layers)
        for kind in ('source', 'runtime'):
            row = changed[kind]['69:42']
            part = next(part for clause in row['clauses'] for part in clause['hindi']
                        if part[0] == 3 and any(map(V.lexical, part[1])))
            part[:] = [2, part[1], [3]]
        # The real w3 forward highlight still survives through the shared owner.
        # A separate literal/reverse oracle must reject the extra w2 ownership.
        with self.assertRaisesRegex(ValueError, 'Wrong (complete Hindi highlight|primary Arabic reverse owner)'):
            V.verify_cases(changed, self.cards, self.cases)

    def test_context_card_cannot_drop_the_reviewed_shared_postposition(self):
        changed = copy.deepcopy(self.cards)
        changed['70:40', 4]['context'] = 'पूरबों'
        with self.assertRaisesRegex(ValueError, 'word-card meaning differs: 70:40 w4'):
            V.verify_cases(self.layers, changed, self.cases)

    def test_context_card_cannot_borrow_neighboring_explicit_pronoun(self):
        changed = copy.deepcopy(self.cards)
        changed['76:28', 7]['context'] = 'हम उनकी जगह ले आएँगे'
        with self.assertRaisesRegex(ValueError, 'word-card meaning differs: 76:28 w7'):
            V.verify_cases(self.layers, changed, self.cases)

    def test_a_source_edit_after_reading_is_rejected(self):
        changed = copy.deepcopy(self.layers['source'])
        changed['69:42']['teacherSummary'] += ' बदला हुआ पाठ'
        with self.assertRaisesRegex(ValueError, 'Source changed after its recorded reading'):
            V.verify_readings(changed, self.baseline)

    def test_missing_ayah_from_a_reading_receipt_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para29-reading-control-') as temporary:
            directory = Path(temporary)
            for filename in ('reviewer-a-reading-record.json', 'reviewer-b-reading-record.json',
                             'lead-reading-record.json'):
                value = V.read(V.HERE / filename)
                if filename == 'reviewer-a-reading-record.json':
                    value['rows'] = value['rows'][:-1]
                (directory / filename).write_text(json.dumps(value, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Reading coverage missing'):
                V.verify_readings(self.layers['source'], self.baseline, directory)

    def test_baseline_cannot_be_refreshed_silently(self):
        with tempfile.TemporaryDirectory(prefix='para29-baseline-control-') as temporary:
            directory = Path(temporary)
            (directory / 'baseline-scope.json').write_bytes(
                (V.HERE / 'baseline-scope.json').read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'accepted baseline changed'):
                V.load_baseline(directory)

    def test_existing_native_assertion_cannot_be_rewritten(self):
        original = (V.ROOT / V.NATIVE).read_bytes()
        changed = original.replace(b'assertFalse("Whitespace should not select either word"',
                                   b'assertTrue("Whitespace should not select either word"', 1)
        self.assertNotEqual(changed, original)
        with self.assertRaisesRegex(ValueError, 'Existing native methods or helper logic changed'):
            V.verify_native_addition(changed, self.baseline)

    def test_the_new_native_method_cannot_be_removed(self):
        original = (V.ROOT / V.NATIVE).read_bytes()
        changed = original.replace(V.ADDED_NATIVE_METHOD.encode(), b'', 1)
        with self.assertRaisesRegex(ValueError, 'must be present exactly once'):
            V.verify_native_addition(changed, self.baseline)

    def test_unrecorded_inherited_oracle_edit_is_rejected(self):
        path = 'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json'
        baseline = {'retainedFixtureJson': {path: self.baseline['retainedFixtureJson'][path]}}
        adjustments = [row for row in self.adjustments if row['path'] == path]
        indices = {row['index'] for row in adjustments}
        with tempfile.TemporaryDirectory(prefix='para29-fixture-control-') as temporary:
            target = Path(temporary) / path
            target.parent.mkdir(parents=True)
            cases = V.read(V.ROOT / path)
            index = next(i for i in range(len(cases)) if i not in indices)
            cases[index]['pieces'][0]['text'] += ' अतिरिक्त'
            target.write_text(json.dumps(cases, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Inherited cases, ordering or unrecorded expectations changed'):
                V.verify_retained_fixtures(temporary, baseline, adjustments)

    def test_an_inherited_oracle_cannot_be_deleted(self):
        path = 'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json'
        baseline = {'retainedFixtureJson': {path: self.baseline['retainedFixtureJson'][path]}}
        with tempfile.TemporaryDirectory(prefix='para29-fixture-count-control-') as temporary:
            target = Path(temporary) / path
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps(V.read(V.ROOT / path)[:-1], ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Inherited fixture count changed'):
                V.verify_retained_fixtures(temporary, baseline, [])


if __name__ == '__main__':
    unittest.main()
