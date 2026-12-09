#!/usr/bin/env python3
"""Authenticate the fresh Para 7 successors before restoring historical bytes.

This read-only boundary first authenticates the separate accepted Para 8
suffix composition and restores the exact published Para 7 view. The original
archive then checks every changed row and complete file while reversing only
5:82–120 and 6:1–110. Neither step transfers reading credit or writes content.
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

# The accepted Para 8 merge changes only the suffix of Surah 6. Authenticate
# that independent publication before presenting the exact published Para 7
# bytes to the original, unchanged archive below. Neither reading is expanded.
MAIN8_COMMIT = "42623728faa491c0e9920d131172e8d2de71662b"
MAIN8_TREE = "2d217d901c789a0ff831f1dd518fc66f22fbc559"
PUBLISHED_COMMIT = "271dcb2e8c157ed953d8811fc430a3fa0925b5ad"
PUBLISHED_TREE = "9f591947c443e8202513ac07fb34204d4301b0e9"
COMMON_COMMIT = "5d376b0c7badfb3937517aa85a1144480b0c1f09"
COMMON_TREE = "9a2fb64db9579e083fdd152a6e05fb85f8f8240f"
MAIN8_PATH = AUDIT + "/main8-preservation.json"
MAIN8_SHA256 = "6a204b8a752900922d0709f4279942083b37c215c63258f01f57c3e62ed240fb"
MAIN8_PATHS = tuple(path for path, surah in PATH_SURAHS.items() if surah == 6)
MAIN8_REFS = [f"6:{number}" for number in (
    111, 122, 124, 128, 130, 132, 133, 135, 141, 145, 146, 149,
    151, 152, 153, 154, 157, 158, 164)]
MAIN8_RETAINED = tuple(AUDIT + "/" + name for name in (
    "previous-content.json.gz", "preservation-contract.json",
    "reviewer-5.json", "reviewer-6-1-55.json", "reviewer-6-56-110.json",
    "root-second-reading.json", "verification.json",
    "tests/preservation/historical-overlay-negative-controls-status.json",
    "tests/preservation/historical-overlay-negative-controls.log",
    "tests/preservation/historical-six-seven-status.json",
    "tests/preservation/historical-six-seven.log",
    "tests/preservation/preservation-negative-controls-status.json",
    "tests/preservation/preservation-negative-controls.log",
    "tests/preservation/preservation-verify-status.json",
    "tests/preservation/preservation-verify.log"))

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
    data = published_para7_bytes(repo, path, data)
    return restore_from_record(data, path, load_preservation(repo))


def validate_main8_record(record):
    check(set(record) == {"schemaVersion", "acceptedCommit", "acceptedTree",
                          "publishedPara7Commit", "publishedPara7Tree", "commonCommit", "commonTree",
                          "reversedRange", "readingCreditForIncomingRows", "files", "retainedPara7Evidence"},
          "Exact Para 8 composition record fields")
    check((record["schemaVersion"], record["acceptedCommit"], record["acceptedTree"],
           record["publishedPara7Commit"], record["publishedPara7Tree"],
           record["commonCommit"], record["commonTree"], record["reversedRange"],
           record["readingCreditForIncomingRows"])
          == (1, MAIN8_COMMIT, MAIN8_TREE, PUBLISHED_COMMIT, PUBLISHED_TREE,
              COMMON_COMMIT, COMMON_TREE, ["6:111", "6:165"], 0),
          "Exact accepted Para 8 ancestry and separate reading scope")
    check([item["path"] for item in record["files"]] == list(MAIN8_PATHS),
          "Para 8 composition covers only three complete Surah 6 files")
    check(set(record["retainedPara7Evidence"]) == set(MAIN8_RETAINED),
          "Original Para 7 archive, reading records and results remain evidence")
    for item in record["files"]:
        check(set(item) == {"path", "commonFileSha256", "acceptedFileSha256",
                            "publishedPara7FileSha256", "composedFileSha256", "changedRows"},
              "Exact Para 8 composition file fields")
        check([entry["ref"] for entry in item["changedRows"]] == MAIN8_REFS,
              "Only the 19 exact accepted Para 8 suffix rows may be reversed")
        for entry in item["changedRows"]:
            check(set(entry) == {"ref", "beforeSha256", "afterSha256", "before"},
                  "Exact Para 8 composition row fields")
    return {item["path"]: item for item in record["files"]}


def load_main8_composition(repo):
    raw = (Path(repo) / MAIN8_PATH).read_bytes()
    check(sha(raw) == MAIN8_SHA256, "Pinned accepted Para 8 composition receipt")
    record = json.loads(raw)
    files = validate_main8_record(record)
    original = validate_record(load_preservation(repo))
    for path, item in files.items():
        check(item["commonFileSha256"] == original[path]["baselineFileSha256"]
              and item["publishedPara7FileSha256"] == original[path]["currentFileSha256"],
              "Composition preserves both whole-file pins in the original Para 7 archive: " + path)
    return record


def restore_para8_from_record(data, path, record):
    """Reverse only the authenticated concurrent suffix, without disk writes."""
    if path not in MAIN8_PATHS:
        return data
    item = validate_main8_record(record)[path]
    check(sha(data) == item["composedFileSha256"], "Current composed Para 7/8 file: " + path)
    rows = indexed(data, path)
    restored = data
    for entry in item["changedRows"]:
        ref = entry["ref"]
        live, before = compact(rows[ref]), compact(entry["before"])
        check(sha(live) == entry["afterSha256"] and restored.count(live) == 1,
              f"Exact accepted Para 8 suffix row: {path} {ref}")
        check(sha(before) == entry["beforeSha256"] and before != live,
              f"Exact published Para 7 suffix predecessor: {path} {ref}")
        if not path.startswith("app/"):
            check(entry["before"]["ref"] == ref, "Published suffix row identity: " + ref)
        restored = restored.replace(live, before, 1)
    check(sha(restored) == item["publishedPara7FileSha256"],
          "Exact published Para 7 whole file after Para 8 inverse: " + path)
    indexed(restored, path)
    return restored


def published_para7_bytes(repo, path, data):
    if path not in MAIN8_PATHS:
        return data
    return restore_para8_from_record(data, path, load_main8_composition(repo))


def verify_main8_retained_evidence(repo, record):
    validate_main8_record(record)
    for path, expected in record["retainedPara7Evidence"].items():
        check(sha((Path(repo) / path).read_bytes()) == expected,
              "Unchanged published Para 7 reading or prior result: " + path)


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
