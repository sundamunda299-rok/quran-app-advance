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
        cls.current = {path: (ROOT / path).read_bytes() for path in cls.files}

    def with_current_hash(self, record, path, data):
        next(item for item in record["files"] if item["path"] == path)["currentFileSha256"] = previous.sha(data)
        return record

    def test_all_six_files_restore_exact_parent_and_retain_old_evidence(self):
        counts, retained = verify_preservation.verify(ROOT)
        self.assertEqual(set(counts), set(previous.PATH_SURAHS))
        self.assertGreater(retained, 0)
        for path, item in self.files.items():
            with self.subTest(path=path):
                restored = previous.restore_previous_bytes(ROOT, path, self.current[path])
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


if __name__ == "__main__":
    unittest.main()
