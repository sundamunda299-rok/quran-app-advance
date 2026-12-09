#!/usr/bin/env python3
"""Reproduce the scoped Para 5 data checks, without rewriting any repository file.

This is structural and regression evidence, not a substitute for the recorded
Arabic/Hindi reading or the separate native reader tests. Semantic expectations
below are literal decisions from that reading, not generated from current data.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
BASELINE = "5d376b0c7badfb3937517aa85a1144480b0c1f09"
REFS = tuple(f"4:{n}" for n in range(24, 148))
ALL_REFS = tuple(f"4:{n}" for n in range(1, 177))
OUTSIDE = tuple(ref for ref in ALL_REFS if ref not in REFS)
SOURCE = "source-vault/easy-hindi/surah-004.json"
RUNTIME = "app/src/main/assets/easy-hindi/004.json"
EXPORT = "data/easy-hindi/004.json"
CARD_KEYS = ("baseMeaning", "contextMeaning", "teacherNote")


class VerificationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def helpers(root=ROOT):
    """Load production compilers from the repository explicitly being checked."""
    folder = str(Path(root).resolve() / "tools")
    for name in ("build_easy_hindi", "validate_easy_hindi", "easy_hindi_notes", "easy_hindi_clauses"):
        existing = sys.modules.get(name)
        if existing is not None and Path(existing.__file__).resolve().parent != Path(folder):
            del sys.modules[name]
    if folder in sys.path:
        sys.path.remove(folder)
    sys.path.insert(0, folder)
    return importlib.import_module("build_easy_hindi"), importlib.import_module("validate_easy_hindi")


def load_layers(root=ROOT):
    root = Path(root)
    source = json.loads((root / SOURCE).read_bytes())
    runtime = json.loads((root / RUNTIME).read_bytes())
    export = json.loads((root / EXPORT).read_bytes())
    require([row.get("ref") for row in source] == list(ALL_REFS), "source coordinates/order differ")
    require([row.get("ref") for row in export] == list(ALL_REFS), "export coordinates/order differ")
    require(runtime.get("format") == 2 and runtime.get("surah") == 4, "runtime format/surah differ")
    require(list(runtime["verses"]) == [str(n) for n in range(1, 177)], "runtime coordinates/order differ")
    return {
        "source": {row["ref"]: row for row in source},
        "runtime": {f"4:{n}": row for n, row in runtime["verses"].items()},
        "export": {row["ref"]: row for row in export},
    }


def compile_row(authored, canonical, build):
    row = build.enrich(build.refine(copy.deepcopy(authored)), canonical[authored["ref"]])
    arabic = canonical[row["ref"]]
    runtime = {key: row[key] for key in ("fullAyahEasy", "teacherSummary")}
    runtime.update(wordCount=len(arabic), clauses=[
        build.runtime_clause(c, row.get("wordMeanings", {}), arabic) for c in row["clauses"]
    ])
    return row, runtime, build.expanded(row, arabic)


def compact_segments(row):
    """Yield each Hindi fragment and its exact canonical word owners."""
    for clause in row["clauses"]:
        groups = {link[0]: frozenset(f"w{n}" for n in range(link[0], link[1] + 1))
                  for link in clause["links"]}
        for span in clause["hindi"]:
            first, fragment = span[:2]
            owners = groups[first] if first else frozenset()
            continuation = None
            if len(span) == 3:
                if first:
                    for shared in span[2]:
                        owners |= groups[shared]
                else:
                    continuation = span[2]
                    owners = frozenset((continuation,))
            yield fragment, owners, continuation


def is_lexical(character):
    return unicodedata.category(character)[0] in "LMN"


def ownership(row, canonical, validator, expanded=False):
    """Character map also detects refined-clause splits shifting Hindi owners."""
    result, fragments, continuations, covered = [], 0, 0, set()
    for index, clause in enumerate(row["clauses"]):
        if index:
            result.append((" ", frozenset()))
        if expanded:
            tokens = clause["arTokens"]
            groups = {}
            for token in tokens:
                groups.setdefault(token.get("groupId", token["id"]), set()).add(token["id"])
            spans = []
            for span in clause["hiTokens"]:
                owners = set(groups.get(span.get("linkId"), ()))
                for shared in span.get("sharedLinkIds", ()):
                    owners.update(groups[shared])
                continuation = span.get("continuedFrom")
                if continuation:
                    owners.add(continuation)
                spans.append((span["text"], frozenset(owners), continuation))
        else:
            spans = compact_segments({"clauses": [clause]})
        for fragment, owners, continuation in spans:
            lexical = any(is_lexical(char) for char in fragment)
            if continuation:
                validator.check_continuation(continuation, row["ref"], canonical, fragment, row["ref"])
                continuations += 1
            if lexical:
                require(bool(owners), f"{row['ref']}: lexical Hindi has no owner: {fragment!r}")
                fragments += 1
                covered.update(owner for owner in owners if owner.startswith("w"))
            result.extend((char, owners if is_lexical(char) else frozenset()) for char in fragment)
    require("".join(char for char, _ in result) == row["fullAyahEasy"], f"{row['ref']}: paragraph reconstruction differs")
    require(covered == {f"w{n}" for n in range(1, len(canonical[row["ref"]]) + 1)},
            f"{row['ref']}: Arabic word lacks lexical Hindi selection")
    return result, fragments, continuations


def runtime_cards(row, ref):
    """Mirror ReadingAlignment's custom-member / standalone-card lookup."""
    cards, groups, members = {}, 0, 0
    for clause in row["clauses"]:
        custom = clause.get("wordMeanings", {})
        grouped_positions = set()
        for link in clause["links"]:
            require(len(link) == 5, f"{ref}: runtime link must include note and base meaning")
            first, last, context, note, base = link
            if first != last:
                groups += 1
                members += last - first + 1
                grouped_positions.update(str(n) for n in range(first, last + 1))
            for word in range(first, last + 1):
                require(word not in cards, f"{ref}: duplicate runtime card {word}")
                if first == last:
                    value = dict(zip(CARD_KEYS, (base, context, note)))
                else:
                    value = custom.get(str(word))
                    require(isinstance(value, dict), f"{ref}: missing individual grouped word card {word}")
                require(all(isinstance(value.get(key), str) and value[key].strip() for key in CARD_KEYS),
                        f"{ref}: incomplete individual word card {word}")
                cards[word] = tuple(value[key] for key in CARD_KEYS)
        require(set(custom) == grouped_positions, f"{ref}: unexpected/missing runtime member card coordinate")
    return cards, groups, members


