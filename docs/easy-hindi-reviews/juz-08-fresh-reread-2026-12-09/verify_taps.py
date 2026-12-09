#!/usr/bin/env python3
"""Check Para 8 publication and independent semantic selection fixtures.

This verifier checks structure and explicit reviewer expectations. It does not
constitute a semantic reading or a native-screen test; those have separate
reading ledgers and API 35 execution receipts.
"""
from __future__ import annotations
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_row
from build_easy_hindi import expanded, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich

BASELINE = '5d376b0c7badfb3937517aa85a1144480b0c1f09'
DIRECTORY = HERE.relative_to(ROOT)
REFS = [f'6:{a}' for a in range(111, 166)] + [f'7:{a}' for a in range(1, 88)]

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def read(path):
    return json.loads(path.read_text())

def git_bytes(revision, path, root=ROOT):
    return subprocess.check_output(['git', 'show', f'{revision}:{path}'], cwd=root)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'

def runs(text):
    total, inside = 0, False
    for char in text:
        current = lexical(char)
        total += current and not inside
        inside = current
    return total

def meaningful(text, start=0, end=None):
    return {p for p in range(start, len(text) if end is None else end) if lexical(text[p])}

def positions(text, anchor, fragment):
    require(anchor and fragment and text.count(anchor) == 1, f'Nonunique/missing anchor: {anchor!r}')
    require(anchor.count(fragment) == 1, f'Nonunique/missing fragment: {fragment!r}')
    start = text.index(anchor) + anchor.index(fragment)
    result = meaningful(text, start, start + len(fragment))
    require(result, f'Fixture has no meaning characters: {fragment!r}')
    return result

def source_maps(row):
    text = row['fullAyahEasy']
    forward, reverse = {}, {}
    offset = 0
    for c in row['clauses']:
        groups = {link[0]: list(range(link[0], link[1] + 1)) for link in c['links']}
        for segment in c['hindi']:
            first, fragment = segment[:2]
            chars = meaningful(text, offset, offset + len(fragment))
            if first:
                owners = [first] + (segment[2] if len(segment) == 3 else [])
                for owner in owners:
                    for position in groups[owner]:
                        forward.setdefault(position, set()).update(chars)
                for p in chars:
                    reverse[p] = (first, groups[first])
            offset += len(fragment)
        offset += 1
    require(offset == len(text) + 1, f'Paragraph offset mismatch: {row["ref"]}')
    return forward, reverse

def fixtures(rows, cards, directory=HERE):
    maps = {ref: source_maps(rows[ref]) for ref in REFS}
    counts = {}
    for filename in ('literal-cases.json', 'reverse-cases.json', 'base-cases.json', 'clause-cases.json'):
        cases = read(directory / filename)
        require(cases, f'No independently authored expectations in {filename}')
        expected_count = {'literal-cases.json': 43, 'reverse-cases.json': 65,
                          'base-cases.json': 32, 'clause-cases.json': 21}[filename]
        require(len(cases) == expected_count, f'Independent fixture inventory changed: {filename}')
        counts[filename] = len(cases)
        for case in cases:
            ref = case['ref']; require(ref in rows, f'Fixture outside Para 8: {ref}')
            row = rows[ref]
            if filename == 'literal-cases.json':
                expected = set()
                for piece in case['pieces']:
                    expected |= positions(row['fullAyahEasy'], piece['anchor'], piece['text'])
                require(maps[ref][0].get(case['word']) == expected,
                        f'Wrong complete Arabic-to-Hindi selection: {ref}:W:{case["word"]}')
            elif filename == 'reverse-cases.json':
                chars = positions(row['fullAyahEasy'], case['anchor'], case['text'])
                expected = (case['word'], case['expectedWords'])
                require(all(maps[ref][1].get(p) == expected for p in chars),
                        f'Wrong Hindi-to-Arabic primary/group: {ref}, {case["text"]!r}')
            elif filename == 'base-cases.json':
                card = cards[ref][case['word']]
                require(card['baseMeaning'] == case['base'], f'Wrong base card: {ref}:{case["word"]}')
                if 'context' in case:
                    require(card['contextMeaning'] == case['context'], f'Wrong context card: {ref}:{case["word"]}')
                if 'noteContains' in case:
                    require(case['noteContains'] in card['teacherNote'], f'Wrong word note: {ref}:{case["word"]}')
            else:
                actual = [[c['startWord'], c['endWord']] for c in row['clauses']]
                require(actual == case['ranges'], f'Wrong independently reviewed clause boundaries: {ref}')
                for expected in case.get('keptTogether', []):
                    require(expected in actual, f'Vocative/dependent clause was split: {ref} {expected}')
    actual_continuations = {}
    for ref, row in rows.items():
        offset = 0
        for clause in row['clauses']:
            for segment in clause['hindi']:
                if not segment[0] and len(segment) == 3:
                    for char in meaningful(row['fullAyahEasy'], offset, offset + len(segment[1])):
                        actual_continuations[(ref, char)] = segment[2]
                offset += len(segment[1])
            offset += 1
    continued = read(directory / 'continuation-cases.json')
    require(len(continued) == 9, 'Exactly nine independently read continued fragments are required')
    expected_continuations = {}
    for case in continued:
        require(case['ref'] in rows, 'Continuation outside Para 8')
        for char in positions(rows[case['ref']]['fullAyahEasy'], case['anchor'], case['text']):
            require((case['ref'], char) not in expected_continuations, 'Duplicate continuation character')
            expected_continuations[(case['ref'], char)] = case['continuedFrom']
    require(actual_continuations == expected_continuations, 'Missing, extra or wrong-source continued Hindi text')
    counts['continuation-cases.json'] = len(continued)
    return counts

