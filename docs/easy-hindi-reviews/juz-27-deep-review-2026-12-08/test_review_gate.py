#!/usr/bin/env python3
"""Isolated regression controls for the Para 27 independent review gate.

Every mutant exists only in copied Python values or mocked reads. No test writes
source, generated assets, review ledgers, fixtures, or frozen native inputs.
Coherent alignment mutants are compiled with the real publisher first: they must
pass publication parity and then fail the independently authored expectations.
"""
from __future__ import annotations

import copy
from contextlib import contextmanager
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import verify as gate
from build_easy_hindi import runtime_clause


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = gate.verify_scope()
        cls.canonical = gate.canonical_words()
        cls.sources, cls.runtime, cls.exported = gate.load_scope()

    def layers(self):
        return copy.deepcopy((self.sources, self.runtime, self.exported))

    @contextmanager
    def replace_json_read(self, name, value):
        """Replace one audit JSON read; preserve every other real input."""
        target = gate.AUDIT / name
        original = gate.read

        def read(path):
            return copy.deepcopy(value) if path == target else original(path)

        with patch.object(gate, 'read', read):
            yield

    @contextmanager
    def replace_text_read(self, path, value):
        original = Path.read_text

        def read_text(candidate, *args, **kwargs):
            return value if candidate == path else original(candidate, *args, **kwargs)

        with patch.object(Path, 'read_text', read_text):
            yield

    @contextmanager
    def replace_bytes_read(self, path, value):
        original = Path.read_bytes

        def read_bytes(candidate, *args, **kwargs):
            return value if candidate == path else original(candidate, *args, **kwargs)

        with patch.object(Path, 'read_bytes', read_bytes):
            yield

    def recompile(self, ref, sources, runtime, exported):
        """Publish a copied mutant without changing any independent answers."""
        arabic = self.canonical[ref]
        compiled = gate.enrich(gate.refine(copy.deepcopy(sources[ref])), arabic)
        exported[ref] = gate.expanded(compiled, arabic)
        runtime[ref] = {
            'fullAyahEasy': compiled['fullAyahEasy'],
            'teacherSummary': compiled['teacherSummary'],
            'wordCount': len(arabic),
            'clauses': [runtime_clause(clause, compiled.get('wordMeanings', {}), arabic)
                        for clause in compiled['clauses']],
        }

    @staticmethod
    def segment(row, fragment):
        candidates = [part for clause in row['clauses'] for part in clause['hindi']
                      if part[1] == fragment]
        if len(candidates) != 1:
            raise AssertionError(f'Negative control needs one exact fragment: {fragment!r}')
        return candidates[0]

    def test_clean_complete_candidate_passes(self):
        result = gate.verify()
        self.assertEqual('passed', result['status'])
        self.assertEqual(399, result['ayahs'])
        self.assertEqual(2528, result['bodyWords'])
        self.assertEqual({'a': 196, 'b': 203, 'root': 399}, result['individualReadings'])
        self.assertEqual({'literal': 72, 'reverse': 95, 'note': 96,
                          'clause': 11, 'clause-note': 44}, result['fixtures'])
        self.assertEqual(106, result['protectedSourceFiles'])
        self.assertEqual(30, result['protectedEarlierSurah51Rows'])
        self.assertEqual(22, result['protectedArabicAndReferenceInputs'])

    def test_old_plot_idiom_owner_fails_even_when_all_publications_agree(self):
        sources, runtime, exported = self.layers()
        ref = '52:42'
        for clause in sources[ref]['clauses']:
            for index, part in enumerate(clause['hindi']):
                if part == [3, 'कोई चाल चलना ']:
                    clause['hindi'][index:index + 1] = [[3, 'कोई चाल '], [2, 'चलना ']]
                    break
        self.recompile(ref, sources, runtime, exported)
        gate.verify_publication(self.canonical, sources, runtime, exported)
        with self.assertRaisesRegex(AssertionError,
                r'Independent Arabic-to-Hindi selection differs: reviewer-a-literal-cases.json:52:42:2'):
            gate.verify_fixtures(self.canonical, runtime)

    def test_missing_shared_tum_fails_even_when_all_publications_agree(self):
        sources, runtime, exported = self.layers()
        ref = '57:14'
        part = self.segment(sources[ref], 'तुम')
        self.assertIn(10, part[2])
        part[2].remove(10)
        self.recompile(ref, sources, runtime, exported)
        gate.verify_publication(self.canonical, sources, runtime, exported)
        with self.assertRaisesRegex(AssertionError,
                r'Independent Arabic-to-Hindi selection differs: reviewer-b-literal-cases.json:57:14:10'):
            gate.verify_fixtures(self.canonical, runtime)

    def test_meaningful_unlinked_text_is_rejected(self):
        sources, runtime, exported = self.layers()
        ref = '52:42'
        part = self.segment(sources[ref], 'कोई चाल चलना ')
        part[0] = 0
        self.recompile(ref, sources, runtime, exported)
        with self.assertRaisesRegex(AssertionError, r'Meaningful unlinked Hindi: 52:42'):
            gate.verify_publication(self.canonical, sources, runtime, exported)

    def test_nonlocal_fragment_cannot_replace_a_local_para27_owner(self):
        sources, runtime, exported = self.layers()
        ref = '52:42'
        part = self.segment(sources[ref], 'कोई चाल चलना ')
        part[:] = [0, part[1], 'Q:52:41:W:1']
        self.recompile(ref, sources, runtime, exported)
        with self.assertRaisesRegex(AssertionError, r'Meaningful unlinked Hindi: 52:42'):
            gate.verify_publication(self.canonical, sources, runtime, exported)

    def test_protected_51_30_semantic_change_is_rejected(self):
        path = gate.ROOT / 'source-vault/easy-hindi/surah-051.json'
        original = path.read_text()
        row, raw = gate.raw_rows(original)['51:30']
        row['teacherSummary'] += ' बदला हुआ।'
        changed = json.dumps(row, ensure_ascii=False, separators=(',', ':'))
        candidate = original.replace(raw.decode(), changed, 1)
        with self.replace_text_read(path, candidate):
            with self.assertRaisesRegex(AssertionError, r'Changed preceding Para 26 row: 51:30'):
                gate.verify_scope()

    def test_protected_51_30_reformatting_is_also_rejected(self):
        path = gate.ROOT / 'source-vault/easy-hindi/surah-051.json'
        original = path.read_text()
        row, raw = gate.raw_rows(original)['51:30']
        changed = json.dumps(row, ensure_ascii=False, indent=2)
        candidate = original.replace(raw.decode(), changed, 1)
        with self.replace_text_read(path, candidate):
            with self.assertRaisesRegex(AssertionError, r'Reformatted preceding Para 26 row: 51:30'):
                gate.verify_scope()

    def test_another_authored_surah_is_protected(self):
        path = gate.ROOT / 'source-vault/easy-hindi/surah-058.json'
        with self.replace_bytes_read(path, path.read_bytes() + b'\n'):
            with self.assertRaisesRegex(AssertionError,
                    r'Changed protected outOfScopeSourceFiles input: source-vault/easy-hindi/surah-058.json'):
                gate.verify_scope()

    def test_stale_runtime_context_55_33_is_rejected(self):
        sources, runtime, exported = self.layers()
        _, card = gate.card_for(runtime['55:33'], 7, '55:33')
        self.assertEqual('तुम ... बाहर निकल', card[2])
        card[2] = 'बाहर निकल'
        with self.assertRaisesRegex(AssertionError, r'Stale runtime links: 55:33'):
            gate.verify_publication(self.canonical, sources, runtime, exported)

    def test_stale_authored_compact_gloss_cannot_hide_behind_custom_context(self):
        sources, runtime, exported = self.layers()
        ref = '55:33'
        _, card = gate.card_for(sources[ref], 7, ref)
        card[2] = 'बाहर निकल'
        self.recompile(ref, sources, runtime, exported)
        with self.assertRaisesRegex(AssertionError, r'Runtime/export word contextMeaning differs: 55:33:7'):
            gate.verify_publication(self.canonical, sources, runtime, exported)

    def test_dropped_individual_reading_is_rejected(self):
        name = 'reviewer-a-reading-record.json'
        ledger = gate.read(gate.AUDIT / name)
        ledger['readings'].pop()
        with self.replace_json_read(name, ledger):
            with self.assertRaisesRegex(AssertionError, r'Incomplete individual reading ledger: reviewer-a-reading-record.json'):
                gate.verify_readings(self.canonical, self.sources, self.baseline)

    def test_duplicate_individual_reading_cannot_preserve_coverage_by_count(self):
        name = 'reviewer-a-reading-record.json'
        ledger = gate.read(gate.AUDIT / name)
        ledger['readings'][-1] = copy.deepcopy(ledger['readings'][0])
        self.assertEqual(196, len(ledger['readings']))
        with self.replace_json_read(name, ledger):
            with self.assertRaisesRegex(AssertionError,
                    r'Unexpected or duplicate individual reading: reviewer-a-reading-record.json:51:31'):
                gate.verify_readings(self.canonical, self.sources, self.baseline)

    def test_wrong_reviewer_final_hash_is_rejected(self):
        name = 'reviewer-a-reading-record.json'
        ledger = gate.read(gate.AUDIT / name)
        row = next(row for row in ledger['readings'] if row['ref'] == '52:42')
        row['afterSha256'] = '0' * 64
        with self.replace_json_read(name, ledger):
            with self.assertRaisesRegex(AssertionError,
                    r'Final source row changed after its recorded reading: 52:42'):
                gate.verify_readings(self.canonical, self.sources, self.baseline)

    def test_wrong_root_final_hash_is_rejected_independently(self):
        name = 'root-reading-ledger.json'
        ledger = gate.read(gate.AUDIT / name)
        row = next(row for row in ledger['rows'] if row['ref'] == '52:42')
        row['afterSha256'] = '0' * 64
        with self.replace_json_read(name, ledger):
            with self.assertRaisesRegex(AssertionError,
                    r'Source changed after its independent root reading: 52:42'):
                gate.verify_readings(self.canonical, self.sources, self.baseline)

    def test_canonical_word_change_is_rejected_by_protected_input_hash(self):
        path = gate.ROOT / 'source-vault/tanzil/quran-uthmani.txt'
        original = path.read_bytes()
        line = next(line for line in original.splitlines() if line.startswith(b'52|42|'))
        word = self.canonical['52:42'][1].encode()
        changed_line = line.replace(word, 'مُحَرَّفٌ'.encode(), 1)
        self.assertNotEqual(line, changed_line)
        candidate = original.replace(line, changed_line, 1)
        with self.replace_bytes_read(path, candidate):
            with self.assertRaisesRegex(AssertionError,
                    r'Changed protected protectedInputs input: source-vault/tanzil/quran-uthmani.txt'):
                gate.verify_scope()

    def test_same_word_count_cannot_hide_changed_arabic_identity(self):
        canonical = copy.deepcopy(self.canonical)
        canonical['52:42'][1] = 'مُحَرَّفٌ'
        with self.assertRaisesRegex(AssertionError, r'Export is stale against reviewed source: 52:42'):
            gate.verify_publication(canonical, self.sources, self.runtime, self.exported)

    def test_changed_independent_reverse_answer_is_rejected(self):
        name = 'reviewer-a-reverse-cases.json'
        cases = gate.read(gate.AUDIT / name)
        case = next(case for case in cases if case['ref'] == '52:42' and case['text'] == 'चलना')
        self.assertEqual(3, case['word'])
        case['word'] = 2
        with self.replace_json_read(name, cases):
            with self.assertRaisesRegex(AssertionError,
                    r'Independent Hindi-to-Arabic primary selection differs: reviewer-a-reverse-cases.json:52:42:2'):
                gate.verify()


if __name__ == '__main__':
    unittest.main(verbosity=2)
