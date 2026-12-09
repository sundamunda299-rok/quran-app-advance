#!/usr/bin/env python3
"""Authenticate the fresh Para 7 successors before restoring historical bytes.

This is a read-only compatibility boundary for earlier review gates. It checks
the complete current file, each exact changed row, and the complete restored
pre-task file. Only 5:82–120 and 6:1–110 may be reversed. It does not transfer
historical reading credit to the corrected content or alter files on disk.
"""

import gzip
import hashlib
import json
from pathlib import Path


AUDIT = "docs/easy-hindi-reviews/juz-07-reread-2026-12-09"
BASELINE_COMMIT = "0e6b6c88084d6959e15a15cc624acd9dc6bd3a21"
ARCHIVE_PATH = AUDIT + "/previous-content.json.gz"
ARCHIVE_SHA256 = "ede4674452a8b05f9194767c071f025277625fe5870cc4b8e348df53b0572271"
HISTORICAL_VERIFIER = "docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py"
PATH_SURAHS = {
    f"{prefix}/{name}{surah:03}.json": surah
    for surah in (5, 6)
    for prefix, name in (("source-vault/easy-hindi", "surah-"),
                         ("data/easy-hindi", ""),
                         ("app/src/main/assets/easy-hindi", ""))
}
RANGES = [[5, 82, 120], [6, 1, 110]]
TOTALS = {5: 120, 6: 165}

# Keep the old verifier otherwise byte-identical to its accepted pre-task text.
# Its existing Para 4/5/6/7 overlays receive the exact bytes they checked before
# this reread. In particular, the new reversal runs before their whole-file pins.
OLD_READER = (
    "def before_para5_context_followup(repo, path):\n"
    "    data = (repo / path).read_bytes()\n"
)
NEW_READER = OLD_READER + (
    "    # Authenticate and reverse only the fresh Para 7 corrections first.\n"
    "    import runpy\n"
    "    helper = repo / \"docs/easy-hindi-reviews/juz-07-reread-2026-12-09/preserve_previous.py\"\n"
    "    data = runpy.run_path(str(helper))[\"restore_previous_bytes\"](repo, path, data)\n"
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def expected_refs(surah):
    return [f"{surah}:{number}" for number in range(1, TOTALS[surah] + 1)]


def allowed_refs(surah):
    lower, upper = (82, 120) if surah == 5 else (1, 110)
    return [f"{surah}:{number}" for number in range(lower, upper + 1)]


def indexed(data, path):
    """Read all rows in their original order, rejecting lost/duplicate ayahs."""
    value = json.loads(data)
    surah = PATH_SURAHS[path]
    if path.startswith("app/"):
        check(isinstance(value, dict) and isinstance(value.get("verses"), dict),
              f"Para 7 runtime format: {path}")
        rows = {f"{surah}:{number}": row for number, row in value["verses"].items()}
    else:
        check(isinstance(value, list), f"Para 7 row-array format: {path}")
        check(all(isinstance(row, dict) and "ref" in row for row in value),
              f"Para 7 complete row objects: {path}")
        rows = {row["ref"]: row for row in value}
        check(len(rows) == len(value), f"Para 7 unique rows: {path}")
    check(list(rows) == expected_refs(surah), f"Para 7 complete ordered surah: {path}")
    return rows


def validate_record(record):
    check(record["schemaVersion"] == 1
          and record["baselineCommit"] == BASELINE_COMMIT
          and record["changedRanges"] == RANGES
          and record["historicalReadingCreditForCurrentRows"] == 0,
          "Para 7 preservation ancestry, scope and reading-credit boundary")
    files = record["files"]
    paths = [item["path"] for item in files]
    check(len(paths) == len(set(paths)) == 6 and set(paths) == set(PATH_SURAHS),
          "Para 7 preservation covers exactly six Surah 5/6 files")
    for item in files:
        path = item["path"]
        entries = item["changedRows"]
        names = [entry["ref"] for entry in entries]
        ordered = allowed_refs(PATH_SURAHS[path])
        check(names and len(names) == len(set(names))
              and names == [ref for ref in ordered if ref in names],
              f"Ordered in-scope fresh Para 7 delta: {path}")
    return {item["path"]: item for item in files}


def load_preservation(repo):
    raw = (Path(repo) / ARCHIVE_PATH).read_bytes()
    check(sha(raw) == ARCHIVE_SHA256, "Pinned fresh Para 7 predecessor archive")
    record = json.loads(gzip.decompress(raw))
    validate_record(record)
    return record


def restore_from_record(data, path, record):
    """Reverse authenticated row objects and require the exact pre-task file.

    The separate record parameter lets negative-control tests prove that the
    inner row and whole-file boundaries still reject corruption after a caller
    deliberately relaxes an outer hash. Production callers load the pinned
    archive through restore_previous_bytes().
    """
    if path not in PATH_SURAHS:
        return data
    item = validate_record(record)[path]
    check(sha(data) == item["currentFileSha256"], f"Current fresh Para 7 file: {path}")
    rows = indexed(data, path)
    restored = data
    for entry in item["changedRows"]:
        ref = entry["ref"]
        live, before = compact(rows[ref]), compact(entry["before"])
        check(sha(live) == entry["afterSha256"] and restored.count(live) == 1,
              f"Current fresh Para 7 row: {path} {ref}")
        check(sha(before) == entry["beforeSha256"] and before != live,
              f"Historical fresh Para 7 row: {path} {ref}")
        if not path.startswith("app/"):
            check(entry["before"]["ref"] == ref, f"Historical fresh Para 7 row identity: {path} {ref}")
        restored = restored.replace(live, before, 1)
    check(sha(restored) == item["baselineFileSha256"],
          f"Exact pre-task Para 7 file; outside scope and envelope retained: {path}")
    indexed(restored, path)
    return restored


def restore_previous_bytes(repo, path, data):
    if path not in PATH_SURAHS:
        return data
    return restore_from_record(data, path, load_preservation(repo))


def verify_retained_history(repo, record):
    """Preserve earlier evidence and prove the sole old-code hook is additive."""
    repo = Path(repo)
    for path, expected in record["retainedHistoricalFiles"].items():
        check(sha((repo / path).read_bytes()) == expected,
              f"Unchanged historical receipt or archive: {path}")
    historical = record["historicalVerifier"]
    check(historical["path"] == HISTORICAL_VERIFIER
          and sha(historical["before"].encode("utf-8")) == historical["beforeSha256"],
          "Exact retained historical verifier text")
    before = historical["before"]
    check(before.count(OLD_READER) == 1 and NEW_READER not in before,
          "Unique historical byte-reader integration point")
    expected = before.replace(OLD_READER, NEW_READER, 1).encode("utf-8")
    check((repo / HISTORICAL_VERIFIER).read_bytes() == expected,
          "Historical verifier retains every existing check with one Para 7 reader hook")
