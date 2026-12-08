#!/usr/bin/env python3
"""Validate the live Para 28 edition and independent review expectations.

This checks coordinates, publication consistency and authored regression cases.
The two actual semantic readings are recorded separately; a passing script is
not a substitute for reading Arabic and Hindi. Android glyph geometry, gestures
and displayed notes are exercised by the native API 35 suite.
"""
from __future__ import annotations

import copy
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
from validate_easy_hindi import canonical_words, check_row

COUNTS = {58: 22, 59: 24, 60: 13, 61: 14, 62: 11, 63: 11, 64: 18, 65: 12, 66: 12}
REFS = [f'{surah}:{number}' for surah, count in COUNTS.items() for number in range(1, count + 1)]
CONTINUATIONS = {
    ('62:3', 'उसे'): 'Q:62:2:W:6',
    ('62:3', 'भेजा है'): 'Q:62:2:W:3',
    ('64:18', 'वह'): 'Q:64:17:W:10',
    ('66:12', 'मिसाल'): 'Q:66:11:W:3',
    ('66:12', 'दी'): 'Q:66:11:W:1',
}
NEUTRAL = {('66:4', 'तो बेहतर है')}
NEUTRAL_EXPLANATIONS = ('शर्त का परिणाम अरबी में छोड़ा गया है',
                        'किसी पास के अरबी शब्द से नहीं')
CASE_COUNTS = {'literal': 54, 'reverse': 55, 'note': 46, 'clause': 49,
               'continuation': 5, 'full-text': 10, 'neutral': 1}


def require(value, message):
    if not value:
        raise ValueError(message)


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def clean(text):
    return ''.join(character if lexical(character) else ' ' for character in text).strip()


def token_count(text):
    return sum(1 for is_word, _ in itertools.groupby(text, lexical) if is_word)


def load_json(path):
    return json.loads(path.read_text())


def read_layers():
    result = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in COUNTS:
        source = load_json(ROOT / f'source-vault/easy-hindi/surah-{surah:03}.json')
        export = load_json(ROOT / f'data/easy-hindi/{surah:03}.json')
        runtime = load_json(ROOT / f'app/src/main/assets/easy-hindi/{surah:03}.json')
        require(runtime['format'] == 2 and runtime['surah'] == surah, f'Runtime identity {surah}')
        for kind, rows in (('source', source), ('expanded', export)):
            require(len({row['ref'] for row in rows}) == len(rows), f'Duplicate {kind} ayahs')
            result[kind].update((row['ref'], row) for row in rows)
        result['runtime'].update((f'{surah}:{number}', row) for number, row in runtime['verses'].items())
    for kind, rows in result.items():
        require(list(rows) == REFS, f'Exactly all 137 ordered Para 28 ayahs required in {kind}')
    return result


def spans(row):
    offset = 0
    for clause in row['clauses']:
        for part in clause['hindi']:
            shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            yield offset, offset + len(part[1]), part[0], {part[0], *shared} - {0}, part
            offset += len(part[1])
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Hindi clause offsets must reconstruct the main text')


def locate(text, anchor, fragment):
    require(anchor and text.count(anchor) == 1, 'Missing or ambiguous anchor: ' + anchor)
    require(fragment and anchor.count(fragment) == 1, 'Missing or ambiguous fragment: ' + fragment)
    start = text.index(anchor) + anchor.index(fragment)
    return {index for index in range(start, start + len(fragment)) if lexical(text[index])}


