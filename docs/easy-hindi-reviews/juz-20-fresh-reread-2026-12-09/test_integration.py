#!/usr/bin/env python3
"""Negative controls for the fresh Para 20 scope and publication integration."""
import copy
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para20_integration_controls', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.changes = {item['ref']: item for item in cls.receipt['changes']}
        cls.before = gate.read_json(gate.original('source-vault/easy-hindi/surah-027.json'))
        cls.after = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-027.json').read_bytes())
        cls.methods = gate.read_json((HERE / 'test-input-transitions.json').read_bytes())
        cls.fixture_contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        cls.inherited_cases = gate.read_json(gate.original(gate.HISTORICAL_CASES))
        cls.helper = gate.preserved_helper(gate.ROOT, gate.baseline_entries())
        cls.layers, cls.counts = gate.verify_compilation()
        import build_easy_hindi
        cls.canonical = build_easy_hindi.canonical_words(gate.ROOT)

    def test_real_reviewed_rows_and_current_semantics_pass(self):
        changed = gate.check_source_transition(self.before, self.after, self.changes)
        self.assertEqual(changed, {ref for ref in gate.REVIEWED_ROWS if ref.startswith('27:')})
        result = gate.verify_semantic_fixtures(self.layers)
        self.assertGreater(result['newSemanticCases'], 0)
        self.assertEqual(self.counts['ayahs'], 171)
        self.assertEqual(self.counts['bodyWords'], 2554)

    def test_previous_para_boundary_cannot_change(self):
        after = copy.deepcopy(self.after)
        after[54]['teacherSummary'] += ' अघोषित परिवर्तन'
        self.assertEqual(after[54]['ref'], '27:55')
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah'):
            gate.check_source_transition(self.before, after, self.changes)

    def test_following_para_boundary_cannot_change(self):
        before = gate.read_json(gate.original('source-vault/easy-hindi/surah-029.json'))
        after = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-029.json').read_bytes())
        self.assertEqual(after[45]['ref'], '29:46')
        after[45]['teacherSummary'] += ' अघोषित परिवर्तन'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah'):
            gate.check_source_transition(before, after, self.changes)

    def test_live_row_and_receipt_cannot_forge_reviewed_successor(self):
        after, changes = copy.deepcopy(self.after), copy.deepcopy(self.changes)
        row = next(row for row in after if row['ref'] in changes)
        row['teacherSummary'] += ' अपठित परिवर्तन'
        changes[row['ref']]['after'] = copy.deepcopy(row)
        with self.assertRaisesRegex(ValueError, 'Independently reviewed successor'):
            gate.check_source_transition(self.before, after, changes)

    def test_false_predecessor_is_rejected(self):
        changes = copy.deepcopy(self.changes)
        ref = next(row['ref'] for row in self.after if row['ref'] in changes)
        changes[ref]['before']['teacherSummary'] += ' झूठा पूर्ववर्ती'
        with self.assertRaisesRegex(ValueError, 'Exact explained source transition'):
            gate.check_source_transition(self.before, self.after, changes)

    def test_blank_change_explanation_is_rejected(self):
        changes = copy.deepcopy(self.changes)
        ref = next(row['ref'] for row in self.after if row['ref'] in changes)
        changes[ref]['reasons'] = ['   ']
        with self.assertRaisesRegex(ValueError, 'Exact explained source transition'):
            gate.check_source_transition(self.before, self.after, changes)

    def test_duplicate_json_keys_are_not_silently_accepted(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            gate.read_json('{"ref":"27:56","ref":"29:46"}')

    def test_another_neutral_word_cannot_join_the_remembrance_exception(self):
        layers = copy.deepcopy(self.layers)
        clause = layers['runtime']['27:56']['clauses'][0]
        part = next(part for part in clause['hindi'] if part[0] > 0)
        part[0] = 0
        clause['note'] += ' अलग अरबी शब्द'
        with self.assertRaisesRegex(ValueError, 'invisible canonical word|supplied-text inventory'):
            gate.verify_runtime_inventory(layers, self.canonical)

    def test_neutral_remembrance_cannot_select_an_arabic_neighbor(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['runtime']['27:83']['clauses']
                    for part in clause['hindi'] if part[0] == 0 and part[1].strip() == 'याद करो')
        part[0] = 1
        with self.assertRaisesRegex(ValueError, 'supplied-text inventory'):
            gate.verify_runtime_inventory(layers, self.canonical)

    def test_remembrance_requires_visible_clause_explanation(self):
        layers = copy.deepcopy(self.layers)
        clause = next(clause for clause in layers['runtime']['27:83']['clauses']
                      if any(part[0] == 0 and part[1].strip() == 'याद करो' for part in clause['hindi']))
        clause['note'] = 'अनजान नोट'
        with self.assertRaisesRegex(ValueError, 'visible explanation'):
            gate.verify_runtime_inventory(layers, self.canonical)

    def test_grouping_adjacent_arabic_words_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        first = layers['runtime']['27:56']['clauses'][0]['links'][0]
        first[1] = first[0] + 1
        with self.assertRaisesRegex(ValueError, 'individual complete card'):
            gate.verify_runtime_inventory(layers, self.canonical)

    def test_undeclared_native_test_changes_are_rejected(self):
        before, _ = self.helper.native_methods(gate.original(gate.NATIVE))
        current, _ = self.helper.native_methods(gate.safe_bytes(gate.ROOT, gate.NATIVE))
        gate.check_method_transitions(before, current, self.methods['native'], gate.NEW_NATIVE_METHODS, 'Native')
        protected = next(name for name in before if name not in
                         {item['method'] for item in self.methods['native']['changes']})
        current[protected] += '\n// silently changed test'
        with self.assertRaisesRegex(ValueError, 'unreviewed inherited method'):
            gate.check_method_transitions(before, current, self.methods['native'], gate.NEW_NATIVE_METHODS, 'Native')

    def test_false_or_unexplained_test_transition_is_rejected(self):
        before, _ = self.helper.python_tests(gate.original(gate.PYTHON_TESTS))
        current, _ = self.helper.python_tests(gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS))
        contract = copy.deepcopy(self.methods['python'])
        self.assertEqual(len(contract['changes']), 1)
        contract['changes'][0]['reason'] = ' '
        with self.assertRaisesRegex(ValueError, 'exact explained method transition'):
            gate.check_method_transitions(before, current, contract, set(), 'Python')
        contract = copy.deepcopy(self.methods['python'])
        contract['changes'][0]['before'] += '# false predecessor'
        with self.assertRaisesRegex(ValueError, 'exact explained method transition'):
            gate.check_method_transitions(before, current, contract, set(), 'Python')

    def test_deleting_an_inherited_test_is_rejected(self):
        before, _ = self.helper.python_tests(gate.original(gate.PYTHON_TESTS))
        current, _ = self.helper.python_tests(gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS))
        del current[next(iter(current))]
        with self.assertRaisesRegex(ValueError, 'inherited method inventory'):
            gate.check_method_transitions(before, current, self.methods['python'], set(), 'Python')

    def test_all_inherited_fixtures_and_reviewed_successors_still_pass(self):
        result = gate.verify_historical_fixtures()
        self.assertEqual(result['retainedPara17To20FixtureCases'], 1527)
        self.assertGreater(result['retainedPara20FixtureCases'], 0)
        self.assertGreater(result['retainedPara17To20ExplicitReverseCases'], 0)

    def test_duplicate_historical_successor_is_rejected(self):
        contract = copy.deepcopy(self.fixture_contract)
        contract['transitions'].append(copy.deepcopy(contract['transitions'][0]))
        with self.assertRaisesRegex(ValueError, 'invalid or duplicated'):
            gate.apply_historical_fixture_transitions(self.inherited_cases, contract)

    def test_false_historical_fixture_predecessor_is_rejected(self):
        contract = copy.deepcopy(self.fixture_contract)
        contract['transitions'][0]['before']['hindi'] += ' असली नहीं'
        with self.assertRaisesRegex(ValueError, 'exact explained Para 20 successor'):
            gate.apply_historical_fixture_transitions(self.inherited_cases, contract)

    def test_historical_fixture_cannot_change_another_para(self):
        contract = copy.deepcopy(self.fixture_contract)
        index = next(i for i, case in enumerate(self.inherited_cases) if case['ref'] not in gate.REF_SET)
        before = copy.deepcopy(self.inherited_cases[index])
        after = copy.deepcopy(before)
        after['hindi'] += ' बदला'
        contract['transitions'].append({'index': index, 'before': before, 'after': after,
                                        'reason': 'This change is outside the authorized Para 20 scope.'})
        with self.assertRaisesRegex(ValueError, 'exact explained Para 20 successor'):
            gate.apply_historical_fixture_transitions(self.inherited_cases, contract)

    def test_historical_successor_cannot_drop_note_or_reverse_assertions(self):
        for field in ('noteContains', 'reverse'):
            with self.subTest(field=field):
                contract = copy.deepcopy(self.fixture_contract)
                item = next(item for item in contract['transitions'] if field in item['before'])
                item['after'][field] = item['after'][field][:len(item['before'][field]) - 1]
                with self.assertRaisesRegex(ValueError, 'lost an inherited assertion'):
                    gate.apply_historical_fixture_transitions(self.inherited_cases, contract)

    def test_historical_fixture_cannot_move_to_a_different_word(self):
        contract = copy.deepcopy(self.fixture_contract)
        contract['transitions'][0]['after']['word'] += 1
        with self.assertRaisesRegex(ValueError, 'exact explained Para 20 successor'):
            gate.apply_historical_fixture_transitions(self.inherited_cases, contract)

    def test_historical_para25_guard_remains_unchanged_and_routed(self):
        for name in ('verify_integration.py', 'test_integration.py'):
            path = gate.PREVIOUS + '/' + name
            self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        workflow = gate.expected_workflow()
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.WORKFLOW), workflow)
        text = workflow.decode()
        self.assertIn('accepted=' + gate.BASELINE, text)
        self.assertIn('accepted=' + gate.PARA25_PUBLICATION, text)
        self.assertIn('cd "$RUNNER_TEMP/accepted-para25-fresh-publication"', text)
        self.assertIn('--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"', text)
        self.assertEqual(text.count('python3 ' + gate.DIRECTORY + '/verify_integration.py\n'), 2)
        accepted = gate.original(gate.WORKFLOW).decode()
        first = '          # The Para 25 integration checks attest the exact accepted publication.\n'
        last = '          python3 docs/easy-hindi-reviews/juz-28-deep-review-2026-12-08/verify_review.py\n'
        self.assertEqual(text.split(first, 1)[1].split(last, 1)[0],
                         accepted.split(first, 1)[1].split(last, 1)[0])
        for directory in ('juz-24-deep-review-2026-12-08', 'juz-28-deep-review-2026-12-08',
                          'juz-28-followup-2026-12-08', 'juz-29-line-review-2026-12-08'):
            self.assertIn('python3 docs/easy-hindi-reviews/' + directory + '/verify_review.py', text)

    def test_incoming_baseline_record_cannot_omit_an_accepted_change(self):
        contract = copy.deepcopy(self.methods['acceptedBaselineTransition'])
        self.assertEqual(gate.check_baseline_transition(contract), 55)
        contract['incomingChanges'].pop()
        with self.assertRaisesRegex(ValueError, 'Exact incoming accepted-main transition'):
            gate.check_baseline_transition(contract)

    def test_incoming_reader_behavior_cannot_be_reverted(self):
        path = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        old = gate.original(path, gate.READING_BASELINE)
        self.assertNotEqual(old, gate.original(path))
        real_read = gate.safe_bytes
        def changed_read(root, relative, mode=None):
            return old if relative == path else real_read(root, relative, mode)
        with patch.object(gate, 'safe_bytes', side_effect=changed_read):
            with self.assertRaisesRegex(ValueError, 'Unreviewed accepted file change'):
                gate.preserve_files(gate.baseline_entries())

    def test_incoming_python_expectations_cannot_be_reverted(self):
        original_reading, _ = self.helper.python_tests(gate.original(gate.PYTHON_TESTS, gate.READING_BASELINE))
        accepted, _ = self.helper.python_tests(gate.original(gate.PYTHON_TESTS))
        current, _ = self.helper.python_tests(gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS))
        name = next(name for name in accepted if accepted[name] != original_reading[name])
        current[name] = original_reading[name]
        with self.assertRaisesRegex(ValueError, 'unreviewed inherited method'):
            gate.check_method_transitions(accepted, current, self.methods['python'], set(), 'Python')

    def test_historical_para25_snapshot_cannot_use_the_new_preservation_head(self):
        gate.check_publication_snapshot_identity(gate.PARA25_PUBLICATION, gate.PARA25_PUBLICATION_TREE)
        with self.assertRaisesRegex(ValueError, 'exact publication, not the preservation baseline'):
            gate.check_publication_snapshot_identity(gate.BASELINE, gate.BASELINE_TREE)


if __name__ == '__main__':
    unittest.main(verbosity=2)
