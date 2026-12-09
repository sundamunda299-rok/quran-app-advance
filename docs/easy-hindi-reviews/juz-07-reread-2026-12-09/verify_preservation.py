#!/usr/bin/env python3
"""Verify exact fresh Para 7 successors and unchanged historical evidence."""

import argparse
import json
import sys
from pathlib import Path

import preserve_previous as previous


def verify(repo):
    record = previous.load_preservation(repo)
    counts = {}
    for item in record["files"]:
        path = item["path"]
        current = (repo / path).read_bytes()
        current = previous.published_para7_bytes(repo, path, current)
        previous.restore_from_record(current, path, record)
        counts[path] = len(item["changedRows"])
    previous.verify_retained_history(repo, record)
    previous.verify_main8_retained_evidence(repo, previous.load_main8_composition(repo))
    contract = json.loads((repo / previous.AUDIT / "preservation-contract.json").read_bytes())
    historical_before = record["historicalVerifier"]["before"]
    expected = {
        "schemaVersion": 1,
        "baselineCommit": previous.BASELINE_COMMIT,
        "changedRanges": previous.RANGES,
        "archive": previous.ARCHIVE_PATH,
        "archiveSha256": previous.ARCHIVE_SHA256,
        "historicalReadingCreditForCurrentRows": 0,
        "retainedHistoricalFiles": len(record["retainedHistoricalFiles"]),
        "historicalVerifier": previous.HISTORICAL_VERIFIER,
        "historicalVerifierBeforeSha256": record["historicalVerifier"]["beforeSha256"],
        "historicalVerifierAfterSha256": previous.sha(
            historical_before.replace(previous.OLD_READER, previous.NEW_READER, 1).encode("utf-8")),
        "files": [{key: value for key, value in item.items() if key != "changedRows"}
                  | {"changedRefs": [entry["ref"] for entry in item["changedRows"]]}
                  for item in record["files"]],
    }
    previous.check(contract == expected, "Preservation summary describes the exact pinned archive")
    return counts, len(record["retainedHistoricalFiles"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    try:
        counts, receipts = verify(args.repo.resolve())
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: exact source/export/runtime successor rows in 5:82–120 and 6:1–110; "
          "the 19 accepted Para 8 suffix rows restore the exact published Para 7 view first; "
          "all six complete pre-task files restored without disk mutation; "
          f"{receipts} historical evidence files unchanged; "
          "all existing historical verifier checks retained. "
          "Mechanical preservation only; no historical reading credit for corrected rows.")
    for path, count in counts.items():
        print(f"  {path}: {count} exact row successors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
