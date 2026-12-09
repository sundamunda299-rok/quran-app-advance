#!/usr/bin/env python3
"""Adversarial controls for the fresh Para 23 publication's concrete risks."""
import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q23_integration_controls', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seals = gate.load_seals()
        record = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.ledger = {item['ref']: item for item in record['changes']}
        cls.before = gate.read_json(gate.original('source-vault/easy-hindi/surah-036.json'))
        cls.after = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-036.json').read_bytes())
        cls.contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        inherited = gate.inherited_rows()
        cls.fixture_rows = {path: inherited[path] for path in cls.contract['files']}
        cls.layers, _ = gate.verify_compilation()

    def check_source(self, after, ledger=None):
        return gate.check_source_transition(self.before, after, self.ledger if ledger is None else ledger,
                                            self.seals['reviewedRows'])

    def apply(self, contract, allowed=None):
        return gate.apply_transitions(contract, self.fixture_rows,
                                      set(self.seals['reviewedRows']) if allowed is None else allowed)

    def test_real_independently_sealed_successors_and_transitions_pass(self):
        expected = {ref for ref in self.seals['reviewedRows'] if ref.startswith('36:')}
        self.assertEqual(self.check_source(self.after), expected)
        result = self.apply(self.contract)
        self.assertEqual(set(result), set(self.fixture_rows))
        self.assertTrue(all(len(result[path]) == len(rows) for path, rows in self.fixture_rows.items()))

    def test_outside_para23_source_change_is_rejected(self):
        after = copy.deepcopy(self.after)
        after[0]['teacherSummary'] += ' अघोषित परिवर्तन'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah'):
            self.check_source(after)

    def test_unreviewed_inside_para23_source_change_is_rejected(self):
        after = copy.deepcopy(self.after)
        row = next(row for row in after if row['ref'] in gate.REFS and row['ref'] not in self.ledger)
        row['teacherSummary'] += ' अपठित परिवर्तन'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah'):
            self.check_source(after)

    def test_forged_live_row_and_matching_ledger_cannot_replace_independent_seal(self):
        after, ledger = copy.deepcopy(self.after), copy.deepcopy(self.ledger)
        row = next(row for row in after if row['ref'] in ledger)
        row['teacherSummary'] += ' अपठित परिवर्तन'
        ledger[row['ref']]['after'] = copy.deepcopy(row)
        with self.assertRaisesRegex(ValueError, 'Independently reviewed successor'):
            self.check_source(after, ledger)

    def test_wrong_accepted_source_predecessor_is_rejected(self):
        ledger = copy.deepcopy(self.ledger)
        ref = next(row['ref'] for row in self.after if row['ref'] in ledger)
        ledger[ref]['before']['teacherSummary'] += ' गलत पूर्ववर्ती'
        with self.assertRaisesRegex(ValueError, 'Exact explained source transition'):
            self.check_source(self.after, ledger)

    def test_missing_ayah_cannot_reduce_scope(self):
        after = copy.deepcopy(self.after)
        after.pop()
        with self.assertRaisesRegex(ValueError, 'Canonical source row inventory'):
            self.check_source(after)

    def test_forging_the_review_receipt_is_rejected(self):
        raw = (HERE / 'review-seals.json').read_bytes() + b' '
        with self.assertRaisesRegex(ValueError, 'unsealed or changed'):
            gate.load_seals(raw=raw)

    def test_duplicate_fixture_transition_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'].append(copy.deepcopy(contract['transitions'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate fixture transition'):
            self.apply(contract)

    def test_wrong_stale_fixture_predecessor_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['before']['ref'] = '1:1'
        with self.assertRaisesRegex(ValueError, 'stale fixture predecessor'):
            self.apply(contract)

    def test_transition_outside_reviewed_rows_is_rejected(self):
        allowed = set(self.seals['reviewedRows']) - {self.contract['transitions'][0]['before']['ref']}
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            self.apply(self.contract, allowed)

    def test_unexplained_fixture_rewrite_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['reason'] = '  '
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            self.apply(contract)

    def test_fixture_cannot_retarget_a_different_ayah(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['after']['ref'] = '1:1'
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation'):
            self.apply(contract)

    def test_historical_overlay_order_is_required(self):
        contract = copy.deepcopy(self.contract)
        contract['appliesAfter'] = 'unreviewed-overlay.json'
        with self.assertRaisesRegex(ValueError, 'baseline or ordering'):
            self.apply(contract)

    def test_neighbor_sticking_fails_independent_literal_expectation(self):
        fixtures = gate.read_json((HERE / 'native-literal-cases.json').read_bytes())
        for case in fixtures:
            row = self.layers['runtime'][case['ref']]
            candidates = [(ci, pi) for ci, clause in enumerate(row['clauses'])
                          if case['word'] in {link[0] for link in clause['links']}
                          for pi, part in enumerate(clause['hindi'])
                          if case['word'] not in [part[0]] + (part[2] if len(part) == 3 else [])]
            if candidates:
                break
        self.assertTrue(candidates, 'The negative control must have a real neighboring fragment')
        layers = copy.deepcopy(self.layers)
        ci, pi = candidates[0]
        part = layers['runtime'][case['ref']]['clauses'][ci]['hindi'][pi]
        if len(part) == 2:
            part.append([])
        part[2].append(case['word'])
        with self.assertRaisesRegex(ValueError, 'Exact runtime literal differs'):
            gate.verify_case('literal', case, layers)

    def test_wrong_word_card_cannot_pass_independent_card_expectation(self):
        case = gate.read_json((HERE / 'native-card-cases.json').read_bytes())[0]
        layers = copy.deepcopy(self.layers)
        card = next(link for clause in layers['runtime'][case['ref']]['clauses']
                    for link in clause['links'] if link[0] == case['word'])
        card[2] += ' पड़ोसी शब्द'
        with self.assertRaisesRegex(ValueError, 'word-card expectation differs'):
            gate.verify_case('card', case, layers)

    def test_changed_main_sentence_requires_its_independent_exact_wording(self):
        case = gate.read_json((HERE / 'paragraph-cases.json').read_bytes())[0]
        layers = copy.deepcopy(self.layers)
        layers['expanded'][case['ref']]['fullAyahEasy'] += ' अपठित बदलाव'
        with self.assertRaisesRegex(ValueError, 'Exact expanded paragraph differs'):
            gate.verify_case('paragraph', case, layers)

    def test_preserved_gates_and_exact_workflow_routing(self):
        for name in ('verify_integration.py', 'test_integration.py'):
            path = gate.PREVIOUS + '/' + name
            self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.WORKFLOW), gate.expected_workflow())
        workflow = gate.expected_workflow().decode()
        self.assertIn('--accepted-snapshot "$RUNNER_TEMP/accepted-para23-fresh-baseline"', workflow)
        for directory in ('juz-24-deep-review-2026-12-08', 'juz-28-deep-review-2026-12-08',
                          'juz-28-followup-2026-12-08', 'juz-29-line-review-2026-12-08'):
            self.assertIn('python3 docs/easy-hindi-reviews/' + directory + '/verify_review.py', workflow)
        for snapshot in ('accepted-para25-fresh-baseline', 'accepted-para27-fresh-baseline',
                         'accepted-para27-second-baseline'):
            self.assertIn(snapshot, workflow)


if __name__ == '__main__':
    unittest.main(verbosity=2)
