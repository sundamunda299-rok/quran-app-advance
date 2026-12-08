#!/usr/bin/env python3
"""Check the manually reviewed Para 16 publication and independent expectations.

This checks saved readings and authored oracles; it is not a semantic reader.
Canonical Arabic, neighbouring paras, and original historical receipts are pinned.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

import historical_review as history

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack

BASELINE = history.BASELINE
REFS = [f'18:{n}' for n in range(75, 111)] + [f'19:{n}' for n in range(1, 99)] + [f'20:{n}' for n in range(1, 136)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for is_word, _ in itertools.groupby(text, lexical) if is_word)


def read_layers():
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in (18, 19, 20):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
            raw = json.loads((ROOT / path).read_text())
            rows = {f'{surah}:{n}': row for n, row in raw['verses'].items()} if kind == 'runtime' else {row['ref']: row for row in raw}
            layers[kind].update({ref: row for ref, row in rows.items() if ref in REFS})
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'All 269 canonical ayahs in order: {kind}')
    return layers


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1, f'Missing or ambiguous anchor: {anchor}')
    require(anchor.count(fragment) == 1, f'Missing or ambiguous fragment: {fragment}')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def ranges(row):
    offset = 0
    for clause in row['clauses']:
        groups = {link[0]: tuple(range(link[0], link[1] + 1)) for link in clause['links']}
        for part in clause['hindi']:
            primary, fragment = part[:2]
            shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            owners = set(itertools.chain.from_iterable(groups.get(owner, ()) for owner in [primary] + shared))
            yield offset, offset + len(fragment), groups.get(primary, ()), owners, part
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Exact Hindi reconstruction')


def verify_oracles(layers, cases=None):
    cases = cases if cases is not None else {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
             for kind in ('literal', 'reverse', 'note', 'continuation')}
    require(all(cases.values()), 'Each independent fixture category is nonempty')
    for kind in ('source', 'runtime'):
        rows = layers[kind]
        for case in cases['literal']:
            require(case['ref'] in REFS, 'Literal scope')
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners, _ in ranges(row) if case['word'] in owners
                      for i in range(first, last) if lexical(text[i])}
            require(actual == expected and expected, f'Wrong {kind} literal: {case["ref"]} w{case["word"]}')
        for case in cases['reverse']:
            require(case['ref'] in REFS, 'Reverse scope')
            row = rows[case['ref']]
            require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi']) for clause in row['clauses']),
                    f'Reverse anchor must lie inside one rendered clause: {case["ref"]}')
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            tested = 0
            for left, right, primary, _, _ in ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        tested += 1
                        require(primary == (case['word'],), f'Wrong {kind} reverse owner: {case["ref"]} {case["text"]}')
            require(tested, 'Reverse case includes Hindi letters')
        expected_continued = {}
        for case in cases['continuation']:
            require(case['ref'] in REFS, 'Continuation scope')
            row = rows[case['ref']]
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            tested = 0
            for left, right, primary, owners, part in ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        tested += 1
                        require(not primary and not owners and len(part) == 3 and part[2] == case['continuedFrom'],
                                f'Wrong {kind} continuation: {case["ref"]} {case["text"]}')
                        key = (case['ref'], i)
                        require(key not in expected_continued, 'Overlapping continuation expectations')
                        expected_continued[key] = case['continuedFrom']
            require(tested, 'Continuation includes a lexical target')
        actual_continued = {(ref, i): part[2]
                            for ref, row in rows.items()
                            for first, last, primary, _, part in ranges(row)
                            if not primary and len(part) == 3 and isinstance(part[2], str)
                            for i in range(first, last) if lexical(row['fullAyahEasy'][i])}
        require(actual_continued == expected_continued,
                f'Every {kind} continued lexical target needs an independent expectation')
    words = {(ref, int(word['id'][1:])): word for ref, row in layers['expanded'].items()
             for clause in row['clauses'] for word in clause['arTokens']}
    for case in cases['note']:
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f'Wrong base: {case["ref"]} w{case["word"]}')
        require(word['contextMeaning'] == case['context'], f'Wrong context: {case["ref"]} w{case["word"]}')
        require(case['noteContains'] and case['noteContains'] in word['teacherNote'],
                f'Wrong note: {case["ref"]} w{case["word"]}')
    return {kind + 'Cases': len(rows) for kind, rows in cases.items()}


def verify_cards_and_targets(layers):
    canonical = canonical_words(ROOT)
    word_count = 0
    hindi_runs = 0
    continuations = []
    for ref in REFS:
        source, runtime, expanded = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        require(source['fullAyahEasy'] == runtime['fullAyahEasy'] == expanded['fullAyahEasy'], f'Full Hindi differs: {ref}')
        words = [word for clause in expanded['clauses'] for word in clause['arTokens']]
        require([word['text'] for word in words] == canonical[ref], f'Canonical Arabic differs: {ref}')
        require([word['id'] for word in words] == [f'w{n}' for n in range(1, len(words) + 1)], f'Arabic identity gap: {ref}')
        for kind in ('source', 'runtime'):
            row = layers[kind][ref]
            covered = []
            for clause in row['clauses']:
                positions = set()
                for first, last, *_ in clause['links']:
                    require(first == last, f'Neighbouring Arabic words still grouped: {ref} w{first}')
                    positions.add(first)
                    covered.append(first)
                for part in clause['hindi']:
                    if part[0]:
                        require(part[0] in positions, f'Hindi primary owner absent: {ref}')
                        if len(part) == 3:
                            require(isinstance(part[2], list) and set(part[2]) <= positions,
                                    f'Invalid shared Hindi owners: {ref}')
                    elif any(map(lexical, part[1])):
                        require(len(part) == 3 and isinstance(part[2], str), f'Unlinked lexical Hindi: {ref} {part[1]}')
            require(covered == list(range(1, len(words) + 1)), f'Exactly one link per canonical Arabic word: {ref}')
            list(ranges(row))
        cards = {}
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Neighbouring Arabic words still grouped: {ref} w{first}')
                cards[first] = clause.get('wordMeanings', {}).get(str(first),
                    {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note})
            for part in clause['hindi']:
                if part[0]:
                    hindi_runs += runs(part[1])
                elif any(map(lexical, part[1])):
                    require(len(part) == 3 and isinstance(part[2], str), f'Unlinked lexical Hindi: {ref} {part[1]}')
                    match = re.fullmatch(r'Q:(\d+):(\d+):W:(\d+)', part[2])
                    require(match is not None, f'Invalid continuation: {ref}')
                    surah, ayah, position = map(int, match.groups())
                    require(ref == f'{surah}:{ayah + 1}', f'Continuation must reference the immediately preceding ayah: {ref}')
                    require(0 < position <= len(canonical[f'{surah}:{ayah}']), f'Continuation Arabic word absent: {ref}')
                    continuations.append({'ref': ref, 'segment': part[1], 'continuedFrom': part[2]})
        for word in words:
            position = int(word['id'][1:])
            require(word.get('baseMeaningScope') != 'aligned_phrase' and word.get('meaningScope') != 'aligned_phrase',
                    f'Phrase meaning incorrectly given as individual word: {ref} w{position}')
            for field, actual in cards[position].items():
                require(actual.strip() and actual == word[field], f'Runtime card differs: {ref} w{position} {field}')
        word_count += len(words)
    require(word_count == 2747, 'Exactly 2,747 Arabic body words')
    expected_continuations = json.loads((HERE / 'continuation-segments.json').read_text())
    require(continuations == expected_continuations and len(continuations) == 6, 'Exactly the six manually explained continuation segments')
    return {'ayahs': len(REFS), 'arabicBodyWords': word_count, 'hindiBodyTargets': hindi_runs,
            'continuationSegments': len(continuations), 'continuationLexicalTargets': sum(runs(c['segment']) for c in continuations)}


def verify_clauses(layers):
    cases = json.loads((HERE / 'clause-cases.json').read_text())
    require(cases, 'Independent dependent-clause and idiom expectations')
    for case in cases:
        require(case['ref'] in REFS, 'Clause fixture belongs to Para 16')
        for kind in ('runtime', 'expanded'):
            clauses = layers[kind][case['ref']]['clauses']
            actual = [[c['links'][0][0], c['links'][-1][1]] if kind == 'runtime'
                      else [c['startWord'], c['endWord']] for c in clauses]
            require(actual == case['ranges'], f'Wrong {kind} clauses: {case["ref"]}')
        for note in case.get('noteCases', []):
            clauses = [c for c in layers['runtime'][case['ref']]['clauses']
                       if (c['links'][0][0], c['links'][-1][1]) == (note['start'], note['end'])]
            require(len(clauses) == 1 and note['contains'] in clauses[0]['note'],
                    f'Missing clause/idiom explanation: {case["ref"]}')
    return len(cases)


def verify_quotation_continuity(layers, cases):
    expected_ranges = {('20:25', '20:35'), ('20:36', '20:44'), ('20:47', '20:48'),
                       ('20:105', '20:107'), ('20:117', '20:119'), ('20:123', '20:124'),
                       ('20:46', '20:48')}
    require(len(cases) == 7 and {(case['firstRef'], case['lastRef']) for case in cases} == expected_ranges,
            'Six inherited quotation ranges and their enclosing 20:46-48 speech are required')
    for kind, rows in layers.items():
        for case in cases:
            first, last = REFS.index(case['firstRef']), REFS.index(case['lastRef'])
            require(first < last and case['reason'], 'Quotation needs a range and explanation')
            opening, closing = case.get('quoteOpen', '“'), case.get('quoteClose', '”')
            require((opening, closing) == (('‘', '’') if case['firstRef'] == '20:47' else ('“', '”')),
                    'Reviewed nested quotation level required')
            texts = [rows[ref]['fullAyahEasy'] for ref in REFS[first:last + 1]]
            require(case['openingAnchor'] in texts[0] and texts[-1].endswith(case['closingTail']),
                    f'Missing {kind} quotation boundary: {case["firstRef"]}')
            speech = ' '.join(texts)
            require(speech.count(opening) == speech.count(closing) == 1
                    and all(closing not in text for text in texts[:-1]),
                    f'Interrupted {kind} continuing quotation: {case["firstRef"]}')
    return len(cases)


REQUIRED_PINS = {str(HERE.relative_to(ROOT) / name) for name in (
    'verify.py', 'test_review_gate.py', 'historical_review.py', 'finalize_publication.py',
    history.IDENTITY_NAME, history.ARCHIVE_NAME, *history.RETAINED_EVIDENCE_NAMES,
    'publication-transition.json',
    'literal-cases.json', 'reverse-cases.json', 'note-cases.json', 'clause-cases.json',
    'continuation-cases.json', 'continuation-segments.json', 'quotation-cases.json', 'case-lineage.json',
)}


def verify_preservation(scope, layers):
    require(scope['baselineCommit'] == BASELINE, 'Exact accepted-main baseline')
    identity, _, _ = history.validate_live(ROOT)
    require(REQUIRED_PINS <= set(scope['finalFileSha256']), 'A required current review input pin is missing')
    for path, expected in scope['finalFileSha256'].items():
        require(sha((ROOT / path).read_bytes()) == history.publication_digest(path, expected),
                'Final reviewed input changed: ' + path)
    methods = history.native_methods((ROOT / history.NATIVE).read_text())
    published_methods = history.published_native_methods(identity['nativeMethods'])
    require(scope['nativeMethods'] == len(identity['nativeMethods'])
            and set(scope['nativeMethodNames']) == set(identity['nativeMethods'])
            and len(methods) == len(published_methods) and set(methods) == set(published_methods),
            'Exact accepted-main native suite and the named Para 22 and Para 29 additions required')
    return history.verify_readings(layers['source'], scope, ROOT)


def main():
    check_runtime_pack(ROOT)
    layers = read_layers()
    scope = json.loads((HERE / 'scope.json').read_text())
    reread = verify_preservation(scope, layers)
    result = verify_cards_and_targets(layers)
    require(result['hindiBodyTargets'] == scope['hindiBodyTargetsPerWidthAndLayout'], 'Exact local Hindi target count')
    require(scope['hindiOpeningTargetsPerWidthAndLayout'] == 24, 'Exactly 24 opening Hindi targets')
    require(result['continuationLexicalTargets'] == scope['continuedHindiTargetsPerWidthAndLayout'] == 9,
            'Exactly nine continuation lexical targets')
    require(sum(len(row['clauses']) for row in layers['runtime'].values()) == scope['runtimeClauses'],
            'Exact rendered clause count')
    result.update(verify_oracles(layers))
    result['clauseCases'] = verify_clauses(layers)
    quotations = json.loads((HERE / 'quotation-cases.json').read_text())
    result['quotationCases'] = verify_quotation_continuity(layers, quotations)
    current = {kind: json.loads((HERE / f'{kind}-cases.json').read_text()) for kind in history.KINDS}
    lineage = json.loads((HERE / 'case-lineage.json').read_text())
    result['retainedOrExplainedOriginalCases'] = history.verify_lineage(current, lineage, ROOT)
    result['newlyReconciledReadingRows'] = reread
    result['acceptedMainNativeMethods'] = scope['nativeMethods']
    result['nativeMethods'] = len(history.published_native_methods(scope['nativeMethodNames']))
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    print('PASS: live Para16 precision, both fixture generations, actual reading identities and immutable accepted-main evidence')


if __name__ == '__main__':
    main()
