#!/usr/bin/env python3
"""Check the Para 7 review, literal expectations, and runtime/export parity.

The recorded readings were performed by the reviewers. This program validates
their coverage and the resulting data; it does not perform a semantic reading.
Native Android tests independently execute the production touch handlers.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
DIRECTORY = "docs/easy-hindi-reviews/juz-07-reread-2026-12-09"
BASELINE = "42623728faa491c0e9920d131172e8d2de71662b"
READING_BASELINE = "590a42962349cf02859fca1803766ddddeaaa18c"
FIXTURE_COUNTS = {"literal": 120, "reverse": 94, "note": 95}
FIXTURE_FILES = {"literal": "native-literal-cases.json",
                 "reverse": "native-reverse-cases.json",
                 "note": "native-card-cases.json"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def row_digest(row):
    return digest(json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def helpers(root=ROOT):
    # Reuse the already accepted format reader and character-mask comparison.
    # Its fixed Para 14 coverage/publication entrypoints are never invoked here.
    return module("para7_literal_helpers", Path(root) /
                  "docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py")


def refs():
    return [f"5:{a}" for a in range(82, 121)] + [f"6:{a}" for a in range(1, 111)]


def paths(surah):
    return (f"source-vault/easy-hindi/surah-{surah:03}.json",
            f"data/easy-hindi/{surah:03}.json",
            f"app/src/main/assets/easy-hindi/{surah:03}.json")


def load(root=ROOT, baseline=False):
    root = Path(root)
    def read(path):
        if baseline:
            return subprocess.check_output(["git", "show", BASELINE + ":" + path], cwd=root)
        return (root / path).read_bytes()
    return {s: [json.loads(read(p)) for p in paths(s)] for s in (5, 6)}


def scope_checks(before, after):
    wanted, changed, preserved = set(refs()), {"source": [], "export": [], "runtime": []}, 0
    for s in (5, 6):
        for index, kind in enumerate(changed):
            a, b = before[s][index], after[s][index]
            if kind == "runtime":
                require({k: v for k, v in a.items() if k != "verses"}
                        == {k: v for k, v in b.items() if k != "verses"}, "Runtime envelope changed")
                require(list(a["verses"]) == list(b["verses"]), "Runtime verse inventory changed")
                pairs = [(f"{s}:{n}", old, b["verses"][n]) for n, old in a["verses"].items()]
            else:
                require([r["ref"] for r in a] == [r["ref"] for r in b], "Source/export inventory changed")
                pairs = [(old["ref"], old, new) for old, new in zip(a, b)]
            for ref, old, new in pairs:
                if ref not in wanted:
                    require(old == new, f"Out-of-scope change: {kind} {ref}")
                    preserved += 1
                elif old != new:
                    changed[kind].append(ref)
    require(len(changed["source"]) == 73, "Expected the 73 independently reviewed source changes")
    require(preserved == 408, "Adjacent para preservation count differs")
    return {"changed": changed, "preservedNeighbourLayerRows": preserved}


def content_checks(layers, canonical, helper):
    views, counters = {}, {"ayahs": 0, "bodyWords": 0, "clauses": 0,
                           "hindiSegments": 0, "lexicalHindiSegments": 0,
                           "cardTripletsCompared": 0, "sharedHindiSegments": 0}
    for ref in refs():
        s, a = map(int, ref.split(":"))
        source, export, runtime = layers[s]
        authored, expanded, compact = source[a - 1], export[a - 1], runtime["verses"][str(a)]
        require(authored["ref"] == expanded["ref"] == ref, "Coordinate mismatch: " + ref)
        require(authored["fullAyahEasy"] == expanded["fullAyahEasy"] == compact["fullAyahEasy"],
                "Paragraph differs between source/export/runtime: " + ref)
        require(authored["teacherSummary"] == expanded["teacherSummary"] == compact["teacherSummary"],
                "Summary differs between source/export/runtime: " + ref)
        view = helper.verse_view(compact)
        views[ref] = view
        words = [w for c in expanded["clauses"] for w in c["arTokens"]]
        require([w["id"] for w in words] == [f"w{i}" for i in range(1, len(canonical[ref]) + 1)],
                "Arabic word positions omitted or duplicated: " + ref)
        require([w["text"] for w in words] == canonical[ref], "Canonical Arabic altered: " + ref)
        require(compact["wordCount"] == len(words), "Runtime word count differs: " + ref)
        require(all(l[0] == l[1] for c in compact["clauses"] for l in c["links"]),
                "A Para 7 word was replaced with a multiword Arabic target: " + ref)
        require(len(expanded["clauses"]) == len(compact["clauses"]), "Clause counts differ: " + ref)
        for ec, cc in zip(expanded["clauses"], compact["clauses"]):
            require((ec["startWord"], ec["endWord"], ec["clauseHindi"])
                    == (cc["links"][0][0], cc["links"][-1][1], "".join(t[1] for t in cc["hindi"])),
                    "Clause boundaries/text differ: " + ref)
            require(len(ec["hiTokens"]) == len(cc["hindi"]), "Hindi segment count differs: " + ref)
            for et, ct in zip(ec["hiTokens"], cc["hindi"]):
                require(et["text"] == ct[1] and et["linkId"] == (f"w{ct[0]}" if ct[0] else None),
                        "Primary Hindi target differs: " + ref)
                require(et.get("sharedLinkIds", []) == [f"w{n}" for n in (ct[2] if len(ct) == 3 and ct[0] else [])],
                        "Shared Hindi owners differ: " + ref)
        for word in words:
            n = int(word["id"][1:])
            expected = {"base": word["baseMeaning"], "context": word["contextMeaning"], "note": word["teacherNote"]}
            require(view["cards"][n] == expected, f"Runtime/export word card differs: {ref} w{n}")
            require(helper.selected_offsets(view, n), f"Arabic word has no lexical Hindi selection: {ref} w{n}")
            counters["cardTripletsCompared"] += 1
        for span in view["spans"]:
            if any(helper.lexical(c) for c in span["text"]):
                require(len(span["primary"]) == 1 and span["owners"], "Unlinked or grouped Hindi text: " + ref)
                require(span["continuedFrom"] is None, "Unexpected cross-ayah substitute target: " + ref)
                counters["lexicalHindiSegments"] += 1
            counters["sharedHindiSegments"] += len(span["owners"]) > 1
        counters["ayahs"] += 1
        counters["bodyWords"] += len(words)
        counters["clauses"] += len(compact["clauses"])
        counters["hindiSegments"] += len(view["spans"])
    require((counters["ayahs"], counters["bodyWords"], counters["cardTripletsCompared"]) == (149, 2774, 2774),
            "Complete Para 7 coverage differs")
    return views, counters


def fixture_checks(root, layers, views, helper):
    directory = Path(root) / DIRECTORY
    fixtures = {kind: json.loads((directory / name).read_text()) for kind, name in FIXTURE_FILES.items()}
    require({k: len(v) for k, v in fixtures.items()} == FIXTURE_COUNTS, "Independent fixture inventory changed")
    result = helper.fixture_checks(views, fixtures)
    require(not result["failures"], "Independent expectations failed: " + json.dumps(result["failures"], ensure_ascii=False))
    cases = json.loads((directory / "native-clause-cases.json").read_text())
    require(len(cases) == 12, "Complete-clause fixture inventory changed")
    for case in cases:
        s, a = map(int, case["ref"].split(":"))
        matches = [c for c in layers[s][1][a - 1]["clauses"]
                   if (c["startWord"], c["endWord"], c["clauseHindi"])
                   == (case["startWord"], case["endWord"], case["hindi"])]
        require(len(matches) == 1, "Reviewed clause split or changed: " + case["ref"])
    result["counts"]["completeClauseCasesPassed"] = len(cases)
    return result["counts"]


def reading_checks(root, layers, canonical):
    directory = Path(root) / DIRECTORY
    observed = []
    five = json.loads((directory / "reviewer-5.json").read_text())["verses"]
    first = json.loads((directory / "reviewer-6-1-55.json").read_text())["ayahs"]
    last = json.loads((directory / "reviewer-6-56-110.json").read_text())["readings"]
    for row in five + first:
        ref = row["ref"]
        require(row.get("checkedWords", row.get("wordsRead")) == [f"w{i}" for i in range(1, len(canonical[ref]) + 1)],
                "Primary word-reading inventory differs: " + ref)
        observed.append(ref)
    for row in last:
        require(row["bodyWordsRead"] == len(canonical[row["ref"]]), "Primary reading word count differs")
        observed.append(row["ref"])
    require(observed == refs(), "Primary reading omits, duplicates, or reorders an ayah")
    root_reading = json.loads((directory / "root-second-reading.json").read_text())
    require([r["ref"] for r in root_reading["ayahs"]] == refs(), "Independent rereading coverage differs")
    for row in root_reading["ayahs"]:
        ref = row["ref"]
        s, a = map(int, ref.split(":"))
        require(row["wordsRead"] == len(canonical[ref]) and bool(row["observation"].strip()),
                "Missing specific rereading record: " + ref)
        require(row["finalSourceSha256"] == row_digest(layers[s][0][a - 1]),
                "Source changed after the final rereading record: " + ref)
    previous = module("para7_reading_publication_boundary", directory / "preserve_previous.py")
    original = previous.validate_record(previous.load_preservation(root))
    composition = previous.load_main8_composition(root)
    previous.verify_main8_retained_evidence(root, composition)
    for surah in (5, 6):
        path = paths(surah)[0]
        raw = (Path(root) / path).read_bytes()
        require(json.loads(raw) == layers[surah][0], "Reading check requires the actual complete source: " + path)
        published = previous.published_para7_bytes(root, path, raw)
        require(digest(published) == original[path]["currentFileSha256"],
                "Published source seal changed after the final Para 7 reading: " + path)
    return {"primaryAyahs": len(observed), "independentRereadAyahs": len(root_reading["ayahs"]),
            "readingBaseline": READING_BASELINE, "publishedPara7Commit": previous.PUBLISHED_COMMIT,
            "publishedSourceSeals": 2, "readingCreditForIncomingPara8Rows": 0}


def verify(root=ROOT):
    root = Path(root)
    sys.path.insert(0, str(root / "tools"))
    validator = module("para7_standard_validator", root / "tools/validate_easy_hindi.py")
    canonical = validator.canonical_words(root)
    for path in ("source-vault/tanzil/quran-uthmani.txt", "source-vault/tanzil/quran-data.js"):
        require((root / path).read_bytes() == subprocess.check_output(["git", "show", BASELINE + ":" + path], cwd=root),
                "Canonical Arabic or para boundary source changed: " + path)
    layers, before = load(root), load(root, baseline=True)
    scope = scope_checks(before, layers)
    for ref in refs():
        s, a = map(int, ref.split(":"))
        validator.check_row(layers[s][0][a - 1], canonical)
    helper = helpers(root)
    views, counts = content_checks(layers, canonical, helper)
    fixtures = fixture_checks(root, layers, views, helper)
    readings = reading_checks(root, layers, canonical)
    changed_paragraphs = [ref for ref in refs() if before[int(ref.split(":")[0])][0][int(ref.split(":")[1]) - 1]["fullAyahEasy"]
                          != layers[int(ref.split(":")[0])][0][int(ref.split(":")[1]) - 1]["fullAyahEasy"]]
    require(len(changed_paragraphs) == 10, "Reviewed paragraph correction inventory changed")
    return {"status": "PASS", "baseline": BASELINE, "range": ["5:82", "6:110"],
            "coverage": counts, "readingRecords": readings, "independentFixtures": fixtures,
            "scope": scope, "mainParagraphChanges": changed_paragraphs,
            "limits": "Automated structure, parity and fixture validation; native results recorded separately. No human scholar or physical-device review claimed."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify()
    raw = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(raw)
    print(raw)
