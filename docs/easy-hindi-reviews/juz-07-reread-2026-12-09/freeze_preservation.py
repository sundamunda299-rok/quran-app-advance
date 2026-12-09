#!/usr/bin/env python3
"""Seal the reviewed Para 7 delta against the fixed pre-task Git revision.

Run only after source review and generation are complete. This writes the new
audit's archive/summary/pin and the one documented historical-verifier hook.
It never changes Quran source, generated content, or historical evidence.
The independent semantic ledgers and literal fixtures remain separate inputs.
"""

import argparse
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path

import preserve_previous as previous


HISTORY_DIRS = (
    "docs/easy-hindi-reviews/juz-04-word-review-2026-12-07",
    "docs/easy-hindi-reviews/juz-05-word-review-2026-12-07",
    "docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07",
    "docs/easy-hindi-reviews/juz-05-10-rereview-2026-12-07",
    "docs/easy-hindi-reviews/juz-08-10-five-pass-audit-2026-12-07",
)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def baseline_bytes(repo, path):
    return git(repo, "show", f"{previous.BASELINE_COMMIT}:{path}")


def make_record(repo):
    record = {
        "schemaVersion": 1,
        "baselineCommit": previous.BASELINE_COMMIT,
        "changedRanges": previous.RANGES,
        "historicalReadingCreditForCurrentRows": 0,
        "files": [],
        "retainedHistoricalFiles": {},
    }
    for path, surah in previous.PATH_SURAHS.items():
        before_raw, after_raw = baseline_bytes(repo, path), (repo / path).read_bytes()
        before, after = previous.indexed(before_raw, path), previous.indexed(after_raw, path)
        changed = [ref for ref in before if previous.compact(before[ref]) != previous.compact(after[ref])]
        previous.check(changed and all(ref in previous.allowed_refs(surah) for ref in changed),
                       f"Only reviewed Para 7 rows changed: {path}")
        entries = [{"ref": ref,
                    "beforeSha256": previous.sha(previous.compact(before[ref])),
                    "afterSha256": previous.sha(previous.compact(after[ref])),
                    "before": before[ref]} for ref in changed]
        record["files"].append({
            "path": path,
            "baselineFileSha256": previous.sha(before_raw),
            "currentFileSha256": previous.sha(after_raw),
            "changedRows": entries,
        })
    # Reverse each delta before sealing: even serialization, runtime envelope,
    # and changes outside the recorded rows must reproduce the exact baseline.
    for item in record["files"]:
        restored = previous.restore_from_record((repo / item["path"]).read_bytes(), item["path"], record)
        previous.check(restored == baseline_bytes(repo, item["path"]), "Exact Git baseline bytes")
    paths = git(repo, "ls-tree", "-r", "--name-only", previous.BASELINE_COMMIT,
                "--", *HISTORY_DIRS).decode("utf-8").splitlines()
    for path in paths:
        if path == previous.HISTORICAL_VERIFIER:
            continue
        old = baseline_bytes(repo, path)
        previous.check((repo / path).read_bytes() == old, f"Existing historical evidence is unchanged: {path}")
        record["retainedHistoricalFiles"][path] = previous.sha(old)
    old_verifier = baseline_bytes(repo, previous.HISTORICAL_VERIFIER)
    record["historicalVerifier"] = {
        "path": previous.HISTORICAL_VERIFIER,
        "beforeSha256": previous.sha(old_verifier),
        "before": old_verifier.decode("utf-8"),
    }
    previous.validate_record(record)
    return record


def seal(repo, record):
    raw = gzip.compress(previous.compact(record), compresslevel=9, mtime=0)
    archive_sha = previous.sha(raw)
    before = record["historicalVerifier"]["before"]
    previous.check(before.count(previous.OLD_READER) == 1, "Unique historical reader hook")
    after = before.replace(previous.OLD_READER, previous.NEW_READER, 1)
    live = (repo / previous.HISTORICAL_VERIFIER).read_text(encoding="utf-8")
    previous.check(live in (before, after), "Historical verifier has no unrelated concurrent changes")
    helper = repo / previous.AUDIT / "preserve_previous.py"
    helper_text = helper.read_text(encoding="utf-8")
    updated, count = re.subn(r'^ARCHIVE_SHA256 = "(?:UNSEALED|[0-9a-f]{64})"$',
                            f'ARCHIVE_SHA256 = "{archive_sha}"', helper_text, flags=re.MULTILINE)
    previous.check(count == 1, "Unique preservation archive pin")
    summary = {
        "schemaVersion": 1,
        "baselineCommit": previous.BASELINE_COMMIT,
        "changedRanges": previous.RANGES,
        "archive": previous.ARCHIVE_PATH,
        "archiveSha256": archive_sha,
        "historicalReadingCreditForCurrentRows": 0,
        "retainedHistoricalFiles": len(record["retainedHistoricalFiles"]),
        "historicalVerifier": previous.HISTORICAL_VERIFIER,
        "historicalVerifierBeforeSha256": record["historicalVerifier"]["beforeSha256"],
        "historicalVerifierAfterSha256": previous.sha(after.encode("utf-8")),
        "files": [{key: value for key, value in item.items() if key != "changedRows"}
                  | {"changedRefs": [entry["ref"] for entry in item["changedRows"]]}
                  for item in record["files"]],
    }
    (repo / previous.ARCHIVE_PATH).write_bytes(raw)
    (repo / previous.AUDIT / "preservation-contract.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    helper.write_text(updated, encoding="utf-8")
    (repo / previous.HISTORICAL_VERIFIER).write_text(after, encoding="utf-8")
    print(f"Sealed {len(record['files'])} files; retained {len(record['retainedHistoricalFiles'])} historical evidence files; archive {archive_sha}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--write", action="store_true", help="Write the new archive, pin, summary and documented hook")
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        record = make_record(repo)
        if args.write:
            seal(repo, record)
        else:
            print("PASS: reviewed delta can be sealed; use --write to save the preservation archive.")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
