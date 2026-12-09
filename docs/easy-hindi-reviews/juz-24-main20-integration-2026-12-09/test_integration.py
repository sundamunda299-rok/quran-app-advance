#!/usr/bin/env python3
"""Memory-only controls for the exact accepted Para 20 / Para 24 union."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


gate = module('para24_main20_controls', HERE / 'verify_integration.py')


def accepted_controls(directory, commit, name):
    gate.parent_module(directory, commit)
    path = directory + '/test_integration.py'
    if (gate.ROOT / path).read_bytes() != gate.bytes_at(commit, path):
        raise ValueError('Accepted semantic control module changed: ' + path)
    return module(name, gate.ROOT / path)


para24 = accepted_controls(gate.PARA24, gate.PUBLICATION, 'accepted_para24_semantic_controls')
para20 = accepted_controls(gate.PARA20, gate.MAIN, 'accepted_para20_semantic_controls')


class PublishedParaTwentyFourSemanticControls(para24.LiveSemanticControls):
    # The six inherited mutations retain their original bodies. The positive
    # assertion now verifies both accepted semantic contracts on the live union.
    def test_actual_live_structural_and_independent_semantic_checks_pass(self):
        result = gate.verify_live_semantics()
        self.assertEqual(result['para24']['ayahs'], 175)
        self.assertEqual(result['para24']['arabicBodyWords'], 2520)
        self.assertEqual(result['para20']['ayahs'], 171)
        self.assertEqual(result['para20']['bodyWords'], 2554)
        self.assertEqual(result['para20']['changedAyahs'], 63)
        self.assertEqual(result['para20']['neutralSemanticCases'], 11)


class PublishedParaTwentyFourAddendumControls(para24.AdditionalSourceAndMeaningControls):
    # All ten published addendum controls still apply without changing a body.
    pass


class AcceptedParaTwentySemanticControls(unittest.TestCase):
    # Reuse exact accepted source/meaning/fixture controls. Its publication-
    # specific test inventory and workflow controls replay in its own worktree.
    setUpClass = para20.IntegrationControls.__dict__['setUpClass']


for method in (
        'test_real_reviewed_rows_and_current_semantics_pass',
        'test_previous_para_boundary_cannot_change',
        'test_following_para_boundary_cannot_change',
        'test_live_row_and_receipt_cannot_forge_reviewed_successor',
        'test_false_predecessor_is_rejected',
        'test_blank_change_explanation_is_rejected',
        'test_duplicate_json_keys_are_not_silently_accepted',
        'test_another_neutral_word_cannot_join_the_remembrance_exception',
        'test_neutral_remembrance_cannot_select_an_arabic_neighbor',
        'test_remembrance_requires_visible_clause_explanation',
        'test_grouping_adjacent_arabic_words_is_rejected',
        'test_all_inherited_fixtures_and_reviewed_successors_still_pass',
        'test_duplicate_historical_successor_is_rejected',
        'test_false_historical_fixture_predecessor_is_rejected',
        'test_historical_fixture_cannot_change_another_para',
        'test_historical_successor_cannot_drop_note_or_reverse_assertions',
        'test_historical_fixture_cannot_move_to_a_different_word'):
    setattr(AcceptedParaTwentySemanticControls, method, getattr(para20.IntegrationControls, method))


class FinitePublicationPreservationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = gate.expected_entries()

    def check(self, path, raw):
        gate.check_expected_file(path, raw, self.entries)

    def test_both_complete_content_sets_and_reader_sources_match_their_parents(self):
        self.assertEqual(len(self.entries), 2800)
        for path in gate.PARA20_CONTENT | gate.PARA24_CONTENT | {
                'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                'app/src/main/java/com/aaris/quran/MainActivity.java'}:
            with self.subTest(path=path):
                self.check(path, (gate.ROOT / path).read_bytes())

    def test_accepted_para20_cannot_revert_to_the_older_para24_parent(self):
        for path in sorted(gate.PARA20_CONTENT):
            old = gate.bytes_at(gate.PUBLICATION, path)
            self.assertNotEqual(old, gate.bytes_at(gate.MAIN, path))
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(path, old)

    def test_published_para24_cannot_revert_to_incoming_main(self):
        for path in sorted(gate.PARA24_CONTENT):
            old = gate.bytes_at(gate.MAIN, path)
            self.assertNotEqual(old, gate.bytes_at(gate.PUBLICATION, path))
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(path, old)

    def test_accepted_continuation_reader_cannot_revert_to_the_first_para24_publication(self):
        for path in ('app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                     'app/src/main/java/com/aaris/quran/MainActivity.java'):
            old = gate.bytes_at(gate.EARLIER_PARA24, path)
            self.assertNotEqual(old, gate.bytes_at(gate.MAIN, path))
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(path, old)

    def test_neither_publication_can_rewrite_its_original_guard_or_evidence(self):
        for directory in (gate.PARA20, gate.PARA24):
            for name in ('verify_integration.py', 'test_integration.py', 'changes.json',
                         'native-fixture-transitions.json'):
                path = directory + '/' + name
                raw = (gate.ROOT / path).read_bytes()
                self.check(path, raw)
                with self.subTest(path=path), self.assertRaises(ValueError):
                    self.check(path, raw + b'\n')

    def test_retargeted_independent_oracles_are_rejected_for_both_paras(self):
        for directory in (gate.PARA20, gate.PARA24):
            path = directory + '/native-reverse-cases.json'
            cases = gate.read_json((gate.ROOT / path).read_bytes())
            self.assertTrue(cases)
            cases[0]['word'] += 1
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(path, (json.dumps(cases, ensure_ascii=False, indent=2) + '\n').encode())

    def test_unrelated_content_and_unlisted_files_cannot_change(self):
        path = 'source-vault/easy-hindi/surah-002.json'
        raw = (gate.ROOT / path).read_bytes()
        self.check(path, raw)
        with self.assertRaises(ValueError):
            self.check(path, raw + b'\n')
        with self.assertRaises(ValueError):
            self.check('source-vault/easy-hindi/unreviewed.json', b'[]\n')


class ExactTestUnionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = gate.helper_module()
        cls.native = (gate.ROOT / gate.NATIVE).read_bytes()
        cls.python = (gate.ROOT / gate.PYTHON_TESTS).read_bytes()
        cls.native_methods, _ = cls.helper.native_methods(cls.native)

    def check(self, native=None, python=None):
        return gate.verify_tests(self.helper, native_raw=self.native if native is None else native,
                                 python_raw=self.python if python is None else python)

    def reject_native_replacement(self, before, after):
        self.assertIn(before, self.native)
        self.assertNotEqual(before, after)
        with self.assertRaises(ValueError):
            self.check(native=self.native.replace(before, after, 1))

    def test_all_233_native_methods_and_110_python_cases_are_the_exact_union(self):
        result = self.check()
        self.assertEqual(result, {'nativeMethods': 233, 'acceptedMainNativeMethodsPreserved': 229,
                                  'publishedPara24MethodsPreserved': 4, 'pythonTests': 110})
        self.assertEqual(self.native, gate.expected_test_file(gate.NATIVE))
        self.assertEqual(self.python, gate.expected_test_file(gate.PYTHON_TESTS))

    def test_none_of_the_nine_new_native_tests_can_disappear(self):
        base, _ = self.helper.native_methods(gate.bytes_at(gate.BASELINE, gate.NATIVE))
        added = set(self.native_methods) - set(base)
        self.assertEqual(len(added), 9)
        for name in sorted(added):
            body = self.native_methods[name].encode()
            self.assertEqual(self.native.count(body), 1)
            with self.subTest(name=name):
                self.reject_native_replacement(body, b'')

    def test_exact_single_word_reverse_selection_cannot_be_removed_for_either_para(self):
        for para in (20, 24):
            line = f'                                        || firstJuz == {para} && lastJuz == {para}\n'.encode()
            self.assertEqual(self.native.count(line), 1)
            with self.subTest(para=para):
                self.reject_native_replacement(line, b'')

    def test_all_three_main_revised_inherited_native_bodies_are_preserved(self):
        base, _ = self.helper.native_methods(gate.bytes_at(gate.BASELINE, gate.NATIVE))
        main, _ = self.helper.native_methods(gate.bytes_at(gate.MAIN, gate.NATIVE))
        changed = {name for name in base if base[name] != main[name]}
        self.assertEqual(changed, {'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds',
                                  'juzTwentyToThirtyKeepsCompleteHindiMeanings',
                                  'reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings'})
        for name in changed:
            with self.subTest(name=name):
                self.reject_native_replacement(main[name].encode(), base[name].encode())

    def test_old_para24_production_traversal_cannot_be_weakened(self):
        self.reject_native_replacement(b'verifyTanzilJuz(24, 175, 2520, 8)', b'assertTrue(true)')

    def test_both_native_fixture_overlays_remain_authenticated_and_routed(self):
        for name in (b'reviewedParaTwentyHistoricalCases', b'applyPara24FreshFixtureTransitions'):
            self.assertGreaterEqual(self.native.count(name), 2)
            with self.subTest(helper=name.decode()):
                self.reject_native_replacement(name, b'bypassedReviewOverlay')

    def test_para20_expanded_reverse_seed_and_both_complete_gesture_scopes_remain(self):
        self.reject_native_replacement(b'(paraTwentyNine || paraTwenty) && words.size() > 1',
                                       b'paraTwentyNine && words.size() > 1')
        for before, after in ((b'completeFreshGestures = paraTwenty || paraTwentyFour ||',
                               b'completeFreshGestures = paraTwentyFour ||'),
                              (b'completeFreshGestures = paraTwenty || paraTwentyFour ||',
                               b'completeFreshGestures = paraTwenty ||')):
            with self.subTest(after=after.decode()):
                self.reject_native_replacement(before, after)

    def test_para20_openings_and_finite_neutral_boundaries_cannot_be_broadened(self):
        self.reject_native_replacement(b'offset = openingPrefix.length();', b'offset = 0;')
        self.reject_native_replacement(
            b'case "Q:27:83:W:1" -> first == 1 && last == 9 &&',
            b'case "Q:27:83:W:1" ->')

    def test_python_eight_neutral_remembrance_cases_and_older_bodies_are_preserved(self):
        for ref, text in (('27:83', 'याद करो'), ('27:87', 'याद करो'),
                          ('28:62', 'याद करो'), ('28:65', 'याद करो'),
                          ('28:74', 'याद करो'), ('28:76', 'याद करो,'),
                          ('29:16', 'याद करो,'), ('29:28', 'याद करो,')):
            before = f"            ('{ref}', '{text}'),\n".encode()
            self.assertEqual(self.python.count(before), 1)
            with self.subTest(line=before.decode()), self.assertRaises(ValueError):
                self.check(python=self.python.replace(before, b'', 1))
        with self.assertRaises(ValueError):
            self.check(python=gate.bytes_at(gate.PUBLICATION, gate.PYTHON_TESTS))

    def test_python_para24_overlay_cannot_be_bypassed(self):
        name = b'para24_fresh_reviewed_fixture_rows'
        self.assertGreaterEqual(self.python.count(name), 3)
        with self.assertRaises(ValueError):
            self.check(python=self.python.replace(name, b'bypassed_para24_overlay', 1))


class CombinedHistoryAndWorkflowControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = gate.read_json((gate.ROOT / gate.MANIFEST).read_bytes())

    def test_actual_edition_history_and_routes_match_the_exact_union(self):
        gate.check_manifest(self.manifest)
        gate.check_workflow((gate.ROOT / gate.WORKFLOW).read_bytes())
        self.assertEqual(self.manifest['version'], '1.3.74')
        self.assertEqual(self.manifest['priorJuzTwentyFreshRereadAudit'],
                         gate.read_json(gate.bytes_at(gate.MAIN, gate.MANIFEST))['latestAudit'])
        self.assertEqual(self.manifest['latestAudit'],
                         gate.read_json(gate.bytes_at(gate.PUBLICATION, gate.MANIFEST))['latestAudit'])

    def test_neither_parent_manifest_can_replace_the_combined_edition(self):
        for commit in (gate.MAIN, gate.PUBLICATION):
            old = gate.read_json(gate.bytes_at(commit, gate.MANIFEST))
            with self.subTest(commit=commit), self.assertRaises(ValueError):
                gate.check_manifest(old)

    def test_new_and_previous_audit_history_cannot_be_dropped(self):
        for key in ('priorJuzTwentyFreshRereadAudit', 'priorJuzTwentyFourFreshRereadAudit',
                    'priorJuzTwentyNineSecondReadingAudit', 'priorJuzTwentyFiveFreshRereadAudit'):
            changed = copy.deepcopy(self.manifest)
            self.assertIn(key, changed)
            del changed[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                gate.check_manifest(changed)

    def test_both_source_sets_keep_their_exact_source_and_asset_digests(self):
        for surah in (27, 28, 29, 39, 40, 41):
            for field in ('sha256', 'sourceSha256'):
                changed = copy.deepcopy(self.manifest)
                next(row for row in changed['surahs'] if row['surah'] == surah)[field] = '0' * 64
                with self.subTest(surah=surah, field=field), self.assertRaises(ValueError):
                    gate.check_manifest(changed)

    def test_review_status_and_edition_cannot_revert(self):
        for field, value in (('version', '1.3.73'), ('reviewStatus', '; '.join(
                item for item in self.manifest['reviewStatus'].split('; ')
                if item != 'JUZ_20_FRESH_TWO_READINGS_AND_PRECISE_WORD_LINKS_COMPLETED'))):
            changed = copy.deepcopy(self.manifest)
            self.assertNotEqual(changed[field], value)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                gate.check_manifest(changed)

    def test_workflow_requires_both_exact_publications_and_all_older_replay_routes(self):
        actual = gate.expected_workflow()
        routes = (
            b'--para20-snapshot "$RUNNER_TEMP/accepted-para20-publication"',
            b'--para24-snapshot "$RUNNER_TEMP/accepted-para24-integrated-publication"',
            b'--published-snapshot "$RUNNER_TEMP/accepted-para24-publication"',
            b'--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-publication"',
            b'--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline"',
            b'--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline"',
            b'--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"',
            (gate.DIRECTORY + '/verify_integration.py').encode(),
            b'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/verify_review.py',
            b'docs/easy-hindi-reviews/native-reader/run_all.py',
        )
        for route in routes:
            self.assertIn(route, actual)
            with self.subTest(route=route.decode()), self.assertRaises(ValueError):
                gate.check_workflow(actual.replace(route, b'disabled-review-route', 1))


if __name__ == '__main__':
    unittest.main(verbosity=2)
