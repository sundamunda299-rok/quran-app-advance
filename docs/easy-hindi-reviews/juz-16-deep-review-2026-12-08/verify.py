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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack

BASELINE = 'df9bf2f7464056d071d3d8cd7e30392a1a50b47b'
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


def verify_oracles(layers):
    cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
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
            require(tested, 'Continuation includes a lexical target')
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
        cards = {}
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Neighbouring Arabic words still grouped: {ref} w{first}')
                cards[first] = {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note}
            for part in clause['hindi']:
                if part[0]:
                    hindi_runs += runs(part[1])
                elif any(map(lexical, part[1])):
                    require(len(part) == 3 and isinstance(part[2], str), f'Unlinked lexical Hindi: {ref} {part[1]}')
                    match = re.fullmatch(r'Q:(\d+):(\d+):W:(\d+)', part[2])
                    require(match is not None, f'Invalid continuation: {ref}')
                    surah, ayah, position = map(int, match.groups())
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
    require(continuations == expected_continuations, 'Exactly the manually explained continuation segments')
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


def verify_preservation(scope, source):
    require(scope['baselineCommit'] == BASELINE, 'Exact published baseline')
    for path, expected in scope['preservedFileSha256'].items():
        require(sha((ROOT / path).read_bytes()) == expected, f'Preserved file changed: {path}')
    for kind, path in (
            ('source', 'source-vault/easy-hindi/surah-018.json'),
            ('expanded', 'data/easy-hindi/018.json'),
            ('runtime', 'app/src/main/assets/easy-hindi/018.json')):
        raw = json.loads((ROOT / path).read_text())
        rows = {f'18:{n}': row for n, row in raw['verses'].items()} if kind == 'runtime' else {row['ref']: row for row in raw}
        require({ref: row_sha(rows[ref]) for ref in [f'18:{n}' for n in range(1, 75)]} == scope['preservedKahfRows'][kind],
                f'Para 15 rows changed: {kind}')
    require({ref: row_sha(row) for ref, row in source.items()} == scope['reviewedSourceRows'], 'Final rows differ from accepted readings')
    methods = re.findall(r'@Test\s+public void (\w+)\(', (ROOT / 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text())
    require(len(methods) == len(set(methods)) == 161 and sorted(methods) == scope['baselineNativeMethods'],
            'All 161 existing native methods remain enabled')


def main():
    check_runtime_pack(ROOT)
    layers = read_layers()
    scope = json.loads((HERE / 'scope.json').read_text())
    verify_preservation(scope, layers['source'])
    for path, expected in scope['finalInputSha256'].items():
        require(sha((ROOT / path).read_bytes()) == expected, f'Final reviewed input changed: {path}')
    result = verify_cards_and_targets(layers)
    result.update(verify_oracles(layers))
    result['clauseCases'] = verify_clauses(layers)
    require(result == scope['expectedCounts'], 'Exact authored expectations and traversal counts')
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    print('PASS: complete Para 16 publication, precise owners, cards, continuations and preserved neighbours')


if __name__ == '__main__':
    main()
