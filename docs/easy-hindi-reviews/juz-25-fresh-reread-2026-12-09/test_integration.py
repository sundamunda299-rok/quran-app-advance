#!/usr/bin/env python3
"""Negative controls for scope, independent successor seals and stale fixtures."""
import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para25_integration_controls', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.changes = {item['ref']: item for item in cls.ledger['changes']}
        cls.before = gate.read_json(gate.original('source-vault/easy-hindi/surah-041.json'))
        cls.after = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-041.json').read_bytes())
        cls.contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        cls.rows = {path: gate.read_json(gate.original(path)) for path in cls.contract['files']}

    def test_real_reviewed_transitions_pass(self):
        changed = gate.check_source_transition(self.before, self.after, self.changes)
        self.assertEqual(changed, {ref for ref in gate.REVIEWED_ROWS if ref.startswith('41:')})
        result = gate.apply_transitions(self.contract, self.rows, set(gate.REVIEWED_ROWS))
        self.assertEqual(set(result), set(self.rows))
        self.assertTrue(all(len(result[path]) == len(rows) for path, rows in self.rows.items()))

    def test_outside_para25_source_change_is_rejected(self):
        after = copy.deepcopy(self.after)
        after[0]['teacherSummary'] += ' अघोषित परिवर्तन'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah'):
            gate.check_source_transition(self.before, after, self.changes)

    def test_forging_both_live_row_and_ledger_cannot_change_reviewed_successor(self):
        after, ledger = copy.deepcopy(self.after), copy.deepcopy(self.changes)
        index = next(i for i, row in enumerate(after) if row['ref'] in ledger)
        row = after[index]
        row['teacherSummary'] += ' अपठित परिवर्तन'
        ledger[row['ref']]['after'] = copy.deepcopy(row)
        with self.assertRaisesRegex(ValueError, 'Independently reviewed successor'):
            gate.check_source_transition(self.before, after, ledger)

    def test_wrong_accepted_predecessor_is_rejected(self):
        ledger = copy.deepcopy(self.changes)
        ref = next(row['ref'] for row in self.after if row['ref'] in ledger)
        ledger[ref]['before']['teacherSummary'] += ' झूठा पूर्ववर्ती'
        with self.assertRaisesRegex(ValueError, 'Exact explained source transition'):
            gate.check_source_transition(self.before, self.after, ledger)

    def test_duplicate_fixture_transition_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'].append(copy.deepcopy(contract['transitions'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate fixture transition'):
            gate.apply_transitions(contract, self.rows, set(gate.REVIEWED_ROWS))

    def test_wrong_stale_fixture_predecessor_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['before']['ref'] = '1:1'
        with self.assertRaisesRegex(ValueError, 'stale fixture predecessor'):
            gate.apply_transitions(contract, self.rows, set(gate.REVIEWED_ROWS))

    def test_fixture_exception_outside_reviewed_rows_is_rejected(self):
        refs = set(gate.REVIEWED_ROWS) - {self.contract['transitions'][0]['before']['ref']}
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            gate.apply_transitions(self.contract, self.rows, refs)

    def test_unexplained_fixture_rewrite_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['reason'] = '   '
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            gate.apply_transitions(contract, self.rows, set(gate.REVIEWED_ROWS))

    def test_fixture_retargeting_cannot_replace_another_ayah(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['after']['ref'] = '45:37'
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            gate.apply_transitions(contract, self.rows, set(gate.REVIEWED_ROWS))

    def test_stale_native_aggregate_is_rejected(self):
        layers, counts = gate.verify_compilation()
        native = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        self.assertEqual(native.count(b'5733, hindiTouches);'), 1)
        stale = native.replace(b'5733, hindiTouches);', b'5732, hindiTouches);', 1)
        with self.assertRaisesRegex(ValueError, 'Native Para 25 traversal count is stale'):
            gate.verify_native_aggregate(layers, counts, native_raw=stale)

    def test_preserved_review_verifier_and_workflow_routing(self):
        old = gate.LATEST + '/verify.py'
        self.assertEqual(gate.safe_bytes(gate.ROOT, old), gate.original(old))
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.WORKFLOW), gate.expected_workflow())
        workflow = gate.expected_workflow().decode()
        for directory in ('juz-24-deep-review-2026-12-08', 'juz-28-deep-review-2026-12-08',
                          'juz-28-followup-2026-12-08', 'juz-29-line-review-2026-12-08'):
            self.assertIn('python3 docs/easy-hindi-reviews/' + directory + '/verify_review.py', workflow)
        self.assertIn('--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"', workflow)


if __name__ == '__main__':
    unittest.main(verbosity=2)
