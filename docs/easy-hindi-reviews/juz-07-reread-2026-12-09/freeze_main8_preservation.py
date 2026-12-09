#!/usr/bin/env python3
"""Seal only the accepted Para 8 suffix composed with published Para 7 bytes.

This does not rewrite the original Para 7 archive, reading records, data, or
prior results. The two exact Git parents and common base supply the assertions;
the live checkout must equal their disjoint row composition byte for byte.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

import preserve_previous as previous


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def at(repo, commit, path):
    return git(repo, "show", commit + ":" + path)


def replace_rows(raw, before, after, refs):
    for ref in refs:
        old, new = previous.compact(before[ref]), previous.compact(after[ref])
        previous.check(raw.count(old) == 1 and old != new, "Unique exact composed row: " + ref)
        raw = raw.replace(old, new, 1)
    return raw


def make_record(repo):
    for commit, tree in ((previous.MAIN8_COMMIT, previous.MAIN8_TREE),
                         (previous.PUBLISHED_COMMIT, previous.PUBLISHED_TREE),
                         (previous.COMMON_COMMIT, previous.COMMON_TREE)):
        previous.check(git(repo, "rev-parse", commit + "^{tree}").decode().strip() == tree,
                       "Exact composition parent tree: " + commit)
    previous.check(git(repo, "rev-parse", previous.MAIN8_COMMIT + "^1").decode().strip()
                   == previous.COMMON_COMMIT, "Incoming Para 8 first parent is the common accepted main")
    original = previous.validate_record(previous.load_preservation(repo))
    record = {
        "schemaVersion": 1,
        "acceptedCommit": previous.MAIN8_COMMIT,
        "acceptedTree": previous.MAIN8_TREE,
        "publishedPara7Commit": previous.PUBLISHED_COMMIT,
        "publishedPara7Tree": previous.PUBLISHED_TREE,
        "commonCommit": previous.COMMON_COMMIT,
        "commonTree": previous.COMMON_TREE,
        "reversedRange": ["6:111", "6:165"],
        "readingCreditForIncomingRows": 0,
        "files": [],
        "retainedPara7Evidence": {},
    }
    for path, surah in previous.PATH_SURAHS.items():
        common = at(repo, previous.COMMON_COMMIT, path)
        accepted = at(repo, previous.MAIN8_COMMIT, path)
        published = at(repo, previous.PUBLISHED_COMMIT, path)
        current = (repo / path).read_bytes()
        previous.check(previous.sha(common) == original[path]["baselineFileSha256"]
                       and previous.sha(published) == original[path]["currentFileSha256"],
                       "Original archive still pins both exact Para 7 parent files: " + path)
        if surah == 5:
            previous.check(accepted == common and current == published,
                           "Surah 5 stays byte-identical to its published Para 7 reading: " + path)
            continue
        common_rows = previous.indexed(common, path)
        accepted_rows = previous.indexed(accepted, path)
        published_rows = previous.indexed(published, path)
        changed = [ref for ref in common_rows if common_rows[ref] != accepted_rows[ref]]
        previous.check(changed == previous.MAIN8_REFS, "Only the 19 independently accepted Para 8 rows differ: " + path)
        previous.check(all(published_rows[ref] == common_rows[ref] for ref in previous.expected_refs(6)[110:]),
                       "Published Para 7 did not change any Para 8 suffix row: " + path)
        previous.check(replace_rows(accepted, accepted_rows, common_rows, changed) == common,
                       "Incoming Para 8 retains every other row, envelope and byte: " + path)
        expected = replace_rows(published, published_rows, accepted_rows, changed)
        previous.check(current == expected, "Live file is exactly the disjoint Para 7/8 composition: " + path)
        record["files"].append({
            "path": path,
            "commonFileSha256": previous.sha(common),
            "acceptedFileSha256": previous.sha(accepted),
            "publishedPara7FileSha256": previous.sha(published),
            "composedFileSha256": previous.sha(current),
            "changedRows": [{"ref": ref, "beforeSha256": previous.sha(previous.compact(published_rows[ref])),
                             "afterSha256": previous.sha(previous.compact(accepted_rows[ref])),
                             "before": published_rows[ref]} for ref in changed],
        })
    for path in previous.MAIN8_RETAINED:
        published = at(repo, previous.PUBLISHED_COMMIT, path)
        previous.check((repo / path).read_bytes() == published,
                       "Original Para 7 archive, reading or actual prior result is unchanged: " + path)
        record["retainedPara7Evidence"][path] = previous.sha(published)
    previous.validate_main8_record(record)
    for item in record["files"]:
        path = item["path"]
        restored = previous.restore_para8_from_record((repo / path).read_bytes(), path, record)
        previous.check(restored == at(repo, previous.PUBLISHED_COMMIT, path),
                       "Composition inverse reproduces the complete published Para 7 file: " + path)
        old = previous.restore_from_record(restored, path, previous.load_preservation(repo))
        previous.check(old == at(repo, previous.COMMON_COMMIT, path),
                       "The unchanged original Para 7 inverse still restores the complete accepted base: " + path)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    record = make_record(repo)
    raw = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode()
    if args.write:
        helper = repo / previous.AUDIT / "preserve_previous.py"
        changed, count = re.subn(r'^MAIN8_SHA256 = "(?:UNSEALED|[0-9a-f]{64})"$',
                                f'MAIN8_SHA256 = "{previous.sha(raw)}"', helper.read_text(), flags=re.MULTILINE)
        previous.check(count == 1, "Unique Para 8 composition receipt pin")
        (repo / previous.MAIN8_PATH).write_bytes(raw)
        helper.write_text(changed)
    print("PASS: three whole Surah 6 files compose exactly from accepted Para 8 and published Para 7; "
          "57 exact row inverses, original Para 7 archive/readings/results unchanged; receipt " + previous.sha(raw))


if __name__ == "__main__":
    main()