def preservation(revision, root=ROOT):
    tree = subprocess.check_output(['git', 'ls-tree', '-r', revision], cwd=root, text=True)
    by_path = {line.split('\t', 1)[1]: line.split()[2] for line in tree.splitlines()}
    paths = []
    for path in by_path:
        number = Path(path).stem
        source = path.startswith('source-vault/easy-hindi/surah-') and path.endswith('.json')
        generated = (path.startswith('data/easy-hindi/') or path.startswith('app/src/main/assets/easy-hindi/')) \
                    and path.endswith('.json') and number.isdigit()
        if not (source or generated):
            continue
        surah = int(number.replace('surah-', ''))
        if surah not in (6, 7):
            paths.append(path)
    paths += ['source-vault/tanzil/quran-uthmani.txt', 'source-vault/tanzil/quran-data.js',
              'app/src/main/assets/fatiha-hindi.json']
    current = subprocess.check_output(['git', 'hash-object', '--stdin-paths'], cwd=root,
                                     input='\n'.join(paths) + '\n', text=True).splitlines()
    require(len(current) == len(paths), 'Cannot count every preserved input')
    changed = [path for path, oid in zip(paths, current) if oid != by_path[path]]
    require(not changed, 'Out-of-scope source/runtime/export or Arabic changed: ' + ', '.join(changed))
    outside = 0
    for surah in (6, 7):
        for path, kind in ((f'source-vault/easy-hindi/surah-{surah:03}.json', 'list'),
                           (f'data/easy-hindi/{surah:03}.json', 'list'),
                           (f'app/src/main/assets/easy-hindi/{surah:03}.json', 'runtime')):
            before, after = json.loads(git_bytes(revision, path, root)), read(root / path)
            if kind == 'runtime':
                before = {f'{surah}:{key}': value for key, value in before['verses'].items()}
                after = {f'{surah}:{key}': value for key, value in after['verses'].items()}
            else:
                before = {row['ref']: row for row in before}; after = {row['ref']: row for row in after}
            require(before.keys() == after.keys(), f'Surah row set changed: {path}')
            for ref in before:
                if ref in REFS: continue
                require(before[ref] == after[ref], f'Out-of-scope ayah changed: {path} {ref}')
                outside += 1
    return {'revision': revision, 'wholeFiles': len(paths), 'outOfScopeRowsAcrossThreeRepresentations': outside,
            'arabicSha256': sha(root / 'source-vault/tanzil/quran-uthmani.txt')}

