#!/usr/bin/env python3
"""Check the published Para 24 data against independently authored expectations.

This is a structural/regression gate, not an automated semantic reading. Shared
Hindi spans keep one reverse primary; their linguistic justification is supplied
by the saved readings, visible notes, and manually authored literal fixtures.
Native Android hit geometry, painting and gestures are checked separately.
"""
from __future__ import annotations

import copy
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from easy_hindi_clauses import refine
from validate_easy_hindi import canonical_words

REFS = ([f'39:{n}' for n in range(32, 76)] +
        [f'40:{n}' for n in range(1, 86)] +
        [f'41:{n}' for n in range(1, 47)])
KINDS = ('literal', 'reverse', 'note')
EXTRA_KINDS = ('clause', 'continuation-notes', 'full-text')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def runs(text):
    return sum(1 for is_word, _ in itertools.groupby(text, lexical) if is_word)


def read_layers(root=ROOT):
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in (39, 40, 41):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json')):
            raw = json.loads((root / path).read_text())
            if kind == 'runtime':
                require(raw.get('format') == 2 and raw.get('surah') == surah,
                        f'Runtime pack identity: {surah}')
                rows = {f'{surah}:{number}': row for number, row in raw['verses'].items()}
            else:
                require(len({row['ref'] for row in raw}) == len(raw), f'Duplicate {kind} row: {surah}')
                rows = {row['ref']: row for row in raw}
            layers[kind].update((ref, row) for ref, row in rows.items() if ref in REFS)
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'Exactly 175 ordered Para 24 ayahs required: {kind}')
    return layers


def read_cases():
    return {kind: json.loads((HERE / f'{kind}-cases.json').read_text()) for kind in KINDS + EXTRA_KINDS}


def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and anchor and text.count(anchor) == 1,
            f'Missing or ambiguous anchor: {anchor}')
    require(isinstance(fragment, str) and fragment and anchor.count(fragment) == 1,
            f'Missing or ambiguous fragment: {fragment}')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def ranges(row):
    """Offsets count Unicode code points; only lexical positions are compared."""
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
    require(offset - 1 == len(row['fullAyahEasy']), 'Exact Hindi reconstruction required')


def word_map(layers):
    return {(ref, int(word['id'][1:])): word
            for ref, row in layers['expanded'].items()
            for clause in row['clauses'] for word in clause['arTokens']}


