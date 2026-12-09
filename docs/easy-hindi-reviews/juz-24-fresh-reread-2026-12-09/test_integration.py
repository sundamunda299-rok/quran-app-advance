#!/usr/bin/env python3
"""Negative controls for the finite Para 24/29 merge; mutations stay in memory."""
import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


gate = module('para24_29_integration_controls', HERE / 'verify_integration.py')
# Reuse six published semantic negative controls without changing their assertions.
# The positive live check includes the addendum; the full historical controls replay separately.
gate.load_previous(gate.ROOT)
old_test_path = gate.DIRECTORY + '/test_review_gate.py'
if (HERE / 'test_review_gate.py').read_bytes() != gate.bytes_at(gate.PUBLICATION, old_test_path):
    raise ValueError('Published Para 24 negative-control bytes changed')
published = module('para24_published_semantic_controls', HERE / 'test_review_gate.py')
class LiveSemanticControls(published.LiveSemanticControls):
    def test_actual_live_structural_and_independent_semantic_checks_pass(self):
        result = gate.verify_live_semantics()
        self.assertEqual(result['para24']['ayahs'], 175)
        self.assertEqual(result['para24']['arabicBodyWords'], 2520)



class FiniteParentPreservationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = gate.expected_entries()

    def check(self, path, raw):
        return gate.check_expected_file(path, raw, self.entries)

    def test_actual_main_reader_and_both_reviewed_source_sets_pass(self):
        paths = (
            'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
            'app/src/main/java/com/aaris/quran/MainActivity.java',
            'source-vault/easy-hindi/surah-039.json',
            'source-vault/easy-hindi/surah-067.json',
            'app/src/main/assets/easy-hindi/039.json',
            'app/src/main/assets/easy-hindi/077.json',
            gate.DIRECTORY + '/native-fixture-transitions.json',
            gate.DIRECTORY + '/review-seals.json',
        )
        for path in paths:
            with self.subTest(path=path):
                self.check(path, (gate.ROOT / path).read_bytes())

    def test_main_continuation_reader_cannot_be_reverted_to_the_para24_parent(self):
        for path in ('app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                     'app/src/main/java/com/aaris/quran/MainActivity.java'):
            old = gate.bytes_at(gate.PUBLICATION, path)
            self.assertNotEqual(old, gate.bytes_at(gate.MAIN, path))
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(path, old)

    def test_concurrent_para29_source_cannot_be_replaced_by_our_older_parent(self):
        path = 'source-vault/easy-hindi/surah-073.json'
        old = gate.bytes_at(gate.PUBLICATION, path)
        self.assertNotEqual(old, gate.bytes_at(gate.MAIN, path))
        with self.assertRaises(ValueError):
            self.check(path, old)

    def test_para24_source_cannot_be_replaced_by_concurrent_main(self):
        path = 'source-vault/easy-hindi/surah-039.json'
        old = gate.bytes_at(gate.MAIN, path)
        self.assertNotEqual(old, gate.bytes_at(gate.PUBLICATION, path))
        with self.assertRaises(ValueError):
            self.check(path, old)

    def test_unrelated_surah_cannot_change_during_the_merge(self):
        path = 'source-vault/easy-hindi/surah-002.json'
        raw = (gate.ROOT / path).read_bytes()
        self.check(path, raw)
        with self.assertRaises(ValueError):
            self.check(path, raw + b'\n')

    def test_a_retargeted_published_reverse_oracle_cannot_be_resealed_by_the_merge(self):
        path = gate.DIRECTORY + '/native-reverse-cases.json'
        cases = gate.read_json((gate.ROOT / path).read_bytes())
        case = next(case for case in cases if case['ref'] == '39:61' and case['text'] == 'उन्हें')
        self.assertEqual(case['word'], 3)
        case['word'] = 1
        import json
        with self.assertRaises(ValueError):
            self.check(path, (json.dumps(cases, ensure_ascii=False, indent=2) + '\n').encode())

    def test_the_published_guard_and_receipts_remain_immutable(self):
        for name in ('verify.py', 'test_review_gate.py', 'review-seals.json',
                     'changes.json', 'native-fixture-transitions.json'):
            path = gate.DIRECTORY + '/' + name
            raw = (gate.ROOT / path).read_bytes()
            self.check(path, raw)
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.check(path, raw + b'\n')

    def test_an_unlisted_file_cannot_gain_permission_from_the_merge(self):
        with self.assertRaises(ValueError):
            self.check('source-vault/easy-hindi/unreviewed.json', b'[]\n')


class AdditionalSourceAndMeaningControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seals = gate.load_seals()
        ledger = gate.read_json((HERE / 'additional-changes.json').read_bytes())
        cls.changes = {item['ref']: item for item in ledger['changes']}
        cls.before = {surah: gate.read_json(gate.bytes_at(gate.PUBLICATION,
                      f'source-vault/easy-hindi/surah-{surah:03}.json')) for surah in (40, 41)}
        cls.after = {surah: gate.read_json((gate.ROOT /
                     f'source-vault/easy-hindi/surah-{surah:03}.json').read_bytes()) for surah in (40, 41)}
        published_gate = gate.load_previous(gate.ROOT)
        cls.previous, cls.layers, _ = published_gate.verify_compilation()
        cls.cases = gate.read_additional_cases(gate.ROOT)

    def source_check(self, surah, after=None, changes=None):
        return gate.check_additional_source(
            self.before[surah], self.after[surah] if after is None else after,
            self.changes if changes is None else changes, self.seals['additionalSourceRows'])

    def test_exactly_the_nine_explained_additional_rows_pass(self):
        expected = {'40:25', '40:39', '40:48', '40:60', '40:61', '40:70',
                    '41:23', '41:29', '41:37'}
        changed = self.source_check(40) | self.source_check(41)
        self.assertEqual(changed, expected)
        for kind in ('literal', 'reverse'):
            self.assertEqual({case['ref'] for case in self.cases[kind]}, expected)
        self.previous.verify_oracles(self.layers, self.cases)

    def test_an_originally_reviewed_ayah_outside_the_addendum_cannot_change_again(self):
        after = copy.deepcopy(self.after[40])
        next(row for row in after if row['ref'] == '40:26')['teacherSummary'] += ' अस्वीकृत बदलाव'
        with self.assertRaises(ValueError):
            self.source_check(40, after=after)

    def test_the_addendum_cannot_change_the_main_hindi_paragraph(self):
        after = copy.deepcopy(self.after[40])
        next(row for row in after if row['ref'] == '40:25')['fullAyahEasy'] += ' अस्वीकृत वाक्य'
        with self.assertRaises(ValueError):
            self.source_check(40, after=after)

    def test_forged_additional_ledger_and_live_row_cannot_replace_the_independent_seal(self):
        after, changes = copy.deepcopy(self.after[40]), copy.deepcopy(self.changes)
        row = next(row for row in after if row['ref'] == '40:39')
        row['teacherSummary'] += ' बिना पढ़े जोड़ा गया कथन'
        changes['40:39']['after'] = copy.deepcopy(row)
        with self.assertRaises(ValueError):
            self.source_check(40, after=after, changes=changes)

    def test_an_additional_change_cannot_claim_a_false_publication_predecessor(self):
        changes = copy.deepcopy(self.changes)
        changes['40:25']['before']['teacherSummary'] += ' गलत पूर्ववर्ती'
        with self.assertRaises(ValueError):
            self.source_check(40, changes=changes)

    def test_every_additional_change_needs_its_exact_receipt(self):
        changes = copy.deepcopy(self.changes)
        del changes['41:29']
        with self.assertRaises(ValueError):
            self.source_check(41, changes=changes)

    def test_additional_source_rows_cannot_be_removed_or_reordered(self):
        for mode in ('remove', 'reorder'):
            after = copy.deepcopy(self.after[41])
            if mode == 'remove':
                after.pop()
            else:
                after[0], after[1] = after[1], after[0]
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.source_check(41, after=after)

    def test_a_shared_saying_subject_still_requires_the_relative_reverse_primary(self):
        layers = copy.deepcopy(self.layers)
        row = layers['runtime']['40:48']
        part = next(part for clause in row['clauses'] for part in clause['hindi']
                    if part[1].strip() == 'वे')
        self.assertEqual(part[0], 2)
        self.assertIn(1, part[2])
        part[:] = [1, part[1], [2]]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime reverse owner'):
            self.previous.verify_oracles(layers, self.cases)

    def test_the_shared_list_conjunction_cannot_include_the_moon_noun(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['runtime']['41:37']['clauses']
                    for part in clause['hindi'] if part[0] == 6 and part[1].strip() == 'चाँद')
        part[:] = [6, part[1], [4, 5]]
        with self.assertRaisesRegex(ValueError, 'Wrong runtime literal: 41:37'):
            self.previous.verify_oracles(layers, self.cases)

    def test_contextual_emphasis_cannot_replace_the_hiya_pronoun_base_meaning(self):
        layers = copy.deepcopy(self.layers)
        word = self.previous.word_map(layers)['40:39', 9]
        self.assertEqual(word['baseMeaning'], 'वह')
        self.assertEqual(word['contextMeaning'], 'ही')
        word['baseMeaning'] = 'ही'
        for clause in layers['runtime']['40:39']['clauses']:
            for link in clause['links']:
                if link[0] == 9:
                    link[4] = 'ही'
        with self.assertRaisesRegex(ValueError, 'Wrong base: 40:39 w9'):
            self.previous.verify_oracles(layers, self.cases)


class CombinedTestInventoryControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous = gate.load_previous(gate.ROOT)
        cls.helper = previous.preserved_helper(gate.ROOT, previous.baseline_entries())
        cls.native = (gate.ROOT / gate.NATIVE).read_bytes()
        cls.python = (gate.ROOT / gate.PYTHON_TESTS).read_bytes()

    def check(self, native=None, python=None):
        return gate.verify_tests(self.helper, native_raw=self.native if native is None else native,
                                 python_raw=self.python if python is None else python)

    def test_actual_union_keeps_all_228_native_and_110_python_cases(self):
        self.check()
        methods, _ = self.helper.native_methods(self.native)
        self.assertEqual(len(methods), 228)
        self.assertEqual(len(self.helper.python_test_cases(self.python)), 110)
        additional = methods['juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths']
        block = ('    ' + additional + '\n\n').encode()
        self.assertEqual(self.native.count(block), 1)
        self.assertEqual(self.native.replace(block, b'', 1), gate.merged_test_file(gate.NATIVE))
        self.assertEqual(self.python, gate.merged_test_file(gate.PYTHON_TESTS))

    def test_either_parent_new_native_test_cannot_disappear(self):
        methods, _ = self.helper.native_methods(self.native)
        for name in ('paraTwentyNineContinuationHighlightsBothAyahs',
                     'juzTwentyFourFreshRereadReverseTargetsAtBothWidths',
                     'juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths'):
            body = methods[name].encode()
            self.assertEqual(self.native.count(body), 1)
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.check(native=self.native.replace(body, b'', 1))

    def test_main_continuation_test_body_cannot_be_weakened(self):
        methods, _ = self.helper.native_methods(self.native)
        body = methods['paraTwentyNineContinuationHighlightsBothAyahs']
        marker = 'assertArabicUnderlinedWords(sourceArabic, List.of(sourceWord));'
        self.assertGreaterEqual(body.count(marker), 1)
        changed = body.replace(marker, 'assertTrue(true);', 1)
        with self.assertRaises(ValueError):
            self.check(native=self.native.replace(body.encode(), changed.encode(), 1))

    def test_old_native_body_cannot_be_silently_edited(self):
        main, _ = self.helper.native_methods(gate.bytes_at(gate.MAIN, gate.NATIVE))
        body = main['productionTapsForEveryJuzTwentyFourWord']
        self.assertIn('verifyTanzilJuz(24, 175, 2520, 8)', body)
        changed = body.replace('verifyTanzilJuz(24, 175, 2520, 8)', 'assertTrue(true)', 1)
        with self.assertRaises(ValueError):
            self.check(native=self.native.replace(body.encode(), changed.encode(), 1))

    def test_native_fixture_overlay_cannot_be_bypassed(self):
        marker = b'applyPara24FreshFixtureTransitions'
        self.assertGreaterEqual(self.native.count(marker), 2)
        with self.assertRaises(ValueError):
            self.check(native=self.native.replace(marker, b'bypassPara24FreshFixtureTransitions'))

    def test_exact_single_arabic_word_requirement_cannot_be_removed(self):
        marker = b'                                        || firstJuz == 24 && lastJuz == 24\n'
        self.assertEqual(self.native.count(marker), 1)
        with self.assertRaises(ValueError):
            self.check(native=self.native.replace(marker, b'', 1))

    def test_main_python_expectations_cannot_revert_to_the_older_para24_parent(self):
        older = gate.bytes_at(gate.PUBLICATION, gate.PYTHON_TESTS)
        self.assertNotEqual(older, self.python)
        with self.assertRaises(ValueError):
            self.check(python=older)

    def test_python_fixture_overlay_cannot_be_bypassed(self):
        marker = b'para24_fresh_reviewed_fixture_rows'
        self.assertGreaterEqual(self.python.count(marker), 3)
        with self.assertRaises(ValueError):
            self.check(python=self.python.replace(marker, b'bypass_para24_fresh_reviewed_fixture_rows'))


class CombinedMetadataAndWorkflowControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = gate.read_json((gate.ROOT / 'data/easy-hindi/manifest.json').read_bytes())

    def test_actual_combined_manifest_and_workflow_pass(self):
        gate.check_manifest(self.manifest)
        gate.check_workflow((gate.ROOT / gate.WORKFLOW).read_bytes())
        self.assertEqual(self.manifest['version'], '1.3.73')

    def test_neither_parent_publication_can_replace_the_combined_manifest(self):
        for parent in (gate.MAIN, gate.PUBLICATION):
            old = gate.read_json(gate.bytes_at(parent, 'data/easy-hindi/manifest.json'))
            with self.subTest(parent=parent), self.assertRaises(ValueError):
                gate.check_manifest(old)

    def test_an_older_edition_cannot_describe_the_combined_payload(self):
        changed = copy.deepcopy(self.manifest)
        changed['version'] = '1.3.72'
        with self.assertRaises(ValueError):
            gate.check_manifest(changed)

    def test_para29_or_para25_audit_history_cannot_be_dropped(self):
        for key in ('paraTwentyNineSecondReading', 'priorJuzTwentyNineSecondReadingAudit',
                    'priorJuzTwentyFiveFreshRereadAudit'):
            changed = copy.deepcopy(self.manifest)
            self.assertIn(key, changed)
            del changed[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                gate.check_manifest(changed)

    def test_both_surah_sets_require_their_exact_source_and_asset_digests(self):
        for surah in (39, 73):
            for field in ('sha256', 'sourceSha256'):
                changed = copy.deepcopy(self.manifest)
                entry = next(entry for entry in changed['surahs'] if entry['surah'] == surah)
                entry[field] = '0' * 64
                with self.subTest(surah=surah, field=field), self.assertRaises(ValueError):
                    gate.check_manifest(changed)

    def test_older_review_status_cannot_be_lost(self):
        changed = copy.deepcopy(self.manifest)
        statuses = changed['reviewStatus'].split('; ')
        self.assertGreater(len(statuses), 3)
        changed['reviewStatus'] = '; '.join(statuses[1:])
        with self.assertRaises(ValueError):
            gate.check_manifest(changed)

    def test_workflow_cannot_drop_semantic_replay_or_native_routes(self):
        actual = gate.expected_workflow()
        gate.check_workflow(actual)
        routes = (
            b'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/verify_review.py',
            b'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09/verify_integration.py',
            (gate.DIRECTORY + '/verify_integration.py').encode(),
            b'docs/easy-hindi-reviews/native-reader/run_all.py',
        )
        for route in routes:
            self.assertIn(route, actual)
            with self.subTest(route=route.decode()), self.assertRaises(ValueError):
                gate.check_workflow(actual.replace(route, b'disabled-review-route.py', 1))


if __name__ == '__main__':
    unittest.main(verbosity=2)
