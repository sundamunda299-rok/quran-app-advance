#!/usr/bin/env python3
"""Fault-injection controls for the fresh Para 8 semantic fixtures and parity."""
import contextlib
import copy
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import verify_taps as review


class Para8Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        canonical = review.canonical_words(review.ROOT)
        cls.rows, cls.cards = {}, {}
        for surah in (6, 7):
            for source in review.read(review.ROOT / f'source-vault/easy-hindi/surah-{surah:03}.json'):
                if source['ref'] in review.REFS:
                    row = review.enrich(review.refine(copy.deepcopy(source)), canonical[source['ref']])
                    cls.rows[row['ref']] = row
            for row in review.read(review.ROOT / f'data/easy-hindi/{surah:03}.json'):
                if row['ref'] in review.REFS:
                    cls.cards[row['ref']] = {int(t['id'][1:]): t for c in row['clauses'] for t in c['arTokens']}

    def changed_read(self, relative, mutate):
        original = review.read
        target = review.ROOT / relative
        def read(path):
            value = original(path)
            if Path(path) == target:
                mutate(value)
            return value
        return patch.object(review, 'read', side_effect=read)

    def test_complete_current_review_and_exact_inventory(self):
        result = review.verify()
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['totals'], {'ayahs': 142, 'bodyWords': 2566, 'runtimeClauses': 387,
                         'linkedSegments': 3099, 'sharedSegments': 82, 'localHindiTargets': 5677,
                         'continuedHindiTargets': 9, 'neutralHindiTargets': 0, 'phraseGroups': 2})
        self.assertEqual(result['localHindiTargetsIncludingOpening'], 5689)
        self.assertEqual(result['preservation']['outOfScopeRowsAcrossThreeRepresentations'], 687)
        self.assertEqual(result['fixtureCounts'], {'literal-cases.json': 43, 'reverse-cases.json': 65,
                         'base-cases.json': 32, 'clause-cases.json': 21, 'continuation-cases.json': 9})

    def test_missing_shared_subject_is_detected(self):
        rows = copy.deepcopy(self.rows)
        segment = next(p for c in rows['6:111']['clauses'] for p in c['hindi'] if p[0] == 2 and p[1].strip() == 'हम')
        self.assertIn(3, segment[2])
        segment[2].remove(3)
        with self.assertRaisesRegex(AssertionError, 'Wrong complete Arabic-to-Hindi selection: 6:111:W:3'):
            review.fixtures(rows, self.cards)

    def test_swapped_primary_is_detected_even_when_forward_sets_are_identical(self):
        rows = copy.deepcopy(self.rows)
        segment = next(p for c in rows['6:111']['clauses'] for p in c['hindi'] if p[0] == 2 and p[1].strip() == 'हम')
        segment[0], segment[2] = 3, [2, 8]
        self.assertEqual(review.source_maps(self.rows['6:111'])[0], review.source_maps(rows['6:111'])[0])
        with self.assertRaisesRegex(AssertionError, 'Wrong Hindi-to-Arabic primary/group: 6:111'):
            review.fixtures(rows, self.cards)

    def test_extra_forward_highlight_is_detected(self):
        rows = copy.deepcopy(self.rows)
        segment = next(p for c in rows['6:111']['clauses'] for p in c['hindi'] if p[0] == 4)
        segment.append([3]) if len(segment) == 2 else segment[2].append(3)
        with self.assertRaisesRegex(AssertionError, 'Wrong complete Arabic-to-Hindi selection: 6:111:W:3'):
            review.fixtures(rows, self.cards)

    def test_phrase_target_cannot_expand_to_a_neighbor(self):
        rows = copy.deepcopy(self.rows)
        link = next(link for c in rows['7:4']['clauses'] for link in c['links'] if link[0] == 1)
        self.assertEqual(link[1], 2)
        link[1] = 3
        with self.assertRaisesRegex(AssertionError, 'Wrong (complete Arabic-to-Hindi selection|Hindi-to-Arabic primary/group)'):
            review.fixtures(rows, self.cards)

    def test_reviewed_clause_boundary_cannot_move(self):
        rows = copy.deepcopy(self.rows)
        rows['6:130']['clauses'][0]['endWord'] -= 1
        with self.assertRaisesRegex(AssertionError, 'Wrong independently reviewed clause boundaries: 6:130'):
            review.fixtures(rows, self.cards)

    def test_base_context_and_note_have_independent_expectations(self):
        cases = review.read(review.HERE / 'base-cases.json')
        for field, fixture_key, error in [('baseMeaning', 'base', 'Wrong base card'),
                                          ('contextMeaning', 'context', 'Wrong context card'),
                                          ('teacherNote', 'noteContains', 'Wrong word note')]:
            with self.subTest(field=field):
                case = next(case for case in cases if fixture_key in case)
                cards = copy.deepcopy(self.cards)
                cards[case['ref']][case['word']][field] = 'बदला हुआ गलत मान'
                with self.assertRaisesRegex(AssertionError, error):
                    review.fixtures(self.rows, cards)

    def test_continuation_never_selects_same_position_in_another_ayah(self):
        rows = copy.deepcopy(self.rows)
        segment = next(p for c in rows['6:157']['clauses'] for p in c['hindi'] if not p[0] and len(p) == 3)
        self.assertEqual(segment[2], 'Q:6:156:W:1')
        segment[2] = 'Q:6:155:W:1'
        with self.assertRaisesRegex(AssertionError, 'Missing, extra or wrong-source continued Hindi text'):
            review.fixtures(rows, self.cards)

    def test_sending_continuation_cannot_become_unlinked_text(self):
        rows = copy.deepcopy(self.rows)
        segment = next(p for c in rows['7:65']['clauses'] for p in c['hindi'] if not p[0] and len(p) == 3)
        self.assertEqual(segment[2], 'Q:7:59:W:2')
        segment.pop()
        with self.assertRaisesRegex(AssertionError, 'Missing, extra or wrong-source continued Hindi text'):
            review.fixtures(rows, self.cards)

    def test_fixtures_cannot_be_silently_dropped(self):
        for name in ('literal-cases.json', 'reverse-cases.json', 'base-cases.json', 'clause-cases.json', 'continuation-cases.json'):
            with self.subTest(fixture=name), self.changed_read(str(review.DIRECTORY / name), lambda rows: rows.pop()):
                with self.assertRaisesRegex(AssertionError, 'Independent fixture inventory changed|Exactly nine'):
                    review.fixtures(self.rows, self.cards)

    def test_ambiguous_substring_does_not_pick_first_occurrence(self):
        with self.assertRaisesRegex(AssertionError, 'Nonunique/missing anchor'):
            review.positions('यह शब्द यह शब्द', 'यह शब्द', 'शब्द')
        with self.assertRaisesRegex(AssertionError, 'Nonunique/missing fragment'):
            review.positions('यह यह शब्द', 'यह यह शब्द', 'यह')

    def test_runtime_export_card_mismatch_is_detected(self):
        def mutate(rows):
            row = next(row for row in rows if row['ref'] == '6:111')
            row['clauses'][0]['arTokens'][0]['baseMeaning'] = 'गलत'
        with self.changed_read('data/easy-hindi/006.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'Published export differs from current authored row: 6:111'):
                review.verify()

    def test_runtime_cannot_drop_a_reviewed_clause(self):
        def mutate(data):
            data['verses']['111']['clauses'].pop()
        with self.changed_read('app/src/main/assets/easy-hindi/006.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'Published runtime differs from current authored row: 6:111'):
                review.verify()

    def test_neighboring_para_row_stays_exact(self):
        def mutate(rows):
            next(row for row in rows if row['ref'] == '7:88')['fullAyahEasy'] += ' बदला'
        with self.changed_read('source-vault/easy-hindi/surah-007.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'Out-of-scope ayah changed'):
                review.preservation(review.BASELINE)

    def test_read_only_cli_does_not_require_a_report_write(self):
        report = {'status': 'passed', 'totals': {}, 'fixtureCounts': {}, 'preservation': {}}
        with patch.object(sys, 'argv', ['verify_taps.py']), patch.object(review, 'verify', return_value=report) as verify, \
                patch.object(Path, 'write_text') as write, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        verify.assert_called_once_with(baseline=review.BASELINE)
        write.assert_not_called()


if __name__ == '__main__':
    unittest.main()
