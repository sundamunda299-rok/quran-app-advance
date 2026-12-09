#!/usr/bin/env python3
"""Mutation controls for Para 14's independently reviewed expectations.

Every defect is introduced in a detached object, a temporary checkout, or a
mocked read. The real source, generated assets, and review fixtures stay intact.
The mutations distinguish semantic errors from well-formed, consistent data.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("juz14_review_verify", HERE / "verify.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class Para14ReviewMutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.load_layers(lambda path: (review.ROOT / path).read_bytes())
        cls.fixtures = {
            kind: json.loads((HERE / f"{kind}-cases.json").read_text())
            for kind in review.FIXTURE_COUNTS
        }
        cls.connected = json.loads((HERE / "connected-continuation-cases.json").read_text())
        cls.baseline = review.Baseline(review.ROOT, review.SCOPE_BASELINE)
        sys.path.insert(0, str(review.ROOT / "tools"))
        import validate_easy_hindi as validator
        cls.canonical = validator.canonical_words(review.ROOT)

    def failures(self, layers):
        return review.fixture_checks(review.all_views(layers), self.fixtures)["failures"]

    def regenerate_ayah(self, layers, surah, number):
        """Use the actual builder so semantic mutants have consistent layers."""
        import build_easy_hindi as builder
        import validate_easy_hindi as validator
        from easy_hindi_clauses import refine
        from easy_hindi_notes import enrich

        row = layers[surah][0][number - 1]
        words = self.canonical[f"{surah}:{number}"]
        validator.check_row(row, self.canonical)
        refined = enrich(refine(copy.deepcopy(row)), words)
        validator.check_row(refined, self.canonical)
        layers[surah][1][number - 1] = builder.expanded(refined, words)
        layers[surah][2]["verses"][str(number)] = {
            "fullAyahEasy": refined["fullAyahEasy"],
            "teacherSummary": refined["teacherSummary"],
            "wordCount": len(words),
            "clauses": [builder.runtime_clause(clause, refined.get("wordMeanings", {}), words)
                        for clause in refined["clauses"]],
        }

    def temporary_inputs(self, root, layers):
        # Verifier mutations fail before the preservation check. Only the six
        # scoped data files need copies; tools and immutable Arabic are read-only.
        (root / "tools").symlink_to(review.ROOT / "tools", target_is_directory=True)
        arabic = root / "source-vault/tanzil"
        arabic.parent.mkdir(parents=True, exist_ok=True)
        arabic.symlink_to(review.ROOT / "source-vault/tanzil", target_is_directory=True)
        for surah in review.LIMITS:
            for relative, payload in zip(review.paths(surah), layers[surah]):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(payload, ensure_ascii=False))

    def test_current_data_and_historical_defects_are_distinguished(self):
        result = review.verify()
        self.assertEqual(result["status"], "passed", result)
        self.assertEqual(result["errors"], [], result)
        self.assertEqual((result["counts"]["ayahs"], result["counts"]["cardsPassed"]),
                         (227, 2499), result)
        self.assertEqual(result["continuationFragments"], 7, result)
        self.assertEqual(result["neutralLexicalFragments"], 0, result)
        self.assertEqual(review.FIXTURE_COUNTS,
                         {"literal": 107, "reverse": 93, "note": 68,
                          "negative": 14, "continuation": 7, "neutral": 0})
        self.assertEqual(result["negativeControl"]["baseline"], review.BASELINE)
        self.assertTrue(result["negativeControl"]["restrictionOwnerCaught"], result)
        self.assertTrue({"literal", "reverse", "note", "continuation"}
                        <= set(result["negativeControl"]["failuresByKind"]), result)

    def test_regenerated_restriction_on_wrong_phrase_is_rejected(self):
        # In 16:92 innama restricts the testing assertion (बस), not its means
        # (इसके ज़रिए). Swap two valid owners and regenerate every layer: counts,
        # JSON shape, paragraph text and source/export consistency still hold.
        layers = copy.deepcopy(self.layers)
        row = layers[16][0][91]
        changed = []
        for clause in row["clauses"]:
            for segment in clause["hindi"]:
                if segment[0] in (21, 24):
                    changed.append((segment[0], segment[1].strip()))
                    segment[0] = 24 if segment[0] == 21 else 21
        self.assertEqual(set(changed), {(21, "बस"), (24, "इसके ज़रिए")})
        self.regenerate_ayah(layers, 16, 92)
        with tempfile.TemporaryDirectory(prefix="juz14-restriction-") as folder:
            root = Path(folder)
            self.temporary_inputs(root, layers)
            result = review.verify(root=root, fixtures_dir=HERE, negative_control=False)
        self.assertEqual(result["counts"]["cardsPassed"], 2499, result)
        self.assertEqual(result["errors"], ["Independent selection/card cases failed"], result)
        self.assertTrue(any(f["kind"] == "literal" and f["ref"] == "16:92"
                            and f["word"] == 21
                            for f in result["independentCases"]["failures"]), result)

    def test_reverse_primary_cannot_hide_behind_identical_forward_owners(self):
        layers = copy.deepcopy(self.layers)
        verse = layers[16][2]["verses"]["48"]
        segment = next(s for c in verse["clauses"] for s in c["hindi"]
                       if s[1].strip() == "चीज़ों")
        self.assertEqual(segment, [8, "चीज़ों ", [4]])
        segment[0], segment[2] = 4, [8]
        before = review.all_views(self.layers)["16:48"]
        after = review.all_views(layers)["16:48"]
        for word in (4, 8):
            self.assertEqual(review.selected_offsets(before, word),
                             review.selected_offsets(after, word))
        failures = self.failures(layers)
        self.assertTrue(any(f["kind"] == "reverse" and f["ref"] == "16:48"
                            and f["word"] == 8 for f in failures), failures)
        self.assertFalse(any(f["kind"] == "literal" and f["ref"] == "16:48"
                             for f in failures), failures)

    def test_object_continuation_cannot_point_to_the_sending_verb(self):
        layers = copy.deepcopy(self.layers)
        verse = layers[16][2]["verses"]["44"]
        segment = next(s for c in verse["clauses"] for s in c["hindi"]
                       if len(s) == 3 and s[2] == "Q:16:43:W:6")
        self.assertEqual(segment[:2], [0, "उन्हें "])
        segment[2] = "Q:16:43:W:2"  # A valid earlier word, but it has no object suffix.
        failures = self.failures(layers)
        self.assertTrue(any(f["kind"] == "continuation" and f["ref"] == "16:44"
                            for f in failures), failures)
        connected = review.connected_checks(review.all_views(layers), self.connected)
        failed_sources = {f["source"] for f in connected["failures"]}
        self.assertTrue({"Q:16:43:W:2", "Q:16:43:W:6"} <= failed_sources, connected)

    def test_correct_highlight_does_not_excuse_an_incomplete_life_giving_card(self):
        layers = copy.deepcopy(self.layers)
        verse = layers[16][2]["verses"]["97"]
        link = next(link for c in verse["clauses"] for link in c["links"]
                    if link[0] == 10)
        self.assertEqual(link[4], "तो हम उसे ज़रूर ज़िंदगी देंगे")
        link[4] = "तो हम उसे ज़रूर देंगे"
        failures = self.failures(layers)
        self.assertTrue(any(f["kind"] == "note" and f["ref"] == "16:97"
                            and f["word"] == 10 for f in failures), failures)
        self.assertFalse(any(f["kind"] in ("literal", "reverse") and f["ref"] == "16:97"
                             for f in failures), failures)

    def test_stale_expanded_export_fails_before_semantic_cases(self):
        layers = copy.deepcopy(self.layers)
        layers[16][1][96]["teacherSummary"] += " बदला हुआ सार।"
        with tempfile.TemporaryDirectory(prefix="juz14-stale-export-") as folder:
            root = Path(folder)
            self.temporary_inputs(root, layers)
            result = review.verify(root=root, fixtures_dir=HERE, negative_control=False)
        self.assertEqual(result["status"], "failed", result)
        self.assertTrue(any("16:97: expanded data is stale" in error
                            for error in result["errors"]), result)
        self.assertNotIn("independentCases", result)

    def test_scope_guard_rejects_arabic_and_neighbor_surah_changes(self):
        original_read = Path.read_bytes
        mutations = (
            ("source-vault/tanzil/quran-uthmani.txt", "Original Arabic source changed"),
            ("source-vault/easy-hindi/surah-017.json", "Out-of-scope file changed"),
        )
        for relative, message in mutations:
            with self.subTest(file=relative):
                target = review.ROOT / relative
                altered = original_read(target) + b"\n"
                with mock.patch.object(Path, "read_bytes",
                                       lambda path: altered if path == target else original_read(path)):
                    with self.assertRaisesRegex(ValueError, message):
                        review.scope_checks(review.ROOT, self.baseline, self.layers)

    def test_losing_vocative_clause_boundary_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        row = layers[15][0][35]
        self.assertTrue(row["clauses"][0]["keepTogether"])
        del row["clauses"][0]["keepTogether"]
        self.regenerate_ayah(layers, 15, 36)
        packed = layers[15][2]["verses"]["36"]
        self.assertEqual(len(packed["clauses"]), 2)
        # The integrating agent supplies the clause oracle alongside verify.py.
        cases = json.loads((HERE / "clause-cases.json").read_text())
        result = review.clause_checks(layers, cases)
        self.assertTrue(any(f["ref"] == "15:36" for f in result["failures"]), result)


if __name__ == "__main__":
    unittest.main()
