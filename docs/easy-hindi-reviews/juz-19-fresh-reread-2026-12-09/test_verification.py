#!/usr/bin/env python3
"""Independent semantic negative controls for the fresh Para 19 review gate."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para19_semantic_controls', HERE / 'verify.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class SemanticControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers, cls.canonical = gate.compile_layers()
        cls.before, cls.change_counts = gate.verify_changes(cls.layers)
        cls.changes = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.cases = {kind: gate.read_json((HERE / f'native-{kind}-cases.json').read_bytes())
                     for kind in gate.FIXTURE_COUNTS}
        cls.historical_original = gate.read_json(gate.safe_bytes(gate.ROOT, gate.HISTORICAL))
        cls.old20_contract = gate.read_json(gate.safe_bytes(gate.ROOT, gate.OLD20_TRANSITIONS))
        cls.new19_contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        cls.after20, _ = gate.apply_historical_transitions(cls.historical_original, cls.old20_contract, para=20)

    def case(self, kind, ref, word=None, text=None):
        return next(c for c in self.cases[kind] if c['ref'] == ref
                    and (word is None or c.get('word') == word)
                    and (text is None or c.get('text') == text))

    def row(self, ref, layer='runtime'):
        return copy.deepcopy(self.layers[layer][ref])

    @staticmethod
    def part(row, text):
        return next(p for c in row['clauses'] for p in c['hindi'] if p[1].strip() == text)

    def copied_ledgers(self, root):
        target = Path(root) / gate.DIRECTORY
        target.mkdir(parents=True)
        for name in gate.READING_FILES:
            (target / name).write_bytes((HERE / name).read_bytes())
        return target

    def test_real_complete_scope_successors_and_oracles_pass(self):
        self.assertEqual(len(gate.REFS), 339)
        self.assertEqual(gate.REFS[0], '25:21')
        self.assertEqual(gate.REFS[-1], '27:55')
        for boundary in ('25:20', '27:56'):
            self.assertNotIn(boundary, gate.REF_SET)
        self.assertEqual(self.change_counts['changedSourceRows'], 79)
        self.assertEqual(self.change_counts['changedRuntimeRows'], 79)
        self.assertEqual(self.change_counts['changedExpandedRows'], 79)
        result = gate.verify_semantics(self.layers, self.canonical)
        self.assertEqual(result['arabicBodyWords'], 2611)
        self.assertEqual(result['independentCases'], {'literal': 110, 'reverse': 121, 'card': 114, 'neutral': 3, 'text': 14})
        self.assertEqual(result['continuedHindiFragments'], 5)
        self.assertEqual(result['neutralHindiFragments'], 3)
        self.assertEqual(gate.verify_readings(self.layers, self.canonical, self.before)['readingLedgers'], 8)

    def test_false_before_row_is_rejected(self):
        cases = copy.deepcopy(self.changes)
        cases[0]['before']['teacherSummary'] += ' अपठित पाठ'
        with self.assertRaisesRegex(ValueError, 'Exact reviewed before/after'):
            gate.check_changes(cases, self.before, self.layers['source'])

    def test_unreviewed_after_row_is_rejected(self):
        rows = copy.deepcopy(self.layers['source'])
        rows['26:135']['wordMeanings']['2']['baseMeaning'] = 'दूसरा अर्थ'
        with self.assertRaisesRegex(ValueError, 'Exact reviewed before/after'):
            gate.check_changes(self.changes, self.before, rows)

    def test_extra_unchanged_row_edit_is_rejected(self):
        rows = copy.deepcopy(self.layers['source'])
        rows['25:21']['teacherSummary'] += ' अनपढ़ा बदलाव'
        with self.assertRaisesRegex(ValueError, 'Unreviewed scoped source'):
            gate.check_changes(self.changes, self.before, rows)

    def test_outside_para_successor_cannot_enter_changes(self):
        cases = copy.deepcopy(self.changes)
        cases[-1]['ref'] = '27:56'
        with self.assertRaisesRegex(ValueError, '79 accepted changed ayahs'):
            gate.check_changes(cases, self.before, self.layers['source'])

    def test_missing_scope_row_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        del layers['source']['26:227']
        with self.assertRaisesRegex(ValueError, 'Complete scoped layer coverage'):
            gate.verify_identities(layers, self.canonical)

    def test_missing_canonical_word_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['26:126']['clauses'][0]['links'].pop()
        with self.assertRaisesRegex(ValueError, 'Missing, grouped, or duplicate canonical'):
            gate.verify_identities(layers, self.canonical)

    def test_arabic_export_text_cannot_change_at_same_word_count(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['25:21']['clauses'][0]['arTokens'][0]['text'] = 'نَصٌّ'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic export identity'):
            gate.verify_identities(layers, self.canonical)

    def test_runtime_export_context_divergence_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        word = next(t for c in layers['expanded']['26:44']['clauses'] for t in c['arTokens'] if t['id'] == 'w3')
        word['contextMeaning'] = 'और अपनी लाठियाँ'
        with self.assertRaisesRegex(ValueError, 'Runtime/export individual card differs: 26:44'):
            gate.verify_identities(layers, self.canonical)

    def test_missing_shared_subject_is_rejected(self):
        row = self.row('25:23')
        case = self.case('literal', '25:23', 7)
        gate.verify_literal(row, case)
        part = self.part(row, 'हम')
        self.assertIn(7, part[2])
        part[2].remove(7)
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 25:23 w7'):
            gate.verify_literal(row, case)

    def test_noah_speech_closing_quote_cannot_disappear(self):
        row = self.row('26:110')
        case = self.case('text', '26:110')
        gate.verify_text(row, case)
        self.assertTrue(row['fullAyahEasy'].endswith('।”'))
        row['fullAyahEasy'] = row['fullAyahEasy'][:-1]
        with self.assertRaisesRegex(ValueError, 'full paragraph or quotation differs: 26:110'):
            gate.verify_text(row, case)

    def test_exact_positions_reject_the_other_identical_hindi_par(self):
        row = self.row('26:97')
        case = self.case('literal', '26:97', 4)
        gate.verify_literal(row, case)
        parts = row['clauses'][0]['hindi']
        # Swap only the two identical पर words. A concatenated-string oracle
        # would still see बेशक पर; the independent character-position oracle
        # must distinguish साफ़ तौर पर from the separate गलत राह पर relation.
        original_last = next(p for p in parts if p[:2] == [4, 'पर '])
        original_last[0] = 6
        first = next(i for i, p in enumerate(parts) if p[:2] == [6, 'साफ़ तौर पर '])
        parts[first:first + 1] = [[6, 'साफ़ तौर '], [4, 'पर ']]
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 26:97 w4'):
            gate.verify_literal(row, case)

    def test_lost_lam_emphasis_is_rejected(self):
        row = self.row('26:97')
        self.part(row, 'बेशक')[2].remove(4)
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 26:97 w4'):
            gate.verify_literal(row, self.case('literal', '26:97', 4))

    def test_queen_command_retains_its_shared_addressee(self):
        row = self.row('27:33')
        self.part(row, 'आप')[2].remove(12)
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 27:33 w12'):
            gate.verify_literal(row, self.case('literal', '27:33', 12))

    def test_passive_wronged_verb_retains_shared_being(self):
        row = self.row('26:227')
        self.part(row, 'होने')[2].remove(13)
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 26:227 w13'):
            gate.verify_literal(row, self.case('literal', '26:227', 13))

    def test_oath_relation_cannot_take_the_oath_taking_verb(self):
        row = self.row('27:49')
        part = self.part(row, 'खाओ कि')
        self.assertEqual(len(part), 2)
        part.append([3])
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 27:49 w3'):
            gate.verify_literal(row, self.case('literal', '27:49', 3))

    def test_same_servants_continuity_cannot_revert_to_other_people(self):
        row = self.row('25:64')
        link = next(l for c in row['clauses'] for l in c['links'] if l[:2] == [1, 1])
        link[3] = 'यह और लोगों का ज़िक्र जोड़ता है। आगे उनकी पहचान बताई जाती है।'
        with self.assertRaisesRegex(ValueError, 'Independent teaching-note assertion differs: 25:64 w1'):
            gate.verify_card(row, self.case('card', '25:64', 1))

    def test_extra_negative_owner_is_rejected(self):
        row = self.row('26:201')
        case = self.case('literal', '26:201', 2)
        gate.verify_literal(row, case)
        negative = next(p for c in row['clauses'] for p in c['hindi'] if p[0] == 1)
        if len(negative) == 2:
            negative.append([2])
        else:
            negative[2].append(2)
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection differs: 26:201 w2'):
            gate.verify_literal(row, case)

    def test_reverse_primary_cannot_be_replaced_by_a_shared_owner(self):
        row = self.row('25:23')
        forward = self.case('literal', '25:23', 7)
        reverse = {'ref': '25:23', 'anchor': 'हम उन सारे', 'text': 'हम', 'word': 1}
        gate.verify_literal(row, forward)
        gate.verify_reverse(row, reverse)
        part = self.part(row, 'हम')
        part[0], part[2] = 7, [1]
        # Ownership sets still agree; the independent reverse primary must fail.
        gate.verify_literal(row, forward)
        with self.assertRaisesRegex(ValueError, 'Exact primary reverse owner'):
            gate.verify_reverse(row, reverse)

    def test_wrong_repeated_word_anchor_is_not_a_valid_oracle(self):
        case = copy.deepcopy(self.case('literal', '25:23', 7))
        case['pieces'][0] = {'anchor': 'मौजूद नहीं है', 'text': 'नहीं'}
        with self.assertRaisesRegex(ValueError, 'anchor/fragment'):
            gate.verify_literal(self.layers['runtime']['25:23'], case)

    def test_extra_note_assertion_is_independently_enforced(self):
        row = self.row('25:38')
        case = self.case('card', '25:38', 1)
        gate.verify_card(row, case)
        needle = case['noteContainsAll'][0]
        for clause in row['clauses']:
            clause['note'] = clause['note'].replace(needle, '')
            for link in clause['links']:
                link[3] = link[3].replace(needle, '')
        with self.assertRaisesRegex(ValueError, 'Independent teaching-note assertion'):
            gate.verify_card(row, case)

    def test_exact_note_contents_rejects_unreviewed_addition(self):
        row = self.row('26:220')
        case = copy.deepcopy(self.case('card', '26:220', 1))
        case['noteContents'] = gate.learning_card(row, 1)['teacher']
        gate.verify_card(row, case)
        link = next(link for c in row['clauses'] for link in c['links'] if link[0] == 1)
        link[3] += ' अपठित अतिरिक्त मतलब।'
        with self.assertRaisesRegex(ValueError, 'Exact individual teacher-note contents'):
            gate.verify_card(row, case)

    def test_wrong_clause_note_is_rejected_even_with_correct_word_note(self):
        row = self.row('26:227')
        case = self.case('card', '26:227', 14)
        gate.verify_card(row, case)
        gate.learning_card(row, 14)['clause']['note'] = 'यह पहले अपवाद का दोहराया हुआ सार है।'
        with self.assertRaisesRegex(ValueError, 'Independent clause-note assertion'):
            gate.verify_card(row, case)

    def test_neutral_remember_cannot_gain_local_arabic_owner(self):
        row = self.row('26:10')
        case = self.case('neutral', '26:10')
        gate.verify_neutral(row, case)
        self.part(row, 'याद करो')[0] = 1
        with self.assertRaisesRegex(ValueError, 'false local or continued Arabic owner'):
            gate.verify_neutral(row, case)

    def test_neutral_remember_cannot_become_an_invented_continuation(self):
        row = self.row('27:7')
        case = self.case('neutral', '27:7')
        self.part(row, 'याद करो').append('Q:27:6:W:1')
        with self.assertRaisesRegex(ValueError, 'false local or continued Arabic owner'):
            gate.verify_neutral(row, case)

    def test_neutral_exact_clause_boundary_is_enforced(self):
        case = copy.deepcopy(self.case('neutral', '27:54'))
        case['endWord'] = 7
        with self.assertRaisesRegex(ValueError, 'Neutral clause boundary'):
            gate.verify_neutral(self.layers['runtime']['27:54'], case)

    def test_continuation_cannot_select_a_neighboring_earlier_word(self):
        layers = copy.deepcopy(self.layers)
        self.part(layers['runtime']['26:219'], 'देखता है।')[2] = 'Q:26:218:W:1'
        with self.assertRaisesRegex(ValueError, 'Exact five retained continuation'):
            gate.verify_nonlocal(layers, self.canonical)

    def test_unlisted_meaningful_neutral_span_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        part = self.part(layers['runtime']['26:201'], 'वे')
        part[:] = [0, part[1]]
        with self.assertRaisesRegex(ValueError, 'Exact three supplied-Hindi'):
            gate.verify_nonlocal(layers, self.canonical)

    def test_missing_reading_ayah_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = self.copied_ledgers(directory)
            name = 'furqan-reading.json'
            receipt = gate.read_json((target / name).read_bytes())
            receipt['entries'].pop(8)
            (target / name).write_text(json.dumps(receipt, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Every recorded ayah is required'):
                gate.verify_readings(self.layers, self.canonical, self.before, Path(directory))

    def test_stale_final_reading_hash_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = self.copied_ledgers(directory)
            name = 'furqan-independent-reading.json'
            receipt = gate.read_json((target / name).read_bytes())
            receipt['ayahs'][0]['authoredRowSha256'] = '0' * 64
            (target / name).write_text(json.dumps(receipt, ensure_ascii=False))
            with self.assertRaisesRegex(ValueError, 'Recorded reading input is stale'):
                gate.verify_readings(self.layers, self.canonical, self.before, Path(directory))

    def test_all_35_older_corrections_have_exact_reconciliation_receipts(self):
        self.assertEqual(gate.verify_reconciliation(self.layers),
                         {'priorReviewCorrectionsReconciled': 35, 'additionalCurrentPreservingRows': 17})

    def test_missing_older_correction_decision_is_rejected(self):
        receipt = gate.read_json((HERE / 'pr180-reconciliation-reading.json').read_bytes())
        followups = gate.read_json((HERE / 'pr180-followup-changes.json').read_bytes())
        receipt['entries'].pop(21)
        with self.assertRaisesRegex(ValueError, '35 older corrections needs a reconciliation'):
            gate.check_reconciliation(followups, receipt, self.layers['source'])

    def test_reconciliation_cannot_override_a_later_accepted_correction(self):
        receipt = gate.read_json((HERE / 'pr180-reconciliation-reading.json').read_bytes())
        followups = gate.read_json((HERE / 'pr180-followup-changes.json').read_bytes())
        row = next(c for c in followups if c['ref'] == '26:227')
        row['after']['clauses'][1]['note'] = row['before']['clauses'][0]['note']
        with self.assertRaisesRegex(ValueError, 'Exact reviewed reconciliation successor differs: 26:227'):
            gate.check_reconciliation(followups, receipt, self.layers['source'])

    def test_all_1527_retained_historical_cases_and_747_reverse_checks_pass(self):
        result = gate.verify_historical_fixtures()
        self.assertEqual(result, {'retainedPara17To20FixtureCases': 1527, 'retainedPara20FixtureCases': 572,
                                 'retainedPara17To20ExplicitReverseCases': 747,
                                 'explainedHistoricalFixtureTransitions': 29,
                                 'explainedPara19HistoricalFixtureTransitions': 27})

    def test_wrong_historical_successor_still_fails_independent_selection(self):
        contract = copy.deepcopy(self.new19_contract)
        transition = next(t for t in contract['transitions'] if t['index'] == 554)
        transition['after']['hindi'] = transition['before']['hindi'] + ' ग़लत'
        cases, _ = gate.apply_historical_transitions(self.after20, contract, para=19)
        with self.assertRaisesRegex(ValueError, 'Retained historical Hindi selection differs: 25:23 w7'):
            gate.verify_historical_case(self.layers['runtime']['25:23'], cases[554])

    def test_an_unchanged_historical_case_cannot_be_weakened(self):
        case = copy.deepcopy(next(c for c in self.after20 if c['ref'] == '25:21'))
        gate.verify_historical_case(self.layers['runtime']['25:21'], case)
        case['hindi'] = 'सिर्फ़ ग़लत नया लक्ष्य'
        with self.assertRaisesRegex(ValueError, 'Retained historical Hindi selection differs'):
            gate.verify_historical_case(self.layers['runtime']['25:21'], case)

    def test_historical_false_predecessor_is_rejected(self):
        contract = copy.deepcopy(self.new19_contract)
        contract['transitions'][0]['before']['hindi'] += ' झूठा पूर्ववर्ती'
        with self.assertRaisesRegex(ValueError, 'Exact explained historical predecessor'):
            gate.apply_historical_transitions(self.after20, contract, para=19)

    def test_discontinuous_reverse_split_must_keep_both_original_words(self):
        contract = copy.deepcopy(self.new19_contract)
        transition = next(t for t in contract['transitions'] if t['index'] == 597)
        transition['after']['reverse'][1]['text'] = 'ग़ौर'
        with self.assertRaisesRegex(ValueError, 'lost an original lexical run'):
            gate.apply_historical_transitions(self.after20, contract, para=19)

    def test_other_historical_reverse_counts_cannot_be_relaxed(self):
        contract = copy.deepcopy(self.new19_contract)
        transition = next(t for t in contract['transitions'] if t['index'] != 597 and 'reverse' in t['after'])
        transition['after']['reverse'].append(copy.deepcopy(transition['after']['reverse'][0]))
        with self.assertRaisesRegex(ValueError, 'dropped an inherited assertion'):
            gate.apply_historical_transitions(self.after20, contract, para=19)

    def test_historical_fixture_file_is_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / gate.HISTORICAL
            path.parent.mkdir(parents=True)
            path.write_bytes(gate.safe_bytes(gate.ROOT, gate.HISTORICAL) + b' ')
            with self.assertRaisesRegex(ValueError, 'Immutable historical fixture bytes'):
                gate.historical_cases(Path(directory))

    def test_unsealed_receipt_is_never_implicitly_approved(self):
        with self.assertRaisesRegex(ValueError, 'unsealed or changed'):
            gate.validate_receipt(b'{}', expected_sha='0' * 64)

    def test_changed_seal_bytes_are_rejected(self):
        raw = b'{"scope": "changed"}'
        with self.assertRaisesRegex(ValueError, 'unsealed or changed'):
            gate.validate_receipt(raw, expected_sha=gate.sha(b'{}'))

    def test_reviewed_seal_is_scoped_and_contains_all_evidence(self):
        receipt = gate.proposed_reviewed_inputs()
        raw = json.dumps(receipt, ensure_ascii=False, indent=2).encode()
        self.assertEqual(gate.validate_receipt(raw, expected_sha=gate.sha(raw))['scope'], gate.SCOPE)
        self.assertEqual(list(receipt['sourceRows']), gate.REFS)
        self.assertEqual(set(receipt['inputSha256']), set(gate.SEALED_FILES))
        del receipt['canonicalRows']['27:55']
        bad = json.dumps(receipt, ensure_ascii=False).encode()
        with self.assertRaisesRegex(ValueError, 'Complete scoped input seals'):
            gate.validate_receipt(bad, expected_sha=gate.sha(bad))


if __name__ == '__main__':
    unittest.main(verbosity=2)
