#!/usr/bin/env python3
"""Check the fresh Para 16 reading's live data and independent expectations.

This is a mechanical verifier of authored evidence, not a linguistic reader.
It does not call the publication adapter or rewrite historical expectations.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '82cef20175e6ab9be1cbeeb500fb9602541c9904'
READING_BASELINE = '82cef20175e6ab9be1cbeeb500fb9602541c9904'
PREVIOUS = 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08'
REFS = ([f'18:{n}' for n in range(75, 111)] + [f'19:{n}' for n in range(1, 99)]
        + [f'20:{n}' for n in range(1, 136)])
REF_SET = set(REFS)
COUNTS = {18: 110, 19: 98, 20: 135}
CARD_FIELDS = ('baseMeaning', 'contextMeaning', 'teacherNote')
KINDS = ('literal', 'reverse', 'note')
OLD_COUNTS = {'literal': 424, 'reverse': 450, 'note': 351,
              'clause': 75, 'continuation': 9, 'quotation': 7}
CHANGED_REFS = ['18:78', '18:82', '18:106', '18:107', '19:6', '19:8', '19:20', '19:34',
                '19:38', '19:52', '19:59', '19:62', '20:10', '20:16', '20:18', '20:35',
                '20:36', '20:44', '20:46', '20:53', '20:62', '20:63', '20:66', '20:70',
                '20:71', '20:82', '20:86', '20:87', '20:96', '20:97', '20:119', '20:121',
                '20:127', '20:130']
IMMUTABLE = {
    'source-vault/tanzil/quran-uthmani.txt': '4b91f9e6e8ac645d039e4ed85b3be492e795232a31cd22d668ac58238722e26f',
    'source-vault/data-quran/word-text/uthmani-qurancom.json': 'c80daa2598285477d9333d7e387372c388b3649b67c668c664921c6a62decfa9',
    'app/src/main/assets/fatiha-hindi.json': '6697e2932cbeb85503b378f73c8a13f762a4445c31452ac069d1fe6b28c6903a',
    PREVIOUS + '/literal-cases.json': '554d3a7f7e9074826fe6f1c6348b1cef5321196615994fa5c4a09f79fb6a4272',
    PREVIOUS + '/reverse-cases.json': 'e0661692c5946b51c9937fb4fadd900e4aac6d763dd2684439bb936ffb44b23d',
    PREVIOUS + '/note-cases.json': 'fbbddaae24b12d5a9e62a52ccd6a1ac9dd3cd4b101265790d89517d4b2fe74b5',
    PREVIOUS + '/clause-cases.json': 'eb7b5413f910225948e3d3278ad6e1f187e83c10f1270f8e232b3ae9686a59bd',
    PREVIOUS + '/continuation-cases.json': '27af8005951426fec217a3cfc0cc493fc458e04c6e312170185e007f7aa5272f',
    PREVIOUS + '/quotation-cases.json': '59e1700d4a787903adeece535f7357c543baa7066a22cd5359bb7cf314098f8e',
    PREVIOUS + '/continuation-segments.json': '0fc693274d8bd44f2538884a8e8560898946f88983fe3bd329e087d8628d0ba4',
}

sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_row
from build_easy_hindi import expanded as expand_row, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def read(root, path):
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink(), 'Missing or redirected review input: ' + path)
    return target.read_bytes()


def load(root, path):
    return decode(read(root, path))


def original(path, root=ROOT, baseline=BASELINE):
    return subprocess.check_output(['git', '-C', str(root), 'show', baseline + ':' + path])


def paths(surah):
    return {'source': f'source-vault/easy-hindi/surah-{surah:03}.json',
            'runtime': f'app/src/main/assets/easy-hindi/{surah:03}.json',
            'expanded': f'data/easy-hindi/{surah:03}.json'}


def indexed(raw, kind, surah):
    value = decode(raw)
    if kind == 'runtime':
        require(value.get('format') == 2 and value.get('surah') == surah, 'Runtime surah identity differs')
        rows = {f'{surah}:{n}': row for n, row in value['verses'].items()}
    else:
        require(isinstance(value, list), 'Expected complete ordered ayah list')
        rows = {row['ref']: row for row in value}
        require(len(rows) == len(value), 'Duplicate source or export ayah')
    require(list(rows) == [f'{surah}:{n}' for n in range(1, COUNTS[surah] + 1)],
            f'Missing, extra or reordered {kind} ayah in surah {surah}')
    return rows


def read_layers(root=ROOT):
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in COUNTS:
        for kind, path in paths(surah).items():
            rows = indexed(read(root, path), kind, surah)
            layers[kind].update((ref, row) for ref, row in rows.items() if ref in REF_SET)
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'All 269 canonical ayahs in order: {kind}')
    return layers


def verify_immutable(root=ROOT):
    for path, expected in IMMUTABLE.items():
        require(sha(read(root, path)) == expected, 'Canonical Arabic, opening or historical fixture changed: ' + path)
    return len(IMMUTABLE)


def verify_outside_scope(root=ROOT):
    """The publication adapter separately preserves every other accepted file."""
    preserved = 0
    for surah in COUNTS:
        for kind, path in paths(surah).items():
            before = indexed(original(path, root), kind, surah)
            after = indexed(read(root, path), kind, surah)
            for ref, row in before.items():
                if ref not in REF_SET:
                    require(after[ref] == row, f'Out-of-scope {kind} row changed: {ref}')
                    preserved += 1
    require(preserved == 74 * 3, 'All 74 neighbouring Kahf rows in three layers must survive')
    return preserved


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for present, _ in itertools.groupby(text, lexical) if present)


def ranges(row, kind):
    """Global paragraph character positions, excluding synthetic clause spaces."""
    offset = 0
    for clause in row['clauses']:
        if kind == 'expanded':
            parts = []
            for item in clause['hiTokens']:
                primary = int(item['linkId'][1:]) if item.get('linkId') else 0
                shared = [int(value[1:]) for value in item.get('sharedLinkIds', [])]
                tail = item.get('continuedFrom') if not primary else shared
                parts.append([primary, item['text']] + ([tail] if tail else []))
        else:
            parts = clause['hindi']
        for part in parts:
            primary, fragment = part[:2]
            shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            yield offset, offset + len(fragment), primary, set(([primary] if primary else []) + shared), part
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Exact Hindi paragraph reconstruction')


def verify_targets(row, ref, kind, word_count, canonical):
    covered, selected, continuations, hindi_runs = [], set(), [], 0
    reconstructed = []
    for clause in row['clauses']:
        if kind == 'expanded':
            positions = [int(word['id'][1:]) for word in clause['arTokens']]
            parts = []
            for token in clause['hiTokens']:
                primary = token.get('linkId')
                require(primary is None or re.fullmatch(r'w[1-9]\d*', primary), f'Non-singleton export owner: {ref}')
                owners = token.get('sharedLinkIds', [])
                require(all(re.fullmatch(r'w[1-9]\d*', owner) for owner in owners), f'Grouped shared export owner: {ref}')
                require(token.get('sharedWordIds', []) == owners, f'Export shared identities disagree: {ref}')
                require('wordIds' not in token, f'Grouped export target: {ref}')
                part = [int(primary[1:]) if primary else 0, token['text']]
                if primary and owners:
                    part.append([int(owner[1:]) for owner in owners])
                elif not primary and 'continuedFrom' in token:
                    part.append(token['continuedFrom'])
                parts.append(part)
            require([clause['startWord'], clause['endWord']] == [positions[0], positions[-1]], f'Export clause bounds differ: {ref}')
        else:
            positions = []
            for link in clause['links']:
                require(len(link) in (3, 4, 5) and link[0] == link[1], f'Non-singleton Arabic link: {ref}')
                positions.append(link[0])
            parts = clause['hindi']
        require(positions == list(range(positions[0], positions[-1] + 1)), f'Clause word order or gap: {ref}')
        covered.extend(positions)
        text = ''.join(part[1] for part in parts)
        if 'clauseHindi' in clause:
            require(text == clause['clauseHindi'], f'Clause reconstruction differs: {ref}')
        reconstructed.append(text)
        for part in parts:
            require(len(part) in (2, 3) and isinstance(part[1], str) and part[1], f'Invalid Hindi span: {ref}')
            primary, fragment = part[:2]
            require(type(primary) is int, f'Invalid primary type: {ref}')
            if primary:
                require(primary in positions, f'Unknown or cross-clause primary: {ref}')
                shared = part[2] if len(part) == 3 else []
                require(isinstance(shared, list) and all(type(w) is int and w in positions for w in shared),
                        f'Unknown or cross-clause shared owner: {ref}')
                require(len(set(shared)) == len(shared) and primary not in shared, f'Duplicate shared owner: {ref}')
                if any(map(lexical, fragment)):
                    selected.update([primary] + shared)
                    hindi_runs += runs(fragment)
            elif any(map(lexical, fragment)):
                require(len(part) == 3 and isinstance(part[2], str), f'Unlinked lexical Hindi: {ref} {fragment}')
                match = re.fullmatch(r'Q:(\d+):(\d+):W:([1-9]\d*)', part[2])
                require(match is not None, f'Invalid continuation identity: {ref}')
                s, a, w = map(int, match.groups())
                require(ref == f'{s}:{a + 1}' and 0 < w <= len(canonical[f'{s}:{a}']),
                        f'Wrong previous-ayah continuation: {ref}')
                continuations.append({'ref': ref, 'segment': fragment, 'continuedFrom': part[2]})
            else:
                require(len(part) == 2, f'Nonlexical continuation or hidden owner: {ref}')
    require(covered == list(range(1, word_count + 1)), f'Every canonical word exactly once: {ref} {kind}')
    require(selected == set(covered), f'Arabic word has no lexical Hindi target: {ref} {kind}')
    require(' '.join(reconstructed) == row['fullAyahEasy'], f'Full Hindi differs from clauses: {ref} {kind}')
    return hindi_runs, continuations


def verify_cards_and_targets(layers, root=ROOT):
    canonical = canonical_words(Path(root))
    for kind in ('source', 'runtime', 'expanded'):
        require(list(layers[kind]) == REFS, f'Complete canonical Para 16 scope: {kind}')
    totals = {'ayahs': len(REFS), 'arabicBodyWords': 0, 'runtimeClauses': 0,
              'hindiBodyTargets': 0, 'wordCardTripletsCompared': 0}
    continuations = []
    for ref in REFS:
        source, runtime, expanded = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        require(source['fullAyahEasy'] == runtime['fullAyahEasy'] == expanded['fullAyahEasy'], f'Full Hindi differs: {ref}')
        require(source['teacherSummary'] == runtime['teacherSummary'] == expanded['teacherSummary'], f'Summary differs: {ref}')
        words = [word for clause in expanded['clauses'] for word in clause['arTokens']]
        require([word['text'] for word in words] == canonical[ref], f'Canonical Arabic differs: {ref}')
        require([word['id'] for word in words] == [f'w{n}' for n in range(1, len(words) + 1)], f'Arabic identity gap: {ref}')
        require(runtime['wordCount'] == len(words), f'Runtime word count differs: {ref}')
        for kind, row in (('source', source), ('runtime', runtime), ('expanded', expanded)):
            target_count, remote = verify_targets(row, ref, kind, len(words), canonical)
            if kind == 'runtime':
                totals['hindiBodyTargets'] += target_count
                continuations.extend(remote)
        cards = {}
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Grouped runtime meaning: {ref}')
                cards[first] = {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note}
                require(str(first) not in clause.get('wordMeanings', {}), f'Unexpected singleton runtime override: {ref}')
        for word in words:
            position = int(word['id'][1:])
            require(word.get('baseMeaningScope') != 'aligned_phrase' and word.get('meaningScope') != 'aligned_phrase',
                    f'Grouped meaning represented as a word: {ref} w{position}')
            for field in CARD_FIELDS:
                require(isinstance(word[field], str) and word[field].strip() and cards[position][field] == word[field],
                        f'Runtime/export card mismatch: {ref} w{position} {field}')
            totals['wordCardTripletsCompared'] += 1
        # Source declarations are independently compiled in memory. An export and
        # runtime changed together cannot conceal a stale or different source row.
        expected = enrich(refine(copy.deepcopy(source)), canonical[ref])
        check_row(expected, canonical)
        expected_runtime = {'fullAyahEasy': expected['fullAyahEasy'], 'teacherSummary': expected['teacherSummary'],
                            'wordCount': len(canonical[ref]), 'clauses': [runtime_clause(c, expected.get('wordMeanings', {}), canonical[ref])
                                                                       for c in expected['clauses']]}
        require(runtime == expected_runtime, f'Source/runtime compilation differs: {ref}')
        require(expanded == expand_row(expected, canonical[ref]), f'Source/export compilation differs: {ref}')
        require(len(runtime['clauses']) == len(expanded['clauses']), f'Clause count parity differs: {ref}')
        totals['arabicBodyWords'] += len(words)
        totals['runtimeClauses'] += len(runtime['clauses'])
    require(totals['arabicBodyWords'] == totals['wordCardTripletsCompared'] == 2747, 'Exactly 2,747 body words and word cards')
    require(totals['runtimeClauses'] == 484, 'Exactly 484 reviewed runtime clauses')
    expected_continuations = load(root, PREVIOUS + '/continuation-segments.json')
    require(continuations == expected_continuations and len(continuations) == 6, 'All six exact continuation spans remain')
    totals.update(continuationSegments=6, continuationLexicalTargets=sum(runs(c['segment']) for c in continuations))
    require(totals['continuationLexicalTargets'] == 9, 'Exactly nine continuation lexical targets')
    # Maryam and Taha each carry the four prefatory Bismillah words. Kahf's
    # beginning is in Para 15 and must not be counted again here.
    lines = read(root, 'source-vault/tanzil/quran-uthmani.txt').decode().splitlines()
    prefatory = []
    for surah in (19, 20):
        line = next(line for line in lines if line.startswith(f'{surah}|1|'))
        arabic = line.split('|', 2)[2].split()
        require(arabic[:4] == canonical['1:1'], f'Canonical opening differs: {surah}:1')
        prefatory.extend(arabic[:4])
    require(len(prefatory) == 8, 'Exactly eight opening Arabic words')
    opening = load(root, 'app/src/main/assets/fatiha-hindi.json')['verses']['1']
    opening_words = [link[0] for clause in opening for link in clause['links']]
    require(opening_words == [1, 2, 3, 4], 'Opening word identities differ')
    totals['openingWords'] = 8
    totals['hindiOpeningTargets'] = 2 * sum(runs(part[1]) for clause in opening for part in clause['hindi'] if part[0])
    require(totals['hindiOpeningTargets'] == 24, 'Exactly 24 opening Hindi targets')
    return totals


def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and anchor and text.count(anchor) == 1, f'Missing or ambiguous anchor: {anchor}')
    require(isinstance(fragment, str) and fragment and anchor.count(fragment) == 1, f'Missing or ambiguous fragment: {fragment}')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def verify_oracles(layers, cases):
    require(set(cases) >= set(KINDS) and all(cases[kind] for kind in KINDS), 'Each independent fixture category must be nonempty')
    for kind in ('source', 'runtime', 'expanded'):
        for case in cases['literal']:
            require(case['ref'] in REF_SET, 'Literal fixture outside Para 16')
            row = layers[kind][case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners, _ in ranges(row, kind) if case['word'] in owners
                      for i in range(first, last) if lexical(text[i])}
            require(expected and actual == expected, f'Wrong {kind} literal: {case["ref"]} w{case["word"]}')
        for case in cases['reverse']:
            require(case['ref'] in REF_SET, 'Reverse fixture outside Para 16')
            row = layers[kind][case['ref']]
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            tested = 0
            for left, right, primary, _, _ in ranges(row, kind):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        tested += 1
                        require(primary == case['word'], f'Wrong {kind} reverse owner: {case["ref"]} {case["text"]}')
            require(tested, 'Reverse fixture has no lexical Hindi character')
        expected_remote = {}
        for case in cases.get('continuation', []):
            require(case['ref'] in REF_SET, 'Continuation fixture outside Para 16')
            row = layers[kind][case['ref']]
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            tested = 0
            for left, right, primary, owners, part in ranges(row, kind):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        tested += 1
                        require(not primary and not owners and len(part) == 3 and part[2] == case['continuedFrom'],
                                f'Wrong {kind} continuation owner: {case["ref"]}')
                        require((case['ref'], i) not in expected_remote, 'Overlapping continuation expectations')
                        expected_remote[case['ref'], i] = case['continuedFrom']
            require(tested, 'Continuation fixture has no lexical target')
        if 'continuation' in cases:
            actual_remote = {(ref, i): part[2] for ref, row in layers[kind].items()
                             for first, last, primary, _, part in ranges(row, kind)
                             if not primary and len(part) == 3 and isinstance(part[2], str)
                             for i in range(first, last) if lexical(row['fullAyahEasy'][i])}
            require(actual_remote == expected_remote, f'Complete {kind} continuation oracle coverage')
    words = {(ref, int(word['id'][1:])): word for ref, row in layers['expanded'].items()
             for clause in row['clauses'] for word in clause['arTokens']}
    for case in cases['note']:
        require((case['ref'], case['word']) in words, 'Card fixture outside canonical scope')
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f'Wrong base: {case["ref"]} w{case["word"]}')
        require(word['contextMeaning'] == case['context'], f'Wrong context: {case["ref"]} w{case["word"]}')
        require(isinstance(case['noteContains'], str) and case['noteContains'].strip()
                and case['noteContains'] in word['teacherNote'], f'Wrong teacher note: {case["ref"]} w{case["word"]}')
    return {kind + 'Cases': len(rows) for kind, rows in cases.items()}


def migrated_cases(root=ROOT, overlay=None):
    old = {kind: load(root, PREVIOUS + f'/{kind}-cases.json') for kind in OLD_COUNTS}
    require(all(len(old[kind]) == count for kind, count in OLD_COUNTS.items()), 'No original independent case may disappear')
    overlay = load(root, DIRECTORY + '/fixture-migrations.json') if overlay is None else overlay
    require(overlay.get('schema') == 1 and overlay.get('baselineCommit') == READING_BASELINE,
            'Fixture migration baseline differs')
    require(overlay.get('appliesAfter') == 'juz-18-fresh-reread-2026-12-09/native-fixture-transitions.json',
            'Fixture migration order differs')
    files = overlay['files']
    permitted = {PREVIOUS + f'/{kind}-cases.json': kind for kind in KINDS}
    require(set(files) <= set(permitted), 'Migration changes an unrelated fixture file')
    result = copy.deepcopy(old)
    for path, identity in files.items():
        require(identity['sha256'] == IMMUTABLE[path] == sha(read(root, path)), 'Historical fixture bytes changed: ' + path)
        require(identity['caseCount'] == len(old[permitted[path]]), 'Historical fixture count differs: ' + path)
    seen, changed_files = set(), set()
    for change in overlay['transitions']:
        path, index = change['path'], change['index']
        require(path in files and type(index) is int and 0 <= index < files[path]['caseCount'], 'Invalid migration coordinate')
        require((path, index) not in seen, 'Duplicate migration coordinate')
        seen.add((path, index))
        changed_files.add(path)
        kind = permitted[path]
        before, after = change['before'], change['after']
        require(before == old[kind][index] and before != after, 'Migration does not match exact predecessor')
        require(before['ref'] == after['ref'] and after['ref'] in REF_SET, 'Migration moved to another ayah')
        require(set(before) <= set(after), 'Migration removed an inherited assertion field')
        if before['word'] != after['word']:
            require(kind == 'reverse' and before['text'] == after['text'],
                    'Migration changed Arabic identity without retaining the exact reverse target')
        require(isinstance(change['reason'], str) and change['reason'].strip(), 'Migration has no semantic reason')
        result[kind][index] = after
    require(changed_files == set(files), 'Migration inventory contains unused or missing files')
    return result, len(seen)


def verify_clause_and_quote_oracles(layers, old):
    for case in old['clause']:
        require(case['ref'] in REF_SET, 'Clause fixture outside scope')
        for kind in ('runtime', 'expanded'):
            clauses = layers[kind][case['ref']]['clauses']
            actual = [[c['links'][0][0], c['links'][-1][1]] if kind == 'runtime'
                      else [c['startWord'], c['endWord']] for c in clauses]
            require(actual == case['ranges'], f'Wrong {kind} clause order: {case["ref"]}')
        for note in case.get('noteCases', []):
            clauses = [c for c in layers['runtime'][case['ref']]['clauses']
                       if (c['links'][0][0], c['links'][-1][1]) == (note['start'], note['end'])]
            require(len(clauses) == 1 and note['contains'] in clauses[0]['note'], f'Missing clause note: {case["ref"]}')
    expected = {('20:25', '20:35'), ('20:36', '20:44'), ('20:47', '20:48'),
                ('20:105', '20:107'), ('20:117', '20:119'), ('20:123', '20:124'), ('20:46', '20:48')}
    require({(c['firstRef'], c['lastRef']) for c in old['quotation']} == expected, 'Quotation inventory differs')
    for kind, rows in layers.items():
        for case in old['quotation']:
            first, last = REFS.index(case['firstRef']), REFS.index(case['lastRef'])
            texts = [rows[ref]['fullAyahEasy'] for ref in REFS[first:last + 1]]
            opening, closing = case.get('quoteOpen', '“'), case.get('quoteClose', '”')
            require(case['openingAnchor'] in texts[0] and texts[-1].endswith(case['closingTail']),
                    f'Quotation boundary changed: {case["firstRef"]} {kind}')
            speech = ' '.join(texts)
            require(speech.count(opening) == speech.count(closing) == 1 and all(closing not in t for t in texts[:-1]),
                    f'Interrupted continuing quotation: {case["firstRef"]} {kind}')
    return {'retainedClauseCases': len(old['clause']), 'retainedQuotationCases': len(old['quotation'])}


def verify_changes(root, layers, current):
    summary = load(root, DIRECTORY + '/change-summary.json')
    require(summary['baselineCommit'] == READING_BASELINE, 'Changed-row review baseline differs')
    require([item['ref'] for item in summary['changes']] == CHANGED_REFS, 'Reviewed change inventory differs')
    before = {}
    for surah in COUNTS:
        before.update({ref: row for ref, row in indexed(original(paths(surah)['source'], root, READING_BASELINE),
                                                       'source', surah).items() if ref in REF_SET})
    actual = [ref for ref in REFS if before[ref] != layers['source'][ref]]
    require(actual == CHANGED_REFS, 'Unrecorded or missing source correction')
    paragraphs = []
    for item in summary['changes']:
        ref = item['ref']
        after = layers['source'][ref]
        require(item['beforeSource'] == before[ref] and item['afterSource'] == after,
                f'Live source differs from reviewed before/after record: {ref}')
        require(item['beforeRowSha256'] == row_sha(before[ref]) and item['afterRowSha256'] == row_sha(after),
                f'Changed-row hash differs: {ref}')
        require(item['reasons'] and all(isinstance(reason, str) and reason.strip() for reason in item['reasons']),
                f'Correction lacks a semantic reason: {ref}')
        require(item['beforeParagraph'] == before[ref]['fullAyahEasy'] and item['afterParagraph'] == after['fullAyahEasy'],
                f'Reviewed full-paragraph text differs: {ref}')
        changed = item['beforeParagraph'] != item['afterParagraph']
        require(item['paragraphChanged'] is changed, f'Wrong paragraph-change claim: {ref}')
        if changed:
            paragraphs.append(ref)
    require(paragraphs == ['18:107', '19:8', '20:53'] and summary['ayahs'] == 34 and summary['paragraphs'] == 3,
            'Exactly 34 source corrections and three full-Hindi revisions')
    # This summary-only correction must not be disguised as a word-card oracle.
    maryam = layers['source']['19:52']
    require('तूर की दाईं ओर' in maryam['teacherSummary']
            and any('तूर की दाईं ओर' in clause['note'] for clause in maryam['clauses']),
            '19:52 summary and clause note must preserve the corrected Hindi grammar')
    covered = {case['ref'] for kind in KINDS for case in current[kind]}
    require(set(CHANGED_REFS) - {'19:52'} <= covered, 'A changed word/owner row lacks an independent new oracle')
    return {'changedSourceRows': len(actual), 'changedHindiParagraphs': len(paragraphs)}


def verify_readings(root, layers):
    """Authenticate actual reading records; hashes alone never create reading credit."""
    document = load(root, DIRECTORY + '/reading-ledger.json')
    require(document.get('schema') == 1 and document.get('readingBaseline') == READING_BASELINE,
            'Reading ledger baseline differs')
    baseline = {}
    for surah in COUNTS:
        source_path = paths(surah)['source']
        baseline.update({ref: row for ref, row in indexed(original(source_path, root, READING_BASELINE), 'source', surah).items()
                         if ref in REF_SET})
    evidence = {'baseline': {}, 'final': {}}
    for reading in document['readings']:
        reader, phase = reading['reader'], reading['phase']
        require(isinstance(reader, str) and reader.strip() and phase in evidence, 'Invalid reading identity or phase')
        for row in reading['rows']:
            ref = row['ref']
            require(ref in REF_SET and isinstance(row['observation'], str) and row['observation'].strip(),
                    'Reading lacks a scoped verse-specific observation')
            key = (reader, ref)
            require(key not in evidence[phase], 'Duplicate reading identity')
            expected = baseline[ref] if phase == 'baseline' else layers['source'][ref]
            require(row['sourceSha256'] == row_sha(expected), f'Reading source hash differs: {phase} {reader} {ref}')
            evidence[phase][key] = row
    changed = {ref for ref in REFS if layers['source'][ref] != baseline[ref]}
    for ref in REFS:
        first = {reader for reader, at in evidence['baseline'] if at == ref}
        require('root' in first and len(first) >= 2, f'Two fresh baseline readers missing: {ref}')
        if ref in changed:
            final = {reader for reader, at in evidence['final'] if at == ref}
            require('root' in final and len(final) >= 2, f'Changed row lacks independent final rereading: {ref}')
    return {'freshBaselineReadingRows': len(REFS), 'changedRowsIndependentlyReread': len(changed)}


def verify(root=ROOT):
    root = Path(root)
    immutable = verify_immutable(root)
    outside = verify_outside_scope(root)
    layers = read_layers(root)
    result = verify_cards_and_targets(layers, root)
    current = {kind: load(root, DIRECTORY + f'/{kind}-cases.json') for kind in KINDS}
    result.update(verify_changes(root, layers, current))
    result.update({'new' + key[0].upper() + key[1:]: value for key, value in verify_oracles(layers, current).items()})
    old, transitions = migrated_cases(root)
    retained = {kind: old[kind] for kind in (*KINDS, 'continuation')}
    result.update({'retained' + key[0].upper() + key[1:]: value for key, value in verify_oracles(layers, retained).items()})
    result.update(verify_clause_and_quote_oracles(layers, old))
    result.update(verify_readings(root, layers))
    result.update(immutableInputs=immutable, preservedOutsideScopeRowsAcrossLayers=outside, explicitFixtureMigrations=transitions)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(verify(args.root), ensure_ascii=False, sort_keys=True))
    print('PASS: all 269 live Para16 ayahs, exact semantic expectations, card parity, continuations and actual reading records')


if __name__ == '__main__':
    main()
