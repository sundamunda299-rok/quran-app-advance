#!/usr/bin/env python3
"""Verify the manually reviewed Para 6 data and independent tap expectations.

This checks recorded results, compilation, ownership and visible card parity.
It does not translate Arabic or substitute for the recorded human-language
readings. Production Android gesture execution is covered by ReaderHitTest.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
DIRECTORY = "docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10"
BASELINE = "c83ce2e6da8cac3f3982211cea2a14fb8cf67980"
FIXTURE_COUNTS = {"literal": 188, "reverse": 141, "base": 48, "note": 30}
MIXED_SCRIPT = re.compile(r"[\u0904-\u0939\u0958-\u0961][\u064b-\u065f\u0670]")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def row_digest(row):
    return digest(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def refs():
    return [f"4:{a}" for a in range(148, 177)] + [f"5:{a}" for a in range(1, 82)]


def load(root=ROOT, baseline=False):
    root = Path(root)
    def read(path):
        if baseline:
            return subprocess.check_output(["git", "show", BASELINE + ":" + path], cwd=root)
        return (root / path).read_bytes()
    return {s: [json.loads(read(p)) for p in (
        f"source-vault/easy-hindi/surah-{s:03}.json",
        f"data/easy-hindi/{s:03}.json",
        f"app/src/main/assets/easy-hindi/{s:03}.json")]
        for s in (4, 5)}


def helpers(root=ROOT):
    return module("para6_literal_helpers", Path(root) /
                  "docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py")


def content_checks(root, layers, helper):
    sys.path.insert(0, str(Path(root) / "tools"))
    validation = module("para6_validation", Path(root) / "tools/validate_easy_hindi.py")
    builder = module("para6_builder", Path(root) / "tools/build_easy_hindi.py")
    canonical = validation.canonical_words(Path(root))
    opening_export = json.loads((Path(root) / "data/easy-hindi/001.json").read_text())
    require(json.loads(builder.fatiha_export(canonical)) == opening_export,
            "Opening export differs from the existing runtime Fatiha asset")
    opening_tokens = [t for c in opening_export[0]["clauses"] for t in c["arTokens"]]
    require([t["text"] for t in opening_tokens] == canonical["1:1"]
            and len(opening_tokens) == 4, "The opening must preserve all four canonical words")
    views, counts = {}, {"ayahs": 0, "bodyWords": 0, "openingWords": 0,
                        "runtimeClauses": 0, "lexicalHindiSegments": 0,
                        "sharedHindiSegments": 0, "retainedPhraseGroups": 0,
                        "groupedArabicWords": 0, "cardTripletsCompared": 0}
    for ref in refs():
        s, a = map(int, ref.split(":"))
        source, exported, runtime = layers[s]
        authored, published, compact = source[a - 1], exported[a - 1], runtime["verses"][str(a)]
        require(authored["ref"] == published["ref"] == ref, "Coordinate mismatch: " + ref)
        validation.check_row(authored, canonical)
        compiled = builder.enrich(builder.refine(copy.deepcopy(authored)), canonical[ref])
        validation.check_row(compiled, canonical)
        expected_export = builder.expanded(compiled, canonical[ref])
        validation.check_row(expected_export, canonical)
        require(published == expected_export, "Expanded export is stale: " + ref)
        expected_runtime = {"fullAyahEasy": compiled["fullAyahEasy"],
                            "teacherSummary": compiled["teacherSummary"],
                            "wordCount": len(canonical[ref]),
                            "clauses": [builder.runtime_clause(c, compiled.get("wordMeanings", {}),
                                                                canonical[ref])
                                        for c in compiled["clauses"]]}
        require(compact == expected_runtime, "Compact runtime is stale: " + ref)
        view = helper.verse_view(compact)
        views[ref] = view
        words = [t for c in published["clauses"] for t in c["arTokens"]]
        require([t["id"] for t in words] == [f"w{i}" for i in range(1, len(canonical[ref]) + 1)],
                "Arabic words omitted or duplicated: " + ref)
        require([t["text"] for t in words] == canonical[ref], "Canonical Arabic changed: " + ref)
        for token in words:
            w = int(token["id"][1:])
            expected_card = {"base": token["baseMeaning"], "context": token["contextMeaning"],
                             "note": token["teacherNote"]}
            require(view["cards"][w] == expected_card, f"Visible card parity differs: {ref} w{w}")
            require(helper.selected_offsets(view, w), f"Arabic word has no lexical selection: {ref} w{w}")
            require(not any(MIXED_SCRIPT.search(value) for value in expected_card.values()),
                    f"Mixed Devanagari/Arabic spelling in a card: {ref} w{w}")
            counts["cardTripletsCompared"] += 1
        for span in view["spans"]:
            if any(helper.lexical(ch) for ch in span["text"]):
                require(span["primary"] and span["owners"], "Unlinked Hindi text: " + ref)
                require(span["continuedFrom"] is None, "Unexpected cross-ayah continuation: " + ref)
                counts["lexicalHindiSegments"] += 1
            counts["sharedHindiSegments"] += len(span["owners"]) > len(span["primary"])
        for clause in compact["clauses"]:
            for first, last, *_ in clause["links"]:
                if first != last:
                    counts["retainedPhraseGroups"] += 1
                    counts["groupedArabicWords"] += last - first + 1
        counts["ayahs"] += 1
        counts["bodyWords"] += len(words)
        counts["runtimeClauses"] += len(compact["clauses"])
        if a == 1 and s != 9:
            counts["openingWords"] += len(opening_tokens)
    require((counts["ayahs"], counts["bodyWords"], counts["cardTripletsCompared"]) == (110, 2503, 2503),
            "Complete Para 6 coverage differs")
    require(counts["openingWords"] == 4, "Para 6 must retain exactly one four-word opening")
    return views, counts, canonical


def fixture_checks(root, layers, views, helper):
    directory = Path(root) / DIRECTORY
    cases = {kind: json.loads((directory / (kind + "-cases.json")).read_text())
             for kind in FIXTURE_COUNTS}
    require({kind: len(rows) for kind, rows in cases.items()} == FIXTURE_COUNTS,
            "Independent fixture inventory changed")
    result = helper.fixture_checks(views, {k: v for k, v in cases.items() if k != "base"})
    require(not result["failures"], "Independent fixture failure: " +
            json.dumps(result["failures"], ensure_ascii=False))
    for case in cases["base"]:
        card = views[case["ref"]]["cards"][case["word"]]
        require(card["base"] == case["base"], "Independent base meaning differs: " + str(case))
        if "context" in case:
            require(card["context"] == case["context"], "Independent context differs: " + str(case))
    full_cases = json.loads((directory / "full-ayah-cases.json").read_text())
    require(len(full_cases) == 4, "Whole-ayah expectation inventory changed")
    for case in full_cases:
        require(views[case["ref"]]["full"] == case["fullAyahEasy"],
                "Independent whole-ayah Hindi differs: " + case["ref"])
    result["counts"].update(baseCompared=len(cases["base"]), basePassed=len(cases["base"]),
                            fullAyahCasesPassed=len(full_cases))
    return cases, result["counts"]


def baseline_controls(root, layers, cases, helper):
    """The previously passing pack must fail the newly authored assertions."""
    old = load(root, baseline=True)
    views = {ref: helper.verse_view(old[int(ref.split(":")[0])][2]["verses"][ref.split(":")[1]])
             for ref in refs()}
    result = helper.fixture_checks(views, {"literal": cases["literal"]})
    failed = {(row["ref"], row["word"]) for row in result["failures"]}
    # Explicit controls: noun leakage, people/deeds, nominalizer leakage, and relative/verb grouping.
    for identity in [("5:4", 22), ("5:66", 23), ("4:150", 7), ("5:73", 22)]:
        require(identity in failed, "Independent regression case does not reject the accepted old bug: " + str(identity))
    changes = {"sourceRows": 0, "fullParagraphs": 0, "summaries": 0}
    for ref in refs():
        s, a = map(int, ref.split(":"))
        before, after = old[s][0][a - 1], layers[s][0][a - 1]
        changes["sourceRows"] += before != after
        changes["fullParagraphs"] += before["fullAyahEasy"] != after["fullAyahEasy"]
        changes["summaries"] += before["teacherSummary"] != after["teacherSummary"]
    require(changes == {"sourceRows": 88, "fullParagraphs": 17, "summaries": 2},
            "Recorded change counts differ from the accepted baseline: " + str(changes))
    runtime_cards, exported_cards = 0, 0
    for ref in refs():
        s, a = map(int, ref.split(":"))
        before = views[ref]["cards"]
        after = helper.verse_view(layers[s][2]["verses"][str(a)])["cards"]
        runtime_cards += sum(card != after[word] for word, card in before.items())
        old_tokens = {t["id"]: t for c in old[s][1][a - 1]["clauses"] for t in c["arTokens"]}
        new_tokens = {t["id"]: t for c in layers[s][1][a - 1]["clauses"] for t in c["arTokens"]}
        exported_cards += sum(any(t[k] != new_tokens[word][k]
                                  for k in ("baseMeaning", "contextMeaning", "teacherNote"))
                              for word, t in old_tokens.items())
    require((runtime_cards, exported_cards) == (211, 210), "Changed card counts differ")
    changes.update(runtimeCardTriplets=runtime_cards, expandedExportCardTriplets=exported_cards)
    return {"baselineLiteralCasesRejected": len(result["failures"]),
            "baselineLiteralCasesRetained": result["counts"].get("literalPassed", 0),
            "recomputedChanges": changes}


def reading_checks(root, layers, canonical):
    ledger = json.loads((Path(root) / DIRECTORY / "manual-review-ledger.json").read_text())
    rows = ledger["rows"]
    require([r["ref"] for r in rows] == refs(), "Manual reading ledger has missing, duplicate or reordered ayahs")
    require(sum(r["arabicWordCount"] for r in rows) == 2503, "Primary word-reading inventory differs")
    for recorded in rows:
        ref = recorded["ref"]
        s, a = map(int, ref.split(":"))
        require(recorded["arabicWordCount"] == len(canonical[ref]), "Per-ayah primary word inventory differs: " + ref)
        require(recorded["primaryReadingRecord"]["ref"] == ref, "Primary reading evidence was reassigned")
        require(bool(recorded["primaryReviewer"]), "Primary reviewer attribution is missing")
        require(recorded["currentOutputVerification"]["canonicalSourceRowSha256"] ==
                row_digest(layers[s][0][a - 1]), "Final source differs from the recorded output identity: " + ref)
    second = ledger["rootSecondCoverage"]
    require(second["declaredBy"] == "/root" and second["ayahCount"] == 110
            and second["arabicWordCount"] == 2503 and second["genericNoteCoverage"],
            "Second-reading coverage or its limits are missing")
    require(ledger["supplementalReview"]["ayahCount"] == 18
            and not ledger["supplementalReview"]["maskBlockers"],
            "Supplemental correction review is incomplete")
    return {"primaryAyahRecords": len(rows), "primaryArabicWords": 2503,
            "currentSourceIdentitiesChecked": len(rows), "independentlyCrossReadSupplementalRows": 18}


def metadata_checks(root):
    root = Path(root)
    a = (root / "app/src/main/assets/easy-hindi/manifest.json").read_bytes()
    b = (root / "data/easy-hindi/manifest.json").read_bytes()
    require(a == b, "Manifest mirrors differ")
    manifest = json.loads(a)
    require(manifest["version"] == "1.3.94", "Unexpected edition")
    review = manifest["paraSixFreshReview"]
    require((review["ayahCount"], review["wordCount"], review["changedSourceAyahCount"],
             review["changedMainParagraphCount"], review["changedSummaryCount"]) == (110, 2503, 88, 17, 2),
            "Review metadata differs")
    for s in (4, 5):
        entry = next(x for x in manifest["surahs"] if x["surah"] == s)
        require(entry["sha256"] == digest((root / f"app/src/main/assets/easy-hindi/{s:03}.json").read_bytes()),
                "Runtime manifest hash differs")
        require(entry["sourceSha256"] == digest((root / f"source-vault/easy-hindi/surah-{s:03}.json").read_bytes()),
                "Source manifest hash differs")


def verify(root=ROOT):
    root = Path(root)
    layers, helper = load(root), helpers(root)
    views, coverage, canonical = content_checks(root, layers, helper)
    cases, fixture_counts = fixture_checks(root, layers, views, helper)
    metadata_checks(root)
    return {"status": "PASS", "baseline": BASELINE, "edition": "1.3.94",
            "coverage": coverage, "independentFixtures": fixture_counts,
            "recordedReadings": reading_checks(root, layers, canonical),
            "negativeControls": baseline_controls(root, layers, cases, helper)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(args.root)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
