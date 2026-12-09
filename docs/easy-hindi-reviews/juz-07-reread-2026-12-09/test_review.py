#!/usr/bin/env python3
"""Negative controls for the actual Para 7 content and independent oracles."""
import copy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify as audit


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = audit.load()
        cls.before = audit.load(baseline=True)
        cls.helper = audit.helpers()
        cls.validator = audit.module("para7_test_validator", audit.ROOT / "tools/validate_easy_hindi.py")
        cls.canonical = cls.validator.canonical_words(audit.ROOT)
        cls.views, cls.counts = audit.content_checks(cls.layers, cls.canonical, cls.helper)
        cls.fixtures = {kind: json.loads((HERE / name).read_text())
                        for kind, name in audit.FIXTURE_FILES.items()}

    def test_current_complete_audit_passes(self):
        self.assertEqual(audit.verify()["status"], "PASS")

    def test_accepted_predecessor_exposes_the_corrected_defects(self):
        old = {ref: self.helper.verse_view(self.before[int(ref.split(":")[0])][2]["verses"][ref.split(":")[1]])
               for ref in audit.refs()}
        failures = self.helper.fixture_checks(old, self.fixtures)["failures"]
        failed_refs = {case["ref"] for case in failures}
        self.assertTrue({"5:89", "5:94", "6:14", "6:32", "6:50", "6:72", "6:106"} <= failed_refs)

    def test_neighboring_good_word_cannot_join_bad_word_selection(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views["5:100"]["spans"] if "अच्छी" in s["text"])
        self.assertNotIn(4, span["owners"])
        span["owners"].add(4)
        failures = self.helper.fixture_checks(views, self.fixtures)["failures"]
        self.assertTrue(any(c["ref"] == "5:100" and c["kind"] == "literal" for c in failures))

    def test_shared_belief_case_cannot_be_dropped(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views["5:84"]["spans"] if s["text"].strip() == "पर")
        self.assertIn(6, span["owners"])
        span["owners"].remove(6)
        failures = self.helper.fixture_checks(views, self.fixtures)["failures"]
        self.assertTrue(any(c["ref"] == "5:84" and c["kind"] == "literal" for c in failures))

    def test_reverse_primary_is_not_replaced_by_an_additional_owner(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views["5:84"]["spans"] if s["text"].strip() == "पर")
        self.assertEqual(span["primary"], [5])
        self.assertIn(6, span["owners"])
        span["primary"] = [6]
        failures = self.helper.fixture_checks(views, self.fixtures)["failures"]
        self.assertTrue(any(c["ref"] == "5:84" and c["kind"] == "reverse" for c in failures))

    def test_runtime_cannot_reintroduce_a_borrowed_neighbor_noun(self):
        changed = copy.deepcopy(self.layers)
        card = next(l for c in changed[6][2]["verses"]["3"]["clauses"] for l in c["links"] if l[0] == 5)
        card[2] = "और ज़मीन में"
        with self.assertRaisesRegex(ValueError, "Runtime/export word card differs"):
            audit.content_checks(changed, self.canonical, self.helper)

    def test_primary_and_shared_export_runtime_owners_must_match(self):
        changed = copy.deepcopy(self.layers)
        token = next(t for c in changed[5][1][83]["clauses"] for t in c["hiTokens"] if t["text"].strip() == "पर")
        self.assertIn("w6", token["sharedLinkIds"])
        token["sharedLinkIds"] = []
        with self.assertRaisesRegex(ValueError, "Shared Hindi owners differ"):
            audit.content_checks(changed, self.canonical, self.helper)

    def test_canonical_arabic_is_not_editable_by_this_review(self):
        changed = copy.deepcopy(self.layers)
        changed[6][1][0]["clauses"][0]["arTokens"][0]["text"] += "ا"
        with self.assertRaisesRegex(ValueError, "Canonical Arabic altered"):
            audit.content_checks(changed, self.canonical, self.helper)

    def test_para_six_neighbor_is_immutable(self):
        changed = copy.deepcopy(self.layers)
        changed[5][0][80]["teacherSummary"] += " बदलाव"
        with self.assertRaisesRegex(ValueError, "Out-of-scope change"):
            audit.scope_checks(self.before, changed)

    def test_para_eight_neighbor_is_immutable(self):
        changed = copy.deepcopy(self.layers)
        changed[6][2]["verses"]["111"]["teacherSummary"] += " बदलाव"
        with self.assertRaisesRegex(ValueError, "Out-of-scope change"):
            audit.scope_checks(self.before, changed)

    def test_final_reading_hash_rejects_later_unreviewed_wording(self):
        changed = copy.deepcopy(self.layers)
        changed[6][0][18]["teacherSummary"] += " बदलाव"
        with self.assertRaisesRegex(ValueError, "Source changed after the final rereading"):
            audit.reading_checks(audit.ROOT, changed, self.canonical)

    def test_ambiguous_substring_anchor_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Text must occur exactly once"):
            self.helper.expected_offsets(self.views["6:14"], {"anchor": "हरगिज़ न होना", "text": "न"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
