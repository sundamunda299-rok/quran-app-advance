#!/usr/bin/env python3
"""Verify preserved manual-reading evidence and final content identity, offline.

This checks hashes, counts, scope and recorded defect closure. It cannot perform
or prove semantic reading. Historical receipts remain byte-for-byte unchanged.
The later para 5–10 rereview has its own whole-file pins. For shared Surah 6,
combine the live prefix through 6:110 with the historical Para 8 suffix.
The fresh Para 4, Para 5 and Para 6 audits retain their separate pinned reverse overlays.
A separate combined-file identity proves both reversal orders restore the exact
independently reviewed parent bytes and the same common historical baseline.
Run with --write-coverage to reproduce the normalized final coverage index.
"""

import argparse
import copy
import gzip
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile


AUDIT = Path(__file__).resolve().parent
RANGES = {6: [[4, 148, 176], [5, 1, 81]], 7: [[5, 82, 120], [6, 1, 110]]}
COUNTS = {6: (110, 2503), 7: (149, 2774)}
CARDS = {"5:104": 13, "6:57": 11, "6:58": 5}
HASH_KEYS = ("sourceSha256", "exportSha256", "runtimeSha256")
READ_SHA = "feb16e83d526029552f839cecdad2ddd6f0840eadfffca796bf6e5e511289222"
DELTA_SHA = "83d25f784623faa73be5e882d3664550b1704f7e5bbbd627b93e1188ac79769e"
FINAL_SHA = "f8f9424eb85a295e0c56f9b8d060988bae8e8208b8926008657556583a280dfd"
INTEGRATION_SHA = "bc75e21ac7fd0f12664a434c406cb8f45747e89153eed07882d29187799ad442"
INTEGRATION_PROOF_SHA = "5b014253ec0a7216728aa6638b6ec0ab8525ce211c481e9339012ae2b64c7731"
FOLLOWUP_DIR = "docs/easy-hindi-reviews/juz-08-10-five-pass-audit-2026-12-07"
FOLLOWUP_SHA = "39409d5d74bf44a2bd82494381d7b95eb66da6401e28c11af25e6825b55f5d74"
FOLLOWUP_CHANGES_SHA = "dfe23fa98886a162bb9045df7175aec91be05f85dab4eeb7c41a8f26a7f3a45c"
FOLLOWUP_BASELINE = "83f054285efad416718f638ce90f7707d1d99526"
REREVIEW_DIR = "docs/easy-hindi-reviews/juz-05-10-rereview-2026-12-07"
REREVIEW_OVERLAY_SHA = "4150beb71fc4512ade1e49dff81f3697aebf0ae3a8744ce322bd320ff14a3abb"
REREVIEW_BASELINE = "7dc155ee3f7242a249a6b25819f141a18d776b7a"
PARA5_DIR = "docs/easy-hindi-reviews/juz-05-word-review-2026-12-07"
PARA5_OVERLAY_SHA = "f3de0f07719ee53e2b687b7c58adad94ee922ddf60329fd7f46396487fd7dca1"
PARA5_BASELINE = "3a61b4c8d802d2fc51a593775993b29095ec9da1"
PARA5_PARENT = "96595dfcb665fab9d18bb8374dc948064da12308"
PARA6_PARENT = "89c3c37968587c840383074ba8855caf760ceb48"
PARA5_PARA6_IDENTITY = "docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/para5-para6-integration-identity.json"
PARA5_PARA6_IDENTITY_SHA = "e0d254ac8c65c800b7c53137c52e0571495ad98249471ee13c878af07e9722a1"
PARA6_BASELINE = "3a61b4c8d802d2fc51a593775993b29095ec9da1"
PARA6_OVERLAY = "docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/para6-before-2026-12-07.json.gz"
PARA6_OVERLAY_SHA = "a4f4af05367a99dc0d042929977161ee43a2acb5fd5f37eabf10822fb40f8730"
PARA4_DIR = "docs/easy-hindi-reviews/juz-04-word-review-2026-12-07"
PARA4_OVERLAY_SHA = "ff4dcdddab12dbc4d1ac156654f66fd87d0a0e3f49c246de5bf1fab22c5d0464"
PARA4_BASELINE = "1fd54220d61528a19deeebfad944b6c0b635468e"
PARA4_PARENT = "5ee79e2e807daa587e017e1de35430ee6bfae5d1"
PARA4_PARA6_UPSTREAM = "878b7fbebbe5abc16e3e1d6bdad67063db713a90"
PARA4_PARA6_IDENTITY = "docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/para4-para6-integration-identity.json"
PARA4_PARA6_IDENTITY_SHA = "c367e27eae113e1d496db2e890755eb3d79987ee4ace79b40549c76ab064f080"
UPSTREAM_COMMIT = "8f1831e3d767d3ed5723d7eefba24e33316a6093"
REVIEWED_COMMIT = "a9b356f4948b5f478a0e163ee4ee0ba9f0d87f27"
INTEGRATION_FILES = ["data/easy-hindi/006.json", "app/src/main/assets/easy-hindi/006.json",
                     "source-vault/easy-hindi/surah-006.json"]
TRANSLATIONS = ("english_saheeh", "hindi_omari", "urdu_jalandhari")
FULL = {(p, n): f"final-read-{n}-para{p}.json" for p in RANGES for n in (1, 2)}
DELTA = {n: f"final-delta-read-{n}.json" for n in (1, 2)}
EXTRA = ["reading-freeze.json", "delta-reading-freeze.json", "final-content-freeze.json",
         "final-delta-continuity.json", "serialization-and-metadata-identity.json",
         "final-root-note-dictionary.json", "late-card-proposed.json", "late-card-applied.json"]
