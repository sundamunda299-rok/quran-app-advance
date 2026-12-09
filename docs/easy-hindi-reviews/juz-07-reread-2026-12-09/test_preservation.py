#!/usr/bin/env python3
"""Negative controls for the fresh Para 7 historical byte boundary."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

import preserve_previous as previous
import verify_preservation


ROOT = Path(__file__).resolve().parents[3]
SOURCE = "source-vault/easy-hindi/surah-005.json"
RUNTIME = "app/src/main/assets/easy-hindi/006.json"


def changed_row(data, path, ref):
    row = copy.deepcopy(previous.indexed(data, path)[ref])
    before = previous.compact(row)
    row["fullAyahEasy"] += " परीक्षण में बदला गया अर्थ।"
    assert data.count(before) == 1
    return data.replace(before, previous.compact(row), 1)


class ParaSevenPreservation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = previous.load_preservation(ROOT)
        cls.files = previous.validate_record(cls.record)
        cls.live = {path: (ROOT / path).read_bytes() for path in cls.files}
        # Keep all nine original inner-boundary controls on their exact sealed
        # Para 7 inputs. New controls below test the live concurrent suffix.
        cls.current = {path: previous.published_para7_bytes(ROOT, path, raw)
                       for path, raw in cls.live.items()}
        cls.composition = previous.load_main8_composition(ROOT)

    def with_current_hash(self, record, path, data):
        next(item for item in record["files"] if item["path"] == path)["currentFileSha256"] = previous.sha(data)
        return record

    def test_all_six_files_restore_exact_parent_and_retain_old_evidence(self):
        counts, retained = verify_preservation.verify(ROOT)
        self.assertEqual(set(counts), set(previous.PATH_SURAHS))
        self.assertGreater(retained, 0)
        for path, item in self.files.items():
            with self.subTest(path=path):
                restored = previous.restore_previous_bytes(ROOT, path, self.live[path])
                self.assertNotEqual(restored, self.current[path])
                self.assertEqual(previous.sha(restored), item["baselineFileSha256"])

    def test_reviewed_row_needs_both_exact_file_and_row_hashes(self):
        ref = self.files[SOURCE]["changedRows"][0]["ref"]
        altered = changed_row(self.current[SOURCE], SOURCE, ref)
        with self.assertRaisesRegex(ValueError, "Current fresh Para 7 file"):
            previous.restore_from_record(altered, SOURCE, self.record)
        record = self.with_current_hash(copy.deepcopy(self.record), SOURCE, altered)
        with self.assertRaisesRegex(ValueError, "Current fresh Para 7 row"):
            previous.restore_from_record(altered, SOURCE, record)

    def test_both_neighboring_paras_remain_protected(self):
        for path, ref in ((SOURCE, "5:81"), ("source-vault/easy-hindi/surah-006.json", "6:111")):
            altered = changed_row(self.current[path], path, ref)
            record = self.with_current_hash(copy.deepcopy(self.record), path, altered)
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, "Exact pre-task Para 7 file"):
                previous.restore_from_record(altered, path, record)

    def test_runtime_envelope_and_trailing_bytes_cannot_hide_behind_new_file_hash(self):
        current = self.current[RUNTIME]
        for altered in (current + b" ", current.replace(b'{"', b'{"unreviewedEnvelope":true,"', 1)):
            json.loads(altered)
            record = self.with_current_hash(copy.deepcopy(self.record), RUNTIME, altered)
            with self.subTest(sha=previous.sha(altered)), self.assertRaisesRegex(ValueError, "Exact pre-task Para 7 file"):
                previous.restore_from_record(altered, RUNTIME, record)

    def test_historical_row_and_full_parent_are_independently_authenticated(self):
        record = copy.deepcopy(self.record)
        entry = previous.validate_record(record)[SOURCE]["changedRows"][0]
        entry["before"]["fullAyahEasy"] += " गलत पुराना पाठ।"
        with self.assertRaisesRegex(ValueError, "Historical fresh Para 7 row"):
            previous.restore_from_record(self.current[SOURCE], SOURCE, record)
        entry["beforeSha256"] = previous.sha(previous.compact(entry["before"]))
        with self.assertRaisesRegex(ValueError, "Exact pre-task Para 7 file"):
            previous.restore_from_record(self.current[SOURCE], SOURCE, record)

    def test_omitted_delta_does_not_bypass_complete_parent_pin(self):
        record = copy.deepcopy(self.record)
        previous.validate_record(record)[SOURCE]["changedRows"].pop(0)
        with self.assertRaisesRegex(ValueError, "Exact pre-task Para 7 file"):
            previous.restore_from_record(self.current[SOURCE], SOURCE, record)

    def test_duplicate_and_outside_scope_delta_are_rejected(self):
        for corruption in ("duplicate", "outside-scope", "wrong-order"):
            record = copy.deepcopy(self.record)
            entries = previous.validate_record(record)[SOURCE]["changedRows"]
            if corruption == "duplicate":
                entries.append(copy.deepcopy(entries[0]))
            elif corruption == "outside-scope":
                entries[0]["ref"] = "5:81"
            else:
                entries.reverse()
            with self.subTest(corruption=corruption), self.assertRaisesRegex(ValueError, "Ordered in-scope fresh Para 7 delta"):
                previous.restore_from_record(self.current[SOURCE], SOURCE, record)

    def test_tampered_archive_is_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory(prefix="para7-preservation-") as temp:
            repo = Path(temp)
            archive = repo / previous.ARCHIVE_PATH
            archive.parent.mkdir(parents=True)
            archive.write_bytes((ROOT / previous.ARCHIVE_PATH).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned fresh Para 7 predecessor archive"):
                previous.load_preservation(repo)

    def test_unrelated_files_are_neither_rewritten_nor_read_from_disk(self):
        path = "source-vault/easy-hindi/surah-007.json"
        original = b"unrelated content does not require a Para 7 archive"
        self.assertIs(previous.restore_previous_bytes(Path("/nonexistent-para7-test"), path, original), original)

    def test_all_three_live_suffixes_restore_exact_published_para7_files(self):
        for path, item in previous.validate_main8_record(self.composition).items():
            with self.subTest(path=path):
                restored = previous.restore_para8_from_record(self.live[path], path, self.composition)
                self.assertEqual(previous.sha(restored), item["publishedPara7FileSha256"])
                self.assertEqual(restored, self.current[path])
                self.assertEqual([entry["ref"] for entry in item["changedRows"]], previous.MAIN8_REFS)
                before, after = previous.indexed(restored, path), previous.indexed(self.live[path], path)
                self.assertEqual([ref for ref in before if before[ref] != after[ref]], previous.MAIN8_REFS)
        self.assertIs(previous.published_para7_bytes(Path("/not-read"), SOURCE, self.live[SOURCE]), self.live[SOURCE])

    def test_forged_para8_suffix_fails_file_and_independent_row_pins(self):
        for path in previous.MAIN8_PATHS:
            altered = changed_row(self.live[path], path, "6:111")
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Current composed Para 7/8 file"):
                previous.restore_para8_from_record(altered, path, self.composition)
            record = copy.deepcopy(self.composition)
            previous.validate_main8_record(record)[path]["composedFileSha256"] = previous.sha(altered)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Exact accepted Para 8 suffix row"):
                previous.restore_para8_from_record(altered, path, record)

    def test_post_reading_para7_edit_cannot_hide_behind_a_new_composition_hash(self):
        for path in previous.MAIN8_PATHS:
            altered = changed_row(self.live[path], path, "6:19")
            record = copy.deepcopy(self.composition)
            previous.validate_main8_record(record)[path]["composedFileSha256"] = previous.sha(altered)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Exact published Para 7 whole file"):
                previous.restore_para8_from_record(altered, path, record)

    def test_composition_rejects_omitted_duplicate_outside_and_reordered_suffix_rows(self):
        path = previous.MAIN8_PATHS[0]
        for corruption in ("omitted", "duplicate", "outside", "reordered"):
            record = copy.deepcopy(self.composition)
            entries = previous.validate_main8_record(record)[path]["changedRows"]
            if corruption == "omitted":
                entries.pop()
            elif corruption == "duplicate":
                entries.append(copy.deepcopy(entries[0]))
            elif corruption == "outside":
                entries[0]["ref"] = "6:110"
            else:
                entries.reverse()
            with self.subTest(corruption=corruption), self.assertRaisesRegex(ValueError, "19 exact accepted Para 8 suffix rows"):
                previous.restore_para8_from_record(self.live[path], path, record)

    def test_tampered_composition_receipt_is_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory(prefix="para7-main8-receipt-") as temp:
            repo = Path(temp)
            receipt = repo / previous.MAIN8_PATH
            receipt.parent.mkdir(parents=True)
            receipt.write_bytes((ROOT / previous.MAIN8_PATH).read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "Pinned accepted Para 8 composition receipt"):
                previous.load_main8_composition(repo)


if __name__ == "__main__":
    unittest.main()
