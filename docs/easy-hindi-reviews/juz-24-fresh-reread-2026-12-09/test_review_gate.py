#!/usr/bin/env python3
"""Adversarial publication and tap-oracle controls; mutate memory only."""
import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para24_fresh_gate_controls', HERE / 'verify.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class SourceAndHistoryControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seals = gate.load_seals()
        cls.ledger = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.changes = {item['ref']: item for item in cls.ledger['changes']}
        cls.before = gate.read_json(gate.original('source-vault/easy-hindi/surah-041.json'))
        cls.after = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-041.json').read_bytes())
        cls.contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        cls.rows = {path: gate.read_json(gate.original(path)) for path in cls.contract['files']}
        # A new transition starts after every accepted overlay, never at an
        # arbitrarily reconstructed predecessor.
        for path in (gate.PARA27_SECOND + '/native-fixture-transition-cases.json',
                     gate.PARA27_FRESH + '/native-fixture-transition-cases.json',
                     gate.PARA25 + '/native-fixture-transitions.json'):
            for item in gate.read_json(gate.safe_bytes(gate.ROOT, path))['transitions']:
                target = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
                if target in cls.rows:
                    assert cls.rows[target][item['index']] == item['before']
                    cls.rows[target][item['index']] = item['after']
        cls.helper = gate.preserved_helper(gate.ROOT, gate.baseline_entries())

    def source_check(self, after=None, ledger=None):
        return gate.check_source_transition(
            self.before, self.after if after is None else after,
            self.changes if ledger is None else ledger, self.seals['sourceRows'])

    def transition_check(self, contract=None, refs=None):
        return gate.apply_transitions(
            self.contract if contract is None else contract, self.rows,
            set(self.seals['sourceRows']) if refs is None else refs)

    def test_actual_approved_source_and_fixture_transitions_pass(self):
        self.assertEqual(self.source_check(),
                         {ref for ref in self.seals['sourceRows'] if ref.startswith('41:')})
        result = self.transition_check()
        self.assertEqual(set(result), set(self.rows))
        self.assertTrue(all(len(result[path]) == len(rows) for path, rows in self.rows.items()))

    def test_first_ayah_of_para25_cannot_change(self):
        after = copy.deepcopy(self.after)
        next(row for row in after if row['ref'] == '41:47')['teacherSummary'] += ' अस्वीकृत बदलाव'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah change: 41:47'):
            self.source_check(after=after)

    def test_forging_the_live_row_and_ledger_cannot_change_the_sealed_successor(self):
        after, ledger = copy.deepcopy(self.after), copy.deepcopy(self.changes)
        row = next(row for row in after if row['ref'] in ledger)
        row['teacherSummary'] += ' बिना पढ़े जोड़ा गया कथन'
        ledger[row['ref']]['after'] = copy.deepcopy(row)
        with self.assertRaisesRegex(ValueError, 'Independently reviewed successor differs'):
            self.source_check(after=after, ledger=ledger)

    def test_a_false_baseline_row_cannot_be_declared_in_the_ledger(self):
        ledger = copy.deepcopy(self.changes)
        ref = next(row['ref'] for row in self.after if row['ref'] in ledger)
        ledger[ref]['before']['teacherSummary'] += ' झूठा पूर्ववर्ती'
        with self.assertRaisesRegex(ValueError, 'Exact explained source transition differs'):
            self.source_check(ledger=ledger)

    def test_a_changed_source_row_requires_its_exact_receipt(self):
        ledger = copy.deepcopy(self.changes)
        ref = next(row['ref'] for row in self.after if row['ref'] in ledger)
        del ledger[ref]
        with self.assertRaisesRegex(ValueError, 'Reviewed source transition is missing'):
            self.source_check(ledger=ledger)

    def test_an_ayah_cannot_be_omitted_or_reordered(self):
        for mutation in ('omit', 'reorder'):
            after = copy.deepcopy(self.after)
            if mutation == 'omit':
                after.pop()
            else:
                after[0], after[1] = after[1], after[0]
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                    ValueError, 'Canonical source row inventory changed'):
                self.source_check(after=after)

    def test_duplicate_fixture_exceptions_are_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'].append(copy.deepcopy(contract['transitions'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate fixture transition'):
            self.transition_check(contract)

    def test_an_exception_requires_the_exact_old_fixture_row(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['before']['ref'] = '1:1'
        with self.assertRaisesRegex(ValueError, 'stale fixture predecessor differs'):
            self.transition_check(contract)

    def test_fixture_exceptions_cannot_leave_the_reviewed_source_scope(self):
        refs = set(self.seals['sourceRows']) - {self.contract['transitions'][0]['before']['ref']}
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation differs'):
            self.transition_check(refs=refs)

    def test_fixture_retargeting_cannot_replace_another_ayah(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['after']['ref'] = '41:47'
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation differs'):
            self.transition_check(contract)

    def test_an_unexplained_fixture_rewrite_is_rejected(self):
        contract = copy.deepcopy(self.contract)
        contract['transitions'][0]['reason'] = '   '
        with self.assertRaisesRegex(ValueError, 'identity, scope, or explanation differs'):
            self.transition_check(contract)

    def test_literal_or_card_fixtures_cannot_move_to_a_different_arabic_word(self):
        contract = copy.deepcopy(self.contract)
        item = next(item for item in contract['transitions']
                    if item['file'] != 'reverse-cases.json' and item['before'].get('word'))
        item['after']['word'] = item['before']['word'] + 1
        with self.assertRaisesRegex(ValueError, 'Only the reviewed 39:61 reverse owner may migrate'):
            self.transition_check(contract)

    def test_a_reverse_fixture_cannot_migrate_to_an_arbitrary_new_word(self):
        contract = copy.deepcopy(self.contract)
        item = next(item for item in contract['transitions'] if item['file'] == 'reverse-cases.json')
        item['after']['word'] = 2
        with self.assertRaisesRegex(ValueError, 'Only the reviewed 39:61 reverse owner may migrate'):
            self.transition_check(contract)

    def test_transition_inventory_cannot_silently_ignore_a_fixture_file(self):
        contract = copy.deepcopy(self.contract)
        path = next(iter(contract['files']))
        contract['transitions'] = [item for item in contract['transitions']
                                  if 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file'] != path]
        with self.assertRaisesRegex(ValueError, 'Unused fixture file transition'):
            self.transition_check(contract)

    def test_every_inherited_native_test_body_remains_exact(self):
        raw = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        inherited, _ = self.helper.native_methods(gate.original(gate.NATIVE))
        body = next(body for body in inherited.values() if body.strip())
        self.assertEqual(raw.decode().count(body), 1)
        closing = body.rfind('}')
        self.assertGreater(closing, 0)
        changed_body = body[:closing] + 'fail("unreviewed inherited-body edit");\n    ' + body[closing:]
        changed = raw.decode().replace(body, changed_body, 1).encode()
        with self.assertRaisesRegex(ValueError, 'inherited native test body changed'):
            gate.verify_test_inputs(self.helper, self.seals, native_raw=changed)

    def test_a_native_helper_cannot_bypass_the_reviewed_fixture_overlay(self):
        raw = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        marker = b'applyPara24FreshFixtureTransitions'
        self.assertGreaterEqual(raw.count(marker), 2)
        changed = raw.replace(marker, b'ignorePara24FreshFixtureTransitions')
        with self.assertRaisesRegex(ValueError, 'Native helper/new assertion bytes differ'):
            gate.verify_test_inputs(self.helper, self.seals, native_raw=changed)

    def test_python_fixture_loader_bytes_cannot_change_unnoticed(self):
        changed = gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS) + b'\n# unreviewed loader modification\n'
        with self.assertRaisesRegex(ValueError, 'Inherited Python tests or the reviewed fixture helper changed'):
            gate.verify_test_inputs(self.helper, self.seals, python_raw=changed)

    def test_prior_gates_remain_immutable_and_the_workflow_preserves_all_replay_routes(self):
        for path in (gate.PREVIOUS + '/verify_review.py', gate.PREVIOUS + '/test_review_gate.py',
                     gate.PARA25 + '/verify_integration.py', gate.PARA25 + '/test_integration.py',
                     gate.PARA27_FRESH + '/verify.py'):
            self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.WORKFLOW), gate.expected_workflow())
        workflow = gate.expected_workflow().decode()
        self.assertIn('--accepted-snapshot "$RUNNER_TEMP/accepted-para24-fresh-baseline"', workflow)
        self.assertIn('--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"', workflow)
        for directory in ('juz-28-deep-review-2026-12-08', 'juz-28-followup-2026-12-08',
                          'juz-29-line-review-2026-12-08'):
            self.assertIn('python3 docs/easy-hindi-reviews/' + directory + '/verify_review.py', workflow)
        self.assertIn('accepted-para27-fresh-baseline', workflow)
        self.assertIn('accepted-para27-second-baseline', workflow)
        self.assertIn('docs/easy-hindi-reviews/native-reader/run_all.py', workflow)


class LiveSemanticControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seals = gate.load_seals()
        cls.previous, cls.layers, cls.counts = gate.verify_compilation()
        cls.overlays, _ = gate.transitioned_fixtures(cls.seals)
        cls.cases = {kind: gate.read_json((HERE / ('native-' + name + '-cases.json')).read_bytes())
                     for kind, name in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}

    def test_actual_live_structural_and_independent_semantic_checks_pass(self):
        self.assertEqual(self.counts['ayahs'], 175)
        self.assertEqual(self.counts['arabicBodyWords'], 2520)
        gate.verify_fixtures(self.previous, self.layers, self.overlays, self.seals)

    def test_a_shared_subject_cannot_pull_in_the_neighbouring_predicate(self):
        layers = copy.deepcopy(self.layers)
        row = layers['runtime']['41:20']
        target = next(part for clause in row['clauses'] for part in clause['hindi']
                      if part[0] == 7 and 'कान' in part[1])
        target[:] = [target[0], target[1], [8, 9]]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime literal: 41:20'):
            self.previous.verify_oracles(layers, self.cases)

    def test_an_anchor_cannot_span_two_expanded_clauses_even_when_its_text_exists(self):
        cases = copy.deepcopy(self.cases)
        case = next(case for case in cases['literal'] if case['ref'] == '41:40' and case['word'] == 7)
        piece = next(piece for piece in case['pieces'] if piece['text'] == 'हैं')
        piece['anchor'] = 'नहीं हैं। तो'
        self.assertIn(piece['anchor'], self.layers['runtime']['41:40']['fullAyahEasy'])
        with self.assertRaisesRegex(ValueError, 'Fresh literal anchor crosses rendered clauses: 41:40 w7'):
            gate.verify_fresh_anchors(self.layers, cases)

    def test_shared_membership_does_not_excuse_the_wrong_reverse_primary(self):
        for case in self.cases['reverse']:
            layers = copy.deepcopy(self.layers)
            row = layers['runtime'][case['ref']]
            first, last = self.previous.locate(row['fullAyahEasy'], case['anchor'], case['text'])
            for left, right, primary, _, part in self.previous.ranges(row):
                if not primary or left >= last or first >= right:
                    continue
                if not any(map(self.previous.lexical, row['fullAyahEasy'][max(first, left):min(last, right)])):
                    continue
                clause = next(c for c in row['clauses'] if any(p is part for p in c['hindi']))
                other = next((link[0] for link in clause['links'] if link[0] != part[0]), None)
                if other is None:
                    continue
                old = part[0]
                part[:] = [other, part[1], [old]]
                cases = copy.deepcopy(self.cases)
                cases['literal'] = [item for item in cases['literal'] if item['ref'] != case['ref']]
                self.assertTrue(cases['literal'])
                with self.assertRaisesRegex(ValueError, 'Wrong runtime reverse owner'):
                    self.previous.verify_oracles(layers, cases)
                return
        self.fail('Independent reverse fixtures need a Hindi target with another Arabic word nearby')

    def test_matching_wrong_runtime_and_export_cards_still_fail_the_independent_meaning(self):
        layers = copy.deepcopy(self.layers)
        case = next(case for case in self.cases['note'] if case['ref'] == '41:6' and case['word'] == 7)
        word = self.previous.word_map(layers)[case['ref'], case['word']]
        word['baseMeaning'] = 'की ओर या तक'
        for clause in layers['runtime'][case['ref']]['clauses']:
            for link in clause['links']:
                if link[0] == case['word']:
                    link[4] = word['baseMeaning']
        with self.assertRaisesRegex(ValueError, 'Wrong base: 41:6 w7'):
            self.previous.verify_oracles(layers, self.cases)

    def test_a_runtime_only_card_drift_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['41:6']['clauses'][0]['links'][0][2] = 'अस्वीकृत नया संदर्भ'
        with self.assertRaisesRegex(ValueError, 'Runtime card differs.*contextMeaning'):
            self.previous.verify_cards_and_targets(layers)

    def test_the_canonical_arabic_cannot_change_with_hindi(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['41:1']['clauses'][0]['arTokens'][0]['text'] = 'تغيير'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic differs'):
            self.previous.verify_cards_and_targets(layers)


if __name__ == '__main__':
    unittest.main(verbosity=2)
