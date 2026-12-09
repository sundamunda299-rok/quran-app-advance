#!/usr/bin/env python3
"""Mechanical evidence for the manually read Para 15, without semantic claims.

Check canonical Arabic coordinates, every owner edge, runtime/export word-card
parity, independent literal fixtures and the two explicitly supplied ellipses.
The native suite separately exercises Android gestures and visible painting.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT)
SCOPE = {f'17:{a}' for a in range(1, 112)} | {f'18:{a}' for a in range(1, 75)}
CARD_FIELDS = ('baseMeaning', 'contextMeaning', 'teacherNote')


def require(value, message):
    if not value:
        raise ValueError(message)


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(lexical(char) and (i == 0 or not lexical(text[i - 1]))
               for i, char in enumerate(text))


def link_id(link):
    return f'w{link[0]}' if link[0] == link[1] else f'g{link[0]}_{link[1]}'


def read(path):
    return json.loads(path.read_text())


def canonical_words(root):
    result = {}
    for raw in (root / 'source-vault/tanzil/quran-uthmani.txt').read_text().splitlines():
        if not re.match(r'^(17|18)\|\d+\|', raw):
            continue
        surah, ayah, arabic = raw.split('|', 2)
        tokens = [part for part in arabic.split()
                  if any('\u0621' <= char <= '\u064a' or char == 'ٱ' for char in part)]
        result[f'{surah}:{ayah}'] = tokens[4:] if ayah == '1' else tokens
    return result


def flattened(row):
    """Published Hindi segments with exact character offsets in the paragraph."""
    segments, offset = [], 0
    for index, clause in enumerate(row['clauses']):
        if index:
            offset += 1
        for token in clause['hiTokens']:
            end = offset + len(token['text'])
            segments.append((offset, end, token))
            offset = end
    require(offset == len(row['fullAyahEasy']), 'Hindi offsets differ: ' + row['ref'])
    return segments


def word_token(row, position):
    matches = [token for clause in row['clauses'] for token in clause['arTokens']
               if token['id'] == f'w{position}']
    require(len(matches) == 1, f"Missing or repeated word card: {row['ref']} word {position}")
    return matches[0]


def piece_positions(full, piece, ref):
    anchor, text = piece['anchor'], piece['text']
    require(anchor and text and full.count(anchor) == 1,
            'Independent fixture anchor is missing or ambiguous: ' + ref + ' ' + anchor)
    require(anchor.count(text) == 1, 'Independent fixture text is ambiguous: ' + ref + ' ' + text)
    start = full.index(anchor) + anchor.index(text)
    return {i for i in range(start, start + len(text)) if lexical(full[i])}


def selected_positions(row, position):
    token = word_token(row, position)
    identity = token.get('groupId', token['id'])
    return {i for start, end, target in flattened(row)
            if target['linkId'] == identity or identity in target.get('sharedLinkIds', [])
            for i in range(start, end) if lexical(row['fullAyahEasy'][i])}


def fixture_positions(row, pieces):
    return set().union(*(piece_positions(row['fullAyahEasy'], piece, row['ref']) for piece in pieces))


def verify_literal_cases(rows, cases):
    require(cases, 'Missing independent literal cases')
    for case in cases:
        ref, position = case['ref'], case['word']
        require(ref in SCOPE, 'Literal case escaped Para 15: ' + ref)
        require(selected_positions(rows[ref], position) == fixture_positions(rows[ref], case['pieces']),
                f'Independent literal selection changed: {ref} word {position}')


def verify_reverse_cases(rows, cases):
    require(cases, 'Missing independent reverse cases')
    for case in cases:
        ref, position = case['ref'], case['word']
        require(ref in SCOPE, 'Reverse case escaped Para 15: ' + ref)
        row = rows[ref]
        token = word_token(row, position)
        expected = token.get('groupId', token['id'])
        points = piece_positions(row['fullAyahEasy'], case, ref)
        require(points, 'Empty reverse fixture: ' + ref)
        for point in points:
            targets = [target for start, end, target in flattened(row) if start <= point < end]
            require(len(targets) == 1 and targets[0]['linkId'] == expected,
                    f'Independent Hindi primary owner changed: {ref} word {position}')


def verify_base_cases(rows, cases):
    require(cases, 'Missing independent base-meaning cases')
    for case in cases:
        ref, position = case['ref'], case['word']
        require(ref in SCOPE, 'Base case escaped Para 15: ' + ref)
        token = word_token(rows[ref], position)
        require(token['baseMeaning'] == case['base'], f'Independent base meaning changed: {ref} word {position}')
        if 'context' in case:
            require(token['contextMeaning'] == case['context'], f'Independent context changed: {ref} word {position}')
        if 'noteContains' in case:
            require(case['noteContains'] in token['teacherNote'], f'Independent card note changed: {ref} word {position}')


def verify_external_cases(rows, source, runtime, continuation_cases, neutral_cases, paired_cases):
    continued_actual, neutral_actual = set(), set()
    for ref in SCOPE:
        row = rows[ref]
        for start, end, target in flattened(row):
            points = {p for p in range(start, end) if lexical(row['fullAyahEasy'][p])}
            if target['linkId'] is not None or not points:
                continue
            if 'continuedFrom' in target:
                continued_actual.update((ref, p, target['continuedFrom']) for p in points)
            else:
                neutral_actual.update((ref, p) for p in points)
    continued_expected, neutral_expected = set(), set()
    for case in continuation_cases:
        ref, canonical = case['ref'], case['continuedFrom']
        match = re.fullmatch(r'Q:(\d+):(\d+):W:(\d+)', canonical)
        require(ref in SCOPE and match is not None, 'Invalid reviewed continuation')
        previous = f'{match[1]}:{match[2]}'
        require(previous in SCOPE and previous != ref, 'Continuation escaped reviewed ayahs')
        word_token(rows[previous], int(match[3]))
        points = piece_positions(rows[ref]['fullAyahEasy'], case, ref)
        continued_expected.update((ref, p, canonical) for p in points)
        if 'noteContains' in case:
            require(any(case['noteContains'] in clause['note'] for clause in runtime[ref]['clauses']),
                    'Continuation explanation changed: ' + ref)
    for case in neutral_cases:
        ref = case['ref']
        require(ref in SCOPE, 'Neutral case escaped Para 15')
        points = piece_positions(rows[ref]['fullAyahEasy'], case, ref)
        neutral_expected.update((ref, p) for p in points)
        require(any(segment[0] == 0 and len(segment) == 2 and segment[1].strip() == case['sourceFragment']
                    for clause in source[ref]['clauses'] for segment in clause['hindi']),
                'Reviewed supplied source fragment changed: ' + ref)
        require(any(case['noteContains'] in clause['note'] for clause in runtime[ref]['clauses']),
                'Supplied-fragment explanation changed: ' + ref)
        require(case['seedWords'] and all(selected_positions(rows[ref], word).isdisjoint(points)
                                        for word in case['seedWords']),
                'Supplied fragment has acquired a false Arabic owner: ' + ref)
    require(continued_actual == continued_expected, 'Continuation target inventory differs from reviewed cases')
    require(neutral_actual == neutral_expected, 'Neutral lexical inventory differs from reviewed ellipses')
    require({case['ref'] for case in neutral_cases} == {'17:7', '17:87'}, 'Neutral ayah scope changed')
    require({case['ref'] for case in continuation_cases} == {'17:51', '18:2', '18:24'},
            'Continuation ayah scope changed')
    paired_expected = {(case['ref'], case['continuedFrom']) for case in continuation_cases}
    require({(case['ref'], case['continuedFrom']) for case in paired_cases} == paired_expected,
            'Paired-reader fixtures omit a reviewed continuation')
    for case in paired_cases:
        match = re.fullmatch(r'Q:(\d+):(\d+):W:(\d+)', case['continuedFrom'])
        previous, position = f'{match[1]}:{match[2]}', int(match[3])
        require(selected_positions(rows[previous], position) == fixture_positions(rows[previous], case['sourcePieces']),
                'Paired source selection changed: ' + previous)
        points = fixture_positions(rows[case['ref']], case['continuedPieces'])
        expected = {p for ref, p, canonical in continued_expected
                    if ref == case['ref'] and canonical == case['continuedFrom']}
        require(points == expected, 'Paired continuation selection changed: ' + case['ref'])
        require(case['neighborWord'] != position, 'Paired-reader neighbor must be a different word')
        word_token(rows[previous], case['neighborWord'])


def audit(root=ROOT):
    root = Path(root)
    canonical = canonical_words(root)
    all_source, all_runtime, all_expanded = {}, {}, {}
    totals = dict(ayahs=0, bodyWords=0, runtimeClauses=0, links=0, groups=0,
                  sharedSegments=0, hindiBodyTargets=0, neutralTargets=0, continuedTargets=0)
    ayahs = []
    paths = ['source-vault/tanzil/quran-uthmani.txt', 'data/easy-hindi/manifest.json',
             'app/src/main/assets/fatiha-hindi.json']
    manifest = read(root / 'data/easy-hindi/manifest.json')
    by_surah = {item['surah']: item for item in manifest['surahs']}
    require((root / 'data/easy-hindi/manifest.json').read_bytes()
            == (root / 'app/src/main/assets/easy-hindi/manifest.json').read_bytes(), 'Manifest mirrors differ')
    for surah, total, reviewed in ((17, 111, 111), (18, 110, 74)):
        source_path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        runtime_path = f'app/src/main/assets/easy-hindi/{surah:03}.json'
        export_path = f'data/easy-hindi/{surah:03}.json'
        paths.extend((source_path, runtime_path, export_path))
        source_list, expanded_list = read(root / source_path), read(root / export_path)
        source = {row['ref']: row for row in source_list}
        expanded = {row['ref']: row for row in expanded_list}
        runtime = read(root / runtime_path)['verses']
        expected_refs = [f'{surah}:{a}' for a in range(1, total + 1)]
        require([row['ref'] for row in source_list] == [row['ref'] for row in expanded_list] == expected_refs,
                'Missing, duplicate or reordered ayah')
        require(set(runtime) == {str(a) for a in range(1, total + 1)}, 'Runtime ayah inventory differs')
        require(by_surah[surah]['sourceSha256'] == hashlib.sha256((root / source_path).read_bytes()).hexdigest(),
                'Source manifest hash differs')
        require(by_surah[surah]['sha256'] == hashlib.sha256((root / runtime_path).read_bytes()).hexdigest(),
                'Runtime manifest hash differs')
        all_source.update(source)
        all_expanded.update(expanded)
        all_runtime.update({f'{surah}:{ayah}': row for ayah, row in runtime.items()})
        for ayah in range(1, reviewed + 1):
            ref = f'{surah}:{ayah}'
            src, run, exp = source[ref], runtime[str(ayah)], expanded[ref]
            for key in ('fullAyahEasy', 'teacherSummary'):
                require(src[key] == run[key] == exp[key], f'{ref}: source/runtime/export {key} differs')
            require(' '.join(c['clauseHindi'] for c in src['clauses']) == src['fullAyahEasy'], ref + ': source paragraph')
            require(' '.join(''.join(h[1] for h in c['hindi']) for c in run['clauses']) == src['fullAyahEasy'],
                    ref + ': runtime paragraph')
            require(' '.join(c['clauseHindi'] for c in exp['clauses']) == src['fullAyahEasy'], ref + ': export paragraph')
            require(run['wordCount'] == len(canonical[ref]), ref + ': canonical word count')
            require(len(run['clauses']) == len(exp['clauses']), ref + ': clause count')
            counts = dict(bodyWords=0, runtimeClauses=len(run['clauses']), links=0, groups=0,
                          sharedSegments=0, hindiBodyTargets=0, neutralTargets=0, continuedTargets=0)
            next_position = 1
            for rc, ec in zip(run['clauses'], exp['clauses']):
                by_start = {link[0]: link for link in rc['links']}
                require(len(by_start) == len(rc['links']) and by_start, ref + ': repeated or missing link')
                require((ec['startWord'], ec['endWord']) == (rc['links'][0][0], rc['links'][-1][1]),
                        ref + ': clause boundaries')
                require(len(rc['hindi']) == len(ec['hiTokens']), ref + ': Hindi segment count')
                require(''.join(h[1] for h in rc['hindi']) == ec['clauseHindi'], ref + ': clause Hindi')
                tokens = {int(t['id'][1:]): t for t in ec['arTokens']}
                require(len(tokens) == len(ec['arTokens']), ref + ': repeated Arabic card')
                forward = {first: [] for first in by_start}
                for index, (segment, token) in enumerate(zip(rc['hindi'], ec['hiTokens'])):
                    primary, text = segment[:2]
                    require(token['text'] == text and len(segment) in (2, 3), ref + ': Hindi span differs')
                    owners = [primary] if primary else []
                    if primary:
                        require(primary in by_start and token['linkId'] == link_id(by_start[primary]), ref + ': primary owner')
                        counts['hindiBodyTargets'] += runs(text)
                        expected_words = [f'w{p}' for p in range(by_start[primary][0], by_start[primary][1] + 1)]
                        require(token.get('wordIds', expected_words) == expected_words, ref + ': group primary words')
                        require('continuedFrom' not in token, ref + ': local target also external')
                    else:
                        require(token['linkId'] is None and token['color'] is None, ref + ': neutral owner')
                        if len(segment) == 3:
                            require(isinstance(segment[2], str) and token.get('continuedFrom') == segment[2],
                                    ref + ': continuation differs')
                            counts['continuedTargets'] += runs(text)
                        else:
                            require('continuedFrom' not in token, ref + ': invented continuation')
                            counts['neutralTargets'] += runs(text)
                    if len(segment) == 3 and isinstance(segment[2], list):
                        shared = segment[2]
                        require(primary and shared and len(set(shared)) == len(shared)
                                and primary not in shared and all(owner in by_start for owner in shared),
                                ref + ': invalid shared owners')
                        require(token.get('sharedLinkIds') == [link_id(by_start[p]) for p in shared], ref + ': shared links')
                        require(token.get('sharedWordIds') == [f'w{p}' for owner in shared
                                                              for p in range(by_start[owner][0], by_start[owner][1] + 1)],
                                ref + ': shared Arabic words')
                        owners += shared
                        counts['sharedSegments'] += 1
                    else:
                        require('sharedLinkIds' not in token and 'sharedWordIds' not in token, ref + ': invented shared owner')
                    for owner in owners:
                        forward[owner].append(index)
                for link in rc['links']:
                    require(len(link) == 5, ref + ': runtime link shape')
                    first, last, context, note, base = link
                    require(first == next_position and last >= first, ref + ': canonical link sequence')
                    next_position = last + 1
                    require(any(runs(rc['hindi'][i][1]) for i in forward[first]), ref + ': word lacks Hindi target')
                    counts['links'] += 1
                    counts['groups'] += first != last
                    for position in range(first, last + 1):
                        require(position in tokens, f'{ref}: missing word {position}')
                        token = tokens[position]
                        require(token['text'] == canonical[ref][position - 1], f'{ref}: Arabic word {position}')
                        specific = rc.get('wordMeanings', {}).get(str(position))
                        card = specific or dict(baseMeaning=base, contextMeaning=context, teacherNote=note)
                        for key in CARD_FIELDS:
                            require(card.get(key) and card[key] == token[key], f'{ref}: word {position} {key} parity')
                        if first != last:
                            require(specific is not None and token.get('groupId') == link_id(link), f'{ref}: grouped card {position}')
                        else:
                            require('groupId' not in token, f'{ref}: unexpected group {position}')
                        counts['bodyWords'] += 1
                require(set(tokens) == set(range(ec['startWord'], ec['endWord'] + 1)), ref + ': Arabic card inventory')
            require(counts['bodyWords'] == run['wordCount'] == next_position - 1, ref + ': final word coverage')
            ayahs.append(dict(ref=ref, **counts))
            totals['ayahs'] += 1
            for key in counts:
                totals[key] += counts[key]
    fixtures = {}
    for kind in ('literal', 'reverse', 'base', 'continuation', 'neutral', 'paired-continuation'):
        relative = DIRECTORY / f'{kind}-cases.json'
        fixtures[kind] = read(root / relative)
        paths.append(relative.as_posix())
    verify_literal_cases(all_expanded, fixtures['literal'])
    verify_reverse_cases(all_expanded, fixtures['reverse'])
    verify_base_cases(all_expanded, fixtures['base'])
    verify_external_cases(all_expanded, all_source, all_runtime,
                          fixtures['continuation'], fixtures['neutral'], fixtures['paired-continuation'])
    opening = read(root / 'app/src/main/assets/fatiha-hindi.json')['verses']['1']
    opening_targets = 2 * sum(runs(h[1]) for clause in opening for h in clause['hindi'] if h[0])
    require(totals['ayahs'] == 185 and totals['bodyWords'] == 2684, 'Reviewed Para 15 inventory changed')
    totals.update(openingWords=8, openingHindiTargets=opening_targets,
                  hindiTargets=totals['hindiBodyTargets'] + opening_targets)
    return dict(status='PASS', scope='17:1–18:74', totals=totals, ayahs=ayahs,
                independentCases={key: len(value) for key, value in fixtures.items()},
                inputHashes={path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in paths})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit(args.repo)
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], **result['totals'], independentCases=result['independentCases']),
                     ensure_ascii=False, indent=2))
