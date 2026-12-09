#!/usr/bin/env python3
"""Check the fresh Para 13 readings, exact fixture successors and shipped cards.

The assertions retain the previous review's complete selections and add the
independently written corrections. Passing a script is not a semantic reading.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# The readings began here; integration.py separately pins the reconciled main.
READING_BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
PRIOR = 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08'
REFS = [f'12:{a}' for a in range(53, 112)] + [f'13:{a}' for a in range(1, 44)] + [f'14:{a}' for a in range(1, 53)]
KINDS = ('literal', 'reverse', 'note', 'shared', 'clause', 'quotation', 'ellipsis', 'boundary')


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def read(root, path):
    return (Path(root) / path).read_bytes()


def json_file(root, path):
    return json.loads(read(root, path))


def module(root):
    path = Path(root) / PRIOR / 'verify.py'
    sys.path.insert(0, str(path.parent))
    sys.path.insert(0, str(Path(root) / 'tools'))
    spec = importlib.util.spec_from_file_location('para13_retained_semantic_checks', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def fixtures(root=ROOT):
    """Apply only exact, reasoned before/after cases; never infer from runtime."""
    directory = HERE.relative_to(ROOT).as_posix()
    record = json_file(root, directory + '/fixture-successors.json')
    require(set(record) == {'basis', 'files', 'replacements', 'added'} and record['basis'].strip(),
            'Fixture successor schema changed')
    result = {}
    for kind in KINDS:
        name = kind + '-cases.json'
        raw = read(root, PRIOR + '/' + name)
        require(record['files'].get(name) == sha(raw), 'Inherited fixture bytes changed: ' + name)
        result[name] = json.loads(raw)
    changed = set()
    for item in record['replacements']:
        require(set(item) == {'file', 'before', 'after', 'reason'} and item['reason'].strip(),
                'Replacement lacks a specific review reason')
        name, before, after = item['file'], item['before'], item['after']
        require(name in result and before != after and before['ref'] in REFS and
                ((after is None and name == 'shared-cases.json') or
                 (after is not None and before['ref'] == after['ref'])), 'Unapproved replacement scope')
        key = name, canonical(before)
        require(key not in changed and result[name].count(before) == 1,
                'Replacement lost its unique exact predecessor')
        changed.add(key)
        if after is None:
            result[name].remove(before)
        else:
            result[name][result[name].index(before)] = after
    for item in record['added']:
        require(set(item) == {'file', 'case', 'reason'} and item['reason'].strip(),
                'Added expectation lacks a review reason')
        name, case = item['file'], item['case']
        require(name in result and case['ref'] in REFS and case not in result[name],
                'Unexpected or duplicate added expectation')
        result[name].append(case)
    for item in record['replacements']:
        if item['after'] is None:
            before = item['before']
            for owner in before['owners']:
                require(any(c['ref'] == before['ref'] and c['word'] == owner
                            for c in result['literal-cases.json']),
                        'Removed shared fragment lacks complete exact owner assertions')
    return result


def layers(root=ROOT):
    old = module(root)
    result = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for s in (12, 13, 14):
        for kind, path in (('source', f'source-vault/easy-hindi/surah-{s:03}.json'),
                           ('runtime', f'app/src/main/assets/easy-hindi/{s:03}.json'),
                           ('expanded', f'data/easy-hindi/{s:03}.json')):
            result[kind].update(old.rows_by_ref(read(root, path), path))
    return old, result


def verify_layers(all_layers, cases, old):
    selected = {kind: {ref: rows[ref] for ref in REFS} for kind, rows in all_layers.items()}
    old.read_json = lambda name: cases[name]
    counts = old.verify_oracles(selected['source'], selected['runtime'], selected['expanded'])
    counts['sharedFragmentCases'] = old.verify_shared_and_complete(selected['source'], selected['runtime'])
    counts['quotationCases'] = old.verify_quotations(all_layers)
    counts['ellipsisCases'] = old.verify_ellipses(selected)
    counts['boundaryCases'] = old.verify_boundary(all_layers)
    for ref in REFS:
        require(len({rows[ref]['fullAyahEasy'] for rows in all_layers.values()}) == 1,
                'Source, runtime and export paragraphs differ: ' + ref)
    clauses = [c for r in selected['runtime'].values() for c in r['clauses']]
    targets = sum(old.runs(part[1]) for c in clauses for part in c['hindi'] if part[0]) + 24
    require(len(clauses) == 410 and targets == 5855, 'Reviewed clause/target inventory changed')
    return dict(counts, runtimeClauses=len(clauses), hindiTargetsPerWidthAndLayout=targets)


def verify_readings(rows, root=ROOT):
    ledger = json_file(root, HERE.relative_to(ROOT).as_posix() + '/reading-ledger.json')
    require([item['ref'] for item in ledger] == REFS, 'Fresh reading ledger does not cover every ayah')
    files = {}
    for item in ledger:
        ref = item['ref']
        require(item['finalSourceRowSha256'] == sha(canonical(rows[ref])), 'Content changed after fresh reading: ' + ref)
        readers = set()
        for key in ('firstReading', 'independentReading'):
            locator = item[key]
            require(locator['receipt'].startswith('readings/') and '..' not in locator['receipt'], 'Unsafe reading receipt path')
            if locator['receipt'] not in files:
                files[locator['receipt']] = json_file(root, HERE.relative_to(ROOT).as_posix() + '/' + locator['receipt'])
            receipt = files[locator['receipt']]
            require(receipt['reviewer'] == locator['reader'], 'Reading identity differs')
            records = [row for row in receipt['rows'] if row['ref'] == ref]
            require(len(records) == 1 and records[0]['notes'] and
                    records[0]['finalSourceRowSha256'] == item['finalSourceRowSha256'],
                    'Fresh reading does not describe the final ayah: ' + ref)
            readers.add(locator['reader'])
        require(len(readers) == 2, 'Each ayah requires distinct fresh readers: ' + ref)
    return {'freshReadings': 308, 'distinctReadersPerAyah': 2, 'readingReceipts': len(files)}


def verify_generated(root=ROOT):
    """Rebuild every affected asset in memory, including unchanged 12:1–52."""
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    arabic = builder.canonical_words(Path(root))
    for s in (12, 13, 14):
        rows = json_file(root, f'source-vault/easy-hindi/surah-{s:03}.json')
        runtime, expanded = {'format': 2, 'surah': s, 'verses': {}}, []
        for authored in rows:
            words = arabic[authored['ref']]
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), words)
            builder.check_row(row, arabic)
            runtime['verses'][row['ref'].split(':')[1]] = {
                'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                'wordCount': len(words),
                'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), words) for c in row['clauses']]}
            expanded.append(builder.expanded(row, words))
        for path, data in ((f'app/src/main/assets/easy-hindi/{s:03}.json', runtime),
                           (f'data/easy-hindi/{s:03}.json', expanded)):
            require(read(root, path) == builder.encode(data), 'Generated asset is stale: ' + path)


def verify(root=ROOT, check_receipts=True):
    old, all_layers = layers(root)
    counts = verify_layers(all_layers, fixtures(root), old)
    if check_receipts:
        counts.update(verify_readings(all_layers['source'], root))
    old.check_runtime_pack(Path(root))
    verify_generated(root)
    canonical_arabic = old.canonical_words(Path(root))
    require(sum(len(canonical_arabic[ref]) for ref in REFS) == 2614, 'Canonical body word count differs')
    for ref in REFS:
        exported = [w['text'] for c in all_layers['expanded'][ref]['clauses'] for w in c['arTokens']]
        require(exported == canonical_arabic[ref], 'Canonical Arabic changed: ' + ref)
    return dict(status='PASS', ayahs=154, arabicBodyWords=2614, openingWords=8,
                unlinkedHindiLexicalFragments=0, **counts)


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
