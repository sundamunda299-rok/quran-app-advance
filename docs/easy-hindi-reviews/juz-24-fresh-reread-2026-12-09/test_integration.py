#!/usr/bin/env python3
"""Corruption controls for the precise source/fixture successor boundary."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fresh_para24_gate', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ReviewedSuccessorControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = gate.contract()
        cls.old_source = gate.read_json(gate.original('source-vault/easy-hindi/surah-041.json'))
        cls.new_source = gate.read_json((gate.ROOT / 'source-vault/easy-hindi/surah-041.json').read_bytes())
        cls.sealed = {ref: value for ref, value in cls.receipt['sourceRows'].items() if ref.startswith('41:')}
        cls.overlay = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        cls.fixtures = {path: gate.read_json((gate.ROOT / path).read_bytes()) for path in cls.overlay['files']}

    def test_complete_live_gate_accepts_the_reviewed_successors(self):
        result = gate.verify()
        self.assertEqual((result['ayahs'], result['arabicBodyWords'], result['changedSourceAyahs']), (175, 2520, 68))
        self.assertEqual((result['nativeMethods'], result['exactFixtureTransitions']), (232, 18))
        self.assertEqual(result['integrationBaselineCommit'], gate.INTEGRATION_BASELINE)

    def test_rejects_reverting_the_concurrently_accepted_runtime(self):
        relative = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        accepted = gate.accepted(relative)
        superseded = gate.original(relative)
        self.assertNotEqual(accepted, superseded)
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / relative
            target.parent.mkdir(parents=True)
            target.write_bytes(superseded)
            with self.assertRaisesRegex(ValueError, 'Unreviewed accepted file change'):
                gate.preserve_files({relative: ('100644', gate.blob(accepted))}, Path(temporary))

    def test_rejects_dropping_the_concurrently_accepted_native_case(self):
        helper = gate.module('para24_controls_publication', gate.ROOT / gate.PUBLICATION)
        methods, _ = helper.native_methods(gate.accepted(gate.NATIVE))
        current = (gate.ROOT / gate.NATIVE).read_text()
        for name in ('paraTwentyNineContinuationHighlightsBothAyahs',
                     'juzTwentyFreshRereadSuppliedVerbsNeverSelectNeighbors'):
            with self.subTest(method=name), tempfile.TemporaryDirectory() as temporary:
                method = methods[name]
                self.assertEqual(current.count(method), 1)
                target = Path(temporary) / gate.NATIVE
                target.parent.mkdir(parents=True)
                target.write_text(current.replace(method, ''), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'All229 inherited methods'):
                    gate.verify_native(helper, Path(temporary))

    def test_rejects_swapping_the_reading_and_integration_publications(self):
        for expected, wrong in ((gate.BASELINE, gate.INTEGRATION_BASELINE),
                                (gate.INTEGRATION_BASELINE, gate.BASELINE)):
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary).resolve()
                outputs = [(str(path) + '\n').encode(), (wrong + '\n').encode()]
                with patch.object(gate, 'git', side_effect=outputs):
                    with self.assertRaisesRegex(ValueError, 'exact accepted ' + expected[:8]):
                        gate.authenticate_snapshot(path, {}, commit=expected)

    def test_rejects_even_a_small_unreviewed_change_in_an_accepted_row(self):
        rows = copy.deepcopy(self.new_source)
        next(row for row in rows if row['ref'] == '41:10')['teacherSummary'] += ' बदला'
        with self.assertRaisesRegex(ValueError, 'Exact reviewed predecessor/successor'):
            gate.check_source_transition(self.old_source, rows, self.sealed)

    def test_rejects_reverting_a_reviewed_correction(self):
        rows = copy.deepcopy(self.new_source)
        index = next(i for i, row in enumerate(rows) if row['ref'] == '41:10')
        rows[index] = copy.deepcopy(self.old_source[index])
        with self.assertRaisesRegex(ValueError, 'correction disappeared'):
            gate.check_source_transition(self.old_source, rows, self.sealed)

    def test_rejects_changes_beyond_para24_in_the_same_surah_file(self):
        rows = copy.deepcopy(self.new_source)
        next(row for row in rows if row['ref'] == '41:47')['teacherSummary'] += ' बदला'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source row'):
            gate.check_source_transition(self.old_source, rows, self.sealed)

    def test_rejects_missing_or_reordered_canonical_rows(self):
        with self.assertRaisesRegex(ValueError, 'Canonical source row inventory'):
            gate.check_source_transition(self.old_source, self.new_source[:-1], self.sealed)

    def test_rejects_a_changed_seal_file_before_using_its_claims(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / gate.DIRECTORY / 'reviewed-inputs.json'
            target.parent.mkdir(parents=True)
            changed = copy.deepcopy(self.receipt)
            changed['sourceRows']['41:10']['after'] = '0' * 64
            target.write_text(json.dumps(changed, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Reviewed input seals changed'):
                gate.contract(Path(temporary))

    def test_all_historical_cases_and_exact_pronoun_assertion_survive(self):
        successors = gate.apply_transitions(self.overlay, self.fixtures)
        self.assertEqual({p: len(v) for p, v in successors.items()}, {p: len(v) for p, v in self.fixtures.items()})
        self.assertEqual(successors[gate.PREVIOUS + '/reverse-cases.json'][90],
                         {'ref': '39:61', 'word': 3, 'anchor': 'अल्लाह उन्हें कामयाबी', 'text': 'उन्हें'})

    def test_rejects_dropping_a_historical_successor(self):
        changed = copy.deepcopy(self.overlay)
        changed['transitions'].pop()
        with self.assertRaisesRegex(ValueError, 'Exactly18'):
            gate.apply_transitions(changed, self.fixtures)

    def test_rejects_duplicate_historical_indices(self):
        changed = copy.deepcopy(self.overlay)
        changed['transitions'][1] = copy.deepcopy(changed['transitions'][0])
        with self.assertRaisesRegex(ValueError, 'duplicate or out-of-range'):
            gate.apply_transitions(changed, self.fixtures)

    def test_rejects_a_fabricated_historical_predecessor(self):
        changed = copy.deepcopy(self.overlay)
        changed['transitions'][0]['before']['word'] += 1
        with self.assertRaisesRegex(ValueError, 'Exact inherited predecessor'):
            gate.apply_transitions(changed, self.fixtures)

    def test_rejects_an_unapproved_reverse_target_change(self):
        changed = copy.deepcopy(self.overlay)
        item = next(row for row in changed['transitions'] if row['before']['ref'] == '39:61' and row['file'] == 'reverse-cases.json')
        item['after']['word'] = 2
        with self.assertRaisesRegex(ValueError, 'Unreviewed reverse identity'):
            gate.apply_transitions(changed, self.fixtures)

    def test_rejects_retargeting_the_hindi_pronoun_to_another_phrase(self):
        changed = copy.deepcopy(self.overlay)
        item = next(row for row in changed['transitions'] if row['before']['ref'] == '39:61' and row['file'] == 'reverse-cases.json')
        item['after']['text'] = 'अल्लाह'
        with self.assertRaisesRegex(ValueError, 'Unreviewed reverse identity'):
            gate.apply_transitions(changed, self.fixtures)


if __name__ == '__main__':
    unittest.main()
