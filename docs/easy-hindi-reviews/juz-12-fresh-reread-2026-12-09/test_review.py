#!/usr/bin/env python3
"""Negative checks for the exact correction scope and retained native coverage."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


V = load('juz12_review_under_test', HERE / 'verify.py')
I = load('juz12_integration_under_test', HERE / 'integration.py')
H = load('juz12_accepted_native_parser', I.ROOT / I.HELPER)


class ReviewScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = sum((V.read_json(V.original(f'source-vault/easy-hindi/surah-{s:03}.json'))
                          for s in (11, 12)), [])
        cls.corrected = copy.deepcopy(cls.before)
        for row in cls.corrected:
            for (ref, path), (_, new) in V.EDITS.items():
                if row['ref'] == ref:
                    target = row
                    for key in path[:-1]:
                        target = target[key]
                    target[path[-1]] = new

    def altered(self, ref):
        rows = copy.deepcopy(self.corrected)
        return rows, next(row for row in rows if row['ref'] == ref)

    def rejected(self, rows):
        with self.assertRaisesRegex(ValueError, 'outside the exact seven'):
            V.checked_source(self.before, rows)

    def test_exact_seven_fields_are_accepted(self):
        self.assertEqual(V.checked_source(self.before, self.corrected), set(V.EDITS))

    def test_main_paragraph_change_is_rejected(self):
        rows, row = self.altered('11:6')
        row['fullAyahEasy'] += ' अतिरिक्त अर्थ।'
        self.rejected(rows)

    def test_shifted_arabic_word_owner_is_rejected(self):
        rows, row = self.altered('12:5')
        row['clauses'][0]['links'][7][0] = 9
        self.rejected(rows)

    def test_missing_runtime_link_context_fix_is_rejected(self):
        rows, row = self.altered('12:5')
        row['clauses'][0]['links'][7][2] = 'वरना वे चलेंगे'
        self.rejected(rows)

    def test_unreviewed_card_note_change_is_rejected(self):
        rows, row = self.altered('12:5')
        row['wordMeanings']['8']['teacherNote'] = 'गलत कार्ड नोट'
        self.rejected(rows)

    def test_outside_para_twelve_change_is_rejected(self):
        rows, row = self.altered('12:53')
        row['teacherSummary'] += ' बदला हुआ।'
        self.rejected(rows)

    def test_duplicate_correction_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            V.read_json('{"before": "accepted", "before": "replacement"}')


class PreservationTests(unittest.TestCase):
    def test_exact_native_addition_preserves_all_old_methods(self):
        I.verify_native(H, (I.ROOT / I.NATIVE).read_bytes())

    def test_changed_old_native_method_is_rejected(self):
        raw = (I.ROOT / I.NATIVE).read_bytes()
        old, _ = H.native_methods(I.original(I.NATIVE))
        name, body = next(iter(old.items()))
        changed = raw.replace(body.encode(), body.replace(name, name + 'Weakened', 1).encode(), 1)
        with self.assertRaisesRegex(ValueError, 'Native test inventory'):
            I.verify_native(H, changed)

    def test_weakened_new_context_assertion_is_rejected(self):
        raw = (I.ROOT / I.NATIVE).read_bytes()
        current, _ = H.native_methods(raw)
        body = current[I.NEW_NATIVE_METHOD]
        self.assertIn('वरना वे चाल चलेंगे', body)
        changed = raw.replace(body.encode(), body.replace('वरना वे चाल चलेंगे', 'वरना वे चलेंगे').encode(), 1)
        with self.assertRaisesRegex(ValueError, 'Reviewed native addition'):
            I.verify_native(H, changed)

    def test_all_historical_replay_arguments_are_preserved(self):
        before = I.original(I.WORKFLOW).decode()
        after = I.expected_workflow().decode()
        old_gate = f'python3 {I.PREVIOUS}/integration.py'
        routes = [line for line in before.splitlines() if old_gate in line]
        self.assertEqual(len(routes), 11)
        for line in routes:
            self.assertIn(line.replace(old_gate, f'python3 {I.DIRECTORY}/integration.py'), after)
        for name in ('verify.py', 'test_review.py', 'test_integration.py'):
            self.assertIn(f'python3 {I.DIRECTORY}/integration.py --previous-script {name}', after)
        self.assertIn('parent: [main, para26]', after)
        self.assertIn('run_parallel_reader.py', after)


if __name__ == '__main__':
    unittest.main(verbosity=2)
