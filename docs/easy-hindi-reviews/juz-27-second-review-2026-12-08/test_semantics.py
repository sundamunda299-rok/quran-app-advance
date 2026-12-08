#!/usr/bin/env python3
"""Copy-only corruption controls for the second Para 27 semantic review."""
import copy
import unittest

import verify_semantics as gate
import test_easy_hindi_validation as inherited


class Para27SecondSemanticGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical = gate.canonical_words()
        cls.sources, cls.runtime, cls.exports = gate.load_scope()
        cls.fixtures = gate.load_fixtures()
        cls.opening_text, _ = gate.verify_openings()

    def assert_source_mutation_rejected(self, ref, mutation, message):
        sources = copy.deepcopy(self.sources)
        mutation(sources[ref])
        runtime, _ = gate.compile_sources(self.canonical, sources)
        with self.assertRaisesRegex(AssertionError, message):
            gate.verify_fixtures(self.canonical, runtime, self.fixtures, self.opening_text)

    @staticmethod
    def part(row, owner, text):
        return next(part for clause in row['clauses'] for part in clause['hindi']
                    if part[0] == owner and part[1] == text)

    @staticmethod
    def rebuild_text(row):
        for clause in row['clauses']:
            clause['clauseHindi'] = ''.join(part[1] for part in clause['hindi'])
        row['fullAyahEasy'] = ' '.join(clause['clauseHindi'] for clause in row['clauses'])

    def test_current_source_runtime_export_and_all_independent_cases(self):
        result = gate.verify()
        self.assertEqual((result['ayahs'], result['bodyWords'], result['openingWords']), (399, 2528, 24))
        self.assertEqual(result['changedEffectiveCards'], 53)

    def test_real_immutable_baseline_reproduces_seventeen_reviewed_defects(self):
        evidence = gate.baseline_regression_evidence()
        self.assertEqual(evidence['confirmedRegressionCases'], 17)
        self.assertTrue(all(case['result'] == 'baseline rejected' for case in evidence['cases']))

    def test_rejects_primary_owner_shift_even_when_recompiled_consistently(self):
        self.assert_source_mutation_rejected('56:29', lambda row: self.part(row, 1, 'केले के पेड़ों ').__setitem__(0, 2),
                                             'forward selection differs|reverse owner differs')

    def test_rejects_overbroad_resumptive_pronoun_sharing(self):
        def mutate(row):
            self.part(row, 21, 'उसके ').append([22])
        self.assert_source_mutation_rejected('57:13', mutate, 'forward selection differs')

    def test_rejects_valid_but_wrong_earlier_word_identity(self):
        self.assert_source_mutation_rejected('56:30', lambda row: self.part(row, 0, 'में।').__setitem__(2, 'Q:56:29:W:1'),
                                             'earlier-word target differs')

    def test_rejects_neutral_introduction_assigned_to_taste_verb(self):
        self.assert_source_mutation_rejected('54:48', lambda row: self.part(row, 0, 'उनसे कहा जाएगा, “').__setitem__(0, 7),
                                             'forward selection differs|stole a local owner')

    def test_rejects_missing_prophethood_explanation_despite_nonempty_fallback(self):
        self.assert_source_mutation_rejected('57:26', lambda row: row['wordMeanings'].pop('8'),
                                             'card meaning differs')

    def test_rejects_wrong_gloss_in_both_runtime_and_export(self):
        def mutate(row):
            link = next(link for clause in row['clauses'] for link in clause['links'] if link[:2] == [37, 37])
            link[2] = row['wordMeanings']['37']['contextMeaning'] = 'अनजान है'
        self.assert_source_mutation_rejected('57:10', mutate, 'card meaning differs')

    def test_rejects_dropped_first_person_object_in_imperative_base(self):
        def mutate(row):
            row['wordMeanings']['7']['baseMeaning'] = 'इंतज़ार करो / देखो'
        self.assert_source_mutation_rejected('57:13', mutate, 'card meaning differs')

    def test_rejects_reintroduced_relative_grammar_gap(self):
        def mutate(row):
            clause = row['clauses'][-1]
            clause['hindi'].remove([9, 'जिन्होंने '])
            self.rebuild_text(row)
        self.assert_source_mutation_rejected('57:7', mutate, 'unique anchor|forward selection|fullAyahEasy')

    def test_rejects_plural_subject_with_singular_summary(self):
        def mutate(row):
            row['teacherSummary'] = row['clauses'][0]['note'] = 'वे खुद को खाली हाथ रह गया पाएँगे।'
        self.assert_source_mutation_rejected('56:67', mutate, 'clause explanation differs|teacherSummary')

    def test_rejects_missing_runtime_card_field(self):
        runtime = copy.deepcopy(self.runtime)
        _, card = gate.card_for(runtime['57:26'], 8, '57:26')
        card.pop()
        with self.assertRaisesRegex(AssertionError, 'Runtime is stale or incomplete'):
            gate.verify_publication(self.canonical, self.sources, runtime, self.exports)

    def test_rejects_unreviewed_neutral_text_even_if_compiler_accepts_it(self):
        sources = copy.deepcopy(self.sources)
        row = sources['56:30']
        self.part(row, 1, 'और ').__setitem__(0, 0)
        runtime, _ = gate.compile_sources(self.canonical, sources)
        # The reviewed local selection also detects this mutation; the global
        # exact-neutral whitelist independently rejects it with literal cases
        # removed from this copy, so no unreviewed text can hide behind a gap.
        fixtures = [(name, who, kind, cases) for name, who, kind, cases in self.fixtures if kind != 'literal']
        with self.assertRaisesRegex(AssertionError, 'neutral character needs an exact independent exception'):
            gate.verify_fixtures(self.canonical, runtime, fixtures, self.opening_text)

    def test_rejects_missing_independent_changed_row_coverage(self):
        result = gate.verify_fixtures(self.canonical, self.runtime, self.fixtures, self.opening_text)
        result['coveredRefs'].remove('57:26')
        with self.assertRaisesRegex(AssertionError, 'lack independent cases'):
            gate.verify_changes(self.canonical, self.sources, gate.load_baseline(),
                                gate.read(gate.AUDIT / 'changes.json'), result, self.exports)


class ImmutableFixtureOverlayControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = gate.ROOT / 'docs/easy-hindi-reviews/juz-27-28-focused-audit-2026-12-06/reverse-cases.json'
        cls.contract = gate.read(gate.AUDIT / 'native-fixture-transition-cases.json')

    def test_overlay_retains_every_old_case_and_checks_seven_nonlocal_answers(self):
        old = gate.read(self.path)
        result = inherited.reviewed_fixture_rows(self.path)
        self.assertEqual(len(old), len(result))
        self.assertEqual(sum(c.get('kind') in ('continuation', 'neutral') for c in result), 7)

    def test_overlay_rejects_changed_immutable_fixture_bytes(self):
        with self.assertRaisesRegex(AssertionError, 'file hash changed'):
            inherited.reviewed_fixture_rows(self.path, raw=self.path.read_bytes() + b' ')

    def test_overlay_rejects_changed_before_row(self):
        contract = copy.deepcopy(self.contract)
        item = next(t for t in contract['transitions'] if t['file'] == 'reverse-cases.json')
        item['before']['text'] = 'गलत'
        with self.assertRaisesRegex(AssertionError, 'before value'):
            inherited.reviewed_fixture_rows(self.path, transitions=contract)

    def test_overlay_rejects_duplicate_index_without_dropping_count(self):
        contract = copy.deepcopy(self.contract)
        entries = [i for i, t in enumerate(contract['transitions']) if t['file'] == 'reverse-cases.json']
        contract['transitions'][entries[1]] = copy.deepcopy(contract['transitions'][entries[0]])
        with self.assertRaisesRegex(AssertionError, 'Duplicate/invalid'):
            inherited.reviewed_fixture_rows(self.path, transitions=contract)

    def test_overlay_rejects_changed_local_identity(self):
        contract = copy.deepcopy(self.contract)
        item = next(t for t in contract['transitions'] if t['file'] == 'literal-cases.json')
        item['after']['word'] += 1
        with self.assertRaisesRegex(AssertionError, 'Local transition changed'):
            inherited.reviewed_fixture_rows(self.path, transitions=contract)


if __name__ == '__main__':
    unittest.main()
