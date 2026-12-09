#!/usr/bin/env python3
"""Verify the fresh Para 11 reading and independently authored tap expectations.

The data checks cover every body word, both unnumbered openings, all three data
layers, and the exact continuation inventory. Independent literal fixtures test
meaning ownership; the separate Android suite exercises actual touch callbacks.
The accepted pre-review data must fail those same independent expectations.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
REVIEW = Path(__file__).resolve().parent
# Para 12 reached main while this review was running. Preserve its accepted
# publication, while keeping the original Para 11 defects as negative controls.
BASELINE = "68ccc016017975b207af586010ec9fc87b3f62fd"
NEGATIVE_BASELINE = "3494c42760bf614c649965ddd54f609eb302202b"
RANGES = {9: (93, 129), 10: (1, 109), 11: (1, 5)}
FIXTURE_COUNTS = {"literal": 55, "reverse": 75, "note": 41,
                  "continuation": 3, "clause-note": 1}
CONNECTED_SOURCES = {"Q:9:117:W:22", "Q:10:104:W:22"}
CONTINUATION_INVENTORY = Counter({("9:118", "Q:9:117:W:22"): 1,
                                  ("10:105", "Q:10:104:W:22"): 2})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def lexical(char):
    return unicodedata.category(char)[0] in "LMN"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


class Baseline:
    """Cache pinned Git blobs; supplied snapshot files must equal those blobs."""

    def __init__(self, root, revision, snapshot=None):
        self.root, self.revision = Path(root), revision
        self.snapshot = Path(snapshot) if snapshot else None
        self.cache = {}

    def read(self, relative):
        if relative not in self.cache:
            result = subprocess.run(["git", "show", f"{self.revision}:{relative}"],
                                    cwd=self.root, capture_output=True, check=False)
            require(result.returncode == 0,
                    f"Cannot read accepted baseline {self.revision}:{relative}; fetch that commit")
            archived = self.snapshot / relative if self.snapshot else None
            if archived and archived.is_file():
                require(archived.read_bytes() == result.stdout,
                        "Baseline snapshot differs from its pinned Git blob: " + relative)
            self.cache[relative] = result.stdout
        return self.cache[relative]


def paths(surah):
    return (f"source-vault/easy-hindi/surah-{surah:03}.json",
            f"data/easy-hindi/{surah:03}.json",
            f"app/src/main/assets/easy-hindi/{surah:03}.json")


def load_layers(read):
    return {surah: [read_json(read(path)) for path in paths(surah)] for surah in RANGES}


def target_refs():
    return [f"{surah}:{ayah}" for surah, (first, last) in RANGES.items()
            for ayah in range(first, last + 1)]


def verse_view(row, legacy=False):
    """Interpret compact links independently, retaining primary and shared owners."""
    spans, cards, clauses, cursor = [], {}, [], 0
    for number, clause in enumerate(row["clauses"]):
        if number:
            cursor += 1  # Native compact paragraphs join clauses with one space.
        start = cursor
        links = {link[0]: link for link in clause["links"]}
        require(len(links) == len(clause["links"]), "Duplicate compact link start")
        clause_words = []
        for link in links.values():
            require(len(link) in (3, 4, 5) if legacy else len(link) == 5,
                    "Unexpected compact link shape")
            first, last, context = link[:3]
            note = link[3] if len(link) > 3 else clause["note"]
            base = link[4] if len(link) > 4 else context
            require(0 < first <= last, "Invalid compact Arabic word range")
            for word in range(first, last + 1):
                original = clause.get("wordMeanings", {}).get(str(word))
                if original is not None:
                    card = {key: original[field] for key, field in (
                        ("base", "baseMeaning"), ("context", "contextMeaning"),
                        ("note", "teacherNote"))}
                else:
                    require(first == last, "A phrase group lacks an individual word card")
                    card = {"base": base, "context": context, "note": note}
                require(word not in cards, f"Duplicate compact Arabic word {word}")
                cards[word] = card
                clause_words.append(word)
        for segment in clause["hindi"]:
            require(len(segment) in (2, 3), "Invalid compact Hindi segment shape")
            primary, text = segment[:2]
            continuation = segment[2] if primary == 0 and len(segment) == 3 else None
            require(continuation is None or isinstance(continuation, str)
                    and re.fullmatch(r"Q:\d+:\d+:W:[1-9]\d*", continuation),
                    "Invalid compact continuation identity")
            shared = segment[2] if primary and len(segment) == 3 else []
            require(isinstance(shared, list), "Shared owners must be link starts")
            starts = [primary] + shared if primary else []
            require(len(starts) == len(set(starts)), "Duplicate compact Hindi owner")
            owners = {word for link_start in starts
                      for word in range(links[link_start][0], links[link_start][1] + 1)}
            primary_words = list(range(links[primary][0], links[primary][1] + 1)) if primary else []
            spans.append({"start": cursor, "end": cursor + len(text), "text": text,
                          "owners": owners, "primary": primary_words,
                          "continuedFrom": continuation, "clause": number})
            require(row["fullAyahEasy"][cursor:cursor + len(text)] == text,
                    "Compact spans differ from their full paragraph offsets")
            cursor += len(text)
        clauses.append({"hindi": row["fullAyahEasy"][start:cursor], "note": clause["note"],
                        "words": clause_words})
    require(cursor == len(row["fullAyahEasy"]), "Compact paragraph has missing final text")
    return {"full": row["fullAyahEasy"], "spans": spans, "cards": cards, "clauses": clauses}


def all_views(layers):
    return {f"{s}:{a}": verse_view(layers[s][2]["verses"][str(a)])
            for s, (first, last) in RANGES.items() for a in range(first, last + 1)}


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


def piece_offsets(view, pieces):
    require(bool(pieces), "Independent selections cannot omit every piece")
    return set().union(*(expected_offsets(view, piece) for piece in pieces))


def fixture_inventory(fixtures):
    require({kind: len(cases) for kind, cases in fixtures.items()} == FIXTURE_COUNTS,
            "Independent fixture inventory changed")
    refs = set(target_refs())
    for kind, cases in fixtures.items():
        identities = set()
        for case in cases:
            require(case["ref"] in refs, "Independent fixture escaped Para 11")
            if kind in ("literal", "note"):
                identity = (case["ref"], case["word"])
            elif kind == "clause-note":
                identity = (case["ref"], case["clauseContains"])
            else:
                identity = (case["ref"], case["anchor"], case["text"])
            require(identity not in identities, "Duplicate independent " + kind + " case")
            identities.add(identity)


def fixture_checks(views, fixtures):
    counts, failures = Counter(), []
    for kind, cases in fixtures.items():
        for index, case in enumerate(cases):
            label = f"{kind}[{index}] {case['ref']}" + (f" w{case['word']}" if "word" in case else "")
            counts[kind + "Compared"] += 1
            try:
                view = views[case["ref"]]
                if kind == "literal":
                    require(selected_offsets(view, case["word"]) == piece_offsets(view, case["pieces"]),
                            "Forward selection differs from the independent exact character set")
                elif kind == "reverse":
                    wanted = case.get("expectedWords", [case["word"]])
                    require(wanted and wanted[0] == case["word"],
                            "Reverse fixture primary does not match its expected group")
                    for offset in expected_offsets(view, case):
                        matching = [s for s in view["spans"] if s["start"] <= offset < s["end"]]
                        require(len(matching) == 1 and matching[0]["primary"] == wanted,
                                "Hindi selection has the wrong primary Arabic word or phrase")
                elif kind == "note":
                    card = view["cards"][case["word"]]
                    require(card["base"] == case["base"], f"Base meaning differs: {card['base']!r}")
                    require(card["context"] == case["context"], f"Context meaning differs: {card['context']!r}")
                    require(case["noteContains"] in card["note"],
                            "Expected explanation is absent from the visible card note")
                    require(not case.get("noteNotContains") or case["noteNotContains"] not in card["note"],
                            "Rejected explanation remains in the visible card note")
                elif kind == "continuation":
                    offsets = expected_offsets(view, case)
                    matches = [s for s in view["spans"] if s["continuedFrom"] == case["continuedFrom"]]
                    actual = {i for span in matches for i in range(span["start"], span["end"])
                              if lexical(view["full"][i])}
                    require(offsets <= actual,
                            "Supplied fragment does not continue the independently specified earlier word")
                    require(not any(offsets & selected_offsets(view, word) for word in view["cards"]),
                            "Continuation is incorrectly owned by a local Arabic word")
                    if case.get("noteContains"):
                        clauses = {s["clause"] for s in matches
                                   if any(s["start"] <= offset < s["end"] for offset in offsets)}
                        notes = [view["clauses"][n]["note"] for n in clauses]
                        notes += [view["cards"][w]["note"] for n in clauses
                                  for w in view["clauses"][n]["words"]]
                        require(any(case["noteContains"] in note for note in notes),
                                "Continuation lacks its visible explanation of the earlier source")
                elif kind == "clause-note":
                    clauses = [c for c in view["clauses"] if case["clauseContains"] in c["hindi"]]
                    require(len(clauses) == 1, "Clause-note selector must identify exactly one reading clause")
                    note = clauses[0]["note"]
                    require(case["noteContains"] in note, "Reviewed clause explanation is absent")
                    require(not case.get("noteNotContains") or case["noteNotContains"] not in note,
                            "Rejected wording remains in the clause explanation")
                else:
                    raise ValueError("Unknown independent fixture kind: " + kind)
                counts[kind + "Passed"] += 1
            except (ValueError, KeyError, TypeError, IndexError) as error:
                failures.append({"case": label, "kind": kind, "ref": case["ref"],
                                 "word": case.get("word"), "error": str(error)})
    return {"counts": dict(counts), "failures": failures}


def connected_checks(views, cases):
    """Check both ends and exhaustive coverage of the independently specified links."""
    counts, failures, covered, identities = Counter(), [], set(), set()
    actual = {(ref, span["start"], span["end"], span["continuedFrom"])
              for ref, view in views.items() for span in view["spans"] if span["continuedFrom"]}
    for case in cases:
        source = f"Q:{case['sourceRef']}:W:{case['sourceWord']}"
        counts["sourcesCompared"] += 1
        try:
            require(source not in identities, "Duplicate connected source identity")
            identities.add(source)
            view = views[case["sourceRef"]]
            require(case["neighborWord"] in view["cards"] and case["neighborWord"] != case["sourceWord"],
                    "Connected negative-control neighbor must be a different valid word")
            page = case["pageRefs"]
            require(len(page) == len(set(page)) and all(ref in views for ref in page)
                    and case["sourceRef"] in page, "Connected page inventory is invalid")
            require(selected_offsets(view, case["sourceWord"]) == piece_offsets(view, case["sourcePieces"]),
                    "Connected source selection differs from its independent literal slices")
            require(bool(case["children"]), "Connected source must have a child")
            children = set()
            for child in case["children"]:
                ref = child["ref"]
                require(ref in page and ref not in children and ref != case["sourceRef"],
                        "Connected child is missing from the page or duplicated")
                source_surah, source_ayah = map(int, case["sourceRef"].split(":"))
                child_surah, child_ayah = map(int, ref.split(":"))
                require(child_surah == source_surah and child_ayah == source_ayah + 1,
                        "Para 11 continuation must come from the exact adjacent earlier ayah")
                children.add(ref)
                target = views[ref]
                expected = piece_offsets(target, child["pieces"])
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
    if identities != CONNECTED_SOURCES:
        failures.append({"source": "connected source inventory",
                         "error": "Expected the two exact independently reviewed source word identities"})
    if covered != actual:
        failures.append({"source": "complete continuation inventory",
                         "error": "Connected cases do not cover every continuation exactly"})
    return {"counts": dict(counts), "failures": failures}


def scope_checks(root, baseline, layers):
    checked, outside_rows, source_rows = 0, 0, 0
    for directory, pattern in (("source-vault/easy-hindi", "surah-*.json"),
                               ("data/easy-hindi", "[0-9][0-9][0-9].json"),
                               ("app/src/main/assets/easy-hindi", "[0-9][0-9][0-9].json")):
        files = sorted((root / directory).glob(pattern))
        first = 1 if directory == "data/easy-hindi" else 2
        require({int(p.stem.removeprefix("surah-")) for p in files} == set(range(first, 115)),
                f"Surah file inventory changed in {directory}")
        for path in files:
            if int(path.stem.removeprefix("surah-")) in RANGES:
                continue
            relative = path.relative_to(root).as_posix()
            require(path.read_bytes() == baseline.read(relative), f"Out-of-scope file changed: {relative}")
            checked += 1
    for surah, (first, last) in RANGES.items():
        for index, relative in enumerate(paths(surah)):
            before, after = read_json(baseline.read(relative)), layers[surah][index]
            if index == 2:
                require(set(before) == set(after)
                        and {k: v for k, v in before.items() if k != "verses"}
                        == {k: v for k, v in after.items() if k != "verses"}
                        and set(before["verses"]) == set(after["verses"]),
                        f"Surah {surah} runtime inventory or metadata changed")
                total = len(before["verses"])
                excluded = [a for a in range(1, total + 1) if not first <= a <= last]
                unchanged = all(before["verses"][str(a)] == after["verses"][str(a)] for a in excluded)
            else:
                require(len(before) == len(after), f"Surah {surah} ayah inventory changed")
                excluded = [a for a in range(1, len(before) + 1) if not first <= a <= last]
                unchanged = all(before[a - 1] == after[a - 1] for a in excluded)
            require(unchanged, f"Outside Para 11 rows changed in {relative}")
            outside_rows += len(excluded)
            if index == 0 and excluded:
                old_lines = baseline.read(relative).splitlines()
                new_lines = (root / relative).read_bytes().splitlines()
                require(len(old_lines) == len(before) + 2 and len(new_lines) == len(old_lines),
                        f"Authored row-per-line format changed in {relative}")
                require(all(new_lines[a] == old_lines[a] for a in excluded),
                        f"Outside Para 11 authored row bytes changed in {relative}")
                source_rows += len(excluded)
    arabic = "source-vault/tanzil/quran-uthmani.txt"
    require((root / arabic).read_bytes() == baseline.read(arabic), "Original Arabic source changed")
    fatiha = "app/src/main/assets/fatiha-hindi.json"
    require((root / fatiha).read_bytes() == baseline.read(fatiha), "Accepted Fatiha runtime asset changed")
    require((checked, outside_rows, source_rows) == (331, 630, 210),
            "Expected preservation coverage for the other paras changed")
    return {"outsideSurahFilesUnchanged": checked, "outsideParaRowsAcrossThreeLayers": outside_rows,
            "outsideParaAuthoredRowBytesUnchanged": source_rows,
            "originalArabicUnchanged": True, "fatihaRuntimeUnchanged": True}


def opening_checks(root, canonical, validator):
    """The two unnumbered openings reuse the accepted four-word Fatiha reading."""
    words = canonical["1:1"]
    require(len(words) == 4, "The reused opening must contain exactly four Arabic words")
    found = {}
    for line in (root / "source-vault/tanzil/quran-uthmani.txt").read_text().splitlines():
        if line.startswith(("10|1|", "11|1|")):
            surah, ayah, text = line.split("|", 2)
            tokens = [t for t in text.split() if any("\u0621" <= c <= "\u064a" or c == "ٱ" for c in t)]
            require(tokens[:4] == words and tokens[4:] == canonical[f"{surah}:{ayah}"],
                    f"Surah {surah} unnumbered opening differs from canonical Fatiha")
            found[int(surah)] = len(tokens[:4])
    require(found == {10: 4, 11: 4}, "Para 11 must contain its two unnumbered openings")
    fatiha = read_json((root / "app/src/main/assets/fatiha-hindi.json").read_bytes())
    exported = read_json((root / "data/easy-hindi/001.json").read_bytes())[0]
    require(fatiha["format"] == 1 and exported["ref"] == "1:1", "Opening reading identity differs")
    validator.check_row(exported, canonical)
    paragraph = " ".join("".join(s[1] for s in c["hindi"]) for c in fatiha["verses"]["1"])
    require(paragraph == exported["fullAyahEasy"], "Opening runtime/export paragraph differs")
    view = verse_view({"fullAyahEasy": paragraph, "clauses": fatiha["verses"]["1"]}, legacy=True)
    tokens = [t for c in exported["clauses"] for t in c["arTokens"]]
    require([t["id"] for t in tokens] == ["w1", "w2", "w3", "w4"]
            and [t["text"] for t in tokens] == words, "Opening Arabic order differs")
    for word, token in enumerate(tokens, 1):
        require(view["cards"][word] == {"base": token["baseMeaning"],
                "context": token["contextMeaning"], "note": token["teacherNote"]},
                f"Opening word {word}: runtime/export visible card differs")
        require(bool(selected_offsets(view, word)), f"Opening word {word}: no lexical Hindi target")
    require(not any(s["continuedFrom"] or not s["primary"] and any(map(lexical, s["text"]))
                    for s in view["spans"]), "Opening has unexplained lexical text")
    return {"surahs": sorted(found), "wordsPerOpening": 4, "arabicWords": 8, "cardsPassed": 8}


def change_stats(layers, accepted):
    old = load_layers(accepted.read)
    changed, paragraphs, summaries, fields = [], [], [], Counter()
    old_views, new_views = all_views(old), all_views(layers)
    for surah, (first, last) in RANGES.items():
        for ayah in range(first, last + 1):
            ref = f"{surah}:{ayah}"
            before, after = old[surah][0][ayah - 1], layers[surah][0][ayah - 1]
            if before != after:
                changed.append(ref)
            if before["fullAyahEasy"] != after["fullAyahEasy"]:
                paragraphs.append(ref)
            if before["teacherSummary"] != after["teacherSummary"]:
                summaries.append(ref)
            for word, card in new_views[ref]["cards"].items():
                for field in ("base", "context", "note"):
                    fields[field] += card[field] != old_views[ref]["cards"][word][field]
    return {"sourceAyahsChanged": len(changed), "sourceRefs": changed,
            "paragraphsChanged": len(paragraphs), "paragraphRefs": paragraphs,
            "summariesChanged": len(summaries), "summaryRefs": summaries,
            "visibleCardFieldChanges": dict(fields)}


def verify(root=ROOT, baseline=BASELINE, baseline_snapshot=None,
           negative_control=True, fixtures_dir=None):
    root = Path(root).resolve()
    fixture_root = Path(fixtures_dir) if fixtures_dir else root / REVIEW.relative_to(ROOT)
    report = {"status": "failed", "errors": [], "scope": "9:93–129;10:1–109;11:1–5",
              "baseline": baseline}
    try:
        require(baseline == BASELINE, "This review's accepted baseline must remain pinned")
        sys.path.insert(0, str(root / "tools"))
        import validate_easy_hindi as validator
        import build_easy_hindi as builder
        from easy_hindi_clauses import refine
        from easy_hindi_notes import enrich

        canonical = validator.canonical_words(root)
        layers = load_layers(lambda p: (root / p).read_bytes())
        fixtures = {kind: read_json((fixture_root / f"{kind}-cases.json").read_bytes())
                    for kind in FIXTURE_COUNTS}
        fixture_inventory(fixtures)
        connected = read_json((fixture_root / "connected-continuation-cases.json").read_bytes())
        require(len(connected) == 2, "Expected two independently reviewed connected source identities")
        counts = Counter()
        for surah, (first, last) in RANGES.items():
            source, expanded, runtime = layers[surah]
            require(len(source) == len(expanded) == validator.COUNTS[surah],
                    f"Surah {surah} ayah count differs")
            require(runtime["format"] == 2 and runtime["surah"] == surah,
                    f"Surah {surah} compact header differs")
            require(set(runtime["verses"]) == {str(a) for a in range(1, len(source) + 1)},
                    f"Surah {surah} compact ayah inventory differs")
            for number in range(first, last + 1):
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
        require(counts["ayahs"] == 151 and counts["arabicWords"] == 2657,
                "Para 11 must contain exactly 151 ayahs and 2657 body words")
        report["counts"] = dict(counts)
        report["openings"] = opening_checks(root, canonical, validator)
        views = all_views(layers)
        neutral = [(ref, s["text"].strip()) for ref, v in views.items() for s in v["spans"]
                   if not s["primary"] and not s["continuedFrom"] and any(map(lexical, s["text"]))]
        require(not neutral, "Para 11 contains an unexplained neutral lexical fragment")
        continuation = [(ref, s) for ref, v in views.items() for s in v["spans"] if s["continuedFrom"]]
        require(Counter((ref, span["continuedFrom"]) for ref, span in continuation) == CONTINUATION_INVENTORY,
                "Expected the exact three reviewed continuation fragments and their prior word identities")
        for ref, span in continuation:
            actual = {i for i in range(span["start"], span["end"]) if lexical(views[ref]["full"][i])}
            matching = [case for case in fixtures["continuation"] if case["ref"] == ref
                        and case["continuedFrom"] == span["continuedFrom"]
                        and expected_offsets(views[ref], case) == actual]
            require(len(matching) == 1, f"{ref}: continuation fragment lacks one exact independent fixture")
        report["neutralLexicalFragments"] = 0
        report["continuationFragments"] = len(continuation)
        report["independentCases"] = fixture_checks(views, fixtures)
        require(not report["independentCases"]["failures"], "Independent selection/card/clause cases failed")
        report["connectedCases"] = connected_checks(views, connected)
        require(not report["connectedCases"]["failures"], "Independent connected continuation cases failed")
        accepted = Baseline(root, baseline, baseline_snapshot)
        report["preservation"] = scope_checks(root, accepted, layers)
        report["changes"] = change_stats(layers, accepted)
        if negative_control:
            historical = Baseline(root, NEGATIVE_BASELINE)
            before_views = all_views(load_layers(historical.read))
            before = fixture_checks(before_views, fixtures)
            failed_kinds = {f["kind"] for f in before["failures"]}
            require({"literal", "reverse", "note", "continuation", "clause-note"} <= failed_kinds,
                    "Original review baseline must fail actual forward, reverse, card, continuation and clause-note expectations")
            connected_before = connected_checks(before_views, connected)
            require(bool(connected_before["failures"]),
                    "Original review baseline must fail the independent connected source/child expectations")
            report["negativeControl"] = {"baseline": NEGATIVE_BASELINE,
                "failedCases": len(before["failures"]),
                "failuresByKind": dict(Counter(f["kind"] for f in before["failures"])),
                "connectedFailures": len(connected_before["failures"]),
                "result": "pre-review defects rejected"}
        report["reviewedFileSha256"] = {p: sha256((root / p).read_bytes()) for s in RANGES for p in paths(s)}
        report["status"] = "passed"
    except (ValueError, KeyError, TypeError, IndexError, OSError, ImportError) as error:
        report["errors"].append(str(error))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--baseline", default=BASELINE)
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