def verify_layers(layers, canonical):
    report = dict(ayahs=137, arabicBodyWords=0, openingWords=36, singletonLinks=0,
                  hindiLexicalTargets=0, localHindiTargets=0, continuationHindiTargets=0,
                  neutralHindiTargets=0, sharedHindiSpans=0,
                  runtimeWordCardsComparedToReviewedExport=0,
                  explicitWordOverrideFieldsCompared=0)
    seen_continuations, seen_neutral = {}, set()
    cards = {}
    for ref in REFS:
        source, runtime, export = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        reviewed = enrich(refine(copy.deepcopy(source)), canonical[ref])
        check_row(source, canonical)
        check_row(reviewed, canonical)
        check_row(export, canonical)
        require(export == expanded(reviewed, canonical[ref]), f'Expanded publication differs from source: {ref}')
        expected_runtime = {
            'fullAyahEasy': source['fullAyahEasy'], 'teacherSummary': source['teacherSummary'],
            'wordCount': len(canonical[ref]),
            'clauses': [runtime_clause(clause, reviewed.get('wordMeanings', {}), canonical[ref])
                        for clause in reviewed['clauses']],
        }
        require(runtime == expected_runtime, f'Runtime publication differs from source: {ref}')
        words = [word for clause in export['clauses'] for word in clause['arTokens']]
        require([word['text'] for word in words] == canonical[ref], f'Canonical Arabic changed: {ref}')
        require([word['id'] for word in words] == [f'w{n}' for n in range(1, len(words) + 1)],
                f'Arabic word positions changed: {ref}')
        # A coherent rebuild alone cannot prove these two publication forms agree:
        # expanded() honors a singleton context override, while runtime_clause()
        # displays the authored link gloss. Compare every actual card directly.
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Neighboring Arabic words grouped: {ref}')
                word = words[first - 1]
                authored = source.get('wordMeanings', {}).get(str(first), {})
                for field, value in (('baseMeaning', base), ('contextMeaning', context),
                                     ('teacherNote', note)):
                    require(isinstance(value, str) and value.strip() and value == word[field],
                            f'Runtime/export {field} differs: {ref} w{first}')
                    if field in authored:
                        require(authored[field] == value,
                                f'Explicit source override differs: {ref} w{first} {field}')
                        report['explicitWordOverrideFieldsCompared'] += 1
                report['runtimeWordCardsComparedToReviewedExport'] += 1
        cards.update(((ref, int(word['id'][1:])), word) for word in words)
        report['arabicBodyWords'] += len(words)
        for row in (source, runtime):
            covered = []
            for clause in row['clauses']:
                positions = {link[0] for link in clause['links']}
                lexical_owners = set()
                for link in clause['links']:
                    require(link[0] == link[1], f'Neighboring Arabic words grouped: {ref}')
                    covered.append(link[0])
                for part in clause['hindi']:
                    if part[0]:
                        owners = {part[0], *(part[2] if len(part) == 3 else [])}
                        require(owners <= positions, f'Owner outside current clause: {ref}')
                        if any(map(lexical, part[1])):
                            lexical_owners.update(owners)
                    elif any(map(lexical, part[1])):
                        key = (ref, clean(part[1]))
                        if len(part) == 3:
                            require(CONTINUATIONS.get(key) == part[2], f'Unexpected continuation: {key}')
                        else:
                            require(key in NEUTRAL, f'Unexplained unlinked Hindi: {key}')
                require(lexical_owners == positions, f'Arabic word lacks a Hindi contribution: {ref}')
            require(covered == list(range(1, len(words) + 1)), f'Arabic coverage incomplete: {ref}')
        for _, _, primary, owners, part in spans(runtime):
            count = token_count(part[1])
            report['hindiLexicalTargets'] += count
            if primary:
                report['localHindiTargets'] += count
                report['sharedHindiSpans'] += len(owners) > 1
            elif len(part) == 3:
                key = (ref, clean(part[1]))
                require(key not in seen_continuations, f'Duplicate continuation: {key}')
                seen_continuations[key] = part[2]
                report['continuationHindiTargets'] += count
            elif count:
                seen_neutral.add((ref, clean(part[1])))
                report['neutralHindiTargets'] += count
        report['singletonLinks'] += len(words)
    require(report['arabicBodyWords'] == 2618, 'Exactly 2,618 body Arabic words required')
    require(report['runtimeWordCardsComparedToReviewedExport'] == 2618,
            'All 2,618 actual runtime cards must agree with the reviewed export')
    require(seen_continuations == CONTINUATIONS, 'All five exact previous-ayah continuation fragments required')
    require(seen_neutral == NEUTRAL, 'Exactly the documented 66:4 supplied consequent is neutral')
    return report, cards