def verify(root=ROOT, baseline=BASELINE):
    """Return the current audit without writing or changing the publication."""
    root = Path(root).resolve()
    directory = root / DIRECTORY
    canonical = canonical_words(root)
    rows, cards, per_ayah = {}, {}, []
    totals = {'ayahs': 0, 'bodyWords': 0, 'runtimeClauses': 0, 'linkedSegments': 0,
              'sharedSegments': 0, 'localHindiTargets': 0, 'continuedHindiTargets': 0,
              'neutralHindiTargets': 0, 'phraseGroups': 0}
    for surah in (6, 7):
        authored = {r['ref']: r for r in read(root / f'source-vault/easy-hindi/surah-{surah:03}.json')}
        exports = {r['ref']: r for r in read(root / f'data/easy-hindi/{surah:03}.json')}
        runtime = read(root / f'app/src/main/assets/easy-hindi/{surah:03}.json')['verses']
        for ref, source in authored.items():
            if ref not in REFS: continue
            check_row(source, canonical)
            row = enrich(refine(copy.deepcopy(source)), canonical[ref]); check_row(row, canonical)
            rows[ref] = row
            expected = expanded(row, canonical[ref]); check_row(expected, canonical)
            require(expected == exports[ref], f'Published export differs from current authored row: {ref}')
            shipped = runtime[ref.split(':')[1]]
            built = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                     'wordCount': len(canonical[ref]),
                     'clauses': [runtime_clause(c, row.get('wordMeanings', {}), canonical[ref]) for c in row['clauses']]}
            require(built == shipped, f'Published runtime differs from current authored row: {ref}')
            require(' '.join(''.join(p[1] for p in c['hindi']) for c in shipped['clauses']) == source['fullAyahEasy'],
                    f'Runtime paragraph loses/changes text: {ref}')
            cards[ref] = {int(t['id'][1:]): t for c in exports[ref]['clauses'] for t in c['arTokens']}
            require(len(cards[ref]) == len(canonical[ref]), f'Missing/duplicate cards: {ref}')
            forward, reverse = source_maps(row)
            require(set(forward) == set(range(1, len(canonical[ref]) + 1)), f'Missing Arabic-to-Hindi targets: {ref}')
            values = {key: 0 for key in totals}; values.update(ayahs=1, bodyWords=len(canonical[ref]), runtimeClauses=len(shipped['clauses']))
            for c in shipped['clauses']:
                for link in c['links']:
                    values['phraseGroups'] += link[0] != link[1]
                    for word in range(link[0], link[1] + 1):
                        custom = c.get('wordMeanings', {}).get(str(word), {})
                        actual = {'baseMeaning': custom.get('baseMeaning', link[4]),
                                  'contextMeaning': custom.get('contextMeaning', link[2]),
                                  'teacherNote': custom.get('teacherNote', link[3] or c['note'])}
                        for field, value in actual.items():
                            require(value and value == cards[ref][word][field], f'Runtime/export card mismatch: {ref}:{word} {field}')
                        require(cards[ref][word]['text'] == canonical[ref][word-1], f'Arabic word mismatch: {ref}:{word}')
                for segment in c['hindi']:
                    if segment[0]:
                        values['linkedSegments'] += 1
                        values['localHindiTargets'] += runs(segment[1])
                        values['sharedSegments'] += len(segment) == 3
                    elif len(segment) == 3:
                        values['continuedHindiTargets'] += runs(segment[1])
                    else:
                        values['neutralHindiTargets'] += runs(segment[1])
            for key in totals: totals[key] += values[key]
            per_ayah.append({'ref': ref, **values})
    require(list(rows) == REFS, 'Missing/out-of-order reviewed ayahs')
    require(totals['ayahs'] == 142 and totals['bodyWords'] == 2566, 'Para 8 canonical count drift')
    require(totals['neutralHindiTargets'] == 0, 'Unexplained unlinked lexical Hindi in Para 8')
    fixture_counts = fixtures(rows, cards, directory)
    paths = [f'{base}/{name}' for base, names in (
        ('source-vault/easy-hindi', ('surah-006.json', 'surah-007.json')),
        ('data/easy-hindi', ('006.json', '007.json')),
        ('app/src/main/assets/easy-hindi', ('006.json', '007.json', 'manifest.json')))
        for name in names]
    paths += [str(p.relative_to(root)) for p in directory.glob('*cases.json')]
    result = {'status': 'passed', 'checkedUtc': datetime.now(timezone.utc).isoformat(),
              'scope': ['6:111', '7:87'], 'totals': totals, 'openingArabicWords': 4,
              'openingHindiTargets': 12, 'localHindiTargetsIncludingOpening': totals['localHindiTargets'] + 12,
              'fixtureCounts': fixture_counts, 'preservation': preservation(baseline, root),
              'inputsSha256': {p: sha(root / p) for p in sorted(paths)}, 'perAyah': per_ayah,
              'claim': 'Structure, explicit semantic fixtures and publication parity; separate from manual reading and native execution.'}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preserve-from', default=BASELINE,
                        help='Exact accepted main revision for outside-Para-8 preservation')
    parser.add_argument('--output', type=Path,
                        help='Optional audit report; omitted for read-only verification')
    args = parser.parse_args()
    result = verify(baseline=args.preserve_from)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ('status', 'totals', 'fixtureCounts', 'preservation')}, ensure_ascii=False))

if __name__ == '__main__':
    main()
