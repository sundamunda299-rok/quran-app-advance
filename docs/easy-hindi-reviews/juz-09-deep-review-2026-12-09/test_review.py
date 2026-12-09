#!/usr/bin/env python3
"""Semantic regression controls for the independent Para 9 review.

All mutations stay in copied data or temporary fixture files. Wrong source
ownership is rebuilt into both generated layers before checking the separate
manual expectations, so successful regeneration cannot conceal wrong meaning.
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
SPEC = importlib.util.spec_from_file_location("juz9_deep_review_verify", HERE / "verify.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class ReviewMutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.load_layers(lambda relative: (review.ROOT / relative).read_bytes())
        cls.fixtures = review.load_fixtures(review.REVIEW)
        cls.baseline = review.Baseline(review.ROOT, review.BASELINE)
        cls.canonical = review.compiler_modules()[0].canonical_words(review.ROOT)

    @staticmethod
    def source(layers, surah, ayah):
        return layers[surah][0][ayah - 1]

    @staticmethod
    def segment(row, predicate):
        return next(segment for clause in row["clauses"] for segment in clause["hindi"]
                    if predicate(segment))

    @staticmethod
    def reconstruct(row):
        for clause in row["clauses"]:
            clause["clauseHindi"] = "".join(segment[1] for segment in clause["hindi"])
        row["fullAyahEasy"] = " ".join(clause["clauseHindi"] for clause in row["clauses"])

    def regenerate(self, layers, surah, ayah):
        row = self.source(layers, surah, ayah)
        self.reconstruct(row)
        exported, runtime = review.compiled_row(row, self.canonical)
        layers[surah][1][ayah - 1] = exported
        layers[surah][2]["verses"][str(ayah)] = runtime

    def semantic_failures_after_consistent_build(self, layers):
        counts, views = review.data_checks(review.ROOT, layers, self.canonical)
        self.assertEqual(counts["cardsPassed"], 2487)
        self.assertEqual(counts["cardFieldsCompared"], 7461)
        return review.fixture_checks(views, self.fixtures)["failures"]

    def assert_failure(self, failures, kind, ref, word=None):
        self.assertTrue(any(case["kind"] == kind and case["ref"] == ref
                            and (word is None or case["word"] == word) for case in failures), failures)

    def test_current_review_and_pinned_negative_baseline(self):
        result = review.verify()
        self.assertEqual(result["status"], "PASS", result)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["counts"]["ayahs"], 159)
        self.assertEqual(result["counts"]["arabicWords"], 2487)
        self.assertEqual(result["counts"]["cardsCompared"], 2487)
        self.assertEqual(result["counts"]["cardsPassed"], 2487)
        self.assertEqual(result["counts"]["cardFieldsCompared"], 7461)
        self.assertEqual(result["fixtureInventory"], {
            "literal-cases.json": 78, "reverse-cases.json": 118, "base-cases.json": 65})
        self.assertEqual(result["neutralLexicalFragments"], 0)
        self.assertEqual(result["continuationFragments"], 0)
        self.assertEqual(result["preservation"]["outsideParaRowsAcrossThreeLayers"], 366)
        self.assertEqual(result["preservation"]["outsideParaAuthoredRowBytesUnchanged"], 122)
        self.assertEqual(result["negativeControl"]["baseline"], review.BASELINE)
        self.assertEqual(set(result["negativeControl"]["failuresByKind"]), {"literal", "reverse", "note"})

    def test_wrong_7_113_conditional_owner_fails_after_consistent_rebuild(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 7, 113)
        segment = self.segment(row, lambda s: s[1].strip() == "तो")
        self.assertEqual(segment[0], 8)
        segment[0] = 5  # Restore confusion between conditional in and emphatic inna.
        self.regenerate(layers, 7, 113)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "7:113", 8)
        self.assert_failure(failures, "reverse", "7:113", 8)

    def test_shared_7_113_emphasis_cannot_change_reverse_primary(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 7, 113)
        segment = self.segment(row, lambda s: s[1].strip() == "ज़रूर")
        self.assertEqual((segment[0], segment[2]), (5, [7]))
        segment[0], segment[2] = 7, [5]
        self.regenerate(layers, 7, 113)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "reverse", "7:113", 5)
        self.assertFalse(any(case["ref"] == "7:113" and case["kind"] in ("literal", "note")
                             for case in failures), failures)

    def test_7_127_singular_cannot_return_to_plural(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 7, 127)
        subject = self.segment(row, lambda s: s[0] == 12 and "वह तुम्हें" in s[1])
        predicate = self.segment(row, lambda s: s[0] == 12 and "छोड़ दे" in s[1])
        subject[1] = subject[1].replace("वह तुम्हें", "वे तुम्हें")
        predicate[1] = predicate[1].replace("छोड़ दे", "छोड़ दें")
        self.regenerate(layers, 7, 127)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "7:127", 12)
        self.assert_failure(failures, "reverse", "7:127", 12)

    def test_7_139_aspect_cannot_swap_with_action(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 7, 139)
        aspect = self.segment(row, lambda s: s[1].strip().startswith("आए हैं"))
        action = self.segment(row, lambda s: s[1].strip() == "करते")
        self.assertEqual((aspect[0], action[0]), (9, 10))
        aspect[0], action[0] = 10, 9
        self.regenerate(layers, 7, 139)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "7:139", 9)
        self.assert_failure(failures, "literal", "7:139", 10)
        self.assert_failure(failures, "reverse", "7:139", 9)
        self.assert_failure(failures, "reverse", "7:139", 10)

    def test_8_4_separate_identities_cannot_be_merged_even_with_exact_cards(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 8, 4)
        clause = row["clauses"][0]
        self.assertEqual(clause["links"][0][:2], [1, 1])
        self.assertEqual(clause["links"][1][:2], [2, 2])
        clause["links"][:2] = [[1, 2, "यही"]]
        segment = self.segment(row, lambda s: s[1].strip() == "यही")
        self.assertEqual(segment[2], [2])
        del segment[2:]
        self.regenerate(layers, 8, 4)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "reverse", "8:4", 1)
        self.assertFalse(any(case["ref"] == "8:4" and case["kind"] in ("literal", "note")
                             for case in failures), failures)

    def test_8_28_cannot_lose_the_shared_pronoun(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 8, 28)
        segment = self.segment(row, lambda s: s[1].strip() == "अल्लाह")
        self.assertEqual((segment[0], segment[2]), (7, [8]))
        del segment[2:]
        self.regenerate(layers, 8, 28)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "8:28", 8)
        self.assertFalse(any(case["ref"] == "8:28" and case["kind"] == "reverse"
                             for case in failures), failures)

    def test_8_32_emphasis_cannot_move_back_to_the_origin_phrase(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 8, 32)
        clause = next(clause for clause in row["clauses"]
                      if any(s[0] == 8 and s[1].strip() == "सच" for s in clause["hindi"]))
        segments = clause["hindi"]
        truth = next(s for s in segments if s[0] == 8 and s[1].strip() == "सच")
        segments.remove(truth)
        demonstrative = next(i for i, s in enumerate(segments) if s[0] == 6)
        segments.insert(demonstrative + 1, truth)
        self.regenerate(layers, 8, 32)
        self.assertIn("यह सच तेरी ओर से ही है", row["fullAyahEasy"])
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "8:32", 7)
        self.assert_failure(failures, "reverse", "8:32", 7)

    def test_8_38_time_cannot_take_the_completion_particles_owner(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 8, 38)
        time = self.segment(row, lambda s: s[1].strip() == "पहले हो")
        completion = self.segment(row, lambda s: s[1].strip().startswith("चुका है"))
        self.assertEqual((time[0], completion[0]), (10, 9))
        time[0], completion[0] = 9, 10
        self.regenerate(layers, 8, 38)
        failures = self.semantic_failures_after_consistent_build(layers)
        self.assert_failure(failures, "literal", "8:38", 9)
        self.assert_failure(failures, "literal", "8:38", 10)
        self.assert_failure(failures, "reverse", "8:38", 9)
        self.assert_failure(failures, "reverse", "8:38", 10)

    def test_android_runtime_card_cannot_differ_from_source_and_export(self):
        layers = copy.deepcopy(self.layers)
        runtime = layers[7][2]["verses"]["200"]
        link = next(link for clause in runtime["clauses"] for link in clause["links"] if link[0] == 10)
        self.assertEqual(link[4], "खूब जानने वाला")
        link[4] = "माहिर इंसान"
        self.assertEqual(review.verse_view(runtime)["cards"][10]["base"], "माहिर इंसान")
        with self.assertRaisesRegex(ValueError, "7:200: Android runtime asset is stale or differs from source"):
            review.data_checks(review.ROOT, layers, self.canonical)

    def test_rebuilt_neutral_lexical_fragment_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        row = self.source(layers, 7, 113)
        segment = self.segment(row, lambda s: s[1].strip() == "तो")
        segment[0] = 0
        self.regenerate(layers, 7, 113)
        with self.assertRaisesRegex(ValueError, "Para 9 contains a neutral lexical fragment"):
            review.data_checks(review.ROOT, layers, self.canonical)

    def test_historical_baseline_fails_the_actual_new_semantic_cases(self):
        views = review.all_views(review.load_layers(self.baseline.read))
        failures = review.fixture_checks(views, self.fixtures)["failures"]
        for kind, ref, word in [("reverse", "7:113", 8), ("literal", "7:127", 12),
                                ("literal", "7:139", 9), ("reverse", "8:4", 1),
                                ("literal", "8:28", 8), ("literal", "8:32", 7),
                                ("literal", "8:38", 9), ("note", "7:200", 10)]:
            with self.subTest(kind=kind, ref=ref, word=word):
                self.assert_failure(failures, kind, ref, word)

    def test_fixture_omission_and_duplication_cannot_keep_a_false_inventory(self):
        for kind in review.FIXTURE_COUNTS:
            with self.subTest(kind=kind, mutation="omit"):
                fixtures = copy.deepcopy(self.fixtures)
                fixtures[kind].pop()
                with self.assertRaisesRegex(ValueError, "Independent fixture inventory changed"):
                    review.fixture_inventory(fixtures)
            with self.subTest(kind=kind, mutation="duplicate"):
                fixtures = copy.deepcopy(self.fixtures)
                fixtures[kind][-1] = copy.deepcopy(fixtures[kind][0])
                with self.assertRaisesRegex(ValueError, "Duplicate independent " + kind):
                    review.fixture_inventory(fixtures)

    def test_published_inventory_must_equal_the_actual_loaded_files(self):
        with tempfile.TemporaryDirectory(prefix="para9-inventory-control-") as folder:
            directory = Path(folder)
            for kind, filename in review.FIXTURE_FILES.items():
                (directory / filename).write_text(json.dumps(self.fixtures[kind], ensure_ascii=False))
            (directory / "fixture-counts.json").write_text(json.dumps({"literal": 78, "reverse": 118, "base": 64}))
            with self.assertRaisesRegex(ValueError, "Published fixture-counts.json differs"):
                review.load_fixtures(directory)

    def test_neighboring_para_rows_are_preserved_in_every_layer(self):
        for surah, ayah in ((7, 87), (8, 41)):
            for layer in range(3):
                with self.subTest(ref=f"{surah}:{ayah}", layer=layer):
                    layers = copy.deepcopy(self.layers)
                    row = (layers[surah][2]["verses"][str(ayah)] if layer == 2
                           else layers[surah][layer][ayah - 1])
                    row["teacherSummary"] += " बदला हुआ सार।"
                    with self.assertRaisesRegex(ValueError, "Outside Para 9 rows changed"):
                        review.scope_checks(review.ROOT, self.baseline, layers)

    def test_original_canonical_arabic_cannot_change(self):
        original = Path.read_bytes
        target = review.ROOT / "source-vault/tanzil/quran-uthmani.txt"
        changed = original(target) + b"\n"
        with mock.patch.object(Path, "read_bytes", lambda path: changed if path == target else original(path)):
            with self.assertRaisesRegex(ValueError, "Original canonical Arabic source changed"):
                review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_baseline_identity_and_supplied_snapshot_are_pinned(self):
        result = review.verify(baseline="HEAD")
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["errors"], ["This review's accepted baseline must remain pinned"])
        with tempfile.TemporaryDirectory(prefix="para9-baseline-control-") as folder:
            relative = review.paths(7)[0]
            target = Path(folder) / relative
            target.parent.mkdir(parents=True)
            target.write_bytes((review.ROOT / relative).read_bytes())
            baseline = review.Baseline(review.ROOT, review.BASELINE, folder)
            with self.assertRaisesRegex(ValueError, "Baseline snapshot differs from its pinned Git blob"):
                baseline.read(relative)


if __name__ == "__main__":
    unittest.main()