def verify_cards_and_targets(layers, canonical=None):
    canonical = canonical if canonical is not None else canonical_words(ROOT)
    counts = dict(ayahs=0, arabicBodyWords=0, hindiBodyTargets=0,
                  sharedHindiSpans=0, neutralPunctuationSpans=0,
                  groupedArabicLinks=0, unlinkedHindiLexicalSpans=0)
    for kind in ('source', 'runtime', 'expanded'):
        require(list(layers[kind]) == REFS, f'Exactly 175 ordered Para 24 ayahs required: {kind}')
    for ref in REFS:
        source, runtime, expanded = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        require(source['fullAyahEasy'] == runtime['fullAyahEasy'] == expanded['fullAyahEasy'],
                f'Full Hindi differs: {ref}')
        require(source['teacherSummary'] == runtime['teacherSummary'] == expanded['teacherSummary'],
                f'Teacher summary differs: {ref}')
        words = [word for clause in expanded['clauses'] for word in clause['arTokens']]
        require([word['text'] for word in words] == canonical[ref], f'Canonical Arabic differs: {ref}')
        require([word['id'] for word in words] == [f'w{n}' for n in range(1, len(words) + 1)],
                f'Canonical Arabic word identity differs: {ref}')
        require(runtime['wordCount'] == len(words), f'Runtime word count differs: {ref}')
        for kind in ('source', 'runtime'):
            covered = []
            row = layers[kind][ref]
            for clause in row['clauses']:
                positions = set()
                for link in clause['links']:
                    require(isinstance(link, list) and len(link) >= 3, f'Invalid {kind} link: {ref}')
                    first, last = link[:2]
                    require(type(first) is int and type(last) is int and first == last,
                            f'Neighbouring Arabic words still grouped: {ref} {kind}')
                    positions.add(first)
                    covered.append(first)
                referenced = set()
                lexical_references = set()
                for part in clause['hindi']:
                    require(isinstance(part, list) and len(part) in (2, 3) and
                            type(part[0]) is int and isinstance(part[1], str) and part[1],
                            f'Invalid {kind} Hindi span: {ref}')
                    primary, fragment = part[:2]
                    if primary:
                        require(primary in positions, f'Hindi primary owner absent: {ref} {kind}')
                        referenced.add(primary)
                        if any(map(lexical, fragment)):
                            lexical_references.add(primary)
                        if len(part) == 3:
                            shared = part[2]
                            require(isinstance(shared, list) and shared and
                                    all(type(owner) is int and owner in positions for owner in shared) and
                                    primary not in shared and len(shared) == len(set(shared)),
                                    f'Invalid shared Hindi owners: {ref} {kind}')
                            referenced.update(shared)
                            if any(map(lexical, fragment)):
                                lexical_references.update(shared)
                            if kind == 'runtime':
                                counts['sharedHindiSpans'] += 1
                        if kind == 'runtime':
                            counts['hindiBodyTargets'] += runs(fragment)
                    else:
                        require(not any(map(lexical, fragment)), f'Unlinked lexical Hindi: {ref} {fragment}')
                        require(len(part) == 2, f'Unexpected neutral target metadata: {ref}')
                        if kind == 'runtime':
                            counts['neutralPunctuationSpans'] += 1
                require(referenced == positions, f'Arabic word lacks a Hindi target: {ref} {kind}')
                require(lexical_references == positions,
                        f'Arabic word has only punctuation as its Hindi target: {ref} {kind}')
            require(covered == list(range(1, len(words) + 1)),
                    f'Exactly one link per canonical Arabic word: {ref} {kind}')
            require(' '.join(''.join(part[1] for part in clause['hindi']) for clause in row['clauses'])
                    == row['fullAyahEasy'], f'Exact {kind} Hindi reconstruction required: {ref}')
            list(ranges(row))

        # Refine only the source's already-authored punctuation/keepTogether units.
        reviewed = refine(copy.deepcopy(source))
        require(len(reviewed['clauses']) == len(runtime['clauses']) == len(expanded['clauses']),
                f'Clause count differs: {ref}')
        for authored, shipped, rich in zip(reviewed['clauses'], runtime['clauses'], expanded['clauses']):
            require([authored['startWord'], authored['endWord']] ==
                    [rich['startWord'], rich['endWord']] ==
                    [shipped['links'][0][0], shipped['links'][-1][1]], f'Clause boundaries differ: {ref}')
            require(authored['hindi'] == shipped['hindi'], f'Source/runtime Hindi targets differ: {ref}')
            require(authored['clauseHindi'] == rich['clauseHindi'] == ''.join(p[1] for p in shipped['hindi']),
                    f'Clause Hindi differs: {ref}')
            require(authored.get('connector') == shipped.get('connector') == rich.get('connector'),
                    f'Clause connector differs: {ref}')
            require(authored['note'] == shipped['note'], f'Clause note differs: {ref}')
            require(not rich.get('groups'), f'Expanded Arabic group remains: {ref}')
            expected_targets = []
            for token in rich['hiTokens']:
                identity = token['linkId']
                require(identity is None or re.fullmatch(r'w[1-9]\d*', identity),
                        f'Expanded reverse primary is not one word: {ref}')
                part = [int(identity[1:]) if identity else 0, token['text']]
                require('wordIds' not in token, f'Expanded reverse target contains grouped words: {ref}')
                if 'sharedLinkIds' in token:
                    require(all(re.fullmatch(r'w[1-9]\d*', owner) for owner in token['sharedLinkIds']),
                            f'Expanded shared identity invalid: {ref}')
                    part.append([int(owner[1:]) for owner in token['sharedLinkIds']])
                    require(token.get('sharedWordIds') == token['sharedLinkIds'],
                            f'Expanded shared word identities differ: {ref}')
                else:
                    require('sharedWordIds' not in token, f'Unexpected expanded shared words: {ref}')
                require('continuedFrom' not in token, f'Unexpected continued target: {ref}')
                expected_targets.append(part)
            require(expected_targets == shipped['hindi'], f'Runtime/export Hindi targets differ: {ref}')
            require(len(shipped['links']) == len(rich['arTokens']), f'Runtime/export word count differs: {ref}')
            for source_link, link, word in zip(authored['links'], shipped['links'], rich['arTokens']):
                require(len(link) == 5, f'Runtime individual card is incomplete: {ref}')
                first, last, context, note, base = link
                require(word['id'] == f'w{first}' and 'groupId' not in word and
                        word.get('baseMeaningScope') != 'aligned_phrase' and
                        word.get('meaningScope') != 'aligned_phrase', f'Individual card is a phrase: {ref} w{first}')
                require(not shipped.get('wordMeanings'), f'Unexpected grouped card override: {ref}')
                for field, actual in [('baseMeaning', base), ('contextMeaning', context), ('teacherNote', note)]:
                    require(isinstance(actual, str) and actual.strip() and actual == word[field],
                            f'Runtime card differs: {ref} w{first} {field}')
                require(source_link[2] == context, f'Source context differs: {ref} w{first}')
                authored_card = source.get('wordMeanings', {}).get(str(first), {})
                if not authored_card.get('teacherNote') and len(source_link) >= 4 and source_link[3]:
                    require(source_link[3] == word['teacherNote'],
                            f'Authored link note differs: {ref} w{first}')
                for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
                    if field in authored_card:
                        require(authored_card[field] == word[field], f'Authored card differs: {ref} w{first} {field}')
        counts['ayahs'] += 1
        counts['arabicBodyWords'] += len(words)
    require(counts['ayahs'] == 175 and counts['arabicBodyWords'] == 2520,
            'Exactly 175 ayahs and 2,520 Arabic body words required')
    return counts


