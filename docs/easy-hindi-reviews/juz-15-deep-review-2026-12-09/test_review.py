#!/usr/bin/env python3
"""Mutation controls for the independent Para 15 content verifier.

All mutations happen in detached objects or temporary files. They deliberately
preserve normal structural constraints where possible, so the literal cases
must catch wrong meaning ownership rather than merely malformed JSON.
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
SPEC = importlib.util.spec_from_file_location("juz15_verify", HERE / "verify.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class ReviewMutations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.load_layers(lambda p: (review.ROOT / p).read_bytes())
        cls.fixtures = {kind: json.loads((HERE / f"{kind}-cases.json").read_text())
                        for kind in review.FIXTURE_COUNTS}
        cls.connected = json.loads((HERE / "connected-continuation-cases.json").read_text())
        cls.scope_baseline = review.Baseline(review.ROOT, review.SCOPE_BASELINE)
        cls.historical_baseline = review.Baseline(review.ROOT, review.BASELINE)

    def failed_cases(self, layers):
        return review.fixture_checks(review.all_views(layers), self.fixtures)["failures"]

    def test_reviewed_data_and_historical_negative_control(self):
        result = review.verify()
        self.assertEqual(result["status"], "passed", result)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["counts"]["cardsPassed"], 2684)
        self.assertEqual(result["baseline"], review.SCOPE_BASELINE)
        self.assertEqual(result["negativeControl"]["baseline"], review.BASELINE)
        self.assertNotEqual(result["baseline"], result["negativeControl"]["baseline"])
        self.assertEqual(result["negativeControl"]["missingRestrictionOwnerCaught"], True)
        self.assertEqual(set(result["negativeControl"]["failuresByKind"]),
                         {"literal", "reverse", "note", "neutral", "continuation"})

    def test_reverse_primary_cannot_hide_behind_identical_forward_owners(self):
        layers = copy.deepcopy(self.layers)
        clause = layers[18][2]["verses"]["56"]["clauses"][0]
        segment = next(s for s in clause["hindi"] if s[1].strip() == "सिर्फ़")
        self.assertEqual(segment, [4, "सिर्फ़ ", [1]])
        segment[0], segment[2] = 1, [4]
        failures = self.failed_cases(layers)
        self.assertTrue(any(f["kind"] == "reverse" and f["ref"] == "18:56"
                            and f["word"] == 4 for f in failures), failures)
        self.assertFalse(any(f["kind"] == "literal" and f["ref"] == "18:56"
                             for f in failures), failures)

    def test_continuation_cannot_switch_verb_to_book(self):
        layers = copy.deepcopy(self.layers)
        clause = layers[18][2]["verses"]["2"]["clauses"][0]
        segment = next(s for s in clause["hindi"]
                       if len(s) == 3 and s[2] == "Q:18:1:W:4")
        segment[2] = "Q:18:1:W:7"
        failures = self.failed_cases(layers)
        self.assertTrue(any(f["kind"] == "continuation" and f["ref"] == "18:2"
                            for f in failures), failures)

    def test_supplied_speech_cannot_become_emphasis_word(self):
        layers = copy.deepcopy(self.layers)
        verse = layers[18][2]["verses"]["48"]
        segment = next(s for c in verse["clauses"] for s in c["hindi"]
                       if s[1].startswith("उनसे कहा जाएगा"))
        segment[0] = 5
        failures = self.failed_cases(layers)
        self.assertTrue(any(f["kind"] == "neutral" and f["ref"] == "18:48"
                            for f in failures), failures)

    def test_connected_revelation_cannot_swap_source_verb_and_book(self):
        layers = copy.deepcopy(self.layers)
        for clause in layers[18][2]["verses"]["1"]["clauses"]:
            for segment in clause["hindi"]:
                if segment[0] in (4, 7):
                    segment[0] = 7 if segment[0] == 4 else 4
        result = review.connected_checks(review.all_views(layers), self.connected)
        failed = {failure["source"] for failure in result["failures"]}
        self.assertIn("Q:18:1:W:4", failed, result)
        self.assertIn("Q:18:1:W:7", failed, result)

    def test_connected_cases_must_cover_second_child_ayah(self):
        cases = copy.deepcopy(self.connected)
        case = next(c for c in cases if c["sourceRef"] == "18:1" and c["sourceWord"] == 4)
        case["children"] = [child for child in case["children"] if child["ref"] != "18:4"]
        result = review.connected_checks(review.all_views(self.layers), cases)
        self.assertTrue(any(f["source"] == "complete continuation inventory"
                            for f in result["failures"]), result)

    def test_correct_target_does_not_excuse_wrong_card(self):
        layers = copy.deepcopy(self.layers)
        verse = layers[18][2]["verses"]["74"]
        link = next(link for c in verse["clauses"] for link in c["links"]
                    if link[0] == 9)
        link[4] = "बेगुनाह को"
        failures = self.failed_cases(layers)
        self.assertTrue(any(f["kind"] == "note" and f["ref"] == "18:74"
                            and f["word"] == 9 for f in failures), failures)
        self.assertFalse(any(f["kind"] in ("literal", "reverse")
                             and f["ref"] == "18:74" for f in failures), failures)

    def temporary_inputs(self, root, layers):
        # Only six data files are needed before the semantic checks. Tools and
        # immutable Arabic are read through symlinks; neither is modified.
        (root / "tools").symlink_to(review.ROOT / "tools", target_is_directory=True)
        arabic = root / "source-vault/tanzil"
        arabic.parent.mkdir(parents=True, exist_ok=True)
        arabic.symlink_to(review.ROOT / "source-vault/tanzil", target_is_directory=True)
        for surah in review.LIMITS:
            for path, payload in zip(review.paths(surah), layers[surah]):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(payload, ensure_ascii=False))

    def test_consistently_regenerated_missing_owner_still_fails(self):
        # The historical missing owner is structurally legal: w1 still owns
        # "और". Rebuilding all three layers must not make that defect pass.
        layers = copy.deepcopy(self.layers)
        row = layers[18][0][55]
        segment = next(s for c in row["clauses"] for s in c["hindi"]
                       if s[1].strip() == "सिर्फ़")
        self.assertEqual(segment[2], [1])
        del segment[2]
        import sys
        sys.path.insert(0, str(review.ROOT / "tools"))
        import build_easy_hindi as builder
        import validate_easy_hindi as validator
        from easy_hindi_clauses import refine
        from easy_hindi_notes import enrich
        words = validator.canonical_words(review.ROOT)["18:56"]
        refined = enrich(refine(copy.deepcopy(row)), words)
        layers[18][1][55] = builder.expanded(refined, words)
        layers[18][2]["verses"]["56"] = {
            "fullAyahEasy": refined["fullAyahEasy"],
            "teacherSummary": refined["teacherSummary"], "wordCount": len(words),
            "clauses": [builder.runtime_clause(c, refined.get("wordMeanings", {}), words)
                        for c in refined["clauses"]]}
        with tempfile.TemporaryDirectory(prefix="juz15-missing-owner-") as folder:
            root = Path(folder)
            self.temporary_inputs(root, layers)
            result = review.verify(root=root, fixtures_dir=HERE, negative_control=False)
        self.assertEqual(result["counts"]["cardsPassed"], 2684, result)
        self.assertEqual(result["errors"], ["Independent selection/card cases failed"], result)
        self.assertTrue(any(f["kind"] == "literal" and f["ref"] == "18:56"
                            and f["word"] == 1 for f in result["independentCases"]["failures"]), result)

    def test_stale_generated_data_fails_before_publication(self):
        layers = copy.deepcopy(self.layers)
        layers[18][1][0]["teacherSummary"] += " बदला हुआ सार।"
        with tempfile.TemporaryDirectory(prefix="juz15-stale-export-") as folder:
            root = Path(folder)
            self.temporary_inputs(root, layers)
            result = review.verify(root=root, fixtures_dir=HERE, negative_control=False)
        self.assertEqual(result["status"], "failed", result)
        self.assertTrue(any("18:1: expanded data is stale" in error for error in result["errors"]), result)

    def test_missing_outside_surah_cannot_disappear_from_glob(self):
        with tempfile.TemporaryDirectory(prefix="juz15-outside-inventory-") as folder:
            root = Path(folder)
            target = root / "source-vault/easy-hindi"
            target.mkdir(parents=True)
            for surah in range(2, 115):
                if surah != 19:
                    (target / f"surah-{surah:03}.json").touch()
            with self.assertRaisesRegex(ValueError, "Surah file inventory changed"):
                review.scope_checks(root, None, self.layers)

    def test_accepted_para_sixteen_tail_cannot_roll_back(self):
        for index, relative in enumerate(review.paths(18)):
            with self.subTest(layer=relative):
                layers = copy.deepcopy(self.layers)
                old = json.loads(self.historical_baseline.read(relative))
                if index == 2:
                    for number in range(75, 111):
                        layers[18][index]["verses"][str(number)] = old["verses"][str(number)]
                else:
                    layers[18][index][74:] = old[74:]
                with self.assertRaisesRegex(ValueError, "Para16 rows18:75–110 changed"):
                    review.scope_checks(review.ROOT, self.scope_baseline, layers)

        # A merge must also retain the authored tail's original row bytes.
        relative = review.paths(18)[0]
        target = review.ROOT / relative
        lines = target.read_bytes().splitlines(keepends=True)
        lines[75] = b" " + lines[75]
        changed = b"".join(lines)
        original_read = Path.read_bytes
        with mock.patch.object(Path, "read_bytes", lambda path: changed if path == target else original_read(path)):
            with self.assertRaisesRegex(ValueError, "Para16 authored tail bytes18:75–110 changed"):
                review.scope_checks(review.ROOT, self.scope_baseline, self.layers)

    def test_accepted_maryam_and_taha_files_cannot_roll_back(self):
        original_read = Path.read_bytes
        for surah in (19, 20):
            for relative in review.paths(surah):
                with self.subTest(file=relative):
                    target = review.ROOT / relative
                    old = self.historical_baseline.read(relative)
                    self.assertNotEqual(old, original_read(target))
                    with mock.patch.object(Path, "read_bytes", lambda path: old if path == target else original_read(path)):
                        with self.assertRaisesRegex(ValueError, "Out-of-scope file changed"):
                            review.scope_checks(review.ROOT, self.scope_baseline, self.layers)


if __name__ == "__main__":
    unittest.main()
