#!/usr/bin/env python3
"""Negative controls for the actual Para 5 source/runtime/export gate.

Mutations are in memory only. Several controls recompile all three layers
consistently, proving that the literal fixtures catch plausible bad alignment
even when the generic schema and the production compiler both accept it.
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path
import sys
import unittest

import verify_content as content


class ContentGateTests(unittest.TestCase):
    root = content.ROOT

    @classmethod
    def setUpClass(cls):
        cls.build, cls.validator = content.helpers(cls.root)
        cls.canonical = cls.validator.canonical_words(cls.root)
        cls.layers = content.load_layers(cls.root)
        cls.before = content.baseline_layers(cls.root)

    def recompiled_mutation(self, ref, mutate):
        layers = copy.deepcopy(self.layers)
        row = layers["source"][ref]
        mutate(row)
        # These regression mistakes deliberately pass the general schema.
        self.validator.check_row(row, self.canonical)
        _, layers["runtime"][ref], layers["export"][ref] = content.compile_row(
            row, self.canonical, self.build)
        return layers

    @staticmethod
    def span(row, fragment):
        found = [span for clause in row["clauses"] for span in clause["hindi"] if span[1] == fragment]
        if len(found) != 1:
            raise AssertionError(f"mutation fragment is not unique: {fragment!r}")
        return found[0]

    def assert_rejected(self, layers, message):
        with self.assertRaisesRegex(content.VerificationError, message):
            content.validate_layers(layers, self.canonical, self.build, self.validator)

    def test_actual_scoped_gate(self):
        result = content.verify(root=self.root)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual((result["ayahCount"], result["wordCount"], result["wordCardCount"]), (124, 2579, 2579))
        self.assertEqual(result["outsideScopeAyahCount"], 52)

    def test_missing_shared_subject_rejected_after_coherent_rebuild(self):
        def mutate(row):
            del self.span(row, "हम ")[2]
        layers = self.recompiled_mutation("4:31", mutate)
        self.assert_rejected(layers, "4:31: literal owner fixture differs")

    def test_wrong_valid_neighbor_owner_rejected_after_coherent_rebuild(self):
        def mutate(row):
            self.span(row, "की ")[0] = 28
        layers = self.recompiled_mutation("4:128", mutate)
        # Word 27 remains covered by shared कामों, so schema coverage passes.
        self.assert_rejected(layers, "4:128: literal owner fixture differs")

    def test_false_individual_phrase_card_rejected_after_coherent_rebuild(self):
        def mutate(row):
            row["wordMeanings"]["34"].update(baseMeaning="भलाई", contextMeaning="भलाई")
        layers = self.recompiled_mutation("4:127", mutate)
        # Both runtime/export agree, but مِنْ alone must not mean भलाई.
        content.card_parity(layers["runtime"]["4:127"], layers["export"]["4:127"], "4:127", 40)
        self.assert_rejected(layers, "4:127: literal word-card fixture differs at word 34")

    def test_wrong_existing_continuation_word_rejected(self):
        def mutate(row):
            self.span(row, "हराम हैं, ")[2] = "Q:4:23:W:2"
        layers = self.recompiled_mutation("4:24", mutate)
        self.assert_rejected(layers, "4:24: literal owner fixture differs")

    def test_lexical_neutral_fallback_rejected(self):
        def mutate(row):
            del self.span(row, "हराम हैं, ")[2]
        layers = self.recompiled_mutation("4:24", mutate)
        self.assert_rejected(layers, "4:24: lexical Hindi has no owner")

    def test_missing_group_member_card_rejected(self):
        runtime = copy.deepcopy(self.layers["runtime"]["4:127"])
        for clause in runtime["clauses"]:
            if "34" in clause.get("wordMeanings", {}):
                del clause["wordMeanings"]["34"]
                break
        else:
            self.fail("fixture grouped member is missing before mutation")
        with self.assertRaisesRegex(content.VerificationError, "missing individual grouped word card 34"):
            content.card_parity(runtime, self.layers["export"]["4:127"], "4:127", 40)

    def test_runtime_export_card_context_divergence_rejected(self):
        export = copy.deepcopy(self.layers["export"]["4:90"])
        token = next(token for clause in export["clauses"] for token in clause["arTokens"] if token["id"] == "w27")
        token["contextMeaning"] += " — गलत कार्ड"
        with self.assertRaisesRegex(content.VerificationError, "runtime/export card parity differs at word 27"):
            content.card_parity(self.layers["runtime"]["4:90"], export, "4:90", len(self.canonical["4:90"]))

    def test_outside_scope_source_mutation_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers["source"]["4:23"]["teacherSummary"] += " बदला हुआ।"
        with self.assertRaisesRegex(content.VerificationError, "4:23: outside-scope source row changed"):
            content.check_preservation(layers, self.before)

    def test_stale_runtime_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers["source"]["4:31"]["teacherSummary"] += " इसे याद रखो।"
        self.assert_rejected(layers, "4:31: compiled source/runtime differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=content.ROOT)
    args, unittest_args = parser.parse_known_args()
    ContentGateTests.root = args.repo.resolve()
    unittest.main(argv=[sys.argv[0], *unittest_args], verbosity=2)


if __name__ == "__main__":
    main()
