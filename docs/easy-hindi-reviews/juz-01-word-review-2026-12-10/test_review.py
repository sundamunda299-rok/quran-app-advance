#!/usr/bin/env python3
"""Negative controls for the complete Para 1 semantic and preservation gate.

Mutations are in memory only. A negative control must fail for the intended
reason; a separate positive control requires the unmodified publication to pass.
These controls do not assign semantic reading credit.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para1_semantic_controls', HERE / 'verify.py')
V = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = V
spec.loader.exec_module(V)


class ParaOneReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.raw, cls.canonical = V.load(False)
        cls.cases = V.fixtures(False)

    def assert_failure(self, result, prefix):
        self.assertFalse(result['passed'])
        self.assertTrue(any(isinstance(label, tuple) and label[:len(prefix)] == prefix
                            for label, _ in result['failures']), result['failures'])

    def changed_read(self, filename, mutate):
        original = V.read
        def changed(path):
            value = original(path)
            if Path(path) == Path(filename):
                value = copy.deepcopy(value)
                mutate(value)
            return value
        return mock.patch.object(V, 'read', side_effect=changed)

    def test_complete_current_para_and_closure_pass(self):
        result = V.run(False)
        self.assertTrue(result['passed'], result['failures'])
        self.assertEqual((result['ayahs'], result['bodyWords']), (148, 2522))
        self.assertEqual(result['independentCases'], {kind: len(cases) for kind, cases in self.cases.items()})
        for kind, minimum in V.CASE_MINIMUMS.items():
            self.assertGreaterEqual(result['independentCases'][kind], minimum)
        self.assertTrue(result['scopeAndReadingClosureChecked'])
        self.assertFalse(result['nativeInteractionTested'])

    def test_forward_selection_rejects_neighbor_even_when_all_expected_text_remains(self):
        case = self.cases['literal'][0]
        original = V.model
        def changed(row):
            text, owners, selects = original(row)
            if row['ref'] == case['ref']:
                extra = next(i for i in V.lex_positions(text) if i not in selects[case['word']])
                selects[case['word']].add(extra)
            return text, owners, selects
        with mock.patch.object(V, 'model', side_effect=changed):
            self.assert_failure(V.run(False), ('literal', 0, case['ref'], case['word']))

    def test_reverse_selection_rejects_wrong_primary_with_correct_shared_contributor(self):
        case = self.cases['reverse'][0]
        original = V.model
        groups = {link[0] for clause in self.rows[case['ref']]['clauses'] for link in clause['links']}
        wrong = next(word for word in groups if word != case['word'])
        def changed(row):
            text, owners, selects = original(row)
            if row['ref'] == case['ref']:
                for offset in V.locate(text, case['anchor'], case['text']):
                    self.assertIn(case['word'], owners[offset])
                    owners[offset] = [wrong] + [word for word in owners[offset] if word != wrong]
            return text, owners, selects
        with mock.patch.object(V, 'model', side_effect=changed):
            self.assert_failure(V.run(False), ('reverse', 0, case['ref'], case['word']))

    def test_note_on_neighbor_does_not_satisfy_the_selected_card(self):
        case = self.cases['note'][0]
        original = V.expanded
        def changed(row, words):
            value = original(row, words)
            if row['ref'] == case['ref']:
                cards = {int(card['id'][1:]): card for clause in value['clauses'] for card in clause['arTokens']}
                neighbor = next(word for word in cards if word != case['word'])
                cards[neighbor]['teacherNote'] = cards[case['word']]['teacherNote']
                cards[case['word']]['teacherNote'] = 'गलत पड़ोसी शब्द का नोट'
            return value
        with mock.patch.object(V, 'expanded', side_effect=changed):
            self.assert_failure(V.run(False), ('note', 0, case['ref'], case['word']))

    def test_explanatory_neutral_text_cannot_acquire_an_arabic_owner(self):
        case = self.cases['neutral'][0]
        original = V.model
        def changed(row):
            text, owners, selects = original(row)
            if row['ref'] == case['ref']:
                for offset in V.locate(text, case['anchor'], case['text']):
                    owners[offset] = [1]
                    selects[1].add(offset)
            return text, owners, selects
        with mock.patch.object(V, 'model', side_effect=changed):
            self.assert_failure(V.run(False), ('neutral', 0, case['ref'], None))

    def test_split_reading_clause_cannot_keep_the_original_complete_clause_claim(self):
        case = self.cases['clause'][0]
        rows = copy.deepcopy(self.rows)
        clause = next(item for item in rows[case['ref']]['clauses'] if item['startWord'] == case['firstWord'])
        clause['endWord'] = case['lastWord'] - 1
        with mock.patch.object(V, 'load', return_value=(rows, self.raw, self.canonical)):
            self.assert_failure(V.run(False), ('clause', 0, case['ref'], None))

    def test_stale_runtime_card_is_rejected_despite_correct_source_and_export(self):
        path = V.ROOT / 'app/src/main/assets/easy-hindi/002.json'
        def mutate(value):
            value['verses']['1']['clauses'][0]['links'][0][2] = 'पुराना गलत अर्थ'
        with self.changed_read(path, mutate):
            self.assert_failure(V.run(False), ('published runtime parity', '2:1'))

    def test_stale_export_card_is_rejected_despite_correct_source_and_runtime(self):
        path = V.ROOT / 'data/easy-hindi/001.json'
        def mutate(value):
            value[0]['clauses'][0]['arTokens'][0]['baseMeaning'] = 'पुराना गलत अर्थ'
        with self.changed_read(path, mutate):
            self.assert_failure(V.run(False), ('published card parity', '1:1'))

    def test_missing_arabic_word_and_punctuation_only_target_fail(self):
        with self.assertRaisesRegex(AssertionError, 'missing Arabic target'):
            V.check_word_targets('control', {1: {0}}, 2)
        with self.assertRaisesRegex(AssertionError, 'word linked only to punctuation'):
            V.check_word_targets('control', {1: {0}, 2: set()}, 2)

    def test_missing_or_duplicate_ayah_cannot_claim_complete_reading(self):
        records = [{'ref': '1:1'}, {'ref': '1:2'}]
        with self.assertRaisesRegex(AssertionError, 'record count'):
            V.unique_records(records[:1], {'1:1', '1:2'}, 'control')
        with self.assertRaisesRegex(AssertionError, 'duplicate ref'):
            V.unique_records([records[0], records[0]], {'1:1', '1:2'}, 'control')

    def test_published_expectations_cannot_diverge_from_independent_reader_cases(self):
        def mutate(value):
            value[0]['word'] = 1
        with self.changed_read(HERE / 'literal-cases.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'published fixtures differ'):
                V.fixtures(False)

    def test_dropped_independent_case_fails_minimum_coverage(self):
        with self.changed_read(HERE / 'reviewer-a-literal-cases.json', lambda value: value.pop()):
            with self.assertRaisesRegex(AssertionError, 'reviewed fixture coverage'):
                V.fixtures(False)

    def test_duplicate_case_cannot_replace_a_distinct_independent_expectation(self):
        def mutate(value):
            value[1] = copy.deepcopy(value[0])
        with self.changed_read(HERE / 'reviewer-a-literal-cases.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'duplicate fixture'):
                V.fixtures(False)

    def test_changed_source_cannot_reuse_a_final_reading_hash(self):
        raw = copy.deepcopy(self.raw)
        raw['2:1']['teacherSummary'] += ' बदला हुआ'
        with self.assertRaisesRegex(AssertionError, 'final independent receipt hash'):
            V.check_coverage(raw, self.canonical)

    def test_the_same_reader_cannot_supply_both_independent_readings(self):
        def mutate(value):
            value['ayahs'][0]['secondReader'] = value['ayahs'][0]['firstReader']
        with self.changed_read(HERE / 'coverage.json', mutate):
            with self.assertRaises(AssertionError):
                V.check_coverage(self.raw, self.canonical)

    def test_unresolved_receipt_cannot_be_promoted_to_accepted(self):
        def mutate(value):
            value['unresolvedFindings'] = ['unresolved semantic discrepancy']
        with self.changed_read(HERE / 'reviewer-a-reading.json', mutate):
            with self.assertRaisesRegex(AssertionError, 'unresolved findings'):
                V.check_coverage(self.raw, self.canonical)

    def test_outside_para_baqarah_row_cannot_change_inside_shared_file(self):
        path = V.ROOT / 'source-vault/easy-hindi/surah-002.json'
        def mutate(value):
            value[141]['fullAyahEasy'] += ' बदला हुआ'
        with self.changed_read(path, mutate):
            with self.assertRaisesRegex(AssertionError, 'outside-scope authored Baqarah'):
                V.check_scope()


class ResumedCorrectionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.raw, cls.canonical = V.load(False)
        cls.changes = V.resumed_corrections()

    def changed_documents(self, proposal_mutation=None, approval_mutation=None, update_proposal_hash=False):
        """Construct deliberately invalid in-memory evidence, never a publication."""
        original = V.review_bytes
        proposal_bytes = original(HERE / V.RESUMED_PROPOSAL)
        proposal = V.unique_json(proposal_bytes)
        approval = V.unique_json(original(HERE / V.RESUMED_APPROVAL))
        if proposal_mutation:
            proposal_mutation(proposal)
            proposal_bytes = (json.dumps(proposal, ensure_ascii=False, indent=2) + '\n').encode()
        if update_proposal_hash:
            approval['proposalSha256'] = hashlib.sha256(proposal_bytes).hexdigest()
        if approval_mutation:
            approval_mutation(approval)
        approval_bytes = (json.dumps(approval, ensure_ascii=False, indent=2) + '\n').encode()
        def changed(path):
            if path == HERE / V.RESUMED_PROPOSAL:
                return proposal_bytes
            if path == HERE / V.RESUMED_APPROVAL:
                return approval_bytes
            return original(path)
        return mock.patch.object(V, 'review_bytes', side_effect=changed)

    def test_only_explicit_resumed_successors_connect_old_readings_to_current_source(self):
        self.assertEqual(set(self.changes), V.RESUMED_CORRECTION_REFS)
        coverage = V.read(HERE / 'coverage.json')
        records = {row['ref']: row for row in coverage['ayahs']}
        for ref, change in self.changes.items():
            self.assertEqual(V.digest(change['before']), records[ref]['reviewedSourceSha256'])
            self.assertEqual(change['after'], self.raw[ref])
            self.assertNotEqual(V.digest(change['before']), V.digest(change['after']))
        V.check_coverage(self.raw, self.canonical)

    def test_changing_proposal_bytes_after_approval_is_rejected(self):
        original = V.review_bytes
        def changed(path):
            raw = original(path)
            return raw + b'\n' if path == HERE / V.RESUMED_PROPOSAL else raw
        with mock.patch.object(V, 'review_bytes', side_effect=changed):
            with self.assertRaisesRegex(AssertionError, 'exact-byte approval hash'):
                V.resumed_corrections()

    def test_approval_cannot_name_different_proposal_bytes(self):
        with self.changed_documents(approval_mutation=lambda value: value.update(proposalSha256='f' * 64)):
            with self.assertRaisesRegex(AssertionError, 'exact-byte approval hash'):
                V.resumed_corrections()

    def test_original_proposal_status_cannot_be_rewritten_as_old_completed_work(self):
        with self.changed_documents(lambda value: value.update(status='PREVIOUSLY_ACCEPTED'), update_proposal_hash=True):
            with self.assertRaisesRegex(AssertionError, 'proposal status must remain original'):
                V.resumed_corrections()

    def test_proposing_reader_cannot_supply_the_independent_approval(self):
        with self.changed_documents(approval_mutation=lambda value: value.update(reviewer='content_recheck')):
            with self.assertRaisesRegex(AssertionError, 'independent resumed approver'):
                V.resumed_corrections()

    def test_missing_independent_correction_observation_is_rejected(self):
        def mutate(value):
            value['changes'][0]['observation'] = ' '
        with self.changed_documents(approval_mutation=mutate):
            with self.assertRaisesRegex(AssertionError, 'independent resumed observation'):
                V.resumed_corrections()

    def test_wrong_approved_before_or_after_digest_is_rejected(self):
        for field, message in [('beforeSha256', 'approved resumed predecessor digest'),
                               ('afterSha256', 'approved resumed successor digest')]:
            with self.subTest(field=field):
                def mutate(value):
                    value['changes'][0][field] = '0' * 64
                with self.changed_documents(approval_mutation=mutate):
                    with self.assertRaisesRegex(AssertionError, message):
                        V.resumed_corrections()

    def test_checksum_consistent_successor_cannot_replace_the_original_reading_input(self):
        target = '2:47'
        changed_before = copy.deepcopy(self.changes[target]['before'])
        changed_before['teacherSummary'] += ' बदला हुआ'
        def proposal(value):
            next(row for row in value['changes'] if row['ref'] == target)['before'] = changed_before
        def approval(value):
            next(row for row in value['changes'] if row['ref'] == target)['beforeSha256'] = V.digest(changed_before)
        with self.changed_documents(proposal, approval, update_proposal_hash=True):
            with self.assertRaisesRegex(AssertionError, 'successor predecessor differs from original accepted reading'):
                V.check_coverage(self.raw, self.canonical)

    def test_unapproved_final_source_cannot_reuse_an_approved_successor(self):
        raw = copy.deepcopy(self.raw)
        raw['2:47']['teacherSummary'] += ' बदला हुआ'
        with self.assertRaisesRegex(AssertionError, 'successor differs from current source'):
            V.check_coverage(raw, self.canonical)

    def test_old_reading_record_cannot_be_restamped_with_resumed_source_hash(self):
        original = V.read
        def changed(path):
            value = original(path)
            if path == HERE / 'coverage.json':
                next(row for row in value['ayahs'] if row['ref'] == '2:47')['reviewedSourceSha256'] = V.digest(self.changes['2:47']['after'])
            return value
        with mock.patch.object(V, 'read', side_effect=changed):
            with self.assertRaisesRegex(AssertionError, 'final independent receipt hash'):
                V.check_coverage(self.raw, self.canonical)

    def test_another_ayah_cannot_be_added_under_a_known_correction(self):
        def proposal(value):
            value['changes'][0]['ref'] = '2:48'
        with self.changed_documents(proposal, update_proposal_hash=True):
            with self.assertRaisesRegex(AssertionError, 'ref coverage'):
                V.resumed_corrections()

    def test_new_semantic_case_cannot_target_a_different_ayah(self):
        def proposal(value):
            next(row for row in value['changes'] if row['ref'] == '2:47')['literalCases'][0]['ref'] = '2:48'
        with self.changed_documents(proposal, update_proposal_hash=True):
            with self.assertRaisesRegex(AssertionError, 'resumed fixture scope'):
                V.resumed_corrections()


if __name__ == '__main__':
    unittest.main()
