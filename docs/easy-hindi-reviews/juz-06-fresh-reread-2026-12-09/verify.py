#!/usr/bin/env python3
"""Validate the current Para 6 publication, cards and independent semantic cases.

This checks data and exact selection ownership. Native Android tests separately
exercise real text layouts and touch events. Neither replaces source reading.
"""
from __future__ import annotations

import argparse
import copy
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BASELINE = '1f8e215ace453f1726da3cd7a26d82cb77c87a81'
RANGES = {4: (148, 176), 5: (1, 81)}
FIXTURES = {'literal': 'literal-cases.json', 'reverse': 'reverse-cases.json', 'note': 'note-cases.json'}


def require(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_bytes())


def baseline_bytes(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', BASELINE + ':' + path])


_path = ROOT / 'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/verify.py'
_spec = importlib.util.spec_from_file_location('para6_independent_compact_helpers', _path)
_support = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_support)
verse_view = _support.verse_view
selected_offsets = _support.selected_offsets
fixture_checks = _support.fixture_checks
lexical = _support.lexical


def target_refs():
    return [f'{surah}:{ayah}' for surah, (first, last) in RANGES.items()
            for ayah in range(first, last + 1)]


def fixture_inventory(fixtures):
    require(set(fixtures) == set(FIXTURES), 'Missing independent fixture kind')
    expected = read(HERE / 'fixture-counts.json')
    require({kind: len(cases) for kind, cases in fixtures.items()} == expected,
            'Independent fixture inventory changed')
    refs = set(target_refs())
    for kind, cases in fixtures.items():
        require(cases, 'Empty independent ' + kind + ' cases')
        seen = set()
        for case in cases:
            require(case['ref'] in refs and type(case['word']) is int and case['word'] > 0,
                    'Invalid independent source coordinate')
            identity = (case['ref'], case['anchor'], case['text']) if kind == 'reverse' else (case['ref'], case['word'])
            require(identity not in seen, 'Duplicate independent ' + kind + ' case')
            seen.add(identity)
            if kind == 'literal':
                require(case.get('pieces'), 'Empty forward selection')
            elif kind == 'note':
                require(all(isinstance(case.get(k), str) and case[k].strip()
                            for k in ('base', 'context', 'noteContains')), 'Incomplete independent card case')


def load_fixtures():
    fixtures = {kind: read(HERE / name) for kind, name in FIXTURES.items()}
    fixture_inventory(fixtures)
    return fixtures


