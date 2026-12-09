#!/usr/bin/env python3
"""Meaningful corruptions that the live Para 15 semantic checks must reject."""
import copy
import json
import unittest
from unittest.mock import patch

import verify as review


class CompleteReview(unittest.TestCase):
    def test_complete_live_review(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual((result['ayahs'], result['arabicWords'], result['wordCards']), (185, 2684, 2684))
        self.assertEqual(result['preservedOutsideScopeRows'], 108)
        self.assertEqual(result['readingRecords'], 185)
        self.assertEqual(result['openingArabicWords'], 8)
        self.assertEqual(result['finalReviewedInputs'], 7)
        self.assertEqual(result['publicationBaseline'], '3494c42760bf614c649965ddd54f609eb302202b')
        self.assertEqual(result['readingBaseline'], '079a7cd8834f3fbb2105a865ed2def12ebc937e3')


class SemanticControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.read_layers()
        cls.canonical = review.canonical_words()
        cls.fixtures = {kind: review.load(review.ROOT, review.DIRECTORY + '/' + kind + '-cases.json')
                        for kind in review.KINDS}

    def rebuilt(self, ref, transform):
        """Mutate all layers consistently, so an authored oracle must catch meaning drift."""
        layers = copy.deepcopy(self.layers)
        source = layers['source'][ref]
        transform(source)
        row = review.enrich(review.refine(copy.deepcopy(source)), self.canonical[ref])
        layers['runtime'][ref] = {
            'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
            'wordCount': len(self.canonical[ref]),
            'clauses': [review.runtime_clause(clause, row.get('wordMeanings', {}), self.canonical[ref])
                        for clause in row['clauses']],
        }
        layers['expanded'][ref] = review.expand_row(row, self.canonical[ref])
        return layers

    def controls(self):
        # These expectations are authored directly from the reviewed Arabic
        # noun/verb distinction; they are not extracted from generated data.
        cases = copy.deepcopy(self.fixtures)
        cases['literal'] = [{'ref': '17:80', 'word': 4,
                             'pieces': [{'anchor': 'दाख़िल कर', 'text': 'दाख़िल'}]}]
        cases['reverse'] = [{'ref': '17:80', 'word': 3,
                             'anchor': 'दाख़िल कर', 'text': 'दाख़िल'}]
        cases['note'] = [{'ref': '17:80', 'word': 4, 'base': 'दाख़िल होना',
                         'context': 'दाख़िल होना', 'noteContains': 'मुदख़ल'}]
        return cases

    def spans(self, ref, fragment, row):
        matches = [segment for clause in row['clauses'] for segment in clause['hindi']
                   if segment[1].strip() == fragment]
        self.assertEqual(len(matches), 1, (ref, fragment))
        return matches[0]

    def test_independent_small_controls_match_the_live_review(self):
        views, result = review.verify_cards_and_targets(self.layers, self.canonical)
        self.assertEqual(result['wordCards'], 2684)
        review.verify_oracles(views, self.controls())

    def test_reversed_primary_is_rejected_even_when_both_forward_owners_still_match(self):
        def change(row):
            part = self.spans('17:80', 'दाख़िल', row)
            self.assertEqual((part[0], part[2]), (3, [4]))
            part[0], part[2] = 4, [3]
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:80', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'Reverse primary differs'):
            review.verify_oracles(views, self.controls())

    def test_shared_noun_cannot_expand_to_the_causative_verb(self):
        def change(row):
            part = self.spans('17:80', 'कर', row)
            self.assertEqual(part[0], 3)
            part.append([4])
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:80', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'Literal target differs'):
            review.verify_oracles(views, self.controls())

    def test_new_group_cannot_merge_distinct_entry_and_truth_meanings(self):
        def change(row):
            clause = row['clauses'][0]
            first = next(link for link in clause['links'] if link[0] == 4)
            clause['links'] = [link for link in clause['links'] if link[0] != 5]
            first[1], first[2] = 5, 'सच्चाई के साथ दाख़िल होना'
            for part in clause['hindi']:
                if part[0] == 5:
                    part[0] = 4
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:80', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'Literal target differs'):
            review.verify_oracles(views, self.controls())

    def test_every_canonical_arabic_word_must_have_its_own_export_token(self):
        layers = copy.deepcopy(self.layers)
        clause = next(c for c in layers['expanded']['17:80']['clauses']
                      if any(w['id'] == 'w4' for w in c['arTokens']))
        clause['arTokens'] = [w for w in clause['arTokens'] if w['id'] != 'w4']
        with self.assertRaises(ValueError):
            review.verify_cards_and_targets(layers, self.canonical)

    def test_singleton_custom_context_must_match_the_runtime_card(self):
        def change(row):
            row['wordMeanings']['4']['contextMeaning'] = 'गलत बदला हुआ अर्थ'
        with self.assertRaisesRegex(ValueError, 'word-card parity differs'):
            review.verify_cards_and_targets(self.rebuilt('17:80', change), self.canonical)

    def test_missing_group_member_card_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        row = layers['source']['17:74']
        self.assertTrue(any(first == 1 and last == 2 for c in row['clauses'] for first, last, *_ in c['links']))
        del row['wordMeanings']['2']['contextMeaning']
        with self.assertRaisesRegex(ValueError, 'Incomplete source grouped card'):
            review.verify_cards_and_targets(layers, self.canonical)

    def test_supplied_context_cannot_be_assigned_to_rahmat(self):
        def change(row):
            part = self.spans('17:87', 'इस पैगाम का बना रहना', row)
            self.assertEqual(part[0], 0)
            part[0] = 2
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:87', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'Neutral fragment incorrectly linked'):
            review.verify_oracles(views, self.controls())

    def test_a_new_unlinked_lexical_word_cannot_sneak_into_the_neutral_whitelist(self):
        def change(row):
            part = self.spans('17:80', 'कर', row)
            part[0] = 0
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:80', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'neutral span inventory differs'):
            review.verify_oracles(views, self.controls())

    def test_wrong_but_existing_earlier_word_cannot_replace_the_continuation_source(self):
        def change(row):
            part = self.spans('17:51', 'बन जाओ', row)
            self.assertEqual(part[2], 'Q:17:50:W:2')
            part[2] = 'Q:17:50:W:1'
        views, _ = review.verify_cards_and_targets(self.rebuilt('17:51', change), self.canonical)
        with self.assertRaisesRegex(ValueError, 'Continuation source identity differs'):
            review.verify_oracles(views, self.controls())

    def test_continuation_inventory_cannot_omit_a_reviewed_fragment(self):
        fixtures = self.controls()
        fixtures['continuation'].pop()
        views, _ = review.verify_cards_and_targets(self.layers, self.canonical)
        with self.assertRaisesRegex(ValueError, 'Complete continuation whitelist differs'):
            review.verify_oracles(views, fixtures)

    def test_neutral_count_cannot_be_inflated_with_a_second_record_for_the_same_span(self):
        fixtures = self.controls()
        repeated = copy.deepcopy(fixtures['neutral'][0])
        repeated['basis'] = 'A second label cannot create another neutral span.'
        fixtures['neutral'].append(repeated)
        views, _ = review.verify_cards_and_targets(self.layers, self.canonical)
        with self.assertRaisesRegex(ValueError, 'Duplicate meaningful neutral exception'):
            review.verify_oracles(views, fixtures)

    def test_source_only_edit_cannot_leave_runtime_or_export_stale(self):
        layers = copy.deepcopy(self.layers)
        layers['source']['17:81']['teacherSummary'] += ' बदला हुआ'
        with self.assertRaisesRegex(ValueError, 'Cross-layer teacherSummary differs'):
            review.verify_cards_and_targets(layers, self.canonical)


class PreservationAndEvidence(unittest.TestCase):
    def patched_read(self, relative, transform):
        original = review.read
        def altered(root, path):
            raw = original(root, path)
            return transform(raw) if path == relative else raw
        return patch.object(review, 'read', side_effect=altered)

    def test_first_para16_row_is_preserved_in_every_layer(self):
        for kind, path in review.paths(18).items():
            def alter(raw):
                data = json.loads(raw)
                row = data['verses']['75'] if kind == 'runtime' else data[74]
                row['teacherSummary'] += ' OUTSIDE PARA 15'
                return json.dumps(data, ensure_ascii=False).encode()
            with self.subTest(kind=kind), self.patched_read(path, alter):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope'):
                    review.verify_outside_scope()

    def test_arabic_canonical_bytes_cannot_change(self):
        with self.patched_read('source-vault/tanzil/quran-uthmani.txt', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Canonical Arabic or opening changed'):
                review.verify_immutable()

    def test_complete_ordered_ayah_inventory_is_required(self):
        path = review.paths(17)['source']
        def alter(raw):
            rows = json.loads(raw)
            rows.pop(55)
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.patched_read(path, alter):
            with self.assertRaisesRegex(ValueError, 'Missing, extra or reordered'):
                review.read_layers()

    def test_ledger_cannot_omit_one_reading(self):
        path = review.DIRECTORY + '/reading-ledger.json'
        def alter(raw):
            value = json.loads(raw)
            value['entries'].pop()
            return json.dumps(value, ensure_ascii=False).encode()
        with self.patched_read(path, alter):
            with self.assertRaisesRegex(ValueError, 'Complete ordered independent reading ledger'):
                review.verify_reading_ledger(review.read_layers(), review.canonical_words())

    def test_stale_final_source_digest_cannot_claim_current_review(self):
        path = review.DIRECTORY + '/reading-ledger.json'
        def alter(raw):
            value = json.loads(raw)
            value['entries'][0]['afterSourceSha256'] = '0' * 64
            return json.dumps(value, ensure_ascii=False).encode()
        with self.patched_read(path, alter):
            with self.assertRaisesRegex(ValueError, 'Reading row digest differs'):
                review.verify_reading_ledger(review.read_layers(), review.canonical_words())

    def test_final_reviewed_input_record_does_not_accept_changed_bytes(self):
        path = review.INPUT_RECORD
        def alter(raw):
            value = json.loads(raw)
            value['sha256']['source-vault/easy-hindi/surah-017.json'] = '0' * 64
            return json.dumps(value).encode()
        with self.patched_read(path, alter):
            with self.assertRaisesRegex(ValueError, 'Final reviewed input bytes changed'):
                review.verify_input_record()


if __name__ == '__main__':
    unittest.main()
