#!/usr/bin/env python3
"""Mutation controls for Para 11's independently authored review expectations.

Mutations stay in detached objects or temporary inputs. Structurally valid
wrong ownership is rebuilt through every data layer to show that regeneration
alone cannot satisfy the separate linguistic fixtures.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("juz11_fresh_verify", HERE / "verify.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class ReviewMutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.load_layers(lambda p: (review.ROOT / p).read_bytes())
        cls.fixtures = {kind: review.read_json((HERE / f"{kind}-cases.json").read_bytes())
                        for kind in review.FIXTURE_COUNTS}
        cls.connected = review.read_json((HERE / "connected-continuation-cases.json").read_bytes())
        cls.baseline = review.Baseline(review.ROOT, review.BASELINE)
        cls.historical = review.Baseline(review.ROOT, review.NEGATIVE_BASELINE)

    def failed_cases(self, layers):
        return review.fixture_checks(review.all_views(layers), self.fixtures)["failures"]

    def assert_failure(self, failures, kind, ref, word=None):
        self.assertTrue(any(f["kind"] == kind and f["ref"] == ref
                            and (word is None or f["word"] == word) for f in failures), failures)

    @staticmethod
    def segment(layers, surah, ayah, predicate, source=False):
        row = layers[surah][0][ayah - 1] if source else layers[surah][2]["verses"][str(ayah)]
        return next(s for c in row["clauses"] for s in c["hindi"] if predicate(s))

    def test_reviewed_data_and_pinned_negative_control(self):
        result = review.verify()
        self.assertEqual(result["status"], "passed", result)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["counts"]["ayahs"], 151)
        self.assertEqual(result["counts"]["cardsCompared"], 2657)
        self.assertEqual(result["counts"]["cardsPassed"], 2657)
        self.assertEqual(result["openings"]["cardsPassed"], 8)
        self.assertEqual(result["neutralLexicalFragments"], 0)
        self.assertEqual(result["continuationFragments"], 3)
        self.assertEqual(result["connectedCases"]["counts"]["sourcesPassed"], 2)
        self.assertEqual(result["connectedCases"]["counts"]["fragmentsCovered"], 3)
        self.assertEqual(result["preservation"]["outsideSurahFilesUnchanged"], 331)
        self.assertEqual(result["preservation"]["outsideParaRowsAcrossThreeLayers"], 630)
        self.assertEqual(result["preservation"]["outsideParaAuthoredRowBytesUnchanged"], 210)
        self.assertEqual(result["baseline"], review.BASELINE)
        self.assertEqual(result["negativeControl"]["baseline"], review.NEGATIVE_BASELINE)
        self.assertNotEqual(result["baseline"], result["negativeControl"]["baseline"])
        self.assertEqual(set(result["negativeControl"]["failuresByKind"]), set(review.FIXTURE_COUNTS))
        self.assertEqual(result["changes"]["sourceAyahsChanged"], 23)
        self.assertEqual(result["changes"]["paragraphRefs"], ["9:118", "10:10", "10:28", "10:37"])

    def test_reverse_primary_cannot_hide_behind_unchanged_forward_owners(self):
        layers = copy.deepcopy(self.layers)
        segment = self.segment(layers, 10, 74, lambda s: s[1].strip() == "बाद")
        self.assertEqual(segment, [4, "बाद ", [3]])
        segment[0], segment[2] = 3, [4]
        failures = self.failed_cases(layers)
        self.assert_failure(failures, "reverse", "10:74", 4)
        self.assertFalse(any(f["kind"] == "literal" and f["ref"] == "10:74" for f in failures), failures)

    def test_continuation_cannot_select_a_different_valid_prior_word(self):
        for surah, child, source in ((9, 118, "Q:9:117:W:22"), (10, 105, "Q:10:104:W:22")):
            with self.subTest(child=f"{surah}:{child}"):
                layers = copy.deepcopy(self.layers)
                segment = self.segment(layers, surah, child, lambda s: len(s) == 3 and s[2] == source)
                segment[2] = source.removesuffix("22") + "23"
                self.assert_failure(self.failed_cases(layers), "continuation", f"{surah}:{child}")
                connected = review.connected_checks(review.all_views(layers), self.connected)
                self.assertTrue(any(f["source"] == source for f in connected["failures"]), connected)

    def test_supplied_verb_cannot_be_assigned_to_local_conjunction(self):
        layers = copy.deepcopy(self.layers)
        segment = self.segment(layers, 9, 118, lambda s: len(s) == 3 and s[2] == "Q:9:117:W:22")
        segment[:] = [1, segment[1]]
        failures = self.failed_cases(layers)
        self.assert_failure(failures, "literal", "9:118", 1)
        self.assert_failure(failures, "continuation", "9:118")

    def test_connected_source_cannot_switch_command_verb_and_complementizer(self):
        layers = copy.deepcopy(self.layers)
        for clause in layers[10][2]["verses"]["104"]["clauses"]:
            for segment in clause["hindi"]:
                if segment[0] in (22, 23):
                    segment[0] = 23 if segment[0] == 22 else 22
        result = review.connected_checks(review.all_views(layers), self.connected)
        self.assertTrue(any(f["source"] == "Q:10:104:W:22" for f in result["failures"]), result)

    def test_connected_cases_cannot_omit_second_fragment_of_same_child(self):
        cases = copy.deepcopy(self.connected)
        case = next(c for c in cases if c["sourceRef"] == "10:104")
        self.assertEqual(len(case["children"][0]["pieces"]), 2)
        case["children"][0]["pieces"].pop()
        result = review.connected_checks(review.all_views(self.layers), cases)
        self.assertTrue(any(f["source"] == "Q:10:104:W:22" for f in result["failures"]), result)

    def test_connected_cases_cannot_drop_one_source_identity(self):
        result = review.connected_checks(review.all_views(self.layers), self.connected[:1])
        self.assertEqual({f["source"] for f in result["failures"]},
                         {"connected source inventory", "complete continuation inventory"}, result)

    def test_exact_target_does_not_excuse_wrong_individual_card(self):
        layers = copy.deepcopy(self.layers)
        link = next(link for c in layers[10][2]["verses"]["61"]["clauses"]
                    for link in c["links"] if link[0] == 25)
        link[4] = "से या में से"
        failures = self.failed_cases(layers)
        self.assert_failure(failures, "note", "10:61", 25)
        self.assertFalse(any(f["kind"] in ("literal", "reverse") and f["ref"] == "10:61"
                             for f in failures), failures)

    def test_clause_note_rejects_bad_wording_even_if_good_sentence_remains(self):
        layers = copy.deepcopy(self.layers)
        case = self.fixtures["clause-note"][0]
        clause = next(c for c in layers[10][2]["verses"]["22"]["clauses"]
                      if case["clauseContains"] in "".join(s[1] for s in c["hindi"]))
        self.assertIn(case["noteContains"], clause["note"])
        clause["note"] += " आ जाती है है।"
        failures = self.failed_cases(layers)
        self.assertEqual([f["kind"] for f in failures], ["clause-note"], failures)

    def test_negative_control_exposes_the_actual_pre_review_defects(self):
        failures = self.failed_cases(review.load_layers(self.historical.read))
        self.assert_failure(failures, "literal", "10:90", 11)
        self.assert_failure(failures, "reverse", "10:108", 11)
        self.assert_failure(failures, "note", "10:61", 25)
        self.assert_failure(failures, "continuation", "10:105")
        self.assert_failure(failures, "clause-note", "10:22")

    @staticmethod
    def regenerate(layers, surah, ayah):
        import sys
        sys.path.insert(0, str(review.ROOT / "tools"))
        import build_easy_hindi as builder
        import validate_easy_hindi as validator
        from easy_hindi_clauses import refine
        from easy_hindi_notes import enrich
        words = validator.canonical_words(review.ROOT)[f"{surah}:{ayah}"]
        source = layers[surah][0][ayah - 1]
        refined = enrich(refine(copy.deepcopy(source)), words)
        layers[surah][1][ayah - 1] = builder.expanded(refined, words)
        layers[surah][2]["verses"][str(ayah)] = {
            "fullAyahEasy": refined["fullAyahEasy"], "teacherSummary": refined["teacherSummary"],
            "wordCount": len(words),
            "clauses": [builder.runtime_clause(c, refined.get("wordMeanings", {}), words)
                        for c in refined["clauses"]]}

    @staticmethod
    def temporary_inputs(root, layers):
        # Inputs only needed before the semantic failures under test. The tools,
        # immutable Arabic and accepted opening are read without modification.
        for relative, directory in (("tools", True), ("source-vault/tanzil", True),
                                    ("data/easy-hindi/001.json", False),
                                    ("app/src/main/assets/fatiha-hindi.json", False)):
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(review.ROOT / relative, target_is_directory=directory)
        for surah in review.RANGES:
            for relative, payload in zip(review.paths(surah), layers[surah]):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(payload, ensure_ascii=False))

    def temporary_verify(self, layers):
        with tempfile.TemporaryDirectory(prefix="juz11-content-mutation-") as folder:
            root = Path(folder)
            self.temporary_inputs(root, layers)
            return review.verify(root=root, fixtures_dir=HERE, negative_control=False)

    def test_coherent_wrong_ownership_in_all_three_layers_still_fails(self):
        layers = copy.deepcopy(self.layers)
        segment = self.segment(layers, 10, 90, lambda s: s[0] == 11 and s[1].strip() == "तो", source=True)
        segment[0] = 14
        self.regenerate(layers, 10, 90)
        result = self.temporary_verify(layers)
        self.assertEqual(result["counts"]["cardsPassed"], 2657, result)
        self.assertEqual(result["errors"], ["Independent selection/card/clause cases failed"], result)
        self.assert_failure(result["independentCases"]["failures"], "literal", "10:90", 11)
        self.assert_failure(result["independentCases"]["failures"], "literal", "10:90", 14)
        self.assert_failure(result["independentCases"]["failures"], "reverse", "10:90", 11)

    def test_rebuilt_neutral_lexical_fragment_cannot_disappear_from_review(self):
        layers = copy.deepcopy(self.layers)
        segment = self.segment(layers, 10, 90, lambda s: s[0] == 11 and s[1].strip() == "तो", source=True)
        segment[0] = 0
        self.regenerate(layers, 10, 90)
        result = self.temporary_verify(layers)
        self.assertEqual(result["counts"]["cardsPassed"], 2657, result)
        self.assertEqual(result["errors"], ["Para 11 contains an unexplained neutral lexical fragment"], result)

    def test_stale_compact_data_fails_before_publication(self):
        layers = copy.deepcopy(self.layers)
        layers[10][2]["verses"]["90"]["teacherSummary"] += " बदला हुआ सार।"
        result = self.temporary_verify(layers)
        self.assertEqual(result["status"], "failed", result)
        self.assertEqual(result["errors"], ["10:90: runtime data is stale or differs from source"], result)

    def test_stale_expanded_data_fails_before_publication(self):
        layers = copy.deepcopy(self.layers)
        layers[10][1][89]["teacherSummary"] += " बदला हुआ सार।"
        result = self.temporary_verify(layers)
        self.assertEqual(result["status"], "failed", result)
        self.assertEqual(result["errors"],
                         ["10:90: expanded data is stale or does not derive from the reviewed source"], result)

    def test_neighboring_para_rows_cannot_change_in_any_layer(self):
        for surah, ayah in ((9, 92), (11, 6)):
            for index, path in enumerate(review.paths(surah)):
                with self.subTest(ref=f"{surah}:{ayah}", layer=path):
                    layers = copy.deepcopy(self.layers)
                    row = layers[surah][index]["verses"][str(ayah)] if index == 2 else layers[surah][index][ayah - 1]
                    row["teacherSummary"] += " बदला हुआ सार।"
                    with self.assertRaisesRegex(ValueError, "Outside Para 11 rows changed"):
                        review.scope_checks(review.ROOT, self.baseline, layers)

    def test_neighboring_authored_rows_keep_exact_original_bytes(self):
        original_read = Path.read_bytes
        for surah, ayah in ((9, 92), (11, 6)):
            with self.subTest(ref=f"{surah}:{ayah}"):
                target = review.ROOT / review.paths(surah)[0]
                lines = original_read(target).splitlines(keepends=True)
                lines[ayah] = b" " + lines[ayah]
                changed = b"".join(lines)
                with mock.patch.object(Path, "read_bytes", lambda path: changed if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, "Outside Para 11 authored row bytes changed"):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_incoming_para_twelve_hud_rows_cannot_roll_back_in_any_layer(self):
        for index, relative in enumerate(review.paths(11)):
            with self.subTest(layer=relative):
                layers = copy.deepcopy(self.layers)
                previous = review.read_json(self.historical.read(relative))
                if index == 2:
                    for ayah in (6, 62):
                        layers[11][index]["verses"][str(ayah)] = previous["verses"][str(ayah)]
                else:
                    for ayah in (6, 62):
                        layers[11][index][ayah - 1] = previous[ayah - 1]
                self.assertNotEqual(layers[11][index], self.layers[11][index])
                with self.assertRaisesRegex(ValueError, "Outside Para 11 rows changed"):
                    review.scope_checks(review.ROOT, self.baseline, layers)

    def test_incoming_para_twelve_yusuf_files_cannot_roll_back(self):
        original_read = Path.read_bytes
        for relative in review.paths(12):
            with self.subTest(file=relative):
                target = review.ROOT / relative
                before_para_twelve = self.historical.read(relative)
                self.assertNotEqual(before_para_twelve, original_read(target))
                with mock.patch.object(Path, "read_bytes", lambda path: before_para_twelve if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, "Out-of-scope file changed"):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_accepted_other_surah_files_cannot_change(self):
        original_read = Path.read_bytes
        for relative in review.paths(18):
            with self.subTest(file=relative):
                target = review.ROOT / relative
                changed = original_read(target) + b"\n"
                with mock.patch.object(Path, "read_bytes", lambda path: changed if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, "Out-of-scope file changed"):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_incoming_para_thirteen_files_cannot_roll_back(self):
        before_para_thirteen = review.Baseline(review.ROOT, '68ccc016017975b207af586010ec9fc87b3f62fd')
        original_read = Path.read_bytes
        for surah in (12, 13, 14):
            for relative in review.paths(surah):
                with self.subTest(file=relative):
                    target = review.ROOT / relative
                    before = before_para_thirteen.read(relative)
                    self.assertNotEqual(before, original_read(target))
                    with mock.patch.object(Path, 'read_bytes', lambda path: before if path == target else original_read(path)):
                        with self.assertRaisesRegex(ValueError, 'Out-of-scope file changed'):
                            review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_incoming_para_ten_tawbah_prefix_cannot_roll_back_in_any_layer(self):
        before_para_ten = review.Baseline(review.ROOT, '2982bc64c4e4096e349ae7ce9f8e612af0803485')
        for index, relative in enumerate(review.paths(9)):
            with self.subTest(layer=relative):
                layers = copy.deepcopy(self.layers)
                previous = review.read_json(before_para_ten.read(relative))
                if index == 2:
                    for ayah in range(1, 93):
                        layers[9][index]['verses'][str(ayah)] = previous['verses'][str(ayah)]
                else:
                    layers[9][index][:92] = previous[:92]
                self.assertNotEqual(layers[9][index], self.layers[9][index])
                with self.assertRaisesRegex(ValueError, 'Outside Para 11 rows changed'):
                    review.scope_checks(review.ROOT, self.baseline, layers)

    def test_incoming_para_ten_anfal_files_cannot_roll_back(self):
        before_para_ten = review.Baseline(review.ROOT, '2982bc64c4e4096e349ae7ce9f8e612af0803485')
        original_read = Path.read_bytes
        for relative in review.paths(8):
            with self.subTest(file=relative):
                target = review.ROOT / relative
                before = before_para_ten.read(relative)
                self.assertNotEqual(before, original_read(target))
                with mock.patch.object(Path, 'read_bytes', lambda path: before if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, 'Out-of-scope file changed'):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_missing_outside_surah_cannot_disappear_from_inventory(self):
        with tempfile.TemporaryDirectory(prefix="juz11-outside-inventory-") as folder:
            root = Path(folder)
            target = root / "source-vault/easy-hindi"
            target.mkdir(parents=True)
            for surah in range(2, 115):
                if surah != 19:
                    (target / f"surah-{surah:03}.json").touch()
            with self.assertRaisesRegex(ValueError, "Surah file inventory changed"):
                review.scope_checks(root, None, self.layers)

    def test_original_arabic_and_fatiha_assets_cannot_change(self):
        original_read = Path.read_bytes
        for relative, message in (("source-vault/tanzil/quran-uthmani.txt", "Original Arabic source changed"),
                                  ("app/src/main/assets/fatiha-hindi.json", "Accepted Fatiha runtime asset changed")):
            with self.subTest(file=relative):
                target = review.ROOT / relative
                changed = original_read(target) + b"\n"
                with mock.patch.object(Path, "read_bytes", lambda path: changed if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, message):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_fixture_omissions_fail_even_when_remaining_cases_are_correct(self):
        for kind in review.FIXTURE_COUNTS:
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(prefix="juz11-fixture-omission-") as folder:
                fixtures = copy.deepcopy(self.fixtures)
                fixtures[kind].pop()
                root = Path(folder)
                for name, rows in fixtures.items():
                    (root / f"{name}-cases.json").write_text(json.dumps(rows, ensure_ascii=False))
                (root / "connected-continuation-cases.json").write_text(json.dumps(self.connected, ensure_ascii=False))
                result = review.verify(fixtures_dir=root, negative_control=False)
                self.assertEqual(result["errors"], ["Independent fixture inventory changed"], result)

    def test_duplicate_fixture_cannot_preserve_a_false_coverage_count(self):
        for kind in ("literal", "reverse", "note", "continuation"):
            with self.subTest(kind=kind):
                fixtures = copy.deepcopy(self.fixtures)
                fixtures[kind][-1] = copy.deepcopy(fixtures[kind][0])
                with self.assertRaisesRegex(ValueError, "Duplicate independent " + kind):
                    review.fixture_inventory(fixtures)

    def test_baseline_cannot_be_replaced_with_current_data(self):
        result = review.verify(baseline="HEAD")
        self.assertEqual(result["errors"], ["This review's accepted baseline must remain pinned"], result)
        with tempfile.TemporaryDirectory(prefix="juz11-baseline-mutation-") as folder:
            relative = review.paths(10)[0]
            target = Path(folder) / relative
            target.parent.mkdir(parents=True)
            target.write_bytes((review.ROOT / relative).read_bytes())
            baseline = review.Baseline(review.ROOT, review.BASELINE, folder)
            with self.assertRaisesRegex(ValueError, "Baseline snapshot differs from its pinned Git blob"):
                baseline.read(relative)


if __name__ == "__main__":
    unittest.main()