def verify_data():
    sys.path.insert(0, str(ROOT / 'tools'))
    import validate_easy_hindi as validator
    import build_easy_hindi as builder
    from easy_hindi_notes import enrich
    from easy_hindi_clauses import refine
    canonical = validator.canonical_words(ROOT)
    counts, changes, views = Counter(), {}, {}
    for surah, (first, last) in RANGES.items():
        source_path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        export_path = f'data/easy-hindi/{surah:03}.json'
        runtime_path = f'app/src/main/assets/easy-hindi/{surah:03}.json'
        source, exported, runtime = [read(ROOT / p) for p in (source_path, export_path, runtime_path)]
        old_source, old_export, old_runtime = [json.loads(baseline_bytes(p)) for p in (source_path, export_path, runtime_path)]
        require(len(source) == len(exported) == validator.COUNTS[surah], 'Surah coverage differs')
        require({k: v for k, v in runtime.items() if k != 'verses'} ==
                {k: v for k, v in old_runtime.items() if k != 'verses'}, 'Compact metadata changed')
        require(set(runtime['verses']) == set(old_runtime['verses']), 'Compact ayah inventory changed')
        for ayah in range(1, len(source) + 1):
            authored, export, packed = source[ayah - 1], exported[ayah - 1], runtime['verses'][str(ayah)]
            if not first <= ayah <= last:
                require(authored == old_source[ayah - 1] and export == old_export[ayah - 1]
                        and packed == old_runtime['verses'][str(ayah)], 'Outside Para 6 row changed')
                counts['outsideParaRowsPreserved'] += 1
                continue
            ref = f'{surah}:{ayah}'
            require(authored['ref'] == export['ref'] == ref, 'Source coordinate/order differs')
            validator.check_row(authored, canonical)
            refined = enrich(refine(copy.deepcopy(authored)), canonical[ref])
            validator.check_row(refined, canonical)
            expected_export = builder.expanded(refined, canonical[ref])
            expected_runtime = {
                'fullAyahEasy': refined['fullAyahEasy'], 'teacherSummary': refined['teacherSummary'],
                'wordCount': len(canonical[ref]),
                'clauses': [builder.runtime_clause(clause, refined.get('wordMeanings', {}), canonical[ref])
                            for clause in refined['clauses']],
            }
            require(export == expected_export, ref + ': stale or incorrect expanded data')
            require(packed == expected_runtime, ref + ': stale or incorrect Android data')
            validator.check_row(export, canonical)
            view, old_view = verse_view(packed), verse_view(old_runtime['verses'][str(ayah)])
            views[ref] = view
            tokens = [token for clause in export['clauses'] for token in clause['arTokens']]
            require([t['id'] for t in tokens] == [f'w{w}' for w in range(1, len(canonical[ref]) + 1)],
                    ref + ': missing/reordered word IDs')
            require([t['text'] for t in tokens] == canonical[ref], ref + ': Arabic text differs')
            require(set(view['cards']) == set(range(1, len(tokens) + 1)), ref + ': missing individual cards')
            changed_cards = []
            for word, token in enumerate(tokens, 1):
                expected = {'base': token['baseMeaning'], 'context': token['contextMeaning'], 'note': token['teacherNote']}
                require(all(isinstance(v, str) and v.strip() for v in expected.values()), 'Empty word lesson')
                require(view['cards'][word] == expected, f'{ref}w{word}: runtime/export card mismatch')
                require(selected_offsets(view, word), f'{ref}w{word}: Arabic word has no Hindi target')
                if expected != old_view['cards'][word]:
                    changed_cards.append(word)
                counts['cardsCompared'] += 1
            require(not any(not span['primary'] and any(map(lexical, span['text'])) for span in view['spans']),
                    ref + ': unlinked Hindi lexical text')
            counts.update(ayahs=1, arabicWords=len(tokens), runtimeClauses=len(packed['clauses']),
                          sharedHindiSegments=sum(len(span['owners']) > len(span['primary']) for span in view['spans']))
            if authored != old_source[ayah - 1]:
                changes[ref] = {'paragraphChanged': authored['fullAyahEasy'] != old_source[ayah - 1]['fullAyahEasy'],
                                'summaryChanged': authored['teacherSummary'] != old_source[ayah - 1]['teacherSummary'],
                                'changedWordCards': changed_cards}
        old_lines = baseline_bytes(source_path).splitlines()
        new_lines = (ROOT / source_path).read_bytes().splitlines()
        require(len(old_lines) == len(new_lines) == len(source) + 2, 'Authored row-per-line format changed')
        require(all(old_lines[a] == new_lines[a] for a in range(1, len(source) + 1)
                    if not first <= a <= last), 'Outside Para 6 authored bytes changed')
    require((counts['ayahs'], counts['arabicWords'], counts['cardsCompared']) == (110, 2503, 2503),
            'Para 6 must contain 110 ayahs and 2503 body words/cards')
    require(counts['outsideParaRowsPreserved'] == 186, 'Outside range preservation inventory differs')
    for path in ('source-vault/tanzil/quran-uthmani.txt', 'app/src/main/assets/fatiha-hindi.json'):
        require((ROOT / path).read_bytes() == baseline_bytes(path), 'Canonical/opening source changed: ' + path)
    manifest = read(ROOT / 'data/easy-hindi/manifest.json')
    require(manifest['version'] == '1.3.93' and manifest['paraSixFreshReread']['wordCount'] == 2503,
            'Publication identity differs')
    require((ROOT / 'data/easy-hindi/manifest.json').read_bytes() ==
            (ROOT / 'app/src/main/assets/easy-hindi/manifest.json').read_bytes(), 'Manifest copies differ')
    counts.update(sourceRowsChanged=len(changes), paragraphsChanged=sum(x['paragraphChanged'] for x in changes.values()),
                  summariesChanged=sum(x['summaryChanged'] for x in changes.values()),
                  wordCardsChanged=sum(len(x['changedWordCards']) for x in changes.values()))
    return dict(counts), changes, views


def verify(root=ROOT):
    require(Path(root).resolve() == ROOT.resolve(), 'Verifier must be imported from the tree being checked')
    counts, changes, views = verify_data()
    result = fixture_checks(views, load_fixtures())
    require(not result['failures'], json.dumps(result['failures'], ensure_ascii=False))
    return {'status': 'PASS', 'baseline': BASELINE, 'scope': ['4:148–176', '5:1–81'],
            'counts': counts, 'fixtures': result['counts'], 'changes': changes,
            'limits': 'Data/ownership validation; native touch execution and semantic readings are recorded separately.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    report = verify()
    counts = report['counts']
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else
          f"PASS: 110 ayahs; 2503 Arabic words and runtime cards; {counts['sourceRowsChanged']} changed rows; "
          f"{counts['paragraphsChanged']} paragraphs; independent fixtures {report['fixtures']}")


if __name__ == '__main__':
    main()
