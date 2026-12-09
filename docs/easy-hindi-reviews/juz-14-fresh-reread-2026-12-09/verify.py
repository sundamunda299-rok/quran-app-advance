#!/usr/bin/env python3
"""Verify Para 14's reviewed data and independently authored selection cases.

This is an offline data check, not a replacement for the two manual readings or
native Android touch tests. It makes no writes unless --output is supplied.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unicodedata
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
BASELINE = "3494c42760bf614c649965ddd54f609eb302202b"
# Preserve the newly accepted Para 10/11/12/13 main; the original reading/negative control stays pinned above.
SCOPE_BASELINE = "0e6b6c88084d6959e15a15cc624acd9dc6bd3a21"
REVIEW = Path(__file__).resolve().parent
LIMITS = {15: 99, 16: 128}
FIXTURE_COUNTS = {'literal': 107, 'reverse': 93, 'note': 68, 'negative': 14, 'continuation': 7, 'neutral': 0}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def lexical(char):
    return unicodedata.category(char)[0] in "LMN"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class Baseline:
    """Read pinned blobs; an optional directory can supply archived copies."""

    def __init__(self, root, revision, snapshot=None):
        self.root, self.revision = root, revision
        self.snapshot = Path(snapshot) if snapshot else None
        self.cache = {}

    def read(self, relative):
        if relative not in self.cache:
            archived = self.snapshot / relative if self.snapshot else None
            if archived and archived.is_file():
                self.cache[relative] = archived.read_bytes()
            else:
                result = subprocess.run(
                    ["git", "show", f"{self.revision}:{relative}"],
                    cwd=self.root, capture_output=True, check=False)
                require(result.returncode == 0,
                        f"Cannot read baseline {self.revision}:{relative}; "
                        "fetch that commit or provide --baseline-snapshot")
                self.cache[relative] = result.stdout
        return self.cache[relative]


def paths(surah):
    return (f"source-vault/easy-hindi/surah-{surah:03}.json",
            f"data/easy-hindi/{surah:03}.json",
            f"app/src/main/assets/easy-hindi/{surah:03}.json")


def load_layers(read):
    return {surah: [json.loads(read(path)) for path in paths(surah)]
            for surah in LIMITS}


def verse_view(row):
    """Independent compact-format interpretation, including shared owners."""
    spans, cards, cursor = [], {}, 0
    for number, clause in enumerate(row["clauses"]):
        if number:
            cursor += 1  # The builder joins clauses with exactly one space.
        links = {link[0]: link for link in clause["links"]}
        for first, last, context, note, base in links.values():
            for word in range(first, last + 1):
                if first == last:
                    card = {"base": base, "context": context, "note": note}
                else:
                    original = clause["wordMeanings"][str(word)]
                    card = {key: original[field] for key, field in (
                        ("base", "baseMeaning"), ("context", "contextMeaning"),
                        ("note", "teacherNote"))}
                require(word not in cards, f"Duplicate compact Arabic word {word}")
                cards[word] = card
        for segment in clause["hindi"]:
            primary, text = segment[:2]
            continuation = segment[2] if primary == 0 and len(segment) == 3 else None
            starts = ([primary] + (segment[2] if len(segment) == 3 else [])) if primary else []
            owners = {word for start in starts
                      for word in range(links[start][0], links[start][1] + 1)}
            primary_words = list(range(links[primary][0], links[primary][1] + 1)) if primary else []
            spans.append({"start": cursor, "end": cursor + len(text), "text": text,
                          "owners": owners, "primary": primary_words,
                          "continuedFrom": continuation})
            require(row["fullAyahEasy"][cursor:cursor + len(text)] == text,
                    "Compact spans differ from their full paragraph offsets")
            cursor += len(text)
    require(cursor == len(row["fullAyahEasy"]), "Compact paragraph has missing final text")
    return {"full": row["fullAyahEasy"], "spans": spans, "cards": cards}


def all_views(layers):
    return {f"{s}:{a}": verse_view(layers[s][2]["verses"][str(a)])
            for s, last in LIMITS.items() for a in range(1, last + 1)}


def selected_offsets(view, word):
    return {i for span in view["spans"] if word in span["owners"]
            for i in range(span["start"], span["end"]) if lexical(view["full"][i])}


def expected_offsets(view, case):
    anchor, text = case["anchor"], case["text"]
    require(view["full"].count(anchor) == 1, f"Anchor must occur exactly once: {anchor!r}")
    require(anchor.count(text) == 1, f"Text must occur exactly once inside anchor: {text!r}")
    start = view["full"].index(anchor) + anchor.index(text)
    result = {i for i in range(start, start + len(text)) if lexical(view["full"][i])}
    require(bool(result), "A selection fixture must contain lexical characters")
    return result


def fixture_checks(views, fixtures):
    counts, failures = Counter(), []
    for kind, cases in fixtures.items():
        for index, case in enumerate(cases):
            label = f"{kind}[{index}] {case['ref']}" + (f" w{case['word']}" if "word" in case else "")
            counts[kind + "Compared"] += 1
            try:
                view = views[case["ref"]]
                if kind == "literal":
                    expected = set().union(*(expected_offsets(view, p) for p in case["pieces"]))
                    actual = selected_offsets(view, case["word"])
                    require(actual == expected, "Forward selection differs from the independent exact character set")
                elif kind == "negative":
                    require(not (selected_offsets(view, case["word"]) & expected_offsets(view, case)),
                            "Selection leaks into an independently excluded neighboring meaning")
                elif kind == "reverse":
                    wanted = case.get("expectedWords", [case["word"]])
                    require(wanted[0] == case["word"], "Reverse fixture primary does not match its expected group")
                    for offset in expected_offsets(view, case):
                        matching = [s for s in view["spans"] if s["start"] <= offset < s["end"]]
                        require(len(matching) == 1 and matching[0]["primary"] == wanted,
                                "Hindi selection has the wrong primary Arabic word or phrase")
                elif kind == "note":
                    card = view["cards"][case["word"]]
                    require(card["base"] == case["base"], f"Base meaning differs: {card['base']!r}")
                    require(card["context"] == case["context"], f"Context meaning differs: {card['context']!r}")
                    require(case["noteContains"] in card["note"], "Expected explanation is absent from the visible card note")
                elif kind == "continuation":
                    offsets = expected_offsets(view, case)
                    actual = {i for s in view["spans"] if s["continuedFrom"] == case["continuedFrom"]
                              for i in range(s["start"], s["end"]) if lexical(view["full"][i])}
                    require(offsets <= actual, "Supplied fragment does not continue the independently specified earlier word")
                    require(not any(offsets & selected_offsets(view, word) for word in view["cards"]),
                            "Continuation is incorrectly owned by a local Arabic word")
                elif kind == "neutral":
                    offsets = expected_offsets(view, case)
                    matching = [s for s in view["spans"] if s["text"].strip() == case["sourceFragment"]]
                    require(len(matching) == 1 and not matching[0]["primary"]
                            and matching[0]["continuedFrom"] is None,
                            "Documented ellipsis is missing, linked, duplicated, or retargeted")
                    actual = {i for i in range(matching[0]["start"], matching[0]["end"])
                              if lexical(view["full"][i])}
                    require(actual == offsets, "Neutral fragment has unexpected lexical text")
                    require(any(case["noteContains"] in c["note"] for c in view["cards"].values()),
                            "Neutral fragment has no visible explanatory word note")
                else:
                    raise ValueError("Unknown independent fixture kind: " + kind)
                counts[kind + "Passed"] += 1
            except (ValueError, KeyError, TypeError, IndexError) as error:
                failures.append({"case": label, "kind": kind, "ref": case["ref"],
                                 "word": case.get("word"), "error": str(error)})
    return {"counts": dict(counts), "failures": failures}


def connected_checks(views, cases):
    """Check both ends of every manually specified cross-ayah relationship.

    Native tests separately execute MainActivity's real page callbacks. This
    check guarantees their independent source/child slices fit the data and
    collectively cover every continuation, including more than one child ayah.
    """
    counts, failures, covered, identities = Counter(), [], set(), set()
    actual = {(ref, span["start"], span["end"], span["continuedFrom"])
              for ref, view in views.items() for span in view["spans"]
              if span["continuedFrom"]}
    for case in cases:
        source = f"Q:{case['sourceRef']}:W:{case['sourceWord']}"
        counts["sourcesCompared"] += 1
        try:
            require(source not in identities, "Duplicate connected source identity")
            identities.add(source)
            view = views[case["sourceRef"]]
            require(case["neighborWord"] in view["cards"]
                    and case["neighborWord"] != case["sourceWord"],
                    "Connected negative-control neighbor must be a different valid word")
            page = case["pageRefs"]
            require(len(page) == len(set(page)) and all(ref in views for ref in page)
                    and case["sourceRef"] in page, "Connected page inventory is invalid")
            neighbor = f"Q:{case['sourceRef']}:W:{case['neighborWord']}"
            require(not any(span["continuedFrom"] == neighbor for ref in page
                            for span in views[ref]["spans"]),
                    "Clear-selection control cannot itself be another displayed continuation source")
            expected = set().union(*(expected_offsets(view, p) for p in case["sourcePieces"]))
            require(selected_offsets(view, case["sourceWord"]) == expected,
                    "Connected source selection differs from its independent literal slices")
            require(bool(case["children"]), "Connected source must have a child")
            children = set()
            for child in case["children"]:
                ref = child["ref"]
                require(ref in page and ref not in children and ref != case["sourceRef"],
                        "Connected child is missing from the page or duplicated")
                children.add(ref)
                target = views[ref]
                expected = set().union(*(expected_offsets(target, p) for p in child["pieces"]))
                spans = [s for s in target["spans"] if s["continuedFrom"] == source]
                offsets = {i for span in spans for i in range(span["start"], span["end"])
                           if lexical(target["full"][i])}
                require(offsets == expected, "Connected child has a wrong, missing, or extra source fragment")
                require(not any(s["owners"] for s in spans), "Connected child also has a local owner")
                covered.update((ref, s["start"], s["end"], source) for s in spans)
                counts["childConnectionsPassed"] += 1
            counts["sourcesPassed"] += 1
        except (ValueError, KeyError, TypeError, IndexError) as error:
            failures.append({"source": source, "error": str(error)})
    counts["fragmentsCovered"] = len(covered)
    if covered != actual:
        failures.append({"source": "complete continuation inventory",
                         "error": "Connected cases do not cover every continuation exactly"})
    return {"counts": dict(counts), "failures": failures}


def clause_checks(layers, cases):
    """Enforce independently read clause boundaries, not builder-derived ones."""
    failures = []
    require(len(cases) == 6, "Expected six reviewed clause relationships")
    for case in cases:
        surah, number = map(int, case["ref"].split(":"))
        clauses = layers[surah][1][number - 1]["clauses"]
        matches = [c for c in clauses if c["startWord"] == case["first"]
                   and c["endWord"] == case["last"]]
        if len(matches) != 1 or not all(fragment in matches[0]["clauseHindi"]
                                         for fragment in case["contains"]):
            failures.append({"ref": case["ref"], "error": "Reviewed address, subject or prohibition was split from its clause"})
    return {"compared": len(cases), "passed": len(cases) - len(failures), "failures": failures}


def reading_coverage(fixture_root, canonical):
    """Check the review records' coordinate/word inventory, without claiming
    that an automated inventory check performs a semantic reading itself.
    """
    seen = set()
    words = 0
    for filename, array, count in (
            ("s15-primary.json", "ayahs", "canonicalWordCount"),
            ("s16-001-064-primary.json", "readings", "wordCount"),
            ("s16-065-128-primary.json", "records", "arabicWordsRead")):
        record = json.loads((fixture_root / "readings" / filename).read_text())
        for row in record[array]:
            ref = row["ref"]
            require(ref not in seen, "Duplicate primary reading record: " + ref)
            require(ref in canonical and row[count] == len(canonical[ref]),
                    "Primary reading word inventory differs: " + ref)
            require(bool(row.get("assessment") or row.get("finding") or row.get("decision")),
                    "Primary reading lacks its specific assessment: " + ref)
            seen.add(ref)
            words += row[count]
    expected = {f"{s}:{a}" for s, last in LIMITS.items() for a in range(1, last + 1)}
    require(seen == expected and words == 2499, "Primary readings do not cover every Para 14 ayah/word")
    return {"primaryAyahRecords": len(seen), "canonicalWordsInRecords": words,
            "automatedSemanticReadingClaimed": False}


def scope_checks(root, baseline, layers):
    checked = 0
    for directory, pattern in (("source-vault/easy-hindi", "surah-*.json"),
                               ("data/easy-hindi", "[0-9][0-9][0-9].json"),
                               ("app/src/main/assets/easy-hindi", "[0-9][0-9][0-9].json")):
        files = sorted((root / directory).glob(pattern))
        first = 1 if directory == "data/easy-hindi" else 2
        require({int(p.stem.removeprefix("surah-")) for p in files} == set(range(first, 115)),
                f"Surah file inventory changed in {directory}")
        for path in files:
            if int(path.stem.removeprefix("surah-")) in LIMITS:
                continue
            relative = path.relative_to(root).as_posix()
            require(path.read_bytes() == baseline.read(relative), f"Out-of-scope file changed: {relative}")
            checked += 1
    arabic = "source-vault/tanzil/quran-uthmani.txt"
    require((root / arabic).read_bytes() == baseline.read(arabic), "Original Arabic source changed")
    fatiha = "app/src/main/assets/fatiha-hindi.json"
    require((root / fatiha).read_bytes() == baseline.read(fatiha), "Accepted Fatiha runtime asset changed")
    return {"outsideSurahFilesUnchanged": checked ,
            "originalArabicUnchanged": True,
            "fatihaRuntimeUnchanged": True}


def verify(root=ROOT, baseline=SCOPE_BASELINE, baseline_snapshot=None,
           negative_control=True, fixtures_dir=None):
    root = Path(root).resolve()
    fixture_root = Path(fixtures_dir) if fixtures_dir else root / REVIEW.relative_to(ROOT)
    report = {"status": "failed", "errors": [], "scope": "15:1–99;16:1–128",
              "baseline": baseline}
    try:
        sys.path.insert(0, str(root / "tools"))
        import validate_easy_hindi as validator
        import build_easy_hindi as builder
        from easy_hindi_clauses import refine
        from easy_hindi_notes import enrich

        canonical = validator.canonical_words(root)
        report["readingCoverage"] = reading_coverage(fixture_root, canonical)
        layers = load_layers(lambda p: (root / p).read_bytes())
        fixtures = {kind: json.loads((fixture_root / f"{kind}-cases.json").read_text())
                    for kind in FIXTURE_COUNTS}
        connected = json.loads((fixture_root / "connected-continuation-cases.json").read_text())
        require(len(connected) == 7, "Expected seven independently reviewed connected source identities")
        require({k: len(v) for k, v in fixtures.items()} == FIXTURE_COUNTS,
                "Independent fixture inventory changed")
        counts = Counter()
        for surah, last in LIMITS.items():
            source, expanded, runtime = layers[surah]
            require(len(source) == len(expanded) == validator.COUNTS[surah],
                    f"Surah {surah} ayah count differs")
            require(runtime["format"] == 2 and runtime["surah"] == surah,
                    f"Surah {surah} compact header differs")
            require(set(runtime["verses"]) == {str(a) for a in range(1, len(source) + 1)},
                    f"Surah {surah} compact ayah inventory differs")
            for number in range(1, last + 1):
                ref = f"{surah}:{number}"
                authored, exported, packed = source[number - 1], expanded[number - 1], runtime["verses"][str(number)]
                require(authored["ref"] == exported["ref"] == ref, f"{ref}: coordinate/order mismatch")
                validator.check_row(authored, canonical)
                validator.check_row(exported, canonical)
                refined = enrich(refine(copy.deepcopy(authored)), canonical[ref])
                validator.check_row(refined, canonical)
                require(exported == builder.expanded(refined, canonical[ref]),
                        f"{ref}: expanded data is stale or does not derive from the reviewed source")
                expected_runtime = {
                    "fullAyahEasy": refined["fullAyahEasy"], "teacherSummary": refined["teacherSummary"],
                    "wordCount": len(canonical[ref]),
                    "clauses": [builder.runtime_clause(c, refined.get("wordMeanings", {}), canonical[ref])
                                for c in refined["clauses"]]}
                require(packed == expected_runtime, f"{ref}: runtime data is stale or differs from source")
                require(authored["fullAyahEasy"] == exported["fullAyahEasy"] == packed["fullAyahEasy"],
                        f"{ref}: source/export/runtime paragraph mismatch")
                require(" ".join("".join(s[1] for s in c["hindi"]) for c in packed["clauses"])
                        == packed["fullAyahEasy"], f"{ref}: compact Hindi reconstruction mismatch")
                view = verse_view(packed)
                tokens = [t for c in exported["clauses"] for t in c["arTokens"]]
                require([t["id"] for t in tokens] == [f"w{w}" for w in range(1, len(canonical[ref]) + 1)],
                        f"{ref}: canonical word IDs are missing or reordered")
                require([t["text"] for t in tokens] == canonical[ref], f"{ref}: Arabic text mismatch")
                for word, token in enumerate(tokens, 1):
                    counts["cardsCompared"] += 1
                    require(view["cards"][word] == {"base": token["baseMeaning"],
                            "context": token["contextMeaning"], "note": token["teacherNote"]},
                            f"{ref}w{word}: runtime/export visible card differs")
                    require(bool(selected_offsets(view, word)), f"{ref}w{word}: no lexical Hindi target")
                    counts["cardsPassed"] += 1
                counts.update(ayahs=1, arabicWords=len(tokens), sourceClauses=len(authored["clauses"]),
                              runtimeClauses=len(packed["clauses"]), hindiSegments=len(view["spans"]))
                for clause in packed["clauses"]:
                    counts["phraseGroups"] += sum(link[0] != link[1] for link in clause["links"])
                    counts["sharedSegments"] += sum(s[0] != 0 and len(s) == 3 for s in clause["hindi"])
                counts["linkedHindiSegments"] += sum(bool(s["primary"]) for s in view["spans"])
        require(counts["ayahs"] == 227 and counts["arabicWords"] == 2499,
                "Para14 must contain exactly227 ayahs and2499 body words")
        report["counts"] = dict(counts)
        views = all_views(layers)
        neutral = [(ref, s["text"].strip()) for ref, v in views.items() for s in v["spans"]
                   if not s["primary"] and not s["continuedFrom"] and any(map(lexical, s["text"]))]
        continuation = [(ref, s) for ref, v in views.items() for s in v["spans"] if s["continuedFrom"]]
        require(sorted(neutral) == sorted((c["ref"], c["sourceFragment"]) for c in fixtures["neutral"]),
                "Meaningful neutral fragments differ from the exact reviewed ellipses")
        require(len(continuation) == 7, "Expected exactly seven reviewed continuation fragments")
        for ref, span in continuation:
            actual = {i for i in range(span["start"], span["end"]) if lexical(views[ref]["full"][i])}
            matching = [case for case in fixtures["continuation"] if case["ref"] == ref
                        and case["continuedFrom"] == span["continuedFrom"]
                        and expected_offsets(views[ref], case) == actual]
            require(len(matching) == 1, f"{ref}: continuation fragment lacks one exact independent fixture")
        report["neutralLexicalFragments"] = len(neutral)
        report["continuationFragments"] = len(continuation)
        oracle = fixture_checks(views, fixtures)
        report["independentCases"] = oracle
        require(not oracle["failures"], "Independent selection/card cases failed")
        report["connectedCases"] = connected_checks(views, connected)
        require(not report["connectedCases"]["failures"], "Independent connected continuation cases failed")
        report["clauseCases"] = clause_checks(layers, json.loads((fixture_root / "clause-cases.json").read_text()))
        require(not report["clauseCases"]["failures"], "Independent clause cases failed")
        old = Baseline(root, baseline, baseline_snapshot)
        report["preservation"] = scope_checks(root, old, layers)
        if negative_control:
            historical = old if baseline == BASELINE else Baseline(root, BASELINE)
            historical_views = all_views(load_layers(historical.read))
            before = fixture_checks(historical_views, fixtures)
            failed_kinds = {f["kind"] for f in before["failures"]}
            require({"literal", "reverse", "note", "continuation"} <= failed_kinds,
                    "Historical baseline must fail actual forward, reverse, card and continuation expectations")
            require(any(f["ref"] == "16:92" and f["word"] == 21 and f["kind"] == "literal"
                        for f in before["failures"]), "Baseline negative control did not catch the restriction owner")
            report["negativeControl"] = {"baseline": BASELINE,
                "failedCases": len(before["failures"]),
                "failuresByKind": dict(Counter(f["kind"] for f in before["failures"])),
                "restrictionOwnerCaught": True, "result": "historical defects rejected"}
            connected_before = connected_checks(historical_views, connected)
            require(bool(connected_before["failures"]),
                    "Historical data must fail the independent connected source/child expectations")
            report["negativeControl"]["connectedFailures"] = len(connected_before["failures"])
        report["reviewedFileSha256"] = {p: sha256((root / p).read_bytes()) for s in LIMITS for p in paths(s)}
        report["status"] = "passed"
    except (ValueError, KeyError, TypeError, IndexError, OSError, ImportError) as error:
        report["errors"].append(str(error))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--baseline", default=SCOPE_BASELINE,
                        help="Scope preservation commit; the historical negative control stays pinned to the original review baseline")
    parser.add_argument("--baseline-snapshot", type=Path)
    parser.add_argument("--skip-negative-control", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(args.root, args.baseline, args.baseline_snapshot, not args.skip_negative_control)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    print(rendered, end="")
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