def verify_cases(layers, cards, directory=HERE, inherited=False):
    counts = {}
    for kind in ('literal', 'reverse', 'note'):
        cases = load_json(directory / f'{kind}-cases.json')
        require(cases, 'Independent cases must not be empty: ' + kind)
        if not inherited:
            require(len(cases) == CASE_COUNTS[kind],
                    f'Exactly {CASE_COUNTS[kind]} independent {kind} cases required')
        checked = 0
        for case in cases:
            ref, word = case['ref'], case['word']
            if inherited and ref not in REFS:
                continue
            require(ref in REFS and (ref, word) in cards, f'Out-of-scope fixture {ref} w{word}')
            row = layers['runtime'][ref]
            text = row['fullAyahEasy']
            if kind == 'literal':
                actual = {i for start, end, _, owners, _ in spans(row) if word in owners
                          for i in range(start, end) if lexical(text[i])}
                expected = set().union(*(locate(text, piece['anchor'], piece['text']) for piece in case['pieces']))
                require(actual == expected, f'Exact forward highlight differs: {ref} w{word}')
            elif kind == 'reverse':
                expected = locate(text, case['anchor'], case['text'])
                owners = {primary for start, end, primary, _, _ in spans(row)
                          if any(start <= i < end for i in expected)}
                require(owners == {word}, f'Exact reverse primary differs: {ref} {case["text"]}')
            else:
                card = cards[(ref, word)]
                require(card['baseMeaning'] == case['base'] and card['contextMeaning'] == case['context'],
                        f'Independent word meaning differs: {ref} w{word}')
                require(case['noteContains'] and case['noteContains'] in card['teacherNote'],
                        f'Independent word note differs: {ref} w{word}')
            checked += 1
        counts[kind] = checked
    return counts


def verify_neutral_case(row, case):
    ref = case['ref']
    require((ref, case['text']) in NEUTRAL, 'Unreviewed neutral fixture')
    require(clean(case['rawSegment']) == case['text'], 'Neutral fixture text differs')
    indices = locate(row['fullAyahEasy'], case['anchor'], case['text'])
    parts = [part for start, end, _, _, part in spans(row)
             if any(start <= index < end for index in indices)]
    require(parts == [[0, case['rawSegment']]], f'Exact neutral fragment differs: {ref}')
    matching = [clause for clause in row['clauses']
                if clause['links'][0][0] == case['start']
                and clause['links'][-1][1] == case['end']]
    require(len(matching) == 1 and parts[0] in matching[0]['hindi'],
            f'Neutral fragment clause differs: {ref}')
    require(all(excerpt in matching[0]['note'] for excerpt in NEUTRAL_EXPLANATIONS),
            f'Neutral explanation differs: {ref}')


def verify_extra_cases(layers):
    counts = {}
    for kind in ('clause', 'continuation', 'full-text', 'neutral'):
        cases = load_json(HERE / f'{kind}-cases.json')
        require(len(cases) == CASE_COUNTS[kind],
                f'Exactly {CASE_COUNTS[kind]} independent {kind} cases required')
        for case in cases:
            ref = case['ref']
            require(ref in REFS, 'Fixture outside Para 28')
            row = layers['runtime'][ref]
            if kind == 'full-text':
                require(row['fullAyahEasy'] == case['text'], f'Full Hindi expectation differs: {ref}')
            elif kind == 'neutral':
                verify_neutral_case(row, case)
            elif kind == 'clause':
                matching = [clause for clause in row['clauses']
                            if clause['links'][0][0] == case['start'] and clause['links'][-1][1] == case['end']]
                require(len(matching) == 1, f'Clause boundary differs: {ref} {case["start"]}–{case["end"]}')
                if case.get('noteContains'):
                    require(case['noteContains'] in matching[0]['note'], f'Clause explanation differs: {ref}')
            else:
                indices = locate(row['fullAyahEasy'], case['anchor'], case['text'])
                parts = [part for start, end, _, _, part in spans(row)
                         if any(start <= i < end for i in indices)]
                require(parts and all(part[0] == 0 and len(part) == 3
                                      and part[2] == case['continuedFrom'] for part in parts),
                        f'Exact previous-ayah target differs: {ref}')
        counts[kind] = len(cases)
    return counts


def main():
    layers = read_layers()
    report, cards = verify_layers(layers, canonical_words(ROOT))
    report['independentCases'] = verify_cases(layers, cards)
    report['independentCases'].update(verify_extra_cases(layers))
    report['retainedPara28Cases'] = verify_cases(layers, cards,
        ROOT / 'docs/easy-hindi-reviews/juz-27-28-focused-audit-2026-12-06', inherited=True)
    assets = load_json(ROOT / 'app/src/main/assets/easy-hindi/manifest.json')
    require(assets == load_json(ROOT / 'data/easy-hindi/manifest.json'), 'Manifests differ')
    review = assets['paraTwentyEightWordReview']
    require((review['edition'], review['firstRef'], review['lastRef'], review['ayahCount'],
             review['wordCount'], review['openingWordCount']) == ('1.3.66', '58:1', '66:12', 137, 2618, 36),
            'Expected Para 28 publication metadata')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print('PASS: live Para 28 publication, all word coordinates and independent expectations')


if __name__ == '__main__':
    main()
