#!/usr/bin/env python3
"""Corruption regressions for retained and combined Para 5/6 reverse overlays.

All mutations are in memory or an isolated temporary directory. Production
content, native-reader fixtures and preserved historical receipts stay intact.
"""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import verify


ROOT = Path(__file__).resolve().parents[3]
SOURCE = "source-vault/easy-hindi/surah-004.json"
RUNTIME = "app/src/main/assets/easy-hindi/004.json"


def current_before_para4(path):
    four = verify.para4_identity_overlay(ROOT)
    five = verify.para5_identity_overlay(ROOT)
    six = verify.para6_overlay(ROOT)
    combined = verify.para5_para6_identity(ROOT, five, six)
    integration = verify.para4_para6_identity(ROOT, four, six, combined)
    return verify.restore_para4_before_combined_para5_para6(
        verify.before_para5_context_followup(ROOT, path), path, four, six, integration)


def compact(row):
    return json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()


def altered_row(data, ref):
    row = next(row for row in json.loads(data) if row["ref"] == ref)
    original = compact(row)
    row["fullAyahEasy"] += " परीक्षण में बदला गया अर्थ।"
    assert data.count(original) == 1
    return data.replace(original, compact(row), 1)


class ParaSixOverlayChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = verify.para6_overlay(ROOT)
        five = verify.para5_identity_overlay(ROOT)
        combined = verify.para5_para6_identity(ROOT, five, cls.files)
        cls.para6_parent = {}
        for path, item in cls.files.items():
            data = current_before_para4(path)
            if path in combined:
                five_on_six = {path: {**five[path],
                                      "afterFileSha256": combined[path]["currentFileSha256"],
                                      "beforeFileSha256": item["currentFileSha256"]}}
                data = verify.restore_before_para5_word_review(data, path, five_on_six)
            cls.para6_parent[path] = data

    def altered_source(self, ref):
        return altered_row(self.para6_parent[SOURCE], ref)

    def test_retained_six_file_delta_restores_frozen_baseline(self):
        expected_counts = {
            "source-vault/easy-hindi/surah-004.json": 25,
            "data/easy-hindi/004.json": 23,
            "app/src/main/assets/easy-hindi/004.json": 25,
            "source-vault/easy-hindi/surah-005.json": 56,
            "data/easy-hindi/005.json": 55,
            "app/src/main/assets/easy-hindi/005.json": 56,
        }
        self.assertEqual(set(self.files), set(expected_counts))
        for path, count in expected_counts.items():
            with self.subTest(path=path):
                self.assertEqual(len(self.files[path]["changedRows"]), count)
                current = self.para6_parent[path]
                restored = verify.restore_earlier_para6_rows(current, path, self.files)
                self.assertNotEqual(restored, current)
                self.assertEqual(verify.sha(restored), self.files[path]["baselineFileSha256"])

    def test_changed_row_requires_both_exact_file_and_after_row_hash(self):
        altered = self.altered_source("4:148")
        with self.assertRaisesRegex(ValueError, "Current fresh Para 6 file"):
            verify.restore_earlier_para6_rows(altered, SOURCE, self.files)
        files = copy.deepcopy(self.files)
        files[SOURCE]["currentFileSha256"] = verify.sha(altered)
        with self.assertRaisesRegex(ValueError, "Current fresh Para 6 row"):
            verify.restore_earlier_para6_rows(altered, SOURCE, files)

    def test_outside_scope_row_remains_protected_by_complete_baseline_hash(self):
        altered = self.altered_source("4:1")
        files = copy.deepcopy(self.files)
        files[SOURCE]["currentFileSha256"] = verify.sha(altered)
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            verify.restore_earlier_para6_rows(altered, SOURCE, files)

    def test_runtime_envelope_remains_protected(self):
        current = self.para6_parent[RUNTIME]
        self.assertTrue(current.startswith(b'{"'))
        altered = current.replace(b'{"', b'{"auditCorruption":true,"', 1)
        files = copy.deepcopy(self.files)
        files[RUNTIME]["currentFileSha256"] = verify.sha(altered)
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            verify.restore_earlier_para6_rows(altered, RUNTIME, files)

    def test_before_row_cannot_be_substituted_even_with_revised_row_hash(self):
        current = self.para6_parent[SOURCE]
        files = copy.deepcopy(self.files)
        entry = next(row for row in files[SOURCE]["changedRows"] if row["ref"] == "4:148")
        entry["before"]["fullAyahEasy"] += " गलत पुराना पाठ।"
        with self.assertRaisesRegex(ValueError, "Historical fresh Para 6 row"):
            verify.restore_earlier_para6_rows(current, SOURCE, files)
        entry["beforeSha256"] = verify.sha(compact(entry["before"]))
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            verify.restore_earlier_para6_rows(current, SOURCE, files)

    def test_omitted_delta_cannot_hide_a_changed_row(self):
        files = copy.deepcopy(self.files)
        files[SOURCE]["changedRows"] = [row for row in files[SOURCE]["changedRows"]
                                         if row["ref"] != "4:148"]
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            verify.restore_earlier_para6_rows(self.para6_parent[SOURCE], SOURCE, files)

    def test_duplicate_and_outside_scope_delta_are_rejected(self):
        for corruption in ("duplicate", "outside-scope"):
            files = copy.deepcopy(self.files)
            entries = files[SOURCE]["changedRows"]
            if corruption == "duplicate":
                entries.append(copy.deepcopy(entries[0]))
            else:
                entries[0]["ref"] = "4:147"
            with self.subTest(corruption=corruption), self.assertRaisesRegex(
                    ValueError, "Ordered in-scope fresh Para 6 delta"):
                verify.restore_earlier_para6_rows(self.para6_parent[SOURCE], SOURCE, files)

    def test_tampered_archive_is_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory(prefix="juz6-overlay-check-") as temp:
            repo = Path(temp)
            archive = repo / verify.PARA6_OVERLAY
            archive.parent.mkdir(parents=True)
            archive.write_bytes((ROOT / verify.PARA6_OVERLAY).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned fresh Para 6 reverse overlay"):
                verify.para6_overlay(repo)

    def test_unrelated_surah_six_is_not_rewritten(self):
        path = "source-vault/easy-hindi/surah-006.json"
        current = current_before_para4(path)
        self.assertEqual(verify.restore_earlier_para6_rows(current, path, self.files), current)


class CombinedParaFiveSixChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.five = verify.para5_identity_overlay(ROOT)
        cls.six = verify.para6_overlay(ROOT)
        cls.combined = verify.para5_para6_identity(ROOT, cls.five, cls.six)

    def restore(self, data, path=SOURCE, five=None, six=None, combined=None):
        return verify.restore_combined_para5_para6_rows(
            data, path, self.five if five is None else five,
            self.six if six is None else six, self.combined if combined is None else combined)

    def test_both_orders_preserve_exact_parent_pins_and_common_baseline(self):
        for path, item in self.combined.items():
            with self.subTest(path=path):
                self.assertEqual(item["para5FileSha256"], self.five[path]["afterFileSha256"])
                self.assertEqual(item["para6FileSha256"], self.six[path]["currentFileSha256"])
                restored = self.restore(current_before_para4(path), path)
                self.assertEqual(verify.sha(restored), self.five[path]["beforeFileSha256"])
                self.assertEqual(verify.sha(restored), self.six[path]["baselineFileSha256"])

    def test_altered_para5_para6_and_outside_rows_remain_rejected(self):
        current = current_before_para4(SOURCE)
        for ref, problem in (("4:24", "Exact pre-audit Para 6 file"),
                             ("4:148", "Current fresh Para 6 row"),
                             ("4:1", "Exact pre-audit Para 6 file")):
            altered = altered_row(current, ref)
            with self.subTest(ref=ref):
                with self.assertRaisesRegex(ValueError, "Current combined Para 5 and Para 6 file"):
                    self.restore(altered)
                combined = copy.deepcopy(self.combined)
                combined[SOURCE]["currentFileSha256"] = verify.sha(altered)
                with self.assertRaisesRegex(ValueError, problem):
                    self.restore(altered, combined=combined)

    def test_missing_para5_delta_cannot_be_hidden_by_the_integration(self):
        five = copy.deepcopy(self.five)
        five[SOURCE]["changedRows"] = [row for row in five[SOURCE]["changedRows"] if row["ref"] != "4:24"]
        with self.assertRaisesRegex(ValueError, "Only recorded Para 5 rows changed"):
            self.restore(current_before_para4(SOURCE), five=five)

    def test_missing_para6_delta_cannot_be_hidden_by_the_integration(self):
        six = copy.deepcopy(self.six)
        six[SOURCE]["changedRows"] = [row for row in six[SOURCE]["changedRows"] if row["ref"] != "4:148"]
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            self.restore(current_before_para4(SOURCE), six=six)

    def test_duplicate_and_outside_scope_para6_delta_stay_rejected(self):
        for corruption in ("duplicate", "outside-scope"):
            six = copy.deepcopy(self.six)
            entries = six[SOURCE]["changedRows"]
            if corruption == "duplicate":
                entries.append(copy.deepcopy(entries[0]))
            else:
                entries[0]["ref"] = "4:147"
            with self.subTest(corruption=corruption), self.assertRaisesRegex(
                    ValueError, "Ordered in-scope fresh Para 6 delta"):
                self.restore(current_before_para4(SOURCE), six=six)

    def test_runtime_envelope_drift_is_not_an_authorized_merge_change(self):
        current = current_before_para4(RUNTIME)
        altered = current.replace(b'{"', b'{"auditCorruption":true,"', 1)
        combined = copy.deepcopy(self.combined)
        combined[RUNTIME]["currentFileSha256"] = verify.sha(altered)
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            self.restore(altered, RUNTIME, combined=combined)

    def test_each_original_parent_file_pin_is_still_enforced(self):
        for field, problem in (("para5FileSha256", "Exact pre-audit Para 6 file"),
                               ("para6FileSha256", "Only recorded Para 5 rows changed")):
            combined = copy.deepcopy(self.combined)
            combined[SOURCE][field] = "0" * 64
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, problem):
                self.restore(current_before_para4(SOURCE), combined=combined)

    def test_tampered_combined_identity_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="juz56-identity-check-") as temp:
            repo = Path(temp)
            identity = repo / verify.PARA5_PARA6_IDENTITY
            identity.parent.mkdir(parents=True)
            identity.write_bytes((ROOT / verify.PARA5_PARA6_IDENTITY).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned combined Para 5 and Para 6 identity"):
                verify.para5_para6_identity(repo, self.five, self.six)

    def test_tampered_upstream_para5_archive_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="juz56-para5-check-") as temp:
            repo = Path(temp)
            archive = repo / verify.PARA5_DIR / "retained-para6-identity.json.gz"
            archive.parent.mkdir(parents=True)
            archive.write_bytes((ROOT / verify.PARA5_DIR / archive.name).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned later Para 5 identity receipt"):
                verify.para5_identity_overlay(repo)


class CombinedParaFourSixChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.four = verify.para4_identity_overlay(ROOT)
        cls.five = verify.para5_identity_overlay(ROOT)
        cls.six = verify.para6_overlay(ROOT)
        cls.combined = verify.para5_para6_identity(ROOT, cls.five, cls.six)
        cls.integration = verify.para4_para6_identity(ROOT, cls.four, cls.six, cls.combined)

    def restore(self, raw, path=SOURCE, four=None, six=None, integration=None):
        return verify.restore_para4_before_combined_para5_para6(
            raw, path, self.four if four is None else four,
            self.six if six is None else six, self.integration if integration is None else integration)

    def test_both_reviewed_parents_and_original_archives_remain_pinned(self):
        for path, item in self.integration.items():
            with self.subTest(path=path):
                upstream = self.restore(verify.before_para5_context_followup(ROOT, path), path)
                self.assertEqual(verify.sha(upstream), self.combined[path]["currentFileSha256"])
                baseline = verify.restore_combined_para5_para6_rows(
                    upstream, path, self.five, self.six, self.combined)
                self.assertEqual(verify.sha(baseline), self.five[path]["beforeFileSha256"])

    def test_changed_and_untouched_rows_cannot_be_hidden_by_a_new_file_digest(self):
        current = verify.before_para5_context_followup(ROOT, SOURCE)
        for ref in ("4:1", "4:24", "4:148"):
            altered = altered_row(current, ref)
            with self.subTest(ref=ref):
                with self.assertRaisesRegex(ValueError, "Current combined Para 4 and Para 6 file"):
                    self.restore(altered)
                integration = copy.deepcopy(self.integration)
                integration[SOURCE]["currentFileSha256"] = verify.sha(altered)
                with self.assertRaises(ValueError):
                    self.restore(altered, integration=integration)

    def test_missing_four_or_six_delta_remains_rejected(self):
        current = verify.before_para5_context_followup(ROOT, SOURCE)
        for branch in ("four", "six"):
            archive = copy.deepcopy(self.four if branch == "four" else self.six)
            archive[SOURCE]["changedRows"].pop(0)
            with self.subTest(branch=branch), self.assertRaises(ValueError):
                self.restore(current, **{branch: archive})

    def test_original_before_and_after_row_pins_remain_enforced(self):
        current = verify.before_para5_context_followup(ROOT, SOURCE)
        for branch in ("four", "six"):
            for field in ("beforeSha256", "afterSha256"):
                archive = copy.deepcopy(self.four if branch == "four" else self.six)
                archive[SOURCE]["changedRows"][0][field] = "0" * 64
                with self.subTest(branch=branch, field=field), self.assertRaises(ValueError):
                    self.restore(current, **{branch: archive})

    def test_all_parent_file_pins_remain_enforced(self):
        current = verify.before_para5_context_followup(ROOT, SOURCE)
        for field in ("para4FileSha256", "para5FileSha256", "para5Para6FileSha256"):
            integration = copy.deepcopy(self.integration)
            integration[SOURCE][field] = "0" * 64
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.restore(current, integration=integration)

    def test_runtime_envelope_and_trailing_bytes_remain_protected(self):
        current = verify.before_para5_context_followup(ROOT, RUNTIME)
        for altered in (current + b" ", current.replace(b'{"', b'{"auditCorruption":true,"', 1)):
            json.loads(altered)  # Exercise valid envelope drift, not malformed JSON.
            integration = copy.deepcopy(self.integration)
            integration[RUNTIME]["currentFileSha256"] = verify.sha(altered)
            with self.subTest(sha=verify.sha(altered)), self.assertRaisesRegex(ValueError, "Only recorded Para 4 rows changed"):
                self.restore(altered, RUNTIME, integration=integration)

    def test_tampered_integration_identity_is_rejected_before_use(self):
        with tempfile.TemporaryDirectory(prefix="juz46-identity-check-") as temp:
            repo = Path(temp)
            path = repo / verify.PARA4_PARA6_IDENTITY
            path.parent.mkdir(parents=True)
            path.write_bytes((ROOT / verify.PARA4_PARA6_IDENTITY).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned combined Para 4 and Para 6 identity"):
                verify.para4_para6_identity(repo, self.four, self.six, self.combined)

    def test_tampered_original_para4_archive_remains_rejected(self):
        with tempfile.TemporaryDirectory(prefix="juz4-identity-check-") as temp:
            repo = Path(temp)
            path = repo / verify.PARA4_DIR / "retained-para6-identity.json.gz"
            path.parent.mkdir(parents=True)
            path.write_bytes((ROOT / verify.PARA4_DIR / path.name).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned later Para 4 identity receipt"):
                verify.para4_identity_overlay(repo)


if __name__ == "__main__":
    unittest.main()