def card_parity(runtime, export, ref, word_count):
    cards, groups, members = runtime_cards(runtime, ref)
    tokens = [token for clause in export["clauses"] for token in clause["arTokens"]]
    require([token["id"] for token in tokens] == [f"w{n}" for n in range(1, word_count + 1)],
            f"{ref}: export card coordinates differ")
    require(set(cards) == set(range(1, word_count + 1)), f"{ref}: runtime word card coverage differs")
    for word, token in enumerate(tokens, 1):
        require(cards[word] == tuple(token[key] for key in CARD_KEYS),
                f"{ref}: runtime/export card parity differs at word {word}")
        require(token.get("baseMeaningScope") == "word" and token.get("meaningScope", "word") == "word",
                f"{ref}: individual word {word} falls back to a phrase card")
    return len(cards), groups, members


# Each set is exact: a neighboring verb, object, noun or preposition must not
# gain the selected fragment. These are intentionally hand-written expectations.
# Optional third field chooses an occurrence when an identical fragment repeats.
OWNER_FIXTURES = {
    "4:24": [("हराम हैं, ", ("Q:4:23:W:1",))],
    "4:31": [("हम ", (7, 10)), ("मिटा देंगे ", (7,)), ("तुम्हारी ", (8, 9)), ("और तुम्हें ", (10,))],
    "4:39": [("वे ", (4, 8)), ("ईमान लाते ", (4,)), ("अल्लाह ने ", (11,)), ("खर्च करते?", (8,))],
    "4:40": [("वह ", (10, 11)), ("उसे कई गुना बढ़ा देता है ", (10,)), ("देता है।", (11,))],
    "4:66": [("हमने ", (2, 3)), ("उन्हें ", (4,), 0), ("हुक्म दिया होता ", (3,)), ("कि ", (5,)),
             ("थोड़े लोगों को ", (15,)), ("छोड़कर ", (14,)), ("कोई ", (12,)), ("ऐसा ", (13,)), ("न ", (12,))],
    "4:74": [("तो ", (18,), 1), ("हम उसे ", (19,)), ("बड़ा ", (21,)), ("इनाम ", (20,)), ("देंगे।", (18, 19))],
    "4:108": [("वे ", (1, 5), 0), ("छिपते हैं, ", (1,)), ("नहीं ", (4,)), ("छिपते।", (5,))],
    "4:125": [("अपना बहुत करीबी दोस्त ", (17,)), ("इब्राहीम को ", (16,)), ("बनाया।", (14,))],
    "4:127": [("जो भी ", (32,)), ("भलाई ", (34, 35)), ("करो, ", (33,))],
    "4:128": [("तुम ", (22, 23)), ("भलाई करो ", (22,)), ("और अल्लाह से डरो, ", (23,)),
              ("तुम्हारे किए ", (28,)), ("कामों ", (27, 28)), ("की ", (27,))],
    "4:129": [("तुम ", (16, 17), 1), ("सुधार करो ", (16,)), ("और अल्लाह से डरो, ", (17,))],
    "4:133": [("वह ", (2, 3, 6)), ("चाहे, ", (2,)), ("तुम्हें हटा सकता है ", (3,)),
              ("दूसरे लोगों को ", (7,)), ("ले आ सकता है।", (6,))],
    "4:134": [("अगर कोई ", (1,)), ("चाहता ", (3,)), ("हो, ", (2,)), ("तो ", (6,)),
              ("के पास ", (6,)), ("दोनों का ", (9, 10))],
    "4:135": [("तुम ", (29, 31)), ("गवाही तोड़-मरोड़ोगे ", (29,)), ("गवाही देने से मुँह फेरोगे, ", (31,)),
              ("तुम्हारे किए ", (36,)), ("कामों ", (35, 36)), ("की ", (35,))],
    "4:140": [("तुम ", (8, 16)), ("सुनो, ", (8,)), ("मत ", (15,)), ("बैठो, ", (16,))],
    "4:142": [("वे ", (8, 11, 13, 16)), ("खड़े होते हैं, ", (8,), 0),
              ("खड़े होते हैं, ", (11,), 1), ("दिखावा करते हैं ", (13,)), ("याद करते हैं।", (16,))],
    "4:147": [("तुम ", (6, 7)), ("शुक्र करो ", (6,)), ("और ईमान रखो, ", (7,)),
              ("क़दर करने वाला, ", (10,)), ("सब जानने वाला ", (11,)), ("है।", (8,))],
}