def verify_oracles(layers, cases=None):
    cases = read_cases() if cases is None else cases
    require(set(KINDS) <= set(cases), 'Literal, reverse and note fixture categories required')
    for kind in KINDS:
        require(isinstance(cases[kind], list) and cases[kind], f'Nonempty {kind} fixture category required')
        for case in cases[kind]:
            require(isinstance(case, dict) and case.get('ref') in REFS and
                    type(case.get('word')) is int and case['word'] > 0, f'Invalid {kind} fixture identity')
    for kind in ('source', 'runtime'):
        for case in cases['literal']:
            row = layers[kind][case['ref']]
            text = row['fullAyahEasy']
            require(isinstance(case.get('pieces'), list) and case['pieces'], 'Literal pieces required')
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners, _ in ranges(row) if case['word'] in owners
                      for i in range(first, last) if lexical(text[i])}
            require(actual == expected and expected, f'Wrong {kind} literal: {case["ref"]} w{case["word"]}')
        for case in cases['reverse']:
            row = layers[kind][case['ref']]
            require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi']) for clause in row['clauses']),
                    f'Reverse anchor crosses rendered clauses: {case["ref"]}')
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            tested = 0
            for left, right, primary, _, _ in ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        tested += 1
                        require(primary == (case['word'],),
                                f'Wrong {kind} reverse owner: {case["ref"]} {case["text"]}')
            require(tested, 'Reverse fixture must include Hindi letters')
    words = word_map(layers)
    for case in cases['note']:
        require((case['ref'], case['word']) in words, f'Note word absent: {case["ref"]}')
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f'Wrong base: {case["ref"]} w{case["word"]}')
        require(word['contextMeaning'] == case['context'], f'Wrong context: {case["ref"]} w{case["word"]}')
        require(isinstance(case['noteContains'], str) and case['noteContains'] and
                case['noteContains'] in word['teacherNote'], f'Wrong note: {case["ref"]} w{case["word"]}')
    return {kind + 'Cases': len(cases[kind]) for kind in KINDS}


