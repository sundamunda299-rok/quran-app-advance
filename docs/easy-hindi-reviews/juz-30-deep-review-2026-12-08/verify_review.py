#!/usr/bin/env python3
"""Check every live Para 30 word and the separately authored semantic cases.

The reading receipts describe the actual Arabic/Hindi review. These checks
establish publication consistency and specific reviewed meanings; they do not
turn structural validity into a claim of semantic or scholarly certification.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from build_easy_hindi import expanded, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich
from validate_easy_hindi import COUNTS, canonical_words, check_row

SURAHS = tuple(range(78, 115))
REFS = [f'{s}:{a}' for s in SURAHS for a in range(1, COUNTS[s] + 1)]
KINDS = ('literal', 'reverse', 'note', 'full-text', 'source-field')


def require(value, message):
    if not value:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text())


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def token_count(text):
    return sum(1 for is_word, _ in itertools.groupby(text, lexical) if is_word)


def spans(row):
    offset = 0
    for clause in row['clauses']:
        for part in clause['hindi']:
            aliases = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            yield offset, offset + len(part[1]), part[0], {part[0], *aliases} - {0}
            offset += len(part[1])
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Clause offsets differ from Hindi paragraph')


def locate(text, anchor, fragment):
    require(anchor and text.count(anchor) == 1, 'Missing or ambiguous anchor: ' + anchor)
    require(fragment and anchor.count(fragment) == 1, 'Missing or ambiguous fragment: ' + fragment)
    first = text.index(anchor) + anchor.index(fragment)
    return {i for i in range(first, first + len(fragment)) if lexical(text[i])}


def read_layers(root=ROOT):
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        source = load(root / f'source-vault/easy-hindi/surah-{surah:03}.json')
        export = load(root / f'data/easy-hindi/{surah:03}.json')
        runtime = load(root / f'app/src/main/assets/easy-hindi/{surah:03}.json')
        require(runtime['format'] == 2 and runtime['surah'] == surah, f'Wrong surah identity {surah}')
        for kind, rows in (('source', source), ('expanded', export)):
            require(len(rows) == len({r['ref'] for r in rows}), f'Duplicate {kind} ayahs')
            layers[kind].update((r['ref'], r) for r in rows)
        layers['runtime'].update((f'{surah}:{n}', row) for n, row in runtime['verses'].items())
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'All 564 ordered Para 30 ayahs required: {kind}')
    return layers


def verify_layers(layers, canonical):
    report = dict(ayahs=564, arabicBodyWords=0, openingWords=148, clauses=0,
                  localHindiTargets=0, sharedHindiSpans=0, cardsCompared=0)
    cards = {}
    for ref in REFS:
        source, runtime, export = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        reviewed = enrich(refine(copy.deepcopy(source)), canonical[ref])
        for row in (source, reviewed, export):
            check_row(row, canonical)
        require(export == expanded(reviewed, canonical[ref]), f'Export differs from source: {ref}')
        expected = dict(fullAyahEasy=source['fullAyahEasy'], teacherSummary=source['teacherSummary'],
                        wordCount=len(canonical[ref]),
                        clauses=[runtime_clause(c, reviewed.get('wordMeanings', {}), canonical[ref])
                                 for c in reviewed['clauses']])
        require(runtime == expected, f'Runtime differs from source: {ref}')
        words = [w for c in export['clauses'] for w in c['arTokens']]
        require([w['text'] for w in words] == canonical[ref], f'Arabic text changed: {ref}')
        require([w['id'] for w in words] == [f'w{n}' for n in range(1, len(words) + 1)],
                f'Arabic IDs shifted: {ref}')
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Unreviewed phrase grouping: {ref} w{first}')
                word = words[first - 1]
                authored = source.get('wordMeanings', {}).get(str(first), {})
                for field, value in (('baseMeaning', base), ('contextMeaning', context), ('teacherNote', note)):
                    require(isinstance(value, str) and value.strip() and value == word[field],
                            f'Runtime/export card differs: {ref} w{first} {field}')
                    if field in authored:
                        require(authored[field] == value, f'Source override lost: {ref} w{first} {field}')
                cards[(ref, first)] = word
                report['cardsCompared'] += 1
        for row in (source, runtime):
            covered = []
            for clause in row['clauses']:
                positions = {link[0] for link in clause['links']}
                owners_with_text = set()
                for link in clause['links']:
                    require(link[0] == link[1], f'Non-singleton Arabic selection: {ref}')
                    covered.append(link[0])
                for part in clause['hindi']:
                    meaningful = any(map(lexical, part[1]))
                    require(part[0] or not meaningful, f'Unlinked Hindi word: {ref} {part[1]}')
                    if meaningful:
                        owners = {part[0], *(part[2] if len(part) == 3 else [])}
                        require(owners <= positions, f'Owner crosses clause: {ref}')
                        owners_with_text.update(owners)
                require(owners_with_text == positions, f'Arabic word has no Hindi meaning: {ref}')
            require(covered == list(range(1, len(words) + 1)), f'Arabic coverage differs: {ref}')
        report['arabicBodyWords'] += len(words)
        report['clauses'] += len(runtime['clauses'])
        for c in runtime['clauses']:
            for part in c['hindi']:
                report['localHindiTargets'] += token_count(part[1])
                report['sharedHindiSpans'] += len(part) == 3
    require(report['arabicBodyWords'] == report['cardsCompared'] == 2308,
            'All 2,308 canonical Arabic words and individual cards must be checked')
    return report, cards


def verify_case(kind, case, layers, cards):
    ref = case['ref']
    require(ref in REFS, 'Fixture outside Para 30: ' + ref)
    row = layers['runtime'][ref]
    text = row['fullAyahEasy']
    if kind == 'full-text':
        require(text == case['text'], f'Full Hindi differs: {ref}')
    elif kind == 'source-field':
        value = layers['source'][ref]
        for key in case['path']:
            value = value[key]
        require(value == case['value'], f'Reviewed source field differs: {ref} {case["path"]}')
    elif kind == 'literal':
        actual = {i for start, end, _, owners in spans(row) if case['word'] in owners
                  for i in range(start, end) if lexical(text[i])}
        expected = set().union(*(locate(text, p['anchor'], p['text']) for p in case['pieces']))
        require(actual == expected, f'Forward highlight differs: {ref} w{case["word"]}')
    elif kind == 'reverse':
        expected = locate(text, case['anchor'], case['text'])
        owners = {primary for start, end, primary, _ in spans(row)
                  if any(start <= i < end for i in expected)}
        require(owners == {case['word']}, f'Reverse primary differs: {ref} {case["text"]}')
    elif kind == 'note':
        card = cards[(ref, case['word'])]
        require(card['baseMeaning'] == case['base'] and card['contextMeaning'] == case['context'],
                f'Word card differs: {ref} w{case["word"]}')
        require(case['noteContains'] and case['noteContains'] in card['teacherNote'],
                f'Word note differs: {ref} w{case["word"]}')
    else:
        raise ValueError('Unknown fixture kind: ' + kind)


def verify_cases(layers, cards, directory=HERE, inherited=False):
    result = {}
    for kind in ('literal', 'reverse', 'note') if inherited else KINDS:
        cases = load(directory / f'{kind}-cases.json')
        require(cases, 'Missing independent cases: ' + kind)
        checked = 0
        for case in cases:
            if inherited and case['ref'] not in REFS:
                continue
            verify_case(kind, case, layers, cards)
            checked += 1
        result[kind] = checked
    return result


def verify_manifest(root=ROOT):
    asset = load(root / 'app/src/main/assets/easy-hindi/manifest.json')
    require(asset == load(root / 'data/easy-hindi/manifest.json'), 'Publication manifests differ')
    for row in asset['surahs']:
        if row['surah'] not in SURAHS:
            continue
        for name, relative in (('sha256', f'app/src/main/assets/easy-hindi/{row["surah"]:03}.json'),
                               ('sourceSha256', f'source-vault/easy-hindi/surah-{row["surah"]:03}.json')):
            require(hashlib.sha256((root / relative).read_bytes()).hexdigest() == row[name],
                    'Manifest checksum differs: ' + relative)
    review = asset['paraThirtyDeepReview']
    require((review['edition'], review['firstRef'], review['lastRef'], review['ayahCount'],
             review['wordCount'], review['openingWordCount']) == ('1.3.68', '78:1', '114:6', 564, 2308, 148),
            'Para 30 review metadata differs')


def verify_scope(root=ROOT):
    record = load(HERE / 'scope-baseline.json')
    for relative, digest in record['sha256'].items():
        require(hashlib.sha256((root / relative).read_bytes()).hexdigest() == digest,
                'Out-of-scope content changed: ' + relative)
    return len(record['sha256'])


def verify_reading_receipts(layers):
    seen = set()
    receipts = (
        ('reviewer-78-82-reading-ledger.json', 'ayahs', 'finalSourceRowSha256'),
        ('reviewer-85-94-ledger.json', 'rows', 'sourceRowSha256'),
        ('reviewer-83-84-95-114-ledger.json', 'rows', 'outputRowSha256'),
    )
    for filename, rows_key, hash_key in receipts:
        for receipt in load(HERE / filename)[rows_key]:
            ref = receipt['ref']
            require(ref in REFS and ref not in seen, 'Missing/duplicate reading scope: ' + ref)
            raw = json.dumps(layers['source'][ref], ensure_ascii=False,
                             sort_keys=True, separators=(',', ':')).encode()
            require(hashlib.sha256(raw).hexdigest() == receipt[hash_key],
                    'Source changed after recorded reading: ' + ref)
            seen.add(ref)
    require(seen == set(REFS), 'Every one of 564 ayahs needs its reading receipt')
    return len(seen)


def main():
    layers = read_layers()
    report, cards = verify_layers(layers, canonical_words(ROOT))
    report['independentCases'] = verify_cases(layers, cards)
    report['retainedCases'] = verify_cases(layers, cards,
        ROOT / 'docs/easy-hindi-reviews/juz-29-30-review', inherited=True)
    verify_manifest()
    report['unchangedScopeFiles'] = verify_scope()
    report['recordedAyahReadings'] = verify_reading_receipts(layers)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print('PASS: every Para 30 source/runtime/export word and independent expectation')


if __name__ == '__main__':
    main()