# Base and contextual meanings distinguish an honest phrase from a false
# standalone gloss. Notes are checked for complete parity separately.
CARD_FIXTURES = (
    ("4:31", 10, None, "और हम तुम्हें दाखिल करेंगे"),
    ("4:39", 8, "और उन्होंने खर्च किया", "और वे खर्च करते"),
    ("4:40", 11, "और वह देता है", "और वह देता है"),
    ("4:66", 2, None, "हमने"),
    ("4:66", 3, None, "हमने हुक्म दिया होता"),
    ("4:74", 18, None, "तो … देंगे"),
    ("4:125", 17, None, "अपना बहुत करीबी दोस्त"),
    ("4:127", 34, "से / में से", "से / में से"),
    ("4:127", 35, "भलाई", "भलाई"),
    ("4:134", 1, "जो कोई", "अगर कोई"),
    ("4:147", 7, "और तुम ईमान लाए", "और तुम ईमान रखो"),
    ("4:147", 11, "सब जानने वाला", "सब जानने वाला"),
)


def semantic_fixtures(source, runtime):
    count = 0
    for ref, fixtures in OWNER_FIXTURES.items():
        spans = list(compact_segments(source[ref]))
        for fragment, expected, *occurrence in fixtures:
            matches = [owners for text, owners, _ in spans if text == fragment]
            index = occurrence[0] if occurrence else 0
            require(len(matches) > index and (bool(occurrence) or len(matches) == 1),
                    f"{ref}: literal owner fixture fragment missing/ambiguous: {fragment!r}")
            wanted = frozenset(f"w{x}" if isinstance(x, int) else x for x in expected)
            require(matches[index] == wanted,
                    f"{ref}: literal owner fixture differs for {fragment!r}: {sorted(matches[index])} != {sorted(wanted)}")
            count += 1
    for ref, word, base, context in CARD_FIXTURES:
        actual, _, _ = runtime_cards(runtime[ref], ref)
        require((base is None or actual[word][0] == base) and actual[word][1] == context,
                f"{ref}: literal word-card fixture differs at word {word}")
        count += 1
    require(source["4:134"]["fullAyahEasy"].startswith("अगर कोई दुनिया का इनाम चाहता हो, तो "),
            "4:134: reviewed conditional sentence differs")
    require(source["4:147"]["fullAyahEasy"].endswith("और अल्लाह क़दर करने वाला, सब जानने वाला है।"),
            "4:147: reviewed coordinated predicates differ")
    return count + 2


