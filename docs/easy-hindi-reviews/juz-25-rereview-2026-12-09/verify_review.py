#!/usr/bin/env python3
"""Check the fresh Para 25 edits, exact selections, and bounded content scope.

The handwritten cases and saved readings are the semantic evidence. Rebuilding
rows here only verifies that the app actually ships those reviewed inputs.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '78d1f837bf302a1491d2b22427d06a97987ff960'
PREVIOUS = ROOT / 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/verify.py'
spec = importlib.util.spec_from_file_location('para25_previous_helpers', PREVIOUS)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
require = previous.require
REFS = previous.REFS


def read(path):
    return json.loads(path.read_text())


def digest(row):
    return hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def original(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', BASELINE + ':' + path])


def verify_content_scope(layers):
    record = read(HERE / 'changes.json')
    require(record['baselineCommit'] == BASELINE, 'Wrong accepted review baseline')
    expected = {change['ref']: change for change in record['changes']}
    require(len(expected) == len(record['changes']) and set(expected) <= set(REFS),
            'Duplicate or out-of-scope changed ayah')
    changed = set()
    paragraphs = set()
    for surah in range(41, 46):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        old = json.loads(original(path))
        current = read(ROOT / path)
        require([r['ref'] for r in old] == [r['ref'] for r in current],
                'Source coordinate order changed: ' + path)
        for before, after in zip(old, current):
            ref = before['ref']
            if before == after:
                continue
            require(ref in REFS and ref in expected, 'Unreviewed changed ayah: ' + ref)
            evidence = expected[ref]
            require(evidence['before'] == before and evidence['after'] == after,
                    'Changed row no longer matches the reviewed edit: ' + ref)
            require(evidence['beforeSha256'] == digest(before)
                    and evidence['afterSha256'] == digest(after), 'Changed-row identity: ' + ref)
            changed.add(ref)
            if before['fullAyahEasy'] != after['fullAyahEasy']:
                paragraphs.add(ref)
    require(changed == set(expected), 'Changed-row evidence is not exact')
    require(paragraphs == set(record['mainHindiChangedRefs']), 'Main-Hindi edit count differs')

    # A surah file shared with Para 24 is allowed only for its Para 25 rows.
    # All other editable and shipped surahs must retain the accepted Git bytes.
    roots = ('source-vault/easy-hindi', 'data/easy-hindi', 'app/src/main/assets/easy-hindi')
    allowed = {f'{directory}/{prefix}{surah:03}.json'
               for directory, prefix in ((roots[0], 'surah-'), (roots[1], ''), (roots[2], ''))
               for surah in range(41, 46)}
    allowed |= {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
    paths = subprocess.check_output(['git', '-C', str(ROOT), 'diff', '--name-only',
                                     BASELINE, '--', *roots], text=True).splitlines()
    require(set(paths) <= allowed, 'Content changed outside Para 25: ' + str(set(paths) - allowed))
    for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi'):
        path = f'{directory}/041.json'
        old = previous.rows(original(path), path)
        current = previous.rows((ROOT / path).read_bytes(), path)
        require(all(old[f'41:{a}'] == current[f'41:{a}'] for a in range(1, 47)),
                'Generated Para 24 rows changed: ' + path)
    return {'changedAyahs': len(changed), 'changedHindiParagraphs': len(paragraphs),
            'outsidePara25ContentPreserved': True}


def verify_fresh_cases(layers):
    counts = {}
    for kind, check in (('literal', previous.verify_literal), ('reverse', previous.verify_reverse)):
        cases = read(HERE / f'{kind}-cases.json')
        require(cases, 'Missing fresh ' + kind + ' cases')
        for case in cases:
            require(case['ref'] in REFS, 'Fresh case outside Para 25')
            for layer in ('source', 'runtime'):
                check(layers[layer][case['ref']], case)
        counts[kind + 'Cases'] = len(cases)
    cards = {(ref, link[0]): dict(base=link[4], context=link[2], note=link[3])
             for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for link in clause['links']}
    for kind in ('base', 'note'):
        cases = read(HERE / f'{kind}-cases.json')
        require(cases, 'Missing fresh ' + kind + ' cases')
        for case in cases:
            actual = cards[case['ref'], case['word']]
            require(actual['base'] == case['base'], f"Fresh base {case['ref']} w{case['word']}")
            if kind == 'note':
                require(actual['context'] == case['context'],
                        f"Fresh contextual meaning {case['ref']} w{case['word']}")
                require(case['noteContains'] in actual['note'],
                        f"Fresh explanation {case['ref']} w{case['word']}")
        counts[kind + 'Cases'] = len(cases)
    texts = read(HERE / 'main-cases.json')
    for case in texts:
        for layer in ('source', 'runtime', 'expanded'):
            require(layers[layer][case['ref']]['fullAyahEasy'] == case['text'],
                    'Reviewed complete Hindi paragraph differs: ' + case['ref'])
    counts['mainHindiCases'] = len(texts)
    return counts


def verify_reading_receipts(layers):
    receipt = read(HERE / 'final-review.json')
    require(receipt['baselineCommit'] == BASELINE, 'Reading receipt baseline differs')
    require([item['ref'] for item in receipt['ayahs']] == REFS,
            'The final reading receipt must cover all 246 ayahs in order')
    for item in receipt['ayahs']:
        ref = item['ref']
        require(item['finalSourceRowSha256'] == digest(layers['source'][ref]),
                'Final reading no longer identifies the shipped source: ' + ref)
        require(item['canonicalArabicWords'] == layers['runtime'][ref]['wordCount'],
                'Reading word count differs: ' + ref)
    primary_refs = []
    for filename, key in (('fussilat-shura-review.json', 'rows'),
                          ('zukhruf-review.json', 'ayahs'),
                          ('dukhan-jathiyah-review.json', 'ayahs')):
        primary_refs.extend(item['ref'] for item in read(HERE / filename)[key])
    require(primary_refs == REFS, 'Primary two-reading records are incomplete or duplicated')
    main_refs = read(HERE / 'changes.json')['mainHindiChangedRefs']
    require([case['ref'] for case in read(HERE / 'main-cases.json')] == main_refs,
            'Every changed main paragraph needs its independent exact-text expectation')
    return len(primary_refs)


def verify_fixture_transitions():
    lineage = read(HERE / 'fixture-transitions.json')
    require(lineage['baselineCommit'] == BASELINE, 'Fixture predecessor differs')
    expected = {(entry['path'], entry['index']): entry for entry in lineage['changes']}
    require(len(expected) == len(lineage['changes']) == 6, 'Exact six explained fixture repairs required')
    seen = set()
    for file in lineage['files']:
        path = file['path']
        old_raw, current_raw = original(path), (ROOT / path).read_bytes()
        require(hashlib.sha256(old_raw).hexdigest() == file['beforeSha256']
                and hashlib.sha256(current_raw).hexdigest() == file['afterSha256'],
                'Fixture inventory hash differs: ' + path)
        before, after = json.loads(old_raw), json.loads(current_raw)
        require(len(before) == len(after), 'Inherited fixture was removed: ' + path)
        for index, (old, current) in enumerate(zip(before, after)):
            key = path, index
            if old == current:
                require(key not in expected, 'Unused fixture transition')
                continue
            require(key in expected and old['ref'] in REFS, 'Unreviewed inherited fixture edit')
            change = expected[key]
            require(change['before'] == old and change['after'] == current and change['reason'],
                    'Fixture transition no longer matches its explained edit')
            seen.add(key)
    require(seen == set(expected), 'Missing inherited fixture transition')
    return len(seen)


def verify():
    layers = previous.read_layers(ROOT)
    # Retain every existing Para 25 semantic expectation. Explicit before/after
    # fixture edits are reviewed separately; no expectation is silently dropped.
    inherited = previous.verify_oracles(layers, ROOT)
    fresh = verify_fresh_cases(layers)
    scope = verify_content_scope(layers)
    retained = previous.verify_retained_expectations(layers, ROOT)
    readings = verify_reading_receipts(layers)
    lineage = verify_fixture_transitions()
    return {'status': 'PASS', 'baselineCommit': BASELINE, **scope,
            'coverage': inherited, 'freshExpectations': fresh,
            'retainedEarlierCases': retained, 'primaryReadingRecords': readings,
            'explainedHistoricalFixtureRepairs': lineage}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
