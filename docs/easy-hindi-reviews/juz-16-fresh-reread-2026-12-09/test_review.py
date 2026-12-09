#!/usr/bin/env python3
"""Negative controls for the live Para16 semantic and evidence checks.

Mutations are in memory only. The positive control exercises the same public
entry point used by the independently authenticated publication adapter.
"""
import copy
import json
import unittest
from unittest.mock import patch

import verify as review


class FreshPara16Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.read_layers()

    def test_complete_live_semantic_publication(self):
        result = review.verify()
        self.assertEqual((result['ayahs'], result['arabicBodyWords'], result['openingWords'], result['runtimeClauses']),
                         (269, 2747, 8, 484))
        self.assertEqual((result['wordCardTripletsCompared'], result['continuationSegments'], result['continuationLexicalTargets']),
                         (2747, 6, 9))

    def test_every_source_export_runtime_card_agrees(self):
        result = review.verify_cards_and_targets(self.layers)
        self.assertEqual(result['wordCardTripletsCompared'], 2747)

    def test_missing_ayah_is_not_counted_as_reviewed(self):
        layers = copy.deepcopy(self.layers)
        del layers['expanded']['20:135']
        with self.assertRaisesRegex(ValueError, 'Complete canonical Para 16 scope'):
            review.verify_cards_and_targets(layers)

    def test_neighbouring_arabic_word_group_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['20:66']['clauses'][0]['links'][0][1] += 1
        with self.assertRaisesRegex(ValueError, 'Non-singleton Arabic link'):
            review.verify_cards_and_targets(layers)

    def test_unlinked_hindi_word_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        part = next(p for c in layers['runtime']['20:127']['clauses'] for p in c['hindi'] if p[1].strip() == 'उसे')
        part[0] = 0
        del part[2:]
        with self.assertRaisesRegex(ValueError, 'Unlinked lexical Hindi: 20:127'):
            review.verify_cards_and_targets(layers)

    def test_missing_possessive_share_breaks_independent_expectation(self):
        layers = copy.deepcopy(self.layers)
        part = next(p for c in layers['runtime']['20:66']['clauses'] for p in c['hindi'] if p[1].strip() == 'उनकी')
        self.assertIn(6, part[2])
        part[2].remove(6)
        cases = self.small_cases()
        cases['literal'] = [{'ref': '20:66', 'word': 6, 'pieces': [
            {'anchor': 'उनकी रस्सियाँ', 'text': 'उनकी'}, {'anchor': 'और लाठियाँ', 'text': 'और लाठियाँ'}]}]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime literal: 20:66 w6'):
            review.verify_oracles(layers, cases)

    def test_relative_object_cannot_return_to_suffix_free_verb(self):
        layers = copy.deepcopy(self.layers)
        part = next(p for c in layers['runtime']['20:127']['clauses'] for p in c['hindi'] if p[1].strip() == 'उसे')
        self.assertEqual(part[0], 3)
        part[0] = 2
        cases = self.small_cases()
        cases['reverse'] = [{'ref': '20:127', 'word': 3, 'anchor': 'हम उसे इसी तरह', 'text': 'उसे'}]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime reverse owner: 20:127'):
            review.verify_oracles(layers, cases)

    def test_only_pronoun_is_shared_not_its_emphasis(self):
        layers = copy.deepcopy(self.layers)
        part = next(p for c in layers['runtime']['20:46']['clauses'] for p in c['hindi'] if p[1].strip() == 'यक़ीनन')
        part.append([6])
        cases = self.small_cases()
        cases['literal'] = [{'ref': '20:46', 'word': 6, 'pieces': [
            {'anchor': 'यक़ीनन मैं', 'text': 'मैं'}, {'anchor': 'सुनता हूँ और', 'text': 'सुनता हूँ'}]}]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime literal: 20:46 w6'):
            review.verify_oracles(layers, cases)

    def test_card_mismatch_cannot_hide_behind_equal_paragraphs(self):
        layers = copy.deepcopy(self.layers)
        word = next(w for c in layers['expanded']['20:86']['clauses'] for w in c['arTokens'] if w['id'] == 'w10')
        word['baseMeaning'] = 'तुमसे किया था'
        with self.assertRaisesRegex(ValueError, 'Runtime/export card mismatch: 20:86 w10 baseMeaning'):
            review.verify_cards_and_targets(layers)

    def test_unchanged_sources_are_required_even_if_both_generated_layers_match(self):
        layers = copy.deepcopy(self.layers)
        layers['source']['20:53']['teacherSummary'] += ' गलत बदलाव'
        with self.assertRaisesRegex(ValueError, 'Summary differs: 20:53'):
            review.verify_cards_and_targets(layers)

    def test_summary_only_grammar_is_an_independent_expectation(self):
        layers = copy.deepcopy(self.layers)
        row = layers['source']['19:52']
        row['teacherSummary'] = row['teacherSummary'].replace('तूर की दाईं ओर', 'तूर के दाईं ओर')
        summary = review.load(review.ROOT, review.DIRECTORY + '/change-summary.json')
        entry = next(item for item in summary['changes'] if item['ref'] == '19:52')
        entry['afterSource'] = copy.deepcopy(row)
        entry['afterRowSha256'] = review.row_sha(row)
        current = {kind: review.load(review.ROOT, review.DIRECTORY + f'/{kind}-cases.json')
                   for kind in review.KINDS}
        # Even a self-consistent edited change record cannot replace this
        # independently authored grammar expectation with the old defect.
        with patch.object(review, 'load', return_value=summary):
            with self.assertRaisesRegex(ValueError, '19:52 summary and clause note'):
                review.verify_changes(review.ROOT, layers, current)

    def test_continuation_cannot_point_to_another_valid_previous_word(self):
        layers = copy.deepcopy(self.layers)
        part = next(p for c in layers['runtime']['19:13']['clauses'] for p in c['hindi']
                    if len(p) == 3 and isinstance(p[2], str))
        part[2] = 'Q:19:12:W:4'
        cases = self.small_cases()
        cases['continuation'] = review.load(review.ROOT, review.PREVIOUS + '/continuation-cases.json')
        with self.assertRaisesRegex(ValueError, 'Wrong runtime continuation owner: 19:13'):
            review.verify_oracles(layers, cases)

    def test_out_of_scope_kahf_change_is_rejected(self):
        read = review.read
        path = 'source-vault/easy-hindi/surah-018.json'

        def altered(root, relative):
            raw = read(root, relative)
            if relative == path:
                rows = json.loads(raw)
                rows[73]['teacherSummary'] += ' बदला हुआ'
                return json.dumps(rows, ensure_ascii=False).encode()
            return raw

        with patch.object(review, 'read', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope source row changed: 18:74'):
                review.verify_outside_scope()

    def test_canonical_arabic_is_immutable(self):
        read = review.read

        def altered(root, path):
            raw = read(root, path)
            return raw + b'\n' if path == 'source-vault/tanzil/quran-uthmani.txt' else raw

        with patch.object(review, 'read', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Canonical Arabic, opening or historical fixture changed'):
                review.verify_immutable()

    def test_migration_cannot_change_the_tapped_arabic_word(self):
        before = review.load(review.ROOT, review.PREVIOUS + '/literal-cases.json')[0]
        after = copy.deepcopy(before)
        after['word'] += 1
        path = review.PREVIOUS + '/literal-cases.json'
        overlay = {'schema': 1, 'baselineCommit': review.READING_BASELINE,
                   'appliesAfter': 'juz-18-fresh-reread-2026-12-09/native-fixture-transitions.json',
                   'files': {path: {'sha256': review.IMMUTABLE[path], 'caseCount': 424}},
                   'transitions': [{'path': path, 'index': 0, 'before': before, 'after': after,
                                    'reason': 'Deliberate mutation must not hide a different tapped word.'}]}
        with self.assertRaisesRegex(ValueError, 'Migration changed Arabic identity'):
            review.migrated_cases(overlay=overlay)

    def test_migration_needs_its_exact_original_case(self):
        before = review.load(review.ROOT, review.PREVIOUS + '/note-cases.json')[0]
        before['base'] += ' unrelated'
        after = copy.deepcopy(before)
        after['base'] += ' again'
        path = review.PREVIOUS + '/note-cases.json'
        overlay = {'schema': 1, 'baselineCommit': review.READING_BASELINE,
                   'appliesAfter': 'juz-18-fresh-reread-2026-12-09/native-fixture-transitions.json',
                   'files': {path: {'sha256': review.IMMUTABLE[path], 'caseCount': 351}},
                   'transitions': [{'path': path, 'index': 0, 'before': before, 'after': after,
                                    'reason': 'An invented predecessor must not be accepted.'}]}
        with self.assertRaisesRegex(ValueError, 'Migration does not match exact predecessor'):
            review.migrated_cases(overlay=overlay)

    def test_missing_independent_reading_is_rejected(self):
        load = review.load

        def altered(root, path):
            value = load(root, path)
            if path == review.DIRECTORY + '/reading-ledger.json':
                for reading in value['readings']:
                    if reading['phase'] == 'baseline' and reading['reader'] != 'root':
                        reading['rows'] = [r for r in reading['rows'] if r['ref'] != '20:135']
            return value

        with patch.object(review, 'load', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Two fresh baseline readers missing: 20:135'):
                review.verify_readings(review.ROOT, self.layers)

    @staticmethod
    def small_cases():
        # Stable hand-authored controls unrelated to the mutation under test.
        return {'literal': [{'ref': '20:95', 'word': 4, 'pieces': [{'anchor': 'ऐ सामरी', 'text': 'ऐ सामरी'}]}],
                'reverse': [{'ref': '20:95', 'word': 4, 'anchor': 'ऐ सामरी', 'text': 'सामरी'}],
                'note': [{'ref': '20:95', 'word': 4, 'base': 'ऐ सामरी', 'context': 'ऐ सामरी',
                          'noteContains': 'ऐ सामरी'}]}


if __name__ == '__main__':
    unittest.main()