def validate_layers(layers, canonical, build, validator):
    totals = {"ayahCount": 0, "wordCount": 0, "wordCardCount": 0,
              "sourceClauseCount": 0, "runtimeClauseCount": 0, "alignmentGroupCount": 0,
              "phraseGroupCount": 0, "phraseMemberCount": 0, "lexicalHindiSpanCount": 0,
              "continuationCount": 0}
    for ref in REFS:
        authored, runtime, export = (layers[key][ref] for key in ("source", "runtime", "export"))
        validator.check_row(authored, canonical)
        compiled, expected_runtime, expected_export = compile_row(authored, canonical, build)
        validator.check_row(compiled, canonical)
        validator.check_row(export, canonical)
        require(runtime == expected_runtime, f"{ref}: compiled source/runtime differ")
        require(export == expected_export, f"{ref}: compiled source/export differ")
        # Reconstruct the runtime representation itself, not just its source.
        compact_runtime = {"ref": ref, "fullAyahEasy": runtime["fullAyahEasy"],
                           "teacherSummary": runtime["teacherSummary"], "clauses": []}
        for clause in runtime["clauses"]:
            compact_runtime["clauses"].append(dict(
                startWord=clause["links"][0][0], endWord=clause["links"][-1][1],
                clauseHindi="".join(span[1] for span in clause["hindi"]),
                note=clause["note"], connector=clause["connector"],
                hindi=clause["hindi"], links=[link[:4] for link in clause["links"]]))
        validator.check_row(compact_runtime, canonical)
        source_map, _, _ = ownership(authored, canonical, validator)
        runtime_map, span_count, continuation_count = ownership(compact_runtime, canonical, validator)
        export_map, _, _ = ownership(export, canonical, validator, expanded=True)
        require(source_map == runtime_map == export_map, f"{ref}: source/runtime/export lexical ownership differs")
        cards, phrase_groups, phrase_members = card_parity(runtime, export, ref, len(canonical[ref]))
        totals["ayahCount"] += 1
        totals["wordCount"] += len(canonical[ref])
        totals["wordCardCount"] += cards
        totals["sourceClauseCount"] += len(authored["clauses"])
        totals["runtimeClauseCount"] += len(runtime["clauses"])
        totals["alignmentGroupCount"] += sum(len(c["links"]) for c in runtime["clauses"])
        totals["phraseGroupCount"] += phrase_groups
        totals["phraseMemberCount"] += phrase_members
        totals["lexicalHindiSpanCount"] += span_count
        totals["continuationCount"] += continuation_count
    require(totals["ayahCount"] == 124 and totals["wordCount"] == totals["wordCardCount"] == 2579,
            "Para 5 canonical ayah/word/card totals differ")
    require(totals["continuationCount"] == 1, "Para 5 continuation count differs")
    totals["semanticFixtureCount"] = semantic_fixtures(layers["source"], layers["runtime"])
    return totals


