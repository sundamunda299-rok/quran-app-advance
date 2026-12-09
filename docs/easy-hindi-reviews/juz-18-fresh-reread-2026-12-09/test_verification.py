#!/usr/bin/env python3
"""Mutation controls for the fresh Para 18 semantic review gate.

Each negative control starts with accepted data and breaks a concrete review
invariant. No repository input is written, and no expected meaning is inferred
from the mutated selection under test.
"""
import copy
from contextlib import contextmanager
import importlib.util
import json
from pathlib import Path
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('para18_fresh_verification', HERE / 'verify.py')
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)


class SemanticControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers, cls.canonical = V.compile_layers()
        cls.before = V.baseline_layers()
        cls.changes = V.read_json(V.safe_bytes(V.ROOT, V.DIRECTORY + '/changes.json'))
        cls.cases = {kind: V.read_json(V.safe_bytes(V.ROOT,
                     V.DIRECTORY + f'/native-{kind}-cases.json')) for kind in V.FIXTURE_KINDS}
        cls.transitions = V.read_json(V.safe_bytes(V.ROOT, V.DIRECTORY + '/native-fixture-transitions.json'))
        historical, _ = V.inherited_legacy()
        cls.inherited = {V.HISTORICAL: historical}
        cls.raw_inherited = {V.HISTORICAL: V.safe_bytes(V.ROOT, V.HISTORICAL)}
        for path in V.OLD_FIXTURES:
            raw = V.safe_bytes(V.ROOT, path)
            cls.inherited[path], cls.raw_inherited[path] = V.read_json(raw), raw

    @contextmanager
    def replaced(self, relative, value):
        raw = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode()
        original_reader = V.safe_bytes
        with mock.patch.object(V, 'safe_bytes', side_effect=lambda root, path:
                               raw if path == relative else original_reader(root, path)):
            yield

    def fixture(self, kind, ref, word=None, text=None):
        return next(case for case in self.cases[kind] if case['ref'] == ref
                    and (word is None or case.get('word') == word)
                    and (text is None or case.get('text') == text))

    def layers_with(self, kind, ref, row):
        result = {name: dict(rows) for name, rows in self.layers.items()}
        result[kind][ref] = row
        return result

    def test_complete_current_review_passes(self):
        result = V.verify()
        self.assertEqual(result['ayahs'], 202)
        self.assertEqual(result['arabicBodyWords'], 2641)
        self.assertEqual(result['changedEffectiveWordCards'], 105)
        self.assertEqual(result['independentCases'], V.FIXTURE_COUNTS)
        self.assertEqual(result['checkedRecordedRowHashes'], 706)
        self.assertEqual(result['retainedReadTimeSourceRows'], 9)
        self.assertEqual(result['readingLedgers'], 8)
        self.assertEqual(result['recordedPrimaryReadAyahs'], 202)
        self.assertEqual(result['recordedIndependentReadAyahs'], 202)
        self.assertEqual(result['genericNoteCompletionReceipts'], 1)
        self.assertEqual(result['genericNoteCompletionAyahs'], 64)
        self.assertEqual(result['completedFullGenericTeacherNotes'], 651)
        self.assertEqual(result['retainedPara17To20FixtureCases'], 1527)
        self.assertEqual(result['retainedPara17To20ExplicitReverseCases'], 747)

    def test_missing_canonical_source_row_is_rejected(self):
        path = V.layer_path('source', 23)
        rows = V.read_json(V.safe_bytes(V.ROOT, path))
        rows.pop(0)
        with self.replaced(path, rows), self.assertRaisesRegex(ValueError, 'inventory'):
            V.compile_layers()

    def test_outside_para18_rows_are_immutable_in_all_layers(self):
        for kind in V.KINDS:
            path = V.layer_path(kind, 25)
            rows = V.read_json(V.safe_bytes(V.ROOT, path))
            row = rows['verses']['21'] if kind == 'runtime' else rows[20]
            row['teacherSummary'] += ' बदली हुई बात।'
            with self.subTest(kind=kind), self.replaced(path, rows), self.assertRaisesRegex(
                    ValueError, 'Outside-Para-18'):
                V.compile_layers()

    def test_arabic_text_change_with_same_word_count_is_rejected(self):
        raw = V.safe_bytes(V.ROOT, V.CANONICAL)
        changed = raw.replace('قَدْ'.encode(), 'لَمْ'.encode(), 1)
        self.assertNotEqual(raw, changed)
        with self.replaced(V.CANONICAL, changed), self.assertRaisesRegex(ValueError, 'Canonical Arabic'):
            V.compile_layers()

    def test_stale_runtime_card_is_rejected(self):
        path = V.layer_path('runtime', 23)
        pack = V.read_json(V.safe_bytes(V.ROOT, path))
        pack['verses']['15']['clauses'][0]['links'][1][2] = 'तुम ज़रूर'
        with self.replaced(path, pack), self.assertRaisesRegex(ValueError, 'Stale generated runtime'):
            V.compile_layers()

    def test_stale_export_arabic_identity_is_rejected(self):
        path = V.layer_path('expanded', 23)
        rows = V.read_json(V.safe_bytes(V.ROOT, path))
        rows[0]['clauses'][0]['arTokens'][0]['text'] = rows[0]['clauses'][0]['arTokens'][1]['text']
        with self.replaced(path, rows), self.assertRaisesRegex(ValueError, 'Stale generated expanded'):
            V.compile_layers()

    def test_false_before_or_after_change_record_is_rejected(self):
        for side in ('before', 'after'):
            changed = copy.deepcopy(self.changes)
            changed['changes'][0][side]['teacherSummary'] += ' गलत।'
            with self.subTest(side=side), self.assertRaisesRegex(ValueError, 'before/after'):
                V.check_changes(changed, self.before['source'], self.layers['source'])

    def test_dropped_or_duplicate_change_record_is_rejected(self):
        for duplicate in (False, True):
            changed = copy.deepcopy(self.changes)
            if duplicate:
                changed['changes'][-1] = copy.deepcopy(changed['changes'][0])
            else:
                changed['changes'].pop()
            with self.subTest(duplicate=duplicate), self.assertRaisesRegex(ValueError, 'changed ayah'):
                V.check_changes(changed, self.before['source'], self.layers['source'])

    def test_additional_unreviewed_scoped_change_is_rejected(self):
        current = copy.deepcopy(self.layers['source'])
        current['23:1']['teacherSummary'] += ' गलत।'
        with self.assertRaisesRegex(ValueError, 'changed ayah'):
            V.check_changes(self.changes, self.before['source'], current)

    def test_singleton_runtime_context_must_match_export(self):
        row = copy.deepcopy(self.layers['runtime']['23:15'])
        row['clauses'][0]['links'][1][2] = 'तुम ज़रूर'
        with self.assertRaisesRegex(ValueError, 'Runtime/export individual card differs'):
            V.verify_identities(self.layers_with('runtime', '23:15', row), self.canonical)

    def test_invisible_arabic_word_is_rejected(self):
        row = copy.deepcopy(self.layers['source']['23:1'])
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 1:
                    part[0] = 2
        with self.assertRaisesRegex(ValueError, 'Invisible or unrecognized'):
            V.verify_identities(self.layers_with('source', '23:1', row), self.canonical)

    def test_attached_subject_cannot_lose_its_shared_hindi(self):
        row = copy.deepcopy(self.layers['runtime']['23:28'])
        part = next(part for clause in row['clauses'] for part in clause['hindi']
                    if len(part) == 3 and part[0] == 3 and part[2] == [2])
        del part[2]
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection'):
            V.verify_literal(row, self.fixture('literal', '23:28', 2))

    def test_plural_participle_cannot_acquire_a_false_subject(self):
        row = copy.deepcopy(self.layers['runtime']['23:15'])
        part = next(part for clause in row['clauses'] for part in clause['hindi']
                    if part[0] == 2 and part[1].strip() == 'तुम')
        part.append([5])
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection'):
            V.verify_literal(row, self.fixture('literal', '23:15', 5))

    def test_reverse_primary_cannot_be_swapped_with_shared_owner(self):
        row = copy.deepcopy(self.layers['runtime']['23:80'])
        part = next(part for clause in row['clauses'] for part in clause['hindi']
                    if part[1].strip() == 'का' and len(part) == 3)
        part[0], part[2] = 7, [8]
        # Forward ownership is deliberately unchanged, so only the independent
        # reverse oracle can expose this regression.
        for word in (7, 8):
            V.verify_literal(row, self.fixture('literal', '23:80', word))
        with self.assertRaisesRegex(ValueError, 'primary reverse owner'):
            V.verify_reverse(row, self.fixture('reverse', '23:80', 8, 'का'))

    def test_same_hindi_word_at_wrong_occurrence_is_rejected(self):
        row = copy.deepcopy(self.layers['runtime']['23:69'])
        parts = row['clauses'][0]['hindi']
        first = next(part for part in parts if part[0] == 2)
        first[0] = 7
        index = next(i for i, part in enumerate(parts) if part[1] == 'नहीं मानते?')
        parts[index:index + 1] = [[2, 'नहीं '], [7, 'मानते?']]
        self.assertEqual(''.join(part[1] for part in parts), row['fullAyahEasy'])
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection'):
            V.verify_literal(row, self.fixture('literal', '23:69', 2))

    def test_ambiguous_anchor_cannot_silently_pick_first_match(self):
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            V.locate('तुम आए और तुम गए', 'तुम', 'तुम')

    def test_causal_word_card_cannot_regress_to_forgot_you(self):
        row = copy.deepcopy(self.layers['runtime']['23:110'])
        link = next(link for clause in row['clauses'] for link in clause['links'] if link[0] == 4)
        link[4] = 'उन्होंने तुम्हें भुला दिया'
        with self.assertRaisesRegex(ValueError, 'word-card meaning'):
            V.verify_card(row, self.fixture('card', '23:110', 4))

    def test_required_teacher_note_cannot_disappear(self):
        row = copy.deepcopy(self.layers['runtime']['23:110'])
        link = next(link for clause in row['clauses'] for link in clause['links'] if link[0] == 4)
        link[3] = 'यहाँ भूलने की बात है।'
        with self.assertRaisesRegex(ValueError, 'teaching-note'):
            V.verify_card(row, self.fixture('card', '23:110', 4))

    def test_vocative_cannot_become_an_orphan_clause(self):
        row = copy.deepcopy(self.layers['runtime']['23:106'])
        first, second = copy.deepcopy(row['clauses'][0]), copy.deepcopy(row['clauses'][0])
        first['links'], second['links'] = first['links'][:2], second['links'][2:]
        row['clauses'] = [first, second]
        with self.assertRaisesRegex(ValueError, 'clause boundaries'):
            V.verify_clause(row, self.fixture('clause', '23:106'))

    def test_clause_explanation_is_an_independent_assertion(self):
        row = copy.deepcopy(self.layers['runtime']['23:106'])
        row['clauses'][0]['note'] = 'गलत सामान्य जानकारी।'
        with self.assertRaisesRegex(ValueError, 'clause-note excerpt'):
            V.verify_clause(row, self.fixture('clause', '23:106'))

    def test_retained_continuation_requires_its_exact_earlier_verb(self):
        row = copy.deepcopy(self.layers['runtime']['23:20'])
        part = next(part for clause in row['clauses'] for part in clause['hindi'] if part[0] == 0)
        part[2] = 'Q:23:19:W:2'
        with self.assertRaisesRegex(ValueError, 'continued-verb identity'):
            V.verify_nonlocal(self.layers_with('runtime', '23:20', row), self.canonical)

    def test_continuation_cannot_become_local_or_ownerless(self):
        for local in (False, True):
            row = copy.deepcopy(self.layers['runtime']['23:20'])
            part = next(part for clause in row['clauses'] for part in clause['hindi'] if part[0] == 0)
            del part[2]
            if local:
                part[0] = 1
            with self.subTest(local=local), self.assertRaises(ValueError):
                V.verify_nonlocal(self.layers_with('runtime', '23:20', row), self.canonical)

    def test_changed_word_card_oracle_cannot_be_dropped(self):
        path = V.DIRECTORY + '/native-card-cases.json'
        cases = copy.deepcopy(self.cases['card'])
        cases.pop()
        with self.replaced(path, cases), self.assertRaisesRegex(ValueError, 'inventory'):
            V.verify_semantics(self.layers, self.canonical)

    def test_reading_receipt_cannot_drop_an_ayah(self):
        path = V.DIRECTORY + '/readings/primary-23-61-118.json'
        receipt = V.read_json(V.safe_bytes(V.ROOT, path))
        receipt['verses'].pop()
        with self.replaced(path, receipt), self.assertRaisesRegex(ValueError, 'recorded ayah'):
            V.verify_readings(self.layers, self.canonical, self.before['source'])

    def test_reading_receipt_cannot_forge_or_remove_input_hash(self):
        path = V.DIRECTORY + '/readings/primary-23-61-118.json'
        for remove in (False, True):
            receipt = V.read_json(V.safe_bytes(V.ROOT, path))
            if remove:
                del receipt['verses'][0]['proposedRowSha256']
            else:
                receipt['verses'][0]['proposedRowSha256'] = '0' * 64
            with self.subTest(remove=remove), self.replaced(path, receipt), self.assertRaises(ValueError):
                V.verify_readings(self.layers, self.canonical, self.before['source'])

    def test_context_sync_stage_cannot_hide_another_source_change(self):
        path = V.DIRECTORY + '/readings/runtime-context-sync-stages.json'
        stages = V.read_json(V.safe_bytes(V.ROOT, path))
        stages[0]['source']['teacherSummary'] += ' गलत।'
        with self.replaced(path, stages), self.assertRaisesRegex(ValueError, 'unrecorded source change'):
            V.verify_readings(self.layers, self.canonical, self.before['source'])

    def generic_completion_inputs(self):
        receipt = V.read_json(V.safe_bytes(V.ROOT,
                    V.DIRECTORY + '/readings/primary-24-generic-note-completion.json'))
        return receipt, V.safe_bytes(V.ROOT, 'data/easy-hindi/024.json')

    def test_full_generic_note_completion_cannot_drop_an_ayah(self):
        receipt, raw = self.generic_completion_inputs()
        receipt['verses'].pop()
        with self.assertRaisesRegex(ValueError, 'Every Nur ayah'):
            V.check_generic_note_completion(receipt, self.layers['expanded'], raw)

    def test_full_generic_note_completion_requires_exact_note_inventory(self):
        for mutation in ('missing', 'duplicate'):
            receipt, raw = self.generic_completion_inputs()
            entry = receipt['verses'][0]
            if mutation == 'missing':
                entry['genericNotesRead'].pop()
            else:
                entry['genericNotesRead'].append(copy.deepcopy(entry['genericNotesRead'][0]))
            entry['count'] = len(entry['genericNotesRead'])
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, 'missing, duplicated'):
                V.check_generic_note_completion(receipt, self.layers['expanded'], raw)

    def test_full_generic_note_completion_rejects_wrong_identity_or_text(self):
        for field, value in (('word', 6), ('arabic', 'غَلَطٌ'),
                             ('teacherNote', 'यहाँ इस शब्द का मतलब है: गलत।')):
            receipt, raw = self.generic_completion_inputs()
            receipt['verses'][0]['genericNotesRead'][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'stale identity/text'):
                V.check_generic_note_completion(receipt, self.layers['expanded'], raw)

    def test_full_generic_note_completion_rejects_stale_input_hashes(self):
        for field in ('inputSha256', 'expandedRowSha256'):
            receipt, raw = self.generic_completion_inputs()
            target = receipt if field == 'inputSha256' else receipt['verses'][0]
            target[field] = '0' * 64
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'is stale'):
                V.check_generic_note_completion(receipt, self.layers['expanded'], raw)

    def test_fixture_migration_requires_exact_before_identity(self):
        contract = copy.deepcopy(self.transitions)
        contract['transitions'][0]['before']['hindi'] += ' गलत'
        with self.assertRaisesRegex(ValueError, 'exact scoped predecessor'):
            V.apply_fixture_transitions(self.inherited, contract, self.raw_inherited)

    def test_fixture_migration_cannot_drop_note_assertions(self):
        contract = copy.deepcopy(self.transitions)
        change = next(item for item in contract['transitions']
                      if isinstance(item['before'].get('noteContains'), list))
        change['after']['noteContains'] = []
        with self.assertRaisesRegex(ValueError, 'drops inherited'):
            V.apply_fixture_transitions(self.inherited, contract, self.raw_inherited)

    def test_fixture_migration_cannot_touch_another_para(self):
        contract = copy.deepcopy(self.transitions)
        cases = self.inherited[V.HISTORICAL]
        index = next(i for i, case in enumerate(cases) if case['ref'] not in V.REF_SET)
        before = copy.deepcopy(cases[index])
        after = copy.deepcopy(before)
        after['hindi'] += ' गलत'
        contract['transitions'][0].update(path=V.HISTORICAL, index=index, before=before, after=after)
        with self.assertRaisesRegex(ValueError, 'exact scoped predecessor'):
            V.apply_fixture_transitions(self.inherited, contract, self.raw_inherited)

    def test_immutable_historical_fixture_bytes_cannot_be_edited(self):
        raw = V.safe_bytes(V.ROOT, V.HISTORICAL) + b'\n'
        with self.replaced(V.HISTORICAL, raw), self.assertRaisesRegex(ValueError, 'Immutable historical'):
            V.inherited_legacy()

    def test_metadata_must_report_actual_changed_card_count(self):
        path = 'data/easy-hindi/manifest.json'
        manifest = V.read_json(V.safe_bytes(V.ROOT, path))
        manifest['latestAudit']['changedEffectiveWordCardCount'] = 104
        _, changes = V.verify_changes(self.layers)
        measurements = {**changes, **V.verify_semantics(self.layers, self.canonical)}
        with self.replaced(path, manifest), self.assertRaisesRegex(ValueError, 'audit metadata'):
            V.verify_metadata(measurements)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            V.read_json('{"ref":"23:1","ref":"23:2"}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
