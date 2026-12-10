#!/usr/bin/env python3
"""Check Para 3 source/export/runtime parity and independent semantic expectations.

This verifies recorded readings and executable expectations. It does not treat
an inventory, token count or generated alignment as a semantic reading.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '6e57ebdb05fff2bc59a812d89bf5717125f20447'
REFS = [f'2:{n}' for n in range(253, 287)] + [f'3:{n}' for n in range(1, 93)]
FIXTURES = {'literal': 'literal-cases.json', 'reverse': 'reverse-cases.json',
            'note': 'card-cases.json'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text())


def row_sha(row):
    return hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


@lru_cache(maxsize=None)
def original(path, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), 'show', BASELINE + ':' + path])


def paths(surah):
    return (f'source-vault/easy-hindi/surah-{surah:03}.json',
            f'data/easy-hindi/{surah:03}.json',
            f'app/src/main/assets/easy-hindi/{surah:03}.json')


def load(root=ROOT):
    return {surah: [read(Path(root) / path) for path in paths(surah)] for surah in (2, 3)}


def helpers(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    return (module('para3_reviewed_builder', Path(root) / 'tools/build_easy_hindi.py'),
            module('para3_compact_reader', Path(root) /
                   'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py'))


def scope_checks(layers, root=ROOT):
    changed = {kind: [] for kind in ('source', 'export', 'runtime')}
    preserved = 0
    for surah in (2, 3):
        for index, (path, kind) in enumerate(zip(paths(surah), changed)):
            before, after = json.loads(original(path, Path(root))), layers[surah][index]
            if kind == 'runtime':
                require({k: v for k, v in before.items() if k != 'verses'} ==
                        {k: v for k, v in after.items() if k != 'verses'}, 'Runtime envelope changed')
                require(list(before['verses']) == list(after['verses']), 'Runtime verse inventory changed')
                pairs = [(f'{surah}:{n}', old, after['verses'][n]) for n, old in before['verses'].items()]
            else:
                require([r['ref'] for r in before] == [r['ref'] for r in after], 'Verse inventory changed')
                pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
            for ref, old, new in pairs:
                if ref in REFS:
                    if old != new:
                        changed[kind].append(ref)
                else:
                    require(old == new, f'Neighboring para changed: {kind} {ref}')
                    preserved += 1
    require(preserved == 1080, 'Neighboring row inventory differs')
    return {'changed': changed, 'preservedAdjacentLayerRows': preserved}


def content_checks(layers, root=ROOT):
    builder, helper = helpers(root)
    canonical = builder.canonical_words(root)
    counts, views = Counter(), {}
    for ref in REFS:
        surah, number = map(int, ref.split(':'))
        source, export, runtime = layers[surah]
        authored, expanded, compact = source[number - 1], export[number - 1], runtime['verses'][str(number)]
        require(authored['ref'] == expanded['ref'] == ref, 'Verse coordinate differs: ' + ref)
        require(not re.search(r'[\u0900-\u097f][\u064b-\u065f]',
                              json.dumps(authored, ensure_ascii=False)),
                'Hindi letter substituted inside an Arabic teaching example: ' + ref)
        compiled = builder.enrich(builder.refine(copy.deepcopy(authored)), canonical[ref])
        builder.check_row(compiled, canonical)
        wanted = {'fullAyahEasy': compiled['fullAyahEasy'], 'teacherSummary': compiled['teacherSummary'],
                  'wordCount': len(canonical[ref]),
                  'clauses': [builder.runtime_clause(c, compiled.get('wordMeanings', {}), canonical[ref])
                              for c in compiled['clauses']]}
        require(compact == wanted, 'Runtime differs from compiled reviewed source: ' + ref)
        require(expanded == builder.expanded(compiled, canonical[ref]),
                'Export differs from compiled reviewed source: ' + ref)
        view = helper.verse_view(compact)
        views[ref] = view
        words = [w for c in expanded['clauses'] for w in c['arTokens']]
        require([w['id'] for w in words] == [f'w{i}' for i in range(1, len(canonical[ref]) + 1)],
                'Arabic word missing, duplicated or reordered: ' + ref)
        require([w['text'] for w in words] == canonical[ref], 'Canonical Arabic differs: ' + ref)
        for word in words:
            position = int(word['id'][1:])
            card = {key: word[field] for key, field in
                    (('base', 'baseMeaning'), ('context', 'contextMeaning'), ('note', 'teacherNote'))}
            require(all(card.values()) and view['cards'][position] == card,
                    f'Incomplete or mismatched Android/export card: {ref} w{position}')
            require(helper.selected_offsets(view, position), f'Arabic word has no Hindi meaning target: {ref} w{position}')
            counts['cardTripletsCompared'] += 1
        for span in view['spans']:
            if any(helper.lexical(c) for c in span['text']):
                require(span['owners'] and span['primary'] and span['continuedFrom'] is None,
                        f'Unreviewed neutral/continuation Hindi word: {ref} {span["text"]!r}')
                counts['lexicalHindiSegments'] += 1
                counts['hindiTouchTargets'] += sum(
                    helper.lexical(char) and (i == 0 or not helper.lexical(span['text'][i - 1]))
                    for i, char in enumerate(span['text']))
            counts['sharedHindiSegments'] += len(span['owners']) > len(span['primary'])
        counts['ayahs'] += 1
        counts['bodyWords'] += len(words)
        counts['clauses'] += len(compact['clauses'])
    require((counts['ayahs'], counts['bodyWords'], counts['cardTripletsCompared']) == (126, 2622, 2622),
            'Incomplete Para 3 coverage')
    for path in ('source-vault/tanzil/quran-uthmani.txt', 'source-vault/tanzil/quran-data.js',
                 'app/src/main/assets/fatiha-hindi.json', 'data/easy-hindi/001.json'):
        require((Path(root) / path).read_bytes() == original(path, Path(root)),
                'Canonical Arabic, boundaries or opening changed: ' + path)
    return views, dict(counts), helper, canonical


def fixture_checks(views, root=ROOT):
    _, helper = helpers(root)
    fixtures = {kind: read(Path(root) / DIRECTORY / filename) for kind, filename in FIXTURES.items()}
    require(all(fixtures.values()), 'Missing independent semantic expectations')
    require(all(c['ref'] in REFS for rows in fixtures.values() for c in rows), 'Fixture outside Para 3')
    result = helper.fixture_checks(views, fixtures)
    require(not result['failures'], 'Independent expectations failed: ' + json.dumps(result['failures'], ensure_ascii=False))
    for case in fixtures['reverse']:
        if 'owners' in case:
            for offset in helper.expected_offsets(views[case['ref']], case):
                actual = next(s for s in views[case['ref']]['spans'] if s['start'] <= offset < s['end'])
                require(actual['owners'] == set(case['owners']), 'Shared owners differ: ' + case['ref'])
    clauses = read(Path(root) / DIRECTORY / 'clause-cases.json')
    for case in clauses:
        surah, ayah = map(int, case['ref'].split(':'))
        row = read(Path(root) / paths(surah)[1])[ayah - 1]
        require(sum((c['startWord'], c['endWord'], c['clauseHindi']) ==
                    (case['first'], case['last'], case['hindi']) for c in row['clauses']) == 1,
                'Reviewed complete clause differs: ' + case['ref'])
    texts = read(Path(root) / DIRECTORY / 'text-cases.json')
    for case in texts:
        require(case['ref'] in REFS and set(case) <= {'ref', 'fullAyahEasy', 'teacherSummary'}
                and len(case) > 1, 'Invalid independent paragraph/summary expectation')
        surah, ayah = map(int, case['ref'].split(':'))
        for path in paths(surah):
            layer = read(Path(root) / path)
            row = layer['verses'][str(ayah)] if isinstance(layer, dict) else layer[ayah - 1]
            require(all(row[key] == value for key, value in case.items() if key != 'ref'),
                    'Independent paragraph/summary expectation differs: ' + case['ref'])
    return result['counts'] | {'exactClauseCases': len(clauses), 'exactTextCases': len(texts)}


def reading_checks(layers, canonical, root=ROOT):
    coverage = read(Path(root) / DIRECTORY / 'reading-coverage.json')
    require(coverage['baselineCommit'] == BASELINE and coverage['schema'] == 1, 'Reading baseline differs')
    require([r['ref'] for r in coverage['readings']] == REFS, 'Reading record skips, repeats or reorders an ayah')
    baseline = {s: json.loads(original(paths(s)[0], Path(root))) for s in (2, 3)}
    for receipt in coverage['readings']:
        ref = receipt['ref']
        s, a = map(int, ref.split(':'))
        require(receipt['bodyWords'] == len(canonical[ref]), 'Reading word inventory differs: ' + ref)
        first, second = receipt['first'], receipt['second']
        require(first['reviewer'] != second['reviewer'], 'Two readings need different reviewers: ' + ref)
        require(first['sourceSha256'] == row_sha(baseline[s][a - 1]), 'First reading input differs: ' + ref)
        require(second['sourceSha256'] == row_sha(layers[s][0][a - 1]), 'Second reading is stale: ' + ref)
        require(first['decision'].strip() and second['decision'].strip(), 'Missing per-ayah reading decision: ' + ref)
    return {'ayahsWithTwoIndependentRecordedReadings': len(REFS), 'wordsInEachReading': 2622}


def verify(root=ROOT):
    layers = load(root)
    scope = scope_checks(layers, root)
    views, counts, helper, canonical = content_checks(layers, root)
    fixtures = fixture_checks(views, root)
    readings = reading_checks(layers, canonical, root)
    manifests = [read(Path(root) / path) for path in
                 ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json')]
    require(manifests[0] == manifests[1], 'Shipped and expanded manifests differ')
    require(manifests[0]['paraThreeFreshReview']['report'] == DIRECTORY + '/README.md', 'Review attribution differs')
    return {'status': 'PASS', 'scope': scope, 'coverage': counts, 'fixtures': fixtures, 'readings': readings}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = verify()
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    print(text, end='')
