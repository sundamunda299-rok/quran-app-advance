#!/usr/bin/env python3
"""Concrete regression controls for the fresh Para 22 publication boundary."""
import copy
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para22_integration_controls', HERE / 'verify.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = gate.reviewed_inputs()
        cls.before = gate.read_json(gate.original('source-vault/easy-hindi/surah-033.json'))
        cls.after = gate.read_json(gate.safe_bytes(gate.ROOT, 'source-vault/easy-hindi/surah-033.json'))
        cls.layers, cls.counts = gate.compile_scope()
        cls.canonical = gate.module('para22_control_builder', gate.ROOT / gate.BUILDER).canonical_words(gate.ROOT)
        cls.previous = gate.module('para22_control_semantics', gate.ROOT / gate.PREVIOUS / 'verify.py')
        cls.contract = gate.read_json((HERE / 'inherited-fixture-transitions.json').read_bytes())
        cls.fixture_rows = {path: gate.read_json(gate.original(path)) for path in cls.contract['files']}

    def test_real_successors_and_complete_canonical_scope_pass(self):
        changed = gate.check_source_transition(self.before, self.after, self.receipt['sourceTransitions'])
        self.assertEqual(changed, {ref for ref in self.receipt['sourceTransitions'] if ref.startswith('33:')})
        self.assertEqual((self.counts['ayahs'], self.counts['arabicBodyWords'], self.counts['openingWords']),
                         (169, 2638, 12))
        gate.verify_identities(self.layers, self.canonical)

    def test_reverted_remote_nikah_owner_is_rejected_by_the_semantic_oracle(self):
        row = copy.deepcopy(self.layers['source']['33:37'])
        case = {'ref': '33:37', 'word': 31,
                'pieces': [{'anchor': 'हमने तुम्हारा निकाह उससे कर दिया',
                            'text': 'हमने तुम्हारा निकाह उससे कर दिया'}]}
        self.previous.verify_literal(row, case)
        fragment = next(part for clause in row['clauses'] for part in clause['hindi']
                        if part[1].strip() == 'निकाह करने')
        self.assertEqual(fragment[0], 0)
        fragment[0] = 31
        with self.assertRaisesRegex(ValueError, 'Literal selection: 33:37 w31'):
            self.previous.verify_literal(row, case)

    def test_outside_para22_source_change_is_rejected(self):
        after = copy.deepcopy(self.after)
        after[0]['teacherSummary'] += ' अपठित परिवर्तन'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah change: 33:1'):
            gate.check_source_transition(self.before, after, self.receipt['sourceTransitions'])

    def test_lost_arabic_word_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['33:31']['clauses'][0]['links'].pop(0)
        with self.assertRaisesRegex(ValueError, 'Missing, grouped, duplicate, or invisible canonical Arabic word'):
            gate.verify_identities(layers, self.canonical)

    def test_changed_arabic_text_is_rejected_even_when_word_count_matches(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['33:31']['clauses'][0]['arTokens'][0]['text'] = 'نص'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic export identity differs: 33:31'):
            gate.verify_identities(layers, self.canonical)

    def test_stale_generated_pack_is_rejected(self):
        path = 'app/src/main/assets/easy-hindi/033.json'
        current = gate.safe_bytes(gate.ROOT, path)
        gate.check_compiled_bytes(path, current, current)
        self.assertNotEqual(gate.original(path), current)
        with self.assertRaisesRegex(ValueError, 'Stale generated content'):
            gate.check_compiled_bytes(path, gate.original(path), current)

    def test_forged_successor_receipt_cannot_reseal_itself(self):
        receipt = copy.deepcopy(self.receipt)
        receipt['sourceTransitions']['33:37']['afterSha256'] = '0' * 64
        with tempfile.TemporaryDirectory(prefix='para22-forged-receipt-') as directory:
            root = Path(directory)
            target = root / gate.DIRECTORY / 'reviewed-inputs.json'
            target.parent.mkdir(parents=True)
            target.write_text(gate.json.dumps(receipt, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Final independently reviewed input seal differs'):
                gate.reviewed_inputs(root)

    def test_exact_fixture_transition_does_not_allow_a_duplicate(self):
        result = gate.apply_transitions(self.contract, self.fixture_rows, set(gate.REFS))
        self.assertEqual({path: len(rows) for path, rows in result.items()},
                         {path: len(rows) for path, rows in self.fixture_rows.items()})
        changed = copy.deepcopy(self.contract)
        changed['transitions'].append(copy.deepcopy(changed['transitions'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate fixture transition'):
            gate.apply_transitions(changed, self.fixture_rows, set(gate.REFS))

    def test_exact_fixture_predecessor_is_required(self):
        changed = copy.deepcopy(self.contract)
        changed['transitions'][0]['before']['ref'] = '1:1'
        with self.assertRaisesRegex(ValueError, 'Exact stale fixture predecessor differs'):
            gate.apply_transitions(changed, self.fixture_rows, set(gate.REFS))

    def test_stale_native_traversal_total_is_rejected(self):
        native = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        self.assertEqual(native.count(b'firstSurah == 29 ? 5452 : 5498, hindiTouches);'), 1)
        stale = native.replace(b'firstSurah == 29 ? 5452 : 5498, hindiTouches);',
                               b'firstSurah == 29 ? 5452 : 5494, hindiTouches);', 1)
        with self.assertRaisesRegex(ValueError, 'Native Para 22 traversal count is stale'):
            gate.verify_native_counts(self.layers, self.counts, native_raw=stale)

    def test_prior_publication_gate_and_ci_replay_routing_are_preserved(self):
        for directory in (gate.LATEST, gate.PARA20, gate.PARA24, gate.MAIN20):
            for filename in ('verify_integration.py', 'test_integration.py'):
                path = directory + '/' + filename
                self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.WORKFLOW), gate.expected_workflow())
        workflow = gate.expected_workflow().decode()
        self.assertIn('accepted=' + gate.BASELINE, workflow)
        self.assertIn('accepted=' + gate.READING_BASELINE, workflow)
        self.assertIn('cd "$RUNNER_TEMP/accepted-para25-fresh-publication"', workflow)
        self.assertIn('--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"', workflow)
        self.assertIn('para20=' + gate.PARA20_BASELINE, workflow)
        self.assertIn('--para20-snapshot "$RUNNER_TEMP/accepted-para20-publication"', workflow)
        self.assertIn('--main20-snapshot "$RUNNER_TEMP/accepted-para24-main20-publication"', workflow)
        self.assertIn('--published-snapshot "$RUNNER_TEMP/accepted-para24-publication"', workflow)
        self.assertIn('--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"', workflow)
        for directory in (gate.PARA20, gate.PARA24, gate.MAIN20):
            for script in ('verify_integration.py', 'test_integration.py'):
                self.assertNotIn('python3 ' + directory + '/' + script, workflow)
        build = '          python3 tools/build_easy_hindi.py\n'
        gate_command = f'          python3 {gate.DIRECTORY}/verify.py\n'
        self.assertIn(gate_command + build, workflow)
        for directory in ('juz-28-deep-review-2026-12-08',
                          'juz-28-followup-2026-12-08', 'juz-29-line-review-2026-12-08'):
            self.assertIn('python3 docs/easy-hindi-reviews/' + directory + '/verify_review.py', workflow)

    def test_para20_replay_rejects_a_different_publication(self):
        gate.check_para20_snapshot_identity(gate.PARA20_BASELINE, gate.PARA20_BASELINE_TREE)
        for commit, tree in (
            ('d11874a4b6bab6253733fcbd065a08bb7f6c1a7a', 'b56a42dca93a3f3ac60b7ba1e9b666061503c608'),
            (gate.PARA20_BASELINE, gate.READING_BASELINE_TREE),
            (gate.BASELINE, gate.BASELINE_TREE),
        ):
            with self.subTest(commit=commit, tree=tree), self.assertRaisesRegex(
                    ValueError, 'Historical Para 20 replay requires its exact 7200 publication'):
                gate.check_para20_snapshot_identity(commit, tree)

    def test_main20_replay_rejects_another_publication_or_partial_paths(self):
        gate.check_main20_snapshot_identity(gate.BASELINE, gate.BASELINE_TREE)
        for commit, tree in ((gate.PARA20_BASELINE, gate.PARA20_BASELINE_TREE),
                             (gate.BASELINE, gate.READING_BASELINE_TREE)):
            with self.subTest(commit=commit, tree=tree), self.assertRaisesRegex(
                    ValueError, 'Historical Para 24/20 replay requires its exact dd3 publication'):
                gate.check_main20_snapshot_identity(commit, tree)
        for arguments, message in (
            (['--main20-snapshot', '/unused'], 'Para 24/20 replay needs all eight exact publication worktrees'),
            (['--para24-snapshot', '/unused'], 'Para 24/20 historical paths require --main20-snapshot'),
            (['--para20-snapshot', '/unused', '--accepted-snapshot', '/unused',
              '--para25-fresh-snapshot', '/unused', '--para27-fresh-snapshot', '/unused',
              '--para27-second-snapshot', '/unused'], 'Choose one authenticated publication replay at a time'),
        ):
            with self.subTest(arguments=arguments):
                run = subprocess.run([sys.executable, '-B', str(HERE / 'verify.py'), *arguments],
                                     capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(message, run.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