def baseline_bytes(root, path):
    return subprocess.run(["git", "show", f"{BASELINE}:{path}"], cwd=root,
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def baseline_layers(root):
    source = json.loads(baseline_bytes(root, SOURCE))
    runtime = json.loads(baseline_bytes(root, RUNTIME))["verses"]
    export = json.loads(baseline_bytes(root, EXPORT))
    return {"source": {row["ref"]: row for row in source},
            "runtime": {f"4:{n}": row for n, row in runtime.items()},
            "export": {row["ref"]: row for row in export}}


def check_preservation(layers, before):
    for key in ("source", "runtime", "export"):
        for ref in OUTSIDE:
            require(layers[key][ref] == before[key][ref], f"{ref}: outside-scope {key} row changed")
    return len(OUTSIDE)


def source_row_bytes(raw):
    result = {}
    for line in raw.splitlines(keepends=True):
        item = line.strip().rstrip(b",")
        if item.startswith(b'{"ref":'):
            result[json.loads(item)["ref"]] = line
    require(set(result) == set(ALL_REFS), "expected one-row-per-line authored source layout")
    return result


def verify(root=ROOT):
    root = Path(root).resolve()
    build, validator = helpers(root)
    canonical = validator.canonical_words(root)
    layers = load_layers(root)
    totals = validate_layers(layers, canonical, build, validator)
    before = baseline_layers(root)
    totals["outsideScopeAyahCount"] = check_preservation(layers, before)
    old_lines = source_row_bytes(baseline_bytes(root, SOURCE))
    new_lines = source_row_bytes((root / SOURCE).read_bytes())
    require(all(old_lines[ref] == new_lines[ref] for ref in OUTSIDE), "outside-scope source row bytes changed")
    for path in ("source-vault/tanzil/quran-uthmani.txt", "source-vault/tanzil/quran-data.js"):
        require((root / path).read_bytes() == baseline_bytes(root, path), f"canonical source changed: {path}")
    metadata = (root / "source-vault/tanzil/quran-data.js").read_text()
    juz = re.search(r"QuranData\.Juz\s*=\s*\[(.*?)\];", metadata, re.S)
    require(juz is not None, "canonical juz metadata missing")
    boundaries = re.findall(r"\[\s*(\d+)\s*,\s*(\d+)\s*\]", juz.group(1))
    require(boundaries[4:6] == [("4", "24"), ("4", "148")], "Para 5 canonical boundaries differ")
    runtime_manifest = (root / "app/src/main/assets/easy-hindi/manifest.json").read_bytes()
    require(runtime_manifest == (root / "data/easy-hindi/manifest.json").read_bytes(), "runtime/export manifest bytes differ")
    manifest = json.loads(runtime_manifest)
    entries = [entry for entry in manifest["surahs"] if entry["surah"] == 4]
    require(len(entries) == 1, "Surah 4 manifest entry missing/duplicate")
    entry = entries[0]
    require(entry["sha256"] == hashlib.sha256((root / RUNTIME).read_bytes()).hexdigest(), "runtime manifest hash differs")
    require(entry["sourceSha256"] == hashlib.sha256((root / SOURCE).read_bytes()).hexdigest(), "source manifest hash differs")
    require(entry["ayahCount"] == 176 and entry["wordCount"] == sum(len(canonical[ref]) for ref in ALL_REFS),
            "Surah 4 manifest coordinates/counts differ")
    require(entry["alignmentGroups"] == sum(len(c["links"]) for row in layers["runtime"].values() for c in row["clauses"]),
            "Surah 4 manifest alignment count differs")
    review = manifest.get("paraFiveFreshReview", {})
    require(all(review.get(k) == v for k, v in {
        "date": "2026-12-09", "firstRef": "4:24", "lastRef": "4:147", "ayahCount": 124, "wordCount": 2579,
        "runtimeExportCardParity": "ALL_2579_BASE_CONTEXT_AND_NOTE_TRIPLETS",
    }.items()), "Para 5 review scope/card metadata differs")
    changed_source = sum(layers["source"][ref] != before["source"][ref] for ref in REFS)
    changed_main = sum(layers["source"][ref]["fullAyahEasy"] != before["source"][ref]["fullAyahEasy"] for ref in REFS)
    changed_summary = sum(layers["source"][ref]["teacherSummary"] != before["source"][ref]["teacherSummary"] for ref in REFS)
    changed_cards = 0
    for ref in REFS:
        old_cards, _, _ = runtime_cards(before["runtime"][ref], ref)
        new_cards, _, _ = runtime_cards(layers["runtime"][ref], ref)
        changed_cards += sum(new_cards[word] != old_cards[word] for word in new_cards)
    changes = {"changedSourceAyahCount": changed_source, "changedMainParagraphCount": changed_main,
               "changedSummaryCount": changed_summary, "changedEffectiveWordCardCount": changed_cards}
    require(all(review.get(k) == v for k, v in changes.items()), "Para 5 change metadata differs from actual baseline delta")
    return {"status": "PASS", "firstRef": REFS[0], "lastRef": REFS[-1], "baseline": BASELINE,
            **totals, **changes, "evidenceKind": "STRUCTURAL_AND_LITERAL_REGRESSION_CHECKS"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.repo), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