def verify_clauses_and_continuity(layers, cases=None):
    cases = read_cases() if cases is None else cases
    for kind in EXTRA_KINDS:
        require(isinstance(cases.get(kind), list) and cases[kind], f'Nonempty {kind} fixture category required')
        require(all(case.get('ref') in REFS for case in cases[kind]), f'Invalid {kind} fixture scope')
    for case in cases['clause']:
        require(('joinedRange' in case) != ('ranges' in case), 'Clause fixture needs one range form')
        for kind in ('source', 'runtime', 'expanded'):
            row = layers[kind][case['ref']]
            if kind == 'source':
                row = refine(copy.deepcopy(row))
            actual = [[c['links'][0][0], c['links'][-1][1]] if kind == 'runtime'
                      else [c['startWord'], c['endWord']] for c in row['clauses']]
            if 'joinedRange' in case:
                require(case['joinedRange'] in actual,
                        f'Reviewed {kind} joined clause was split: {case["ref"]} {case["joinedRange"]}')
            else:
                require(actual == case['ranges'], f'Wrong {kind} clause ranges: {case["ref"]}')
    words = word_map(layers)
    for case in cases['continuation-notes']:
        require(type(case.get('word')) is int and (case['ref'], case['word']) in words,
                f'Continuation note word absent: {case["ref"]}')
        expected = case.get('noteContains')
        require(isinstance(expected, str) and expected, 'Nonempty continuation note substring required')
        require(expected in words[case['ref'], case['word']]['teacherNote'],
                f'Missing expanded continuation note: {case["ref"]} w{case["word"]}')
        links = [link for clause in layers['runtime'][case['ref']]['clauses'] for link in clause['links']
                 if link[0] == link[1] == case['word']]
        require(len(links) == 1 and expected in links[0][3],
                f'Missing runtime continuation note: {case["ref"]} w{case["word"]}')
    for case in cases['full-text']:
        require(('text' in case) != ('contains' in case), 'Full-text fixture needs exact text or contains')
        expected = case.get('text', case.get('contains'))
        require(isinstance(expected, str) and expected, 'Nonempty full-text expectation required')
        for kind in ('source', 'runtime', 'expanded'):
            actual = layers[kind][case['ref']]['fullAyahEasy']
            require(actual == expected if 'text' in case else expected in actual,
                    f'Wrong {kind} reviewed full text: {case["ref"]}')
    return {'clauseCases': len(cases['clause']),
            'continuationNoteCases': len(cases['continuation-notes']),
            'fullTextCases': len(cases['full-text'])}


def verify_regressions(layers):
    """Small independent sentinels for mistakes found in the actual readings."""
    words = word_map(layers)
    for kind in ('source', 'runtime'):
        rows = layers[kind]
        require('किस पर सज़ा आएगी' in rows['39:40']['fullAyahEasy'], '39:40 pronoun/coming construction regressed')
        require('ज़िंदा रखता है' not in rows['40:67']['fullAyahEasy'], '40:67 invented separate keeping-alive verb returned')
        require('ताकि आगे तुम अपनी पूरी ताक़त तक पहुँचो' in rows['40:67']['fullAyahEasy'],
                '40:67 reach-purpose construction regressed')
        require('तबाही है' not in rows['41:41']['fullAyahEasy'] and 'आई…' in rows['41:41']['fullAyahEasy'],
                '41:41 understood consequence must remain an explained ellipsis')
        require('और वे ऊबते नहीं' in rows['41:38']['fullAyahEasy'], '41:38 explicit pronoun missing')
    require(words['40:3', 6]['baseMeaning'] == 'सज़ा' and
            words['40:3', 6]['contextMeaning'] == 'सज़ा', '40:3 punishment noun became an agent')
    require(words['41:41', 1]['baseMeaning'] == 'बेशक' and
            words['41:41', 1]['contextMeaning'] == 'बेशक', '41:41 inna must remain the emphasis particle')
    require('फ़रिश्ते' in words['41:31', 1]['teacherNote'] and
            '41:30' in words['41:31', 1]['teacherNote'], '41:31 angel speaker note missing')
    return {'targetedRegressionFamilies': 6}


def verify_opening_scope(root=ROOT):
    """Check the two canonical openings; native tests cover their shared renderer."""
    lines = (root / 'source-vault/tanzil/quran-uthmani.txt').read_text().splitlines()
    expected = canonical_words(root)['1:1']
    for surah in (40, 41):
        matches = [line.split('|', 2)[2] for line in lines if line.startswith(f'{surah}|1|')]
        require(len(matches) == 1, f'Canonical opening absent: {surah}')
        words = [word for word in matches[0].split()
                 if any('\u0621' <= char <= '\u064a' or char == 'ٱ' for char in word)][:4]
        require(len(words) == 4, f'Canonical opening must have four words: {surah}')
        require(words == expected, f'Canonical opening differs: {surah}')
    return {'openingSurahs': [40, 41], 'openingArabicWords': 8,
            'nativeOpeningGesturesCheckedSeparately': True}


def main():
    layers = read_layers()
    result = {'check': 'STRUCTURAL_AND_AUTHORED_REGRESSIONS_NOT_SCHOLARLY_APPROVAL',
              'status': 'PASS', **verify_cards_and_targets(layers),
              **verify_oracles(layers), **verify_clauses_and_continuity(layers),
              **verify_regressions(layers), **verify_opening_scope()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, FileNotFoundError) as exc:
        print(json.dumps({'check': 'PARA_24_REVIEW_GATE', 'status': 'FAIL', 'reason': str(exc)},
                         ensure_ascii=False, indent=2), file=sys.stderr)
        raise SystemExit(1)