REQUIRED_FILES = {
    *(f"{prefix}/{sur:03}.json" for prefix in ("data/easy-hindi", "app/src/main/assets/easy-hindi")
      for sur in (4, 5, 6)),
    *(f"source-vault/easy-hindi/surah-{sur:03}.json" for sur in (4, 5, 6)),
    "data/easy-hindi/001.json", "app/src/main/assets/fatiha-hindi.json",
    *(f"source-vault/translations/{name}.json" for name in TRANSLATIONS),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")).encode())


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def refs(para):
    return [f"{s}:{a}" for s, lo, hi in RANGES[para] for a in range(lo, hi + 1)]


def indexed(rows, expected, label):
    names = [row["ref"] for row in rows]
    check(names == expected and len(set(names)) == len(names), f"{label}: ordered unique scope")
    return dict(zip(names, rows))


def identity(row):
    return {"ref": row["ref"], "words": row.get("words", row.get("arabicWords")),
            "sourceSha256": row.get("sourceSha256", row.get("sourceRowSha256")),
            "exportSha256": row.get("exportSha256", row.get("expandedRowSha256")),
            "runtimeSha256": row.get("runtimeSha256", row.get("runtimeRowSha256"))}


def manifest_rows(manifest, label):
    check(set(manifest["files"]) == REQUIRED_FILES, f"{label}: exactly 14 frozen files")
    check(set(manifest["paras"]) == {"6", "7"}, f"{label}: para scope")
    rows = {}
    for para, (ayahs, words) in COUNTS.items():
        part = manifest["paras"][str(para)]
        check((part["ayahs"], part["bodyWords"], part["openingWords"]) == (ayahs, words, 4),
              f"{label}: para {para} counts")
        check(part["ranges"] == RANGES[para], f"{label}: para {para} ranges")
        group = indexed(part["rows"], refs(para), f"{label} para {para}")
        check(sum(x["words"] for x in group.values()) == words, f"{label}: body word sum")
        rows.update({ref: identity(row) for ref, row in group.items()})
    return rows


def observation(row):
    check(bool(row.get("observation", row.get("observations"))), f"{row['ref']}: observation missing")
    for key in ("read", "manualReadComplete"):
        if key in row:
            check(row[key] is True, f"{row['ref']}: incomplete recorded reading")


def reverse_recorded_changes(row, entries):
    """Undo recorded field edits, checking each exact after-value first."""
    result = copy.deepcopy(row)
    for entry in reversed(entries):
        for change in reversed(entry["changes"]):
            parts = [part.replace("~1", "/").replace("~0", "~")
                     for part in change["path"].split("/")[1:]]
            check(change["path"].startswith("/") and parts, "Recorded field path")
            parent = result
            for part in parts[:-1]:
                parent = parent[int(part)] if isinstance(parent, list) else parent[part]
            key = int(parts[-1]) if isinstance(parent, list) else parts[-1]
            operation = change["op"]
            if operation in ("add", "replace"):
                check(parent[key] == change["after"],
                      f"{row['ref']}: unrecorded after-state at {change['path']}")
                if operation == "add":
                    del parent[key]
                else:
                    parent[key] = copy.deepcopy(change["before"])
            elif operation == "remove":
                check(isinstance(parent, dict) and key not in parent, "Recorded removed field")
                parent[key] = copy.deepcopy(change["before"])
            else:
                check(False, "Unknown recorded edit operation")
    return result


def restore_earlier_para7_rows(data, path, para7_changes):
    # Restore only the revised Para 7 rows. Verify each live row first,
    # then let the original verifier authenticate the complete historical file.
    changes = para7_changes.get(path, {})
    if changes:
        current = json.loads(data)
        rows = ({row["ref"].split(":")[1]: row for row in current}
                if isinstance(current, list) else current["verses"])
        for ref, (after_sha, before) in changes.items():
            verse = ref.split(":")[1]
            compact = lambda row: json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()
            live = compact(rows[verse])
            check(sha(live) == after_sha and data.count(live) == 1, f"Current Para 7 row: {path} {ref}")
            data = data.replace(live, compact(before), 1)
    return data


def para5_identity_overlay(repo):
    """Authenticate the later, disjoint Para 5 edits without new reading credit."""
    raw = (repo / PARA5_DIR / "retained-para6-identity.json.gz").read_bytes()
    check(sha(raw) == PARA5_OVERLAY_SHA, "Pinned later Para 5 identity receipt")
    record = json.loads(gzip.decompress(raw))
    check(record["schemaVersion"] == 1 and record["baselineCommit"] == PARA5_BASELINE,
          "Later Para 5 receipt ancestry")
    check(record["reviewReport"] == PARA5_DIR + "/README.md"
          and record["changedRange"] == ["4:24", "4:147"]
          and record["protectedRange"] == ["4:148", "4:176"]
          and record["newParaSixReadingCredit"] == 0,
          "Later Para 5 receipt scope and no added Para 6 reading credit")
    expected_paths = {"source-vault/easy-hindi/surah-004.json", "data/easy-hindi/004.json",
                      "app/src/main/assets/easy-hindi/004.json"}
    paths = [item["path"] for item in record["files"]]
    check(len(paths) == len(set(paths)) == 3 and set(paths) == expected_paths,
          "Exactly three shared Surah 4 identity files")
    for item in record["files"]:
        names = [change["ref"] for change in item["changedRows"]]
        allowed = [f"4:{number}" for number in range(24, 148)]
        check(names and len(names) == len(set(names))
              and names == [ref for ref in allowed if ref in names],
              f"Only ordered unique Para 5 rows: {item['path']}")
    return {item["path"]: item for item in record["files"]}


def restore_before_para5_word_review(data, path, para5_changes):
    item = para5_changes.get(path)
    if item is None:
        return data
    check(sha(data) == item["afterFileSha256"], f"Current later Para 5 whole-file pin: {path}")
    current = json.loads(data)
    rows = ({row["ref"]: row for row in current} if isinstance(current, list)
            else {"4:" + number: row for number, row in current["verses"].items()})
    check(list(rows) == [f"4:{number}" for number in range(1, 177)],
          f"All 176 shared Surah 4 rows remain present and ordered: {path}")
    compact = lambda row: json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()
    for change in item["changedRows"]:
        ref = change["ref"]
        live, before = compact(rows[ref]), compact(change["before"])
        check(sha(live) == change["afterSha256"] and data.count(live) == 1,
              f"Exact later Para 5 row: {path} {ref}")
        check(sha(before) == change["beforeSha256"] and before != live,
              f"Exact prior Para 5 row: {path} {ref}")
        data = data.replace(live, before, 1)
    check(sha(data) == item["beforeFileSha256"],
          f"Only recorded Para 5 rows changed; every other byte is retained: {path}")
    return data


def para6_overlay(repo):
    raw = (repo / PARA6_OVERLAY).read_bytes()
    check(sha(raw) == PARA6_OVERLAY_SHA, "Pinned fresh Para 6 reverse overlay")
    record = json.loads(gzip.decompress(raw))
    check(record["schemaVersion"] == 1 and record["baselineCommit"] == PARA6_BASELINE
          and record["scope"] == RANGES[6]
          and record["historicalReadingCreditForChangedRows"] == 0,
          "Fresh Para 6 ancestry, exact scope and no historical reading credit")
    expected = {
        *(f"source-vault/easy-hindi/surah-{s:03}.json" for s in (4, 5)),
        *(f"{prefix}/{s:03}.json" for s in (4, 5)
          for prefix in ("data/easy-hindi", "app/src/main/assets/easy-hindi")),
    }
    files = {item["path"]: item for item in record["files"]}
    check(len(files) == len(record["files"]) == 6 and set(files) == expected,
          "Fresh Para 6 overlay contains exactly six source/export/runtime files")
    return files


def restore_earlier_para6_rows(data, path, files):
    item = files.get(path)
    if item is None:
        return data
    check(sha(data) == item["currentFileSha256"], f"Current fresh Para 6 file: {path}")
    current = json.loads(data)
    surah = item["surah"]
    check(surah in (4, 5) and path.endswith(f"{surah:03}.json"),
          f"Fresh Para 6 file coordinate: {path}")
    if isinstance(current, list):
        rows = {row["ref"]: row for row in current}
        check(len(rows) == len(current), f"Unique fresh Para 6 rows: {path}")
    else:
        rows = {f"{surah}:{verse}": row for verse, row in current["verses"].items()}
    changed = [entry["ref"] for entry in item["changedRows"]]
    check(len(set(changed)) == len(changed)
          and changed == [ref for ref in rows if ref in set(changed)]
          and set(changed) <= set(refs(6)), f"Ordered in-scope fresh Para 6 delta: {path}")
    compact = lambda row: json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()
    for entry in item["changedRows"]:
        ref = entry["ref"]
        live, before = compact(rows[ref]), compact(entry["before"])
        check(sha(live) == entry["afterSha256"] and data.count(live) == 1,
              f"Current fresh Para 6 row: {path} {ref}")
        check(sha(before) == entry["beforeSha256"] and before != live,
              f"Historical fresh Para 6 row: {path} {ref}")
        if isinstance(current, list):
            check(entry["before"]["ref"] == ref, f"Historical fresh Para 6 reference: {ref}")
        data = data.replace(live, before, 1)
    check(sha(data) == item["baselineFileSha256"], f"Exact pre-audit Para 6 file: {path}")
    return data


def para5_para6_identity(repo, para5_changes, para6_files):
    """Pin only the combined shared files; retain both original audit archives."""
    raw = (repo / PARA5_PARA6_IDENTITY).read_bytes()
    check(sha(raw) == PARA5_PARA6_IDENTITY_SHA, "Pinned combined Para 5 and Para 6 identity")
    record = json.loads(raw)
    check(record["schemaVersion"] == 1 and record["baselineCommit"] == PARA5_BASELINE == PARA6_BASELINE
          and record["para5Commit"] == PARA5_PARENT and record["para6Commit"] == PARA6_PARENT
          and record["contentVersion"] == "1.3.40" and record["newReadingCredit"] == 0,
          "Combined Para 5 and Para 6 ancestry, edition and no added reading credit")
    check(record["archives"] == {
        PARA5_DIR + "/retained-para6-identity.json.gz": PARA5_OVERLAY_SHA,
        PARA6_OVERLAY: PARA6_OVERLAY_SHA,
    } and record["scopes"] == {"para5": [[4, 24, 147]], "para6": RANGES[6]},
          "Both original archives and their disjoint reading scopes are retained")
    files = {item["path"]: item for item in record["files"]}
    check(len(files) == len(record["files"]) == 3 and set(files) == set(para5_changes)
          and set(files) <= set(para6_files), "Only the three shared Surah 4 file identities advance")
    for path, item in files.items():
        five, six = para5_changes[path], para6_files[path]
        check(item["baselineFileSha256"] == five["beforeFileSha256"] == six["baselineFileSha256"]
              and item["para5FileSha256"] == five["afterFileSha256"]
              and item["para6FileSha256"] == six["currentFileSha256"],
              f"Both original whole-file pins and common baseline remain exact: {path}")
        check(set(change["ref"] for change in five["changedRows"]).isdisjoint(
              change["ref"] for change in six["changedRows"]),
              f"Para 5 and Para 6 recorded row deltas are disjoint: {path}")
    return files


def restore_combined_para5_para6_rows(data, path, para5_changes, para6_files, combined_files):
    item = combined_files.get(path)
    if item is None:
        return restore_earlier_para6_rows(data, path, para6_files)
    check(sha(data) == item["currentFileSha256"], f"Current combined Para 5 and Para 6 file: {path}")

    # First remove only the original Para 6 row delta. The intermediate bytes
    # must match the untouched upstream Para 5 whole-file pin exactly, allowing
    # the original Para 5 verifier to run with every guard unchanged.
    six_on_five = {path: {**para6_files[path],
                          "currentFileSha256": item["currentFileSha256"],
                          "baselineFileSha256": item["para5FileSha256"]}}
    para5_only = restore_earlier_para6_rows(data, path, six_on_five)
    baseline = restore_before_para5_word_review(para5_only, path, para5_changes)

    # Also prove the reverse order: the original Para 5 row delta must expose
    # the exact independently tested Para 6 file. Its original whole-file and
    # per-row guards then run unchanged. No archived before/after row is edited.
    five_on_six = {path: {**para5_changes[path],
                          "afterFileSha256": item["currentFileSha256"],
                          "beforeFileSha256": item["para6FileSha256"]}}
    para6_only = restore_before_para5_word_review(data, path, five_on_six)
    other_baseline = restore_earlier_para6_rows(para6_only, path, para6_files)
    check(baseline == other_baseline and sha(baseline) == item["baselineFileSha256"],
          f"Both disjoint audit reversal orders restore the same exact baseline: {path}")
    return baseline


def para4_identity_overlay(repo):
    """Authenticate disjoint Para 4 edits while retaining every later Surah 4 byte."""
    raw = (repo / PARA4_DIR / "retained-para6-identity.json.gz").read_bytes()
    check(sha(raw) == PARA4_OVERLAY_SHA, "Pinned later Para 4 identity receipt")
    record = json.loads(gzip.decompress(raw))
    check(record["schemaVersion"] == 1 and record["baselineCommit"] == PARA4_BASELINE,
          "Later Para 4 receipt ancestry")
    check(record["reviewReport"] == PARA4_DIR + "/README.md"
          and record["changedRange"] == ["4:1", "4:23"]
          and record["protectedRange"] == ["4:24", "4:176"]
          and record["newParaSixReadingCredit"] == 0,
          "Later Para 4 receipt scope and no added Para 6 reading credit")
    expected_paths = {"source-vault/easy-hindi/surah-004.json", "data/easy-hindi/004.json",
                      "app/src/main/assets/easy-hindi/004.json"}
    paths = [item["path"] for item in record["files"]]
    check(len(paths) == len(set(paths)) == 3 and set(paths) == expected_paths,
          "Exactly three Para 4 shared-file identity records")
    for item in record["files"]:
        names = [change["ref"] for change in item["changedRows"]]
        allowed = [f"4:{number}" for number in range(1, 24)]
        check(names and len(names) == len(set(names))
              and names == [ref for ref in allowed if ref in names],
              f"Only ordered unique Para 4 rows: {item['path']}")
    return {item["path"]: item for item in record["files"]}


def restore_before_para4_word_review(data, path, para4_changes):
    return restore_review_rows(data, path, para4_changes, "Para 4")


def restore_review_rows(data, path, changes, label):
    item = changes.get(path)
    if item is None:
        return data
    check(sha(data) == item["afterFileSha256"], f"Current later {label} whole-file pin: {path}")
    current = json.loads(data)
    rows = ({row["ref"]: row for row in current} if isinstance(current, list)
            else {"4:" + number: row for number, row in current["verses"].items()})
    check(list(rows) == [f"4:{number}" for number in range(1, 177)],
          f"All 176 shared Surah 4 rows remain present and ordered: {path}")
    compact = lambda row: json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()
    for change in item["changedRows"]:
        ref = change["ref"]
        live, before = compact(rows[ref]), compact(change["before"])
        check(sha(live) == change["afterSha256"] and data.count(live) == 1,
              f"Exact later {label} row: {path} {ref}")
        check(sha(before) == change["beforeSha256"] and before != live,
              f"Exact prior {label} row: {path} {ref}")
        data = data.replace(live, before, 1)
    check(sha(data) == item["beforeFileSha256"],
          f"Only recorded {label} rows changed; every other byte is retained: {path}")
    return data


def para4_para6_identity(repo, para4_changes, para6_files, combined_files):
    """Keep both original audits pinned while authenticating their disjoint merge."""
    raw = (repo / PARA4_PARA6_IDENTITY).read_bytes()
    check(sha(raw) == PARA4_PARA6_IDENTITY_SHA, "Pinned combined Para 4 and Para 6 identity")
    record = json.loads(raw)
    check(record["schemaVersion"] == 1
          and record["para4ParentCommit"] == PARA4_PARENT
          and record["para6ParentCommit"] == PARA4_PARA6_UPSTREAM
          and record["commonParentCommit"] == PARA4_BASELINE
          and record["newSemanticReadingCredit"] == 0,
          "Combined Para 4 and Para 6 ancestry and no added reading credit")
    check(record["para4OverlaySha256"] == PARA4_OVERLAY_SHA
          and record["para5Para6IdentitySha256"] == PARA5_PARA6_IDENTITY_SHA
          and record["para6OverlaySha256"] == PARA6_OVERLAY_SHA
          and record["para4SharedScope"] == [[4, 1, 23]]
          and record["para6SharedScope"] == [[4, 148, 176]],
          "Original pinned overlays and disjoint shared scopes")
    entries = record["files"]
    paths = [item["path"] for item in entries]
    check(len(paths) == len(set(paths)) == 3
          and set(paths) == set(para4_changes) == set(combined_files),
          "Exactly three combined Para 4 and Para 6 shared files")
    for item in entries:
        path = item["path"]
        four, six, combined = para4_changes[path], para6_files[path], combined_files[path]
        check(item["para4FileSha256"] == four["afterFileSha256"]
              and item["para5FileSha256"] == four["beforeFileSha256"] == combined["para5FileSha256"]
              and item["para5Para6FileSha256"] == combined["currentFileSha256"],
              f"Both exact parent file pins and common Para 5 state: {path}")
        four_refs = {row["ref"] for row in four["changedRows"]}
        six_refs = {row["ref"] for row in six["changedRows"]}
        check(four_refs.isdisjoint(six_refs), f"Disjoint Para 4 and Para 6 row deltas: {path}")
    return {item["path"]: item for item in entries}


def restore_para4_before_combined_para5_para6(data, path, para4_changes, para6_files, integration_files):
    """Prove both independent parents, then return exact upstream Para 5+6 bytes."""
    item = integration_files.get(path)
    if item is None:
        return data
    check(sha(data) == item["currentFileSha256"], f"Current combined Para 4 and Para 6 file: {path}")

    # Order one: undo only the recorded Para 4 rows. The resulting complete
    # file must match the unchanged upstream Para 5+6 integration identity.
    four_on_six = {path: {**para4_changes[path],
                         "afterFileSha256": item["currentFileSha256"],
                         "beforeFileSha256": item["para5Para6FileSha256"]}}
    upstream = restore_before_para4_word_review(data, path, four_on_six)

    # Order two: undo only the recorded Para 6 rows to recover the independently
    # reviewed Para 4 file. Its original archive then restores the Para 5 parent.
    six_on_four = {path: {**para6_files[path],
                         "currentFileSha256": item["currentFileSha256"],
                         "baselineFileSha256": item["para4FileSha256"]}}
    para4_parent = restore_earlier_para6_rows(data, path, six_on_four)
    five_from_four = restore_before_para4_word_review(para4_parent, path, para4_changes)
    six_on_five = {path: {**para6_files[path],
                         "currentFileSha256": item["para5Para6FileSha256"],
                         "baselineFileSha256": item["para5FileSha256"]}}
    five_from_six = restore_earlier_para6_rows(upstream, path, six_on_five)
    check(five_from_four == five_from_six and sha(five_from_four) == item["para5FileSha256"],
          f"Both Para 4 and Para 6 reversal orders retain the exact Para 5 parent: {path}")
    return upstream


def before_para5_context_followup(repo, path):
    data = (repo / path).read_bytes()
    # Authenticate and reverse only the fresh Para 7 corrections first.
    import runpy
    helper = repo / "docs/easy-hindi-reviews/juz-07-reread-2026-12-09/preserve_previous.py"
    data = runpy.run_path(str(helper))["restore_previous_bytes"](repo, path, data)
    if path not in {"source-vault/easy-hindi/surah-004.json", "data/easy-hindi/004.json",
                    "app/src/main/assets/easy-hindi/004.json"}:
        return data
    archive = (repo / PARA5_DIR / "context-followup-reverse.json.gz").read_bytes()
    check(sha(archive) == "c81c4d2599c203e5bd660eb3e10796fe51ddf424ff896ba9a27128bab4fa1f26", "Pinned Para 5 context follow-up")
    changes = json.loads(gzip.decompress(archive))
    return restore_review_rows(data, path, changes, "Para 5 follow-up")


def bytes_at_rereview(repo, path, para7_editions, para5_changes, para6_files, combined_files, para4_changes, para4_para6_files):
    data = before_para5_context_followup(repo, path)
    data = restore_para4_before_combined_para5_para6(data, path, para4_changes, para6_files, para4_para6_files)
    data = restore_combined_para5_para6_rows(data, path, para5_changes, para6_files, combined_files)
    for edition in para7_editions:
        data = restore_earlier_para7_rows(data, path, edition)
    if path not in INTEGRATION_FILES:
        return data

    # This audit stops at 6:110. Compare its exact live prefix with the original
    # whole-file pin, even when a later edition revises the Para 8 suffix.
    marker = b'"111":{"fullAyahEasy":' if path.startswith("app/") else b'{"ref":"6:111",'
    check(data.count(marker) == 1, f"Unique Para 8 boundary: {path}")
    with ZipFile(repo / REREVIEW_DIR / "surah-006-para8-at-rereview.zip") as archive:
        suffix = archive.read(path)
    check(suffix.startswith(marker), f"Historical Para 8 suffix starts at 6:111: {path}")
    return data[:data.index(marker)] + suffix


def rereview_historical_snapshot(repo):
    """Validate current bytes first, then reconstruct the old pinned identities.

    The overlay carries exact before objects and before/after hashes. The
    original whole-file pins check every live row in this audit’s range,
    and the archived suffix preserves the independent older Para 8 receipts.
    No network, Git checkout, inferred mapping, or reading credit is involved.
    """
    raw = (repo / REREVIEW_DIR / "retained-evidence-overlay.json").read_bytes()
    check(sha(raw) == REREVIEW_OVERLAY_SHA, "Pinned para 5–10 identity overlay")
    record = json.loads(raw)
    check(record["schemaVersion"] == 1 and record["baselineCommit"] == REREVIEW_BASELINE
          and record["edition"] == "1.3.33", "Rereview overlay ancestry and edition")
    check(record["historicalVerifier"] == "docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py"
          and record["reviewReport"] == REREVIEW_DIR + "/README.md"
          and record["changeJournal"] == REREVIEW_DIR + "/changes.json", "Rereview evidence paths")
    check(sha((repo / record["changeJournal"]).read_bytes()) == record["changeJournalSha256"],
          "Pinned rereview change journal")
    paths = [row["path"] for row in record["files"]]
    expected_paths = {
        *(f"source-vault/easy-hindi/surah-{s:03}.json" for s in (4, 5, 6)),
        *(f"{prefix}/{s:03}.json" for s in (4, 5, 6)
          for prefix in ("data/easy-hindi", "app/src/main/assets/easy-hindi")),
    }
    check(len(paths) == len(set(paths)) == 9 and set(paths) == expected_paths,
          "Exactly nine rereviewed historical content files")
    para7_archive = (repo / Path(record["historicalVerifier"]).parent / "para7-before-1.3.37.json.gz").read_bytes()
    check(sha(para7_archive) == "830c9fe911c8b0961ea83e4bd4c6124ef4a3bd844d640f3cd7d5276cd34fa785", "Pinned Para 7 changes")
    latest_archive = (AUDIT / "para7-before-1.3.38.json.gz").read_bytes()
    check(sha(latest_archive) == "3e228a47519301b20040bfe0ef010023075d5d832209cabe3077c781dc0df3d8", "Pinned Para 7 context corrections")
    para7_editions = [json.loads(gzip.decompress(blob)) for blob in (latest_archive, para7_archive)]
    para6_files = para6_overlay(repo)
    para5_changes = para5_identity_overlay(repo)
    combined_files = para5_para6_identity(repo, para5_changes, para6_files)
    para4_changes = para4_identity_overlay(repo)
    para4_para6_files = para4_para6_identity(repo, para4_changes, para6_files, combined_files)
    restored, pins = {}, {}
    for item in record["files"]:
        path, surah = item["path"], item["surah"]
        current_bytes = bytes_at_rereview(repo, path, para7_editions, para5_changes, para6_files, combined_files, para4_changes, para4_para6_files)
        check(sha(current_bytes) == item["currentFileSha256"], f"Rereview file hash: {path}")
        current = json.loads(current_bytes)
        check(digest(current) == item["currentCanonicalSha256"], f"Current canonical rereview file: {path}")
        result = copy.deepcopy(current)
        if item["format"] == "rows":
            check(isinstance(result, list), f"Rereview array format: {path}")
            positions = {row["ref"]: index for index, row in enumerate(result)}
            check(len(positions) == len(result), f"Unique current rereview rows: {path}")
            current_rows = {row["ref"]: row for row in current}
        else:
            check(item["format"] == "verses" and isinstance(result, dict), f"Rereview verses format: {path}")
            envelope = {key: value for key, value in current.items() if key != "verses"}
            check(digest(envelope) == item["currentEnvelopeSha256"], f"Current runtime envelope: {path}")
            check("verses" not in item["baselineEnvelope"], f"Historical runtime envelope: {path}")
            current_rows = {f"{surah}:{key}": row for key, row in current["verses"].items()}
            positions = {ref: ref.split(":")[1] for ref in current_rows}
        entries = item["changedRows"]
        changed_refs = [entry["ref"] for entry in entries]
        check(len(changed_refs) == len(set(changed_refs))
              and changed_refs == [ref for ref in current_rows if ref in set(changed_refs)],
              f"Ordered unique changed rereview rows: {path}")
        for entry in entries:
            ref = entry["ref"]
            check(ref in current_rows and ref.startswith(f"{surah}:"), f"Rereview row scope: {ref}")
            check(digest(current_rows[ref]) == entry["afterSha256"], f"Exact current rereview row: {ref}")
            check(digest(entry["before"]) == entry["beforeSha256"]
                  and entry["beforeSha256"] != entry["afterSha256"], f"Exact historical rereview row: {ref}")
            if item["format"] == "rows":
                check(entry["before"]["ref"] == ref, f"Historical rereview reference: {ref}")
                result[positions[ref]] = copy.deepcopy(entry["before"])
            else:
                result["verses"][positions[ref]] = copy.deepcopy(entry["before"])
        if item["format"] == "verses":
            result = {**copy.deepcopy(item["baselineEnvelope"]), "verses": result["verses"]}
        check(digest(result) == item["baselineCanonicalSha256"], f"Reconstructed historical file: {path}")
        restored[path], pins[path] = result, item
    return restored, pins


def build_coverage(repo, audit=AUDIT):
    historical_snapshot, rereview_pins = rereview_historical_snapshot(repo)

    def historical_load(path):
        relative = str(path.relative_to(repo))
        return copy.deepcopy(historical_snapshot[relative]) if relative in historical_snapshot else load(path)

    evidence = audit / "evidence"
    historical_names = sorted(list(FULL.values()) + list(DELTA.values()) + EXTRA)
    names = sorted(historical_names + ["integration-freeze.json", "upstream-integration-identity.json"])
    raw = {name: (evidence / name).read_bytes() for name in names}
    docs = {name: json.loads(data) for name, data in raw.items()}
    for name, expected in [("reading-freeze.json", READ_SHA),
                           ("delta-reading-freeze.json", DELTA_SHA),
                           ("final-content-freeze.json", FINAL_SHA),
                           ("integration-freeze.json", INTEGRATION_SHA),
                           ("upstream-integration-identity.json", INTEGRATION_PROOF_SHA)]:
        check(sha(raw[name]) == expected, f"{name}: preserved manifest hash")
    old, delta, final = [docs[n] for n in EXTRA[:3]]
    old_rows, delta_rows, final_rows = [manifest_rows(m, n) for m, n in zip((old, delta, final), EXTRA[:3])]
    integration, proof = docs["integration-freeze.json"], docs["upstream-integration-identity.json"]
    integrated_rows = manifest_rows(integration, "integration-freeze.json")
    all_refs = refs(6) + refs(7)
    changed = [ref for ref in all_refs if old_rows[ref] != delta_rows[ref]]
    check(changed == list(CARDS), "Exactly the three approved ayahs changed after full readings")
    check(delta_rows == final_rows, "Serialization changed a canonical content row")
    check(integrated_rows == final_rows, "Upstream integration changed a reviewed canonical row")
    check(final["deltaReadingManifestSha256"] == DELTA_SHA, "Final manifest delta ancestry")
    check(final["priorFreezeManifestSha256"] == READ_SHA, "Final manifest original ancestry")
    check((integration["reviewedContentManifestSha256"], integration["upstreamCommit"],
           integration["reviewedCommit"], integration["edition"]) ==
          (FINAL_SHA, UPSTREAM_COMMIT, REVIEWED_COMMIT, "1.3.31"), "Pinned integration ancestry and edition")
    check((proof["reviewedContentManifestSha256"], proof["integrationManifestSha256"],
           proof["upstreamCommit"], proof["reviewedCommit"]) ==
          (FINAL_SHA, INTEGRATION_SHA, UPSTREAM_COMMIT, REVIEWED_COMMIT), "Pinned integration evidence ancestry")
    check([p for p in final["files"] if final["files"][p] != integration["files"][p]] == INTEGRATION_FILES
          and proof["changedHistoricalFrozenFiles"] == INTEGRATION_FILES,
          "Integration may change only the three historical surah006 file hashes")
    check(proof["reviewedRowsUnchanged"] == 259 and proof["unchangedHistoricalFrozenFileCount"] == 11,
          "Integration receipt counts")
    preserved = proof["preservedEvidenceFilesSha256"]
    check(set(preserved) == {"evidence/" + n for n in historical_names}, "Exactly 14 historical evidence files retained")
    for name in historical_names:
        check(sha(raw[name]) == preserved["evidence/" + name], f"{name}: historical evidence bytes changed")
    # A later, separately read Para8 audit changes only the other part of the
    # shared Surah6 files. Keep all historical receipts and the 259 owned rows
    # pinned; advance the three whole-file pins only through its exact receipt.
    followup_path = repo / FOLLOWUP_DIR / "shared-surah-006-identity.json"
    followup_raw = followup_path.read_bytes()
    check(sha(followup_raw) == FOLLOWUP_SHA, "Pinned disjoint Para8 follow-up identity")
    followup = json.loads(followup_raw)
    change_raw = (repo / FOLLOWUP_DIR / "changes.json").read_bytes()
    check(sha(change_raw) == FOLLOWUP_CHANGES_SHA == followup["changeJournalSha256"],
          "Pinned manual change journal")
    journal = json.loads(change_raw)
    check(followup["baselineCommit"] == journal["baselineCommit"] == FOLLOWUP_BASELINE
          and followup["priorIntegrationManifestSha256"] == INTEGRATION_SHA
          and followup["edition"] == "1.3.32", "Disjoint follow-up ancestry")
    check(followup["changeJournal"] == FOLLOWUP_DIR + "/changes.json"
          and followup["reviewReport"] == FOLLOWUP_DIR + "/README.md", "Follow-up source records")
    check(followup["protectedParaRange"] == [6, 7]
          and followup["protectedReviewedAyahsUnchanged"] == 259
          and followup["protectedBodyWords"] == 5277
          and followup["newParaSixSevenReadingCredit"] == 0
          and followup["protectedRowsSha256"] == digest(integrated_rows),
          "All 259 earlier reviewed identities retained with no new reading credit")
    check(set(followup["filesBefore"]) == set(followup["filesAfter"]) == set(INTEGRATION_FILES),
          "Only the three shared Surah6 files may advance")
    for path in INTEGRATION_FILES:
        check(followup["filesBefore"][path] == integration["files"][path], "Follow-up before-file identity")
    for path, expected in integration["files"].items():
        if path in INTEGRATION_FILES:
            expected = followup["filesAfter"][path]
        if path in rereview_pins:
            # Current bytes and their canonical rows were verified above. This
            # older receipt must still pin the exact before-file identity.
            check(rereview_pins[path]["baselineFileSha256"] == expected,
                  f"Historical file identity before rereview: {path}")
        else:
            check(sha((repo / path).read_bytes()) == expected, f"Current file hash: {path}")

    # Check every historical row against the independently pinned reconstruction.
    # Changed current rows remain covered by the newer rereview record above.
    current, objects = {}, {}
    for sur in (4, 5, 6):
        source_list = historical_load(repo / f"source-vault/easy-hindi/surah-{sur:03}.json")
        expanded_list = historical_load(repo / f"data/easy-hindi/{sur:03}.json")
        source = {x["ref"]: x for x in source_list}
        expanded = {x["ref"]: x for x in expanded_list}
        runtime = historical_load(repo / f"app/src/main/assets/easy-hindi/{sur:03}.json")["verses"]
        check(len(source) == len(source_list) and len(expanded) == len(expanded_list), "Duplicate current row")
        if sur == 6:
            whole_six = {"sourceSha256": source, "exportSha256": expanded,
                         "runtimeSha256": {"6:" + k: row for k, row in runtime.items()}}
        for ref in (x for x in all_refs if x.startswith(f"{sur}:")):
            s, e, r = source[ref], expanded[ref], runtime[ref.split(":")[1]]
            tokens = [t for c in e["clauses"] for t in c["arTokens"]]
            check([t["id"] for t in tokens] == [f"w{i}" for i in range(1, len(tokens) + 1)],
                  f"{ref}: contiguous Arabic word coverage")
            check(r["wordCount"] == len(tokens), f"{ref}: runtime word count")
            current[ref] = {"ref": ref, "words": len(tokens),
                            **dict(zip(HASH_KEYS, map(digest, (s, e, r))))}
            objects[ref] = (s, e, r)
    check(current == integrated_rows, "Current 259 source/export/runtime rows differ from integration manifest")

    # These 55 ayahs are outside this manual review. The separately pinned Para8
    # follow-up records their current identity without adding Para6/7 credit.
    outside = [f"6:{a}" for a in range(111, 166)]
    whole_six_refs = [f"6:{a}" for a in range(1, 166)]
    for layer in HASH_KEYS:
        check(list(whole_six[layer]) == whole_six_refs, f"{layer}: exactly 165 ordered surah006 rows")
    upstream_rows = indexed(proof["upstreamRows"], outside, "Pinned upstream outside-scope rows")
    followup_rows = indexed(followup["rows"], outside, "Pinned follow-up outside-scope rows")
    check((followup["sharedRange"], followup["sharedAyahs"], followup["sharedBodyWords"],
           followup["unchangedSharedAyahs"]) == ([6, 111, 165], 55, 1143, 34), "Follow-up exact shared scope")
    changed_shared = [ref for ref in outside if followup_rows[ref] != upstream_rows[ref]]
    recorded_edits = {}
    for loop in journal["loops"]:
        for entry in loop["entries"]:
            if entry["ref"].startswith("6:"):
                recorded_edits.setdefault(entry["ref"], []).append(entry)
    check(len(changed_shared) == 21 and changed_shared == followup["changedRefs"]
          and set(changed_shared) == set(recorded_edits), "Exactly 21 independently recorded Para8 edits")
    publication_rows = indexed(proof["publicationRowsOutsideReview"], outside, "Historical outside-scope rows")
    publication_source = indexed(proof["publicationSourceRowsOutsideReview"], outside, "Historical source reconstruction")
    check(proof["upstreamOutsideReviewRange"] == [6, 111, 165] and proof["upstreamOutsideReviewAyahs"] == 55,
          "Upstream integration range")
    check(sum(r["words"] for r in upstream_rows.values()) == proof["upstreamOutsideReviewBodyWords"] == 1143,
          "Upstream outside-scope body word count")
    check(set(proof["upstreamFileSha256"]) == set(INTEGRATION_FILES), "Pinned upstream file scope")
    for path in INTEGRATION_FILES:
        check(proof["publicationFileSha256"][path] == final["files"][path], "Historical publication file identity")
    for ref in outside:
        words = sum(len(c["arTokens"]) for c in whole_six["exportSha256"][ref]["clauses"])
        actual = {"ref": ref, "words": words,
                  **{layer: digest(whole_six[layer][ref]) for layer in HASH_KEYS}}
        check(actual == followup_rows[ref], f"{ref}: current content differs from pinned follow-up")
        check(words == upstream_rows[ref]["words"], f"{ref}: unchanged canonical word count")
        if ref in recorded_edits:
            restored = reverse_recorded_changes(whole_six["sourceSha256"][ref], recorded_edits[ref])
            check(digest(restored) == upstream_rows[ref]["sourceSha256"],
                  f"{ref}: recorded edits do not restore the pinned baseline")
        else:
            check(actual == upstream_rows[ref], f"{ref}: unreviewed outside-scope change")
        check(whole_six["runtimeSha256"][ref]["wordCount"] == words, f"{ref}: upstream runtime word count")
        check(digest(publication_source[ref]) == publication_rows[ref]["sourceSha256"],
              f"{ref}: historical source reconstruction hash")
    historical_six_source = [whole_six["sourceSha256"][f"6:{a}"] for a in range(1, 111)] + list(publication_source.values())
    compact_historical_six = ("[\n" + ",\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":"))
                                               for row in historical_six_source) + "\n]\n").encode()
    check(sha(compact_historical_six) == final["files"]["source-vault/easy-hindi/surah-006.json"],
          "Reconstructed historical surah006 publication bytes")
    comparisons = {}
    for name in TRANSLATIONS:
        data = load(repo / f"source-vault/translations/{name}.json")
        rows = data["quran"] if "quran" in data else [x for values in data.values() for x in values]
        comparisons[name] = {f"{x['chapter']}:{x['verse']}": x for x in rows}
        check(len(comparisons[name]) == len(rows), f"{name}: duplicate reference row")
    reference_hash = lambda ref: digest({n: comparisons[n][ref] for n in TRANSLATIONS})
    opening_export = load(repo / "data/easy-hindi/001.json")[0]
    opening_runtime = load(repo / "app/src/main/assets/fatiha-hindi.json")["verses"]["1"]
    check(opening_export["ref"] == "1:1", "Canonical opening identity")
    check(sum(len(c["arTokens"]) for c in opening_export["clauses"]) == 4, "Four opening words")
    opening_hashes = {"exportSha256": digest(opening_export), "runtimeSha256": digest(opening_runtime),
                      "referenceSha256": reference_hash("1:1")}

    # Preserve and validate the full receipts at their actual, historical freeze.
    receipts = {}
    for (para, number), name in FULL.items():
        receipt = docs[name]
        expected_status = f"COMPLETE_FINAL_READING_{number}" if para == 6 else "COMPLETE_READ_WITH_3_PENDING_CARD_CORRECTIONS"
        check(receipt["status"] == expected_status, f"{name}: historical completion status")
        check(receipt.get("manifestSha256", receipt.get("freezeManifestSha256")) == READ_SHA, f"{name}: reading freeze")
        for key in ("freezeFiles", "frozenFileSha256"):
            if key in receipt:
                check(receipt[key] == old["files"], f"{name}: original frozen file identities")
        ayahs, words = COUNTS[para]
        check(receipt.get("ayahsRead", receipt.get("completedAyahs")) == ayahs, f"{name}: ayah count")
        check(receipt.get("bodyWordsRead", receipt.get("completedArabicBodyWords")) == words, f"{name}: word count")
        check(receipt.get("openingWordsRead", receipt.get("completedOpeningWords")) == 4, f"{name}: opening count")
        rows = receipt.get("ayahs", receipt.get("coverage", receipt.get("rows")))
        rows = indexed(rows, refs(para), name)
        for ref, row in rows.items():
            check(identity(row) == old_rows[ref], f"{name} {ref}: actual original row hashes")
            observation(row)
            if "referenceSha256" in row:
                check(row["referenceSha256"] == reference_hash(ref), f"{name} {ref}: reference hashes")
        check(sum(identity(x)["words"] for x in rows.values()) == words, f"{name}: coverage word sum")
        opening = receipt["opening"]
        check(opening.get("words", opening.get("arabicWords")) == 4, f"{name}: opening receipt")
        check(bool(opening.get("observation", opening.get("observations"))), f"{name}: opening observation")
        for key, actual in [("exportSha256", opening_hashes["exportSha256"]),
                            ("expandedRowSha256", opening_hashes["exportSha256"]),
                            ("runtimeAssetRowSha256", opening_hashes["runtimeSha256"]),
                            ("fatihaRuntimeRowSha256", opening_hashes["runtimeSha256"]),
                            ("referenceSha256", opening_hashes["referenceSha256"])]:
            if key in opening:
                check(opening[key] == actual, f"{name}: opening {key}")
        if para == 6:
            check(receipt["unresolvedDefects"] == [], f"{name}: unresolved defect")
            for note_hash, note in receipt["notes"].items():
                check(digest(note["text"]) == note_hash, f"{name}: literal note dictionary hash")
        else:
            check([(x["ref"], x["word"]) for x in receipt["findings"]] == list(CARDS.items()),
                  f"{name}: historical findings must be exactly the three resolved cards")
        receipts[para, number] = rows
    dictionary = docs["final-root-note-dictionary.json"]
    metadata = docs[FULL[7, 2]]["noteDictionary"]
    check(sha(raw[metadata["file"]]) == metadata["sha256"], "Root original note dictionary hash")
    check(len(dictionary) == metadata["uniqueNotesRead"] == 201, "Root note dictionary count")
    check([x["id"] for x in dictionary] == list(range(1, 202)), "Root note dictionary IDs")
    check([i for lo, hi in metadata["rangesRead"] for i in range(lo, hi + 1)] == list(range(1, 202)),
          "Root note dictionary complete recorded coverage")
    batches = docs[FULL[7, 2]]["batches"]
    check(all(b["allOutputRead"] is True and b["truncated"] is False for b in batches),
          "Root full-reading batches are recorded as completely read without truncation")
    batch_refs = [ref for b in batches for ref in
                  (b["refs"] if "refs" in b else
                   [f"{b['surah']}:{a}" for a in range(b["firstAyah"], b["lastAyah"] + 1)])]
    check(batch_refs == refs(7), "Root full-reading batches cover the complete ordered scope")

    delta_receipts = {}
    for number, name in DELTA.items():
        receipt = docs[name]
        check(receipt["status"].startswith("COMPLETE_"), f"{name}: completion status")
        check(receipt["manifestSha256"] == DELTA_SHA, f"{name}: actual postpatch reading freeze")
        check((receipt["ayahsRead"], receipt["bodyWordsRead"]) == (3, 60), f"{name}: complete three-ayah scope")
        unresolved = receipt.get("remainingDefects", receipt.get("unresolvedDefects"))
        check(unresolved == [], f"{name}: unresolved defects after patch")
        rows = indexed(receipt["coverage"], list(CARDS), name)
        for ref, row in rows.items():
            check(identity(row) == delta_rows[ref], f"{name} {ref}: final delta row hashes")
            observation(row)
            if "referenceSha256" in row:
                check(row["referenceSha256"] == reference_hash(ref), f"{name} {ref}: reference hashes")
        check(sum(x["words"] for x in rows.values()) == 60, f"{name}: delta word sum")
        delta_receipts[number] = rows
    first_delta = docs[DELTA[1]]
    check(first_delta["originalReceiptSha256"] == sha(raw[FULL[7, 1]]), "Delta links to byte-exact original receipt")
    check([(x["ref"], x["word"]) for x in first_delta["resolvedOriginalFindings"]] == list(CARDS.items()),
          "All three original findings have recorded postpatch closure")

    continuity = docs["final-delta-continuity.json"]
    check((continuity["originalManifestSha256"], continuity["finalManifestSha256"]) == (READ_SHA, DELTA_SHA),
          "Continuity uses original and delta reading manifests")
    check([x["ref"] for x in continuity["changedAyahs"]] == list(CARDS), "Continuity changed scope")
    for item in continuity["changedAyahs"]:
        check(item["before"] == old_rows[item["ref"]] and item["after"] == delta_rows[item["ref"]], "Continuity exact row transition")
    unchanged = [ref for ref in all_refs if ref not in CARDS]
    check(continuity["unchangedRefs"] == unchanged and continuity["unchangedAyahCount"] == 256, "256 unchanged ayahs")

    # The applied record embeds the complete before/after source rows, so the
    # narrow patch can be checked without shipping or checking out a baseline.
    proposals = indexed(docs["late-card-proposed.json"]["entries"], list(CARDS), "Late proposals")
    applied = indexed(docs["late-card-applied.json"]["entries"], list(CARDS), "Applied cards")
    for ref, word in CARDS.items():
        before, after = applied[ref]["sourceBefore"], applied[ref]["sourceAfter"]
        check(digest(before) == old_rows[ref]["sourceSha256"], f"{ref}: preserved prepatch source")
        check(digest(after) == final_rows[ref]["sourceSha256"] and after == objects[ref][0], f"{ref}: applied source")
        expected = copy.deepcopy(before)
        for clause in expected["clauses"]:
            for i, link in enumerate(clause["links"]):
                if link[:2] == [word, word]:
                    check(link == proposals[ref]["sourceLinkBefore"], f"{ref}: exact original card")
                    clause["links"][i] = proposals[ref]["sourceLinkAfter"]
        expected.setdefault("wordMeanings", {}).update(proposals[ref]["wordMeaningsMerge"])
        check(expected == after, f"{ref}: only the approved source card changed")
    serial = docs["serialization-and-metadata-identity.json"]
    check((serial["testedContentManifestSha256"], serial["finalContentManifestSha256"]) == (DELTA_SHA, FINAL_SHA),
          "Serialization proof manifest transition")
    whitespace_files = [f"source-vault/easy-hindi/surah-{s:03}.json" for s in (5, 6)]
    check([x["path"] for x in serial["files"]] == whitespace_files
          and serial["changedFrozenFiles"] == whitespace_files, "Serialization receipt has exactly both source files")
    check([p for p in delta["files"] if delta["files"][p] != final["files"][p]] == whitespace_files,
          "Only the two source file serializations changed")
    check(serial["semanticRowsChanged"] == 0 and serial["all259SourceExportRuntimeRowFingerprintsUnchanged"] is True,
          "Serialization proof preserves all rows")
    for item in serial["files"]:
        check(item["path"] in whitespace_files and item["beforeSha256"] == delta["files"][item["path"]]
              and item["afterSha256"] == final["files"][item["path"]] and item["canonicalJsonUnchanged"] is True,
              "Serialization file identity")
        # Reproduce the delta freeze's original pretty serialization from the
        # current parsed source; this proves whole-file JSON identity offline.
        historical_source = (historical_six_source if item["path"] == "source-vault/easy-hindi/surah-006.json"
                             else historical_load(repo / item["path"]))
        previous_bytes = (json.dumps(historical_source, ensure_ascii=False, indent=2) + "\n").encode()
        check(sha(previous_bytes) == item["beforeSha256"], f"{item['path']}: whitespace-only serialization")
    for path in REQUIRED_FILES:
        if path.startswith("source-vault/translations/") or path in ("data/easy-hindi/001.json", "app/src/main/assets/fatiha-hindi.json"):
            check(old["files"][path] == delta["files"][path] == final["files"][path], "Opening/reference bytes unchanged")

    rows = []
    for para in RANGES:
        for ref in refs(para):
            readings = []
            for number in (1, 2):
                patched = ref in CARDS
                credited = delta_receipts[number][ref] if patched else receipts[para, number][ref]
                readings.append({"pass": number, "fullReadingReceipt": "evidence/" + FULL[para, number],
                                 "creditedReceipt": "evidence/" + (DELTA[number] if patched else FULL[para, number]),
                                 "basis": "fresh_postpatch_complete_ayah" if patched else "unchanged_canonical_row",
                                 "recordedManifestSha256": DELTA_SHA if patched else READ_SHA,
                                 "recordedIdentity": identity(credited)})
            rows.append({"ref": ref, "para": para, "words": final_rows[ref]["words"],
                         "readingFreezeIdentity": old_rows[ref], "finalContentIdentity": final_rows[ref],
                         "readings": readings})
    return {
        "schemaVersion": 3, "status": "TWO_COMPLETE_MANUAL_READINGS_RETAINED_AFTER_DISJOINT_FOLLOWUP_REVIEW",
        "verificationScope": "Mechanical identity, counts, contiguous coverage and recorded defect closure only. Semantic reading is evidenced by the preserved manual receipts; this verifier does not perform or prove it.",
        "metadataScope": "The serialization receipt is checked here for content file and canonical-row continuity. Its separate builder/audit-metadata and test claims are retained as historical evidence; they are covered by the independent scope/test reports, not extra current-file pins in this content verifier.",
        "evidenceFilesSha256": {"evidence/" + n: sha(raw[n]) for n in names},
        "readingFreezeSha256": READ_SHA, "deltaReadingFreezeSha256": DELTA_SHA, "finalContentFreezeSha256": FINAL_SHA,
        "integratedContentFreezeSha256": INTEGRATION_SHA,
        "integration": {"manifest": "evidence/integration-freeze.json", "proof": "evidence/upstream-integration-identity.json",
                        "reviewedCommit": REVIEWED_COMMIT, "upstreamCommit": UPSTREAM_COMMIT,
                        "reviewedRowsUnchanged": 259, "changedHistoricalFrozenFiles": INTEGRATION_FILES,
                        "outsideReviewRange": [6, 111, 165], "outsideReviewAyahs": 55, "outsideReviewBodyWords": 1143,
                        "scopeLimit": "Historical upstream identities and the f8f942 publication freeze remain pinned. The later separate Para8 follow-up advances only outside-scope content through its own exact identity record; no Para6/7 manual-reading credit is added."},
        "laterSharedSurahReview": {
            "identityRecord": FOLLOWUP_DIR + "/shared-surah-006-identity.json",
            "identitySha256": FOLLOWUP_SHA, "changeJournalSha256": FOLLOWUP_CHANGES_SHA,
            "baselineCommit": FOLLOWUP_BASELINE, "edition": "1.3.32",
            "protectedReviewedRowsUnchanged": 259, "otherFrozenFilesUnchanged": 11,
            "outsideReviewRange": [6, 111, 165], "outsideReviewAyahs": 55,
            "changedRefs": changed_shared, "unchangedSharedAyahs": 34,
            "recordedSourceEditsReverseToPinnedBaseline": True, "newParaSixSevenReadingCredit": 0},
        "totals": {"ayahs": 259, "bodyWordsPerReading": 5277, "displayedOpeningWordsPerReading": 8,
                   "canonicalOpeningWords": 4, "totalWordsPerReading": 5285, "finalAyahReadingInstances": 518,
                   "unchangedAyahs": 256, "changedAyahsFreshlyRereadTwice": 3, "deltaWordsPerReading": 60},
        "paras": {str(p): {"ranges": RANGES[p], "ayahs": COUNTS[p][0], "bodyWords": COUNTS[p][1], "openingWords": 4} for p in RANGES},
        "changedAyahs": list(CARDS), "rows": rows,
        "openings": [{"para": p, "canonicalRef": "1:1", "words": 4, **opening_hashes,
                      "receipts": ["evidence/" + FULL[p, n] for n in (1, 2)],
                      "basis": "Original complete opening readings; opening and reference file hashes unchanged across all three freezes."} for p in RANGES],
        "unresolvedDefects": [],
        "historicalStatusPolicy": "Original pending-card and pre-regeneration statuses remain unchanged in raw evidence. The final three findings are closed only by the applied record plus both fresh complete-ayah delta receipts.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--write-coverage", action="store_true", help="Reproduce the normalized index after all evidence/content checks pass")
    args = parser.parse_args()
    try:
        expected = build_coverage(args.repo.resolve())
        coverage = AUDIT / "final-two-read-coverage.json"
        if args.write_coverage:
            coverage.write_text(json.dumps(expected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        check(load(coverage) == expected, "Normalized coverage differs from the preserved receipts and final content")
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: exact disjoint Para 5 and Para 6 deltas and both commuting pre-audit byte reconstructions; "
          "exact 1.3.33 rereview pins and reversible historical reconstruction; "
          "14 historical content/reference/opening files; 259 historical source/export/runtime rows; "
          "two complete recorded readings (5277 body + 8 displayed opening words each); "
          "256 unchanged ayahs + 3 ayahs/60 words freshly reread twice; no recorded unresolved defects; "
          "55 outside-scope ayahs match the separately pinned Para8 follow-up (21 changed, 34 retained). "
          "Historical receipts and coverage remain unchanged; no old reading credit is applied to changed rows. "
          "Mechanical verification only; new semantic reading is documented in the separate rereview ledgers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
