#!/usr/bin/env python3
"""Verify Para 9 source, generated data, exact cards and independent tap cases.

This is a content verifier. The separate integration wrapper seals repository
paths, and the native Android suite checks actual touch callbacks and cards.
Fixture expectations are authored by the reviewers, never generated here.
"""
from __future__ import annotations

import argparse
import copy
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys


def find_root():
    candidates = [*Path(__file__).resolve().parents, Path.cwd(), *Path.cwd().parents]
    for candidate in candidates:
        if (candidate / "tools/build_easy_hindi.py").is_file():
            return candidate
    raise RuntimeError("Run this review from its Quran repository or install it in the review directory")


ROOT = find_root()
REVIEW_RELATIVE = Path("docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09")
REVIEW = ROOT / REVIEW_RELATIVE
BASELINE = "0e6b6c88084d6959e15a15cc624acd9dc6bd3a21"
RANGES = {7: (88, 206), 8: (1, 40)}
FIXTURE_FILES = {"literal": "literal-cases.json", "reverse": "reverse-cases.json",
                 "note": "base-cases.json"}
FIXTURE_COUNTS = {"literal": 78, "reverse": 118, "note": 65}

# These helpers interpret compact owners and compare independent expectations.
# Their Para 11-specific range, count, continuation and preservation checks are
# deliberately not reused for this separate Para 9 review.
_support_path = ROOT / "docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/verify.py"
_support_spec = importlib.util.spec_from_file_location("para9_compact_review_helpers", _support_path)
_support = importlib.util.module_from_spec(_support_spec)
_support_spec.loader.exec_module(_support)
require = _support.require
read_json = _support.read_json
lexical = _support.lexical
Baseline = _support.Baseline
verse_view = _support.verse_view
selected_offsets = _support.selected_offsets
fixture_checks = _support.fixture_checks


def paths(surah):
    return (f"source-vault/easy-hindi/surah-{surah:03}.json",
            f"data/easy-hindi/{surah:03}.json",
            f"app/src/main/assets/easy-hindi/{surah:03}.json")


def target_refs():
    return [f"{surah}:{ayah}" for surah, (first, last) in RANGES.items()
            for ayah in range(first, last + 1)]


def load_layers(read):
    return {surah: [read_json(read(path)) for path in paths(surah)] for surah in RANGES}


def all_views(layers):
    return {f"{surah}:{ayah}": verse_view(layers[surah][2]["verses"][str(ayah)])
            for surah, (first, last) in RANGES.items() for ayah in range(first, last + 1)}


def load_fixtures(directory):
    directory = Path(directory)
    fixtures = {kind: read_json((directory / file).read_bytes())
                for kind, file in FIXTURE_FILES.items()}
    fixture_inventory(fixtures)
    published = read_json((directory / "fixture-counts.json").read_bytes())
    actual = {"base" if kind == "note" else kind: len(cases)
              for kind, cases in fixtures.items()}
    require(published == actual, "Published fixture-counts.json differs from the actual loaded cases")
    return fixtures


def fixture_inventory(fixtures):
    require(isinstance(fixtures, dict) and set(fixtures) == set(FIXTURE_COUNTS),
            "Independent fixture kinds changed")
    require(all(isinstance(cases, list) for cases in fixtures.values())
            and {kind: len(cases) for kind, cases in fixtures.items()} == FIXTURE_COUNTS,
            "Independent fixture inventory changed")
    refs = set(target_refs())
    for kind, cases in fixtures.items():
        identities, surahs = set(), set()
        for case in cases:
            require(isinstance(case, dict) and case.get("ref") in refs,
                    "Independent fixture escaped Para 9")
            require(type(case.get("word")) is int and case["word"] > 0,
                    "Independent fixture has an invalid Arabic word position")
            surahs.add(int(case["ref"].split(":")[0]))
            if kind == "literal":
                identity = (case["ref"], case["word"])
                require(isinstance(case.get("pieces"), list) and case["pieces"],
                        "Independent literal lacks its reviewed pieces")
                for piece in case["pieces"]:
                    require(all(isinstance(piece.get(key), str) and piece[key].strip()
                                for key in ("anchor", "text")), "Invalid literal fixture piece")
            elif kind == "reverse":
                require(all(isinstance(case.get(key), str) and case[key].strip()
                            for key in ("anchor", "text")), "Invalid reverse fixture fragment")
                identity = (case["ref"], case["anchor"], case["text"])
                expected = case.get("expectedWords", [case["word"]])
                require(isinstance(expected, list) and expected and expected[0] == case["word"]
                        and all(type(word) is int and word > 0 for word in expected)
                        and len(expected) == len(set(expected)), "Invalid reviewed reverse Arabic identity")
            else:
                identity = (case["ref"], case["word"])
                require(all(isinstance(case.get(key), str) and case[key].strip()
                            for key in ("base", "context", "noteContains")),
                        "Every reviewed card requires base, context and a local note expectation")
            require(identity not in identities, "Duplicate independent " + kind + " case")
            identities.add(identity)
        require(surahs == {7, 8}, "Every fixture kind must cover both Para 9 surahs")


