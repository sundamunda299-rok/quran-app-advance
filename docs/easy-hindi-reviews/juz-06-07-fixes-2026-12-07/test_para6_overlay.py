#!/usr/bin/env python3
"""Corruption regressions for the fresh Para 6 historical reverse overlay.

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


def compact(row):
    return json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()


class ParaSixOverlayChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = verify.para6_overlay(ROOT)

    def altered_source(self, ref):
        data = (ROOT / SOURCE).read_bytes()
        row = next(row for row in json.loads(data) if row["ref"] == ref)
        original = compact(row)
        row["fullAyahEasy"] += " परीक्षण में बदला गया अर्थ।"
        self.assertEqual(data.count(original), 1)
        return data.replace(original, compact(row), 1)

    def test_real_six_file_delta_restores_frozen_baseline(self):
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
                current = (ROOT / path).read_bytes()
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
        current = (ROOT / RUNTIME).read_bytes()
        self.assertTrue(current.startswith(b'{"'))
        altered = current.replace(b'{"', b'{"auditCorruption":true,"', 1)
        files = copy.deepcopy(self.files)
        files[RUNTIME]["currentFileSha256"] = verify.sha(altered)
        with self.assertRaisesRegex(ValueError, "Exact pre-audit Para 6 file"):
            verify.restore_earlier_para6_rows(altered, RUNTIME, files)

    def test_before_row_cannot_be_substituted_even_with_revised_row_hash(self):
        current = (ROOT / SOURCE).read_bytes()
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
            verify.restore_earlier_para6_rows((ROOT / SOURCE).read_bytes(), SOURCE, files)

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
                verify.restore_earlier_para6_rows((ROOT / SOURCE).read_bytes(), SOURCE, files)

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
        current = (ROOT / path).read_bytes()
        self.assertEqual(verify.restore_earlier_para6_rows(current, path, self.files), current)


if __name__ == "__main__":
    unittest.main()