def compiler_modules(root=ROOT):
    tools = str(Path(root) / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import validate_easy_hindi as validator
    import build_easy_hindi as builder
    from easy_hindi_clauses import refine
    from easy_hindi_notes import enrich
    return validator, builder, refine, enrich


def compiled_row(authored, canonical, modules=None):
    validator, builder, refine, enrich = modules or compiler_modules()
    ref = authored["ref"]
    validator.check_row(authored, canonical)
    # This order is the production build order.
    refined = enrich(refine(copy.deepcopy(authored)), canonical[ref])
    validator.check_row(refined, canonical)
    exported = builder.expanded(refined, canonical[ref])
    validator.check_row(exported, canonical)
    packed = {"fullAyahEasy": refined["fullAyahEasy"],
              "teacherSummary": refined["teacherSummary"],
              "wordCount": len(canonical[ref]),
              "clauses": [builder.runtime_clause(clause, refined.get("wordMeanings", {}), canonical[ref])
                          for clause in refined["clauses"]]}
    return exported, packed


def data_checks(root, layers, canonical=None):
    """Check all 159 rows and 2,487 exact individual cards, including groups."""
    modules = compiler_modules(root)
    validator = modules[0]
    canonical = canonical if canonical is not None else validator.canonical_words(root)
    counts = Counter()
    for surah, (first, last) in RANGES.items():
        source, exported, runtime = layers[surah]
        require(isinstance(source, list) and isinstance(exported, list)
                and len(source) == len(exported) == validator.COUNTS[surah],
                f"Surah {surah}: ayah count differs")
        require(runtime["format"] == 2 and runtime["surah"] == surah,
                f"Surah {surah}: compact header differs")
        require(set(runtime["verses"]) == {str(a) for a in range(1, len(source) + 1)},
                f"Surah {surah}: compact ayah inventory differs")
        for ayah in range(first, last + 1):
            ref = f"{surah}:{ayah}"
            authored, export, packed = source[ayah - 1], exported[ayah - 1], runtime["verses"][str(ayah)]
            require(authored["ref"] == export["ref"] == ref, f"{ref}: canonical coordinate/order mismatch")
            validator.check_row(export, canonical)
            expected_export, expected_runtime = compiled_row(authored, canonical, modules)
            require(export == expected_export,
                    f"{ref}: expanded data is stale or does not derive from the reviewed source")
            require(packed == expected_runtime, f"{ref}: Android runtime asset is stale or differs from source")
            require(authored["fullAyahEasy"] == export["fullAyahEasy"] == packed["fullAyahEasy"],
                    f"{ref}: source/export/runtime paragraph mismatch")
            require(packed["wordCount"] == len(canonical[ref]), f"{ref}: runtime canonical word count differs")
            view = verse_view(packed)
            tokens = [token for clause in export["clauses"] for token in clause["arTokens"]]
            require([token["id"] for token in tokens] == [f"w{word}" for word in range(1, len(canonical[ref]) + 1)],
                    f"{ref}: canonical word IDs are missing or reordered")
            require([token["text"] for token in tokens] == canonical[ref], f"{ref}: canonical Arabic text differs")
            require(set(view["cards"]) == set(range(1, len(tokens) + 1)),
                    f"{ref}: individual runtime card inventory differs")
            for word, token in enumerate(tokens, 1):
                expected = {"base": token["baseMeaning"], "context": token["contextMeaning"],
                            "note": token["teacherNote"]}
                counts["cardsCompared"] += 1
                require(all(isinstance(value, str) and value.strip() for value in expected.values()),
                        f"{ref}w{word}: an individual card field is empty")
                require(view["cards"][word] == expected,
                        f"{ref}w{word}: runtime/export base, context or teaching note differs")
                require(bool(selected_offsets(view, word)), f"{ref}w{word}: no lexical Hindi target")
                counts["cardsPassed"] += 1
                counts["cardFieldsCompared"] += 3
            counts.update(ayahs=1, arabicWords=len(tokens), sourceClauses=len(authored["clauses"]),
                          runtimeClauses=len(packed["clauses"]), hindiSegments=len(view["spans"]))
            for clause in packed["clauses"]:
                counts["phraseGroups"] += sum(link[0] != link[1] for link in clause["links"])
                counts["sharedSegments"] += sum(segment[0] != 0 and len(segment) == 3
                                                for segment in clause["hindi"])
            counts["linkedHindiSegments"] += sum(bool(span["primary"]) for span in view["spans"])
    require(counts["ayahs"] == 159 and counts["arabicWords"] == 2487
            and counts["cardsCompared"] == counts["cardsPassed"] == 2487,
            "Para 9 must contain exactly 159 ayahs and 2487 body words and cards")
    views = all_views(layers)
    neutral = [(ref, span["text"].strip()) for ref, view in views.items() for span in view["spans"]
               if not span["primary"] and any(map(lexical, span["text"]))]
    require(not neutral, "Para 9 contains a neutral lexical fragment")
    require(not any(span["continuedFrom"] for view in views.values() for span in view["spans"]),
            "Para 9 unexpectedly contains a previous-ayah continuation")
    return dict(counts), views


def scope_checks(root, baseline, layers):
    """Preserve all out-of-Para rows in the two touched surahs and original Arabic.

    Repository-wide path and artifact seals belong to the integration verifier.
    """
    root = Path(root)
    outside_rows, authored_bytes = 0, 0
    for surah, (first, last) in RANGES.items():
        for layer, relative in enumerate(paths(surah)):
            old_bytes = baseline.read(relative)
            before, after = read_json(old_bytes), layers[surah][layer]
            if layer == 2:
                require(set(before) == set(after)
                        and {key: value for key, value in before.items() if key != "verses"}
                        == {key: value for key, value in after.items() if key != "verses"}
                        and set(before["verses"]) == set(after["verses"]),
                        f"Surah {surah}: runtime inventory or metadata changed")
                total = len(before["verses"])
                excluded = [a for a in range(1, total + 1) if not first <= a <= last]
                unchanged = all(before["verses"][str(a)] == after["verses"][str(a)] for a in excluded)
            else:
                require(len(before) == len(after), f"Surah {surah}: ayah inventory changed")
                excluded = [a for a in range(1, len(before) + 1) if not first <= a <= last]
                unchanged = all(before[a - 1] == after[a - 1] for a in excluded)
            require(unchanged, f"Outside Para 9 rows changed in {relative}")
            outside_rows += len(excluded)
            if layer == 0:
                original_lines, current_lines = old_bytes.splitlines(), (root / relative).read_bytes().splitlines()
                require(len(original_lines) == len(before) + 2 and len(current_lines) == len(original_lines),
                        f"Authored row-per-line format changed in {relative}")
                require(all(current_lines[a] == original_lines[a] for a in excluded),
                        f"Outside Para 9 authored row bytes changed in {relative}")
                authored_bytes += len(excluded)
    arabic = "source-vault/tanzil/quran-uthmani.txt"
    require((root / arabic).read_bytes() == baseline.read(arabic), "Original canonical Arabic source changed")
    require((outside_rows, authored_bytes) == (366, 122), "Outside Para 9 row preservation inventory differs")
    return {"outsideParaRowsAcrossThreeLayers": outside_rows,
            "outsideParaAuthoredRowBytesUnchanged": authored_bytes, "originalArabicUnchanged": True}


def change_stats(layers, baseline):
    before = load_layers(baseline.read)
    old_views, current_views = all_views(before), all_views(layers)
    changed, paragraphs, summaries, card_refs, fields = [], [], [], [], Counter()
    for surah, (first, last) in RANGES.items():
        for ayah in range(first, last + 1):
            ref = f"{surah}:{ayah}"
            old, new = before[surah][0][ayah - 1], layers[surah][0][ayah - 1]
            if old != new:
                changed.append(ref)
            if old["fullAyahEasy"] != new["fullAyahEasy"]:
                paragraphs.append(ref)
            if old["teacherSummary"] != new["teacherSummary"]:
                summaries.append(ref)
            for word, card in current_views[ref]["cards"].items():
                previous = old_views[ref]["cards"][word]
                if card != previous:
                    card_refs.append(f"{ref}:W:{word}")
                for key in ("base", "context", "note"):
                    fields[key] += previous[key] != card[key]
    return {"sourceAyahsChanged": len(changed), "sourceRefs": changed,
            "paragraphsChanged": len(paragraphs), "paragraphRefs": paragraphs,
            "summariesChanged": len(summaries), "summaryRefs": summaries,
            "visibleCardsChanged": len(card_refs), "visibleCardRefs": card_refs,
            "visibleCardFieldChanges": dict(fields)}


def verify(root=ROOT, baseline=BASELINE, baseline_snapshot=None, negative_control=True, fixtures_dir=None):
    root = Path(root).resolve()
    fixture_root = Path(fixtures_dir).resolve() if fixtures_dir else root / REVIEW_RELATIVE
    report = {"status": "FAIL", "errors": [], "scope": "7:88–206;8:1–40", "baseline": baseline}
    try:
        require(baseline == BASELINE, "This review's accepted baseline must remain pinned")
        fixtures = load_fixtures(fixture_root)
        report["fixtureInventory"] = {FIXTURE_FILES[kind]: len(cases) for kind, cases in fixtures.items()}
        layers = load_layers(lambda relative: (root / relative).read_bytes())
        report["counts"], views = data_checks(root, layers)
        report["neutralLexicalFragments"] = 0
        report["continuationFragments"] = 0
        report["independentCases"] = fixture_checks(views, fixtures)
        require(not report["independentCases"]["failures"], "Independent selection/card cases failed")
        accepted = Baseline(root, baseline, baseline_snapshot)
        report["preservation"] = scope_checks(root, accepted, layers)
        report["changes"] = change_stats(layers, accepted)
        if negative_control:
            rejected = fixture_checks(all_views(load_layers(accepted.read)), fixtures)
            failures = rejected["failures"]
            require({failure["kind"] for failure in failures} == {"literal", "reverse", "note"},
                    "Pinned pre-review baseline must fail forward, reverse and card expectations")
            report["negativeControl"] = {"baseline": BASELINE, "failedCases": len(failures),
                                         "failuresByKind": dict(Counter(f["kind"] for f in failures)),
                                         "failedRefs": sorted({f["ref"] for f in failures},
                                                              key=lambda ref: tuple(map(int, ref.split(":")))),
                                         "result": "pre-review defects rejected"}
        report["reviewedFileSha256"] = {
            relative: hashlib.sha256((root / relative).read_bytes()).hexdigest()
            for surah in RANGES for relative in paths(surah)}
        report["status"] = "PASS"
    except (ValueError, KeyError, TypeError, IndexError, OSError, ImportError) as error:
        report["errors"].append(str(error))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true", help="Print the complete machine-readable report")
    parser.add_argument("--output", type=Path, help="Also save the complete JSON report")
    parser.add_argument("--fixtures-dir", type=Path)
    parser.add_argument("--skip-negative-control", action="store_true")
    args = parser.parse_args()
    result = verify(args.root, negative_control=not args.skip_negative_control, fixtures_dir=args.fixtures_dir)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    if args.json:
        print(rendered, end="")
    elif result["status"] == "PASS":
        counts = result["counts"]
        print(f"Para 9 passed: {counts['ayahs']} ayahs, {counts['cardsPassed']} exact cards, "
              f"{sum(result['fixtureInventory'].values())} independent cases; no neutral lexical fragments.")
    else:
        print("Para 9 failed: " + "; ".join(result["errors"]))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
