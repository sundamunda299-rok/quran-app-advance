#!/usr/bin/env python3
"""Verify the complete live Para 15 rereading and its independent tap oracles.

The reading ledger records editorial work; these checks cannot perform that
work. They independently check every canonical word, all three data layers,
exact authored selection expectations, and the preserved neighbouring ayahs.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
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
BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
READING_BASELINE = '079a7cd8834f3fbb2105a865ed2def12ebc937e3'
REFS = [f'17:{n}' for n in range(1, 112)] + [f'18:{n}' for n in range(1, 75)]
REF_SET = set(REFS)
COUNTS = {17: 111, 18: 110}
CARD_FIELDS = ('baseMeaning', 'contextMeaning', 'teacherNote')
KINDS = ('literal', 'reverse', 'note', 'continuation', 'neutral')
SCOPE = {'firstRef': '17:1', 'lastRef': '18:74', 'ayahCount': 185, 'wordCount': 2684}
IMMUTABLE = {
    'source-vault/tanzil/quran-uthmani.txt': '4b91f9e6e8ac645d039e4ed85b3be492e795232a31cd22d668ac58238722e26f',
    'source-vault/data-quran/word-text/uthmani-qurancom.json': 'c80daa2598285477d9333d7e387372c388b3649b67c668c664921c6a62decfa9',
    'app/src/main/assets/fatiha-hindi.json': '6697e2932cbeb85503b378f73c8a13f762a4445c31452ac069d1fe6b28c6903a',
}
INPUT_RECORD = DIRECTORY + '/finalreviewed-inputs.json'
INPUT_PATHS = sorted([f'{directory}/{s:03}.json'
                      for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
                      for s in COUNTS]
                     + [f'source-vault/easy-hindi/surah-{s:03}.json' for s in COUNTS]
                     + ['source-vault/tanzil/quran-uthmani.txt'])

sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_row
from build_easy_hindi import expanded as expand_row, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich


def require(value, message):
    if not value:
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
    require(target.is_file() and not target.is_symlink()
            and all(not p.is_symlink() for p in target.parents), 'Missing or redirected review input: ' + path)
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
        rows = {f'{surah}:{number}': row for number, row in value['verses'].items()}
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
        require(list(rows) == REFS, 'All 185 canonical ayahs in order: ' + kind)
    return layers


def verify_immutable(root=ROOT):
    for path, expected in IMMUTABLE.items():
        require(sha(read(root, path)) == expected, 'Canonical Arabic or opening changed: ' + path)
    return len(IMMUTABLE)


def verify_outside_scope(root=ROOT):
    preserved = 0
    for surah in COUNTS:
        for kind, path in paths(surah).items():
            before = indexed(original(path, root), kind, surah)
            after = indexed(read(root, path), kind, surah)
            for ref, row in before.items():
                if ref not in REF_SET:
                    require(row_sha(after[ref]) == row_sha(row), f'Out-of-scope {kind} row changed: {ref}')
                    preserved += 1
    require(preserved == 108, 'All 36 later Kahf rows in three layers must survive')
    return preserved


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for present, _ in itertools.groupby(text, lexical) if present)


def id_words(identity):
    singleton = re.fullmatch(r'w([1-9]\d*)', identity or '')
    if singleton:
        return [int(singleton[1])]
    group = re.fullmatch(r'g([1-9]\d*)_([1-9]\d*)', identity or '')
    require(group is not None and int(group[1]) < int(group[2]), 'Invalid Arabic link identity')
    return list(range(int(group[1]), int(group[2]) + 1))


def view(row, kind, ref, word_count, canonical):
    """Interpret each format independently as exact paragraph character spans."""
    spans, covered, selected, cards, cursor = [], [], set(), {}, 0
    for number, clause in enumerate(row['clauses']):
        if number:
            cursor += 1
        groups, positions = {}, []
        if kind == 'expanded':
            for token in clause['arTokens']:
                words = id_words(token['id'])
                require(len(words) == 1, f'Arabic token has a group identity: {ref}')
                position = words[0]
                require(token['text'] == canonical[ref][position - 1], f'Canonical Arabic token changed: {ref}:{position}')
                identity = token.get('groupId', token['id'])
                members = id_words(identity)
                require(position in members, f'Arabic token outside its group: {ref}')
                groups[identity] = members
                positions.append(position)
                require(position not in cards, f'Duplicate Arabic card: {ref}:{position}')
                require(all(isinstance(token.get(k), str) and token[k].strip() for k in CARD_FIELDS),
                        f'Incomplete individual word card: {ref}:{position}')
                if len(members) > 1:
                    require(token.get('meaningScope') == 'word' and token.get('baseMeaningScope') == 'word',
                            f'Group replaces an individual word card: {ref}:{position}')
                cards[position] = {k: token[k] for k in CARD_FIELDS}
            parts = []
            for token in clause['hiTokens']:
                identity = token.get('linkId')
                primary = groups.get(identity, []) if identity else []
                require(not identity or identity in groups, f'Unknown export primary: {ref}')
                if len(primary) > 1:
                    require(token.get('wordIds') == [f'w{w}' for w in primary], f'Export group members differ: {ref}')
                else:
                    require('wordIds' not in token, f'Unexpected export group target: {ref}')
                shared_ids = token.get('sharedLinkIds', [])
                require(isinstance(shared_ids, list) and len(shared_ids) == len(set(shared_ids))
                        and all(v in groups and v != identity for v in shared_ids), f'Invalid export shared owners: {ref}')
                shared = [word for group in shared_ids for word in groups[group]]
                require(token.get('sharedWordIds', []) == [f'w{w}' for w in shared], f'Export shared identities disagree: {ref}')
                require(not shared or primary, f'Ownerless shared export target: {ref}')
                parts.append((token['text'], primary, set(primary + shared), token.get('continuedFrom')))
        else:
            for link in clause['links']:
                require(isinstance(link, list) and len(link) in (3, 4, 5)
                        and type(link[0]) is int and type(link[1]) is int
                        and 1 <= link[0] <= link[1] <= word_count, f'Invalid Arabic link: {ref}')
                first, last = link[:2]
                require(first not in groups, f'Duplicate link start: {ref}')
                members = list(range(first, last + 1))
                groups[first] = members
                positions.extend(members)
                if kind == 'runtime':
                    require(len(link) == 5, f'Incomplete runtime card link: {ref}')
                    for position in members:
                        if first == last:
                            card = dict(zip(CARD_FIELDS, (link[4], link[2], link[3])))
                        else:
                            custom = clause.get('wordMeanings', {}).get(str(position), {})
                            card = {k: custom.get(k) for k in CARD_FIELDS}
                        require(all(isinstance(v, str) and v.strip() for v in card.values()),
                                f'Incomplete individual word card: {ref}:{position}')
                        require(position not in cards, f'Duplicate runtime card: {ref}:{position}')
                        cards[position] = card
                elif first != last:
                    for position in members:
                        custom = row.get('wordMeanings', {}).get(str(position), {})
                        require(all(isinstance(custom.get(k), str) and custom[k].strip() for k in CARD_FIELDS),
                                f'Incomplete source grouped card: {ref}:{position}')
            parts = []
            for segment in clause['hindi']:
                require(isinstance(segment, list) and len(segment) in (2, 3)
                        and type(segment[0]) is int, f'Invalid Hindi segment: {ref}')
                primary, fragment = segment[:2]
                require(primary == 0 or primary in groups, f'Unknown or cross-clause primary: {ref}')
                shared = segment[2] if primary and len(segment) == 3 else []
                require(isinstance(shared, list) and all(type(v) is int and v in groups for v in shared)
                        and len(set(shared)) == len(shared) and primary not in shared, f'Invalid shared owner: {ref}')
                owners = {w for first in ([primary] + shared if primary else []) for w in groups[first]}
                parts.append((fragment, groups.get(primary, []), owners,
                              segment[2] if not primary and len(segment) == 3 else None))
        require(positions and positions == list(range(positions[0], positions[-1] + 1)),
                f'Clause word order or gap: {ref} {kind}')
        require(all(set(members) <= set(positions) for members in groups.values()), f'Cross-clause group: {ref}')
        if kind != 'runtime':
            require([clause['startWord'], clause['endWord']] == [positions[0], positions[-1]], f'Clause bounds differ: {ref}')
        covered.extend(positions)
        text = ''.join(part[0] for part in parts)
        require(kind == 'runtime' or text == clause['clauseHindi'], f'Clause Hindi reconstruction differs: {ref}')
        for fragment, primary, owners, continuation in parts:
            require(isinstance(fragment, str) and fragment, f'Empty or invalid Hindi span: {ref}')
            meaningful = any(map(lexical, fragment))
            require(not continuation or not owners, f'Continuation also selects a local word: {ref}')
            if continuation is not None:
                require(meaningful and isinstance(continuation, str), f'Nonlexical or invalid continuation: {ref}')
                match = re.fullmatch(r'Q:(\d+):(\d+):W:([1-9]\d*)', continuation)
                require(match is not None, f'Invalid continuation identity: {ref}')
                s, a, w = map(int, match.groups())
                this_s, this_a = map(int, ref.split(':'))
                require(s == this_s and 1 <= a < this_a and f'{s}:{a}' in canonical
                        and w <= len(canonical[f'{s}:{a}']), f'Invalid earlier source word: {ref}')
            if meaningful:
                selected.update(owners)
            require(row['fullAyahEasy'][cursor:cursor + len(fragment)] == fragment,
                    f'Hindi paragraph differs from spans: {ref} {kind}')
            spans.append({'start': cursor, 'end': cursor + len(fragment), 'text': fragment,
                          'primary': primary, 'owners': owners, 'continuedFrom': continuation,
                          'clause': number, 'startWord': positions[0], 'endWord': positions[-1]})
            cursor += len(fragment)
    require(covered == list(range(1, word_count + 1)), f'Every canonical word exactly once: {ref} {kind}')
    require(selected == set(covered), f'Arabic word has no lexical Hindi target: {ref} {kind}')
    require(cursor == len(row['fullAyahEasy']), f'Missing paragraph text: {ref} {kind}')
    return {'full': row['fullAyahEasy'], 'spans': spans, 'cards': cards, 'row': row, 'kind': kind}


def semantic_offsets(current):
    return {i: (tuple(span['primary']), tuple(sorted(span['owners'])), span['continuedFrom'])
            for span in current['spans'] for i in range(span['start'], span['end']) if lexical(current['full'][i])}


def verify_cards_and_targets(layers, canonical):
    views = {kind: {} for kind in layers}
    words = clauses = targets = groups = 0
    for ref in REFS:
        count = len(canonical[ref])
        source, runtime, exported = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        require(runtime['wordCount'] == count, 'Runtime word count differs: ' + ref)
        for field in ('fullAyahEasy', 'teacherSummary'):
            require(source[field] == runtime[field] == exported[field], 'Cross-layer ' + field + ' differs: ' + ref)
        for kind in views:
            views[kind][ref] = view(layers[kind][ref], kind, ref, count, canonical)
        expected = enrich(refine(copy.deepcopy(source)), canonical[ref])
        check_row(expected, canonical)
        expected_runtime = {'fullAyahEasy': expected['fullAyahEasy'], 'teacherSummary': expected['teacherSummary'],
                            'wordCount': count, 'clauses': [runtime_clause(c, expected.get('wordMeanings', {}), canonical[ref])
                                                          for c in expected['clauses']]}
        require(runtime == expected_runtime, 'Runtime differs from current source compilation: ' + ref)
        require(exported == expand_row(expected, canonical[ref]), 'Export differs from current source compilation: ' + ref)
        require(views['runtime'][ref]['cards'] == views['expanded'][ref]['cards'], 'Runtime/export word-card parity differs: ' + ref)
        require(semantic_offsets(views['source'][ref]) == semantic_offsets(views['runtime'][ref])
                == semantic_offsets(views['expanded'][ref]), 'Cross-layer primary/shared/continuation targets differ: ' + ref)
        words += count
        clauses += len(runtime['clauses'])
        groups += sum(link[0] != link[1] for clause in runtime['clauses'] for link in clause['links'])
        targets += sum(runs(span['text']) for span in views['runtime'][ref]['spans'] if span['primary'])
    require(words == 2684, 'All 2684 canonical Arabic words must be verified')
    return views, {'ayahs': len(REFS), 'arabicWords': words, 'wordCards': words,
                   'runtimeClauses': clauses, 'genuineGroups': groups, 'localHindiTargets': targets}


def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and isinstance(fragment, str) and anchor and fragment
            and text.count(anchor) == 1 and anchor.count(fragment) == 1, 'Ambiguous or missing independent anchor')
    start = text.index(anchor) + anchor.index(fragment)
    positions = {i for i in range(start, start + len(fragment)) if lexical(text[i])}
    require(positions, 'Independent fixture has no lexical text')
    return positions


def selected_offsets(current, word):
    return {i for span in current['spans'] if word in span['owners']
            for i in range(span['start'], span['end']) if lexical(current['full'][i])}


def verify_oracles(views, fixtures):
    require(set(fixtures) == set(KINDS), 'Independent fixture categories missing or unknown')
    counts = {}
    for kind, cases in fixtures.items():
        require(isinstance(cases, list) and cases, 'Missing independent ' + kind + ' cases')
        require(len({row_sha(case) for case in cases}) == len(cases), 'Duplicate independent ' + kind + ' case')
        if kind == 'neutral':
            require(len({(case['ref'], case['sourceFragment']) for case in cases}) == len(cases),
                    'Duplicate meaningful neutral exception')
        for case in cases:
            ref = case['ref']
            require(ref in REF_SET, 'Fixture outside the reviewed para: ' + ref)
            if kind in ('literal', 'reverse', 'note'):
                require(type(case['word']) is int and case['word'] in views['runtime'][ref]['cards'], 'Invalid fixture word: ' + ref)
            for layer, by_ref in views.items():
                current = by_ref[ref]
                if kind == 'literal':
                    require(isinstance(case['pieces'], list) and case['pieces'], 'Empty independent literal slices')
                    expected = set().union(*(locate(current['full'], p['anchor'], p['text']) for p in case['pieces']))
                    require(selected_offsets(current, case['word']) == expected,
                            f'Literal target differs: {ref}:{case["word"]} {layer}')
                elif kind == 'reverse':
                    wanted = case.get('expectedWords', [case['word']])
                    require(isinstance(wanted, list) and wanted and wanted[0] == case['word']
                            and all(type(w) is int for w in wanted), 'Invalid reverse group expectation')
                    actual = semantic_offsets(current)
                    for offset in locate(current['full'], case['anchor'], case['text']):
                        require(actual[offset][0] == tuple(wanted), f'Reverse primary differs: {ref} {layer}')
                elif kind == 'note':
                    if layer == 'source':
                        continue
                    card = current['cards'][case['word']]
                    require(card['baseMeaning'] == case['base'] and card['contextMeaning'] == case['context']
                            and isinstance(case['noteContains'], str) and case['noteContains']
                            and case['noteContains'] in card['teacherNote'], f'Independent word card differs: {ref}:{case["word"]} {layer}')
                elif kind == 'continuation':
                    expected = locate(current['full'], case['anchor'], case['text'])
                    actual = semantic_offsets(current)
                    require(all(actual[offset] == ((), (), case['continuedFrom']) for offset in expected),
                            f'Continuation source identity differs: {ref} {layer}')
                elif kind == 'neutral':
                    expected = locate(current['full'], case['anchor'], case['text'])
                    matching = [s for s in current['spans'] if s['text'].strip() == case['sourceFragment']]
                    require(len(matching) == 1, f'Neutral fragment missing or duplicated: {ref} {layer}')
                    span = matching[0]
                    actual = {i for i in range(span['start'], span['end']) if lexical(current['full'][i])}
                    require(actual == expected and not span['primary'] and not span['owners'] and span['continuedFrom'] is None,
                            f'Neutral fragment incorrectly linked or retargeted: {ref} {layer}')
                    if 'startWord' in case or 'endWord' in case:
                        # Refinement may split a longer authored source clause;
                        # the native fixture names the final displayed clause.
                        if layer == 'source':
                            require(span['startWord'] <= case['startWord'] <= case['endWord'] <= span['endWord'],
                                    'Neutral source clause does not contain its displayed clause: ' + ref)
                        else:
                            require([span['startWord'], span['endWord']] == [case['startWord'], case['endWord']],
                                    'Neutral displayed clause bounds differ: ' + ref)
                    require(isinstance(case['seedWords'], list) and len(case['seedWords']) == 2
                            and len(set(case['seedWords'])) == 2 and all(type(w) is int and span['startWord'] <= w <= span['endWord']
                                                                      for w in case['seedWords']), 'Invalid neutral prior-selection controls: ' + ref)
                    if layer != 'expanded':
                        note = current['row']['clauses'][span['clause']]['note']
                        require(case['noteContains'] and case['noteContains'] in note, 'Neutral fragment lacks its visible clause explanation: ' + ref)
        counts[kind] = len(cases)
    for layer, by_ref in views.items():
        neutral_spans = [span for current in by_ref.values() for span in current['spans']
                         if not span['primary'] and span['continuedFrom'] is None and any(map(lexical, span['text']))]
        require(len(neutral_spans) == len(fixtures['neutral']), 'Exact meaningful neutral span inventory differs: ' + layer)
        for kind in ('neutral', 'continuation'):
            actual = {(ref, i, span['continuedFrom']) for ref, current in by_ref.items() for span in current['spans']
                      if not span['primary'] and (span['continuedFrom'] is not None) == (kind == 'continuation')
                      for i in range(span['start'], span['end']) if lexical(current['full'][i])}
            expected = {(case['ref'], i, case.get('continuedFrom')) for case in fixtures[kind]
                        for i in locate(by_ref[case['ref']]['full'], case['anchor'], case['text'])}
            require(actual == expected, f'Complete {kind} whitelist differs: {layer}')
    return counts


def verify_reading_ledger(layers, canonical, root=ROOT):
    record = load(root, DIRECTORY + '/reading-ledger.json')
    require(record.get('schema') == 1 and record.get('baselineCommit') == READING_BASELINE
            and record.get('scope') == SCOPE, 'Reading ledger identity or scope differs')
    entries = record['entries']
    require(isinstance(entries, list) and [row['ref'] for row in entries] == REFS, 'Complete ordered independent reading ledger required')
    before, accepted = {}, {}
    for surah in COUNTS:
        before.update(indexed(original(paths(surah)['source'], root, READING_BASELINE), 'source', surah))
        accepted.update(indexed(original(paths(surah)['source'], root, BASELINE), 'source', surah))
    required = {'ref', 'canonicalWordCount', 'beforeSourceSha256', 'afterSourceSha256',
                'primaryReviewer', 'primaryFocus', 'secondReviewer', 'secondFocus', 'outcome'}
    changed = []
    for item in entries:
        ref = item['ref']
        require(set(item) == required and item['canonicalWordCount'] == len(canonical[ref]), 'Incomplete reading evidence: ' + ref)
        require(all(isinstance(item[key], str) and item[key].strip() for key in
                    ('primaryReviewer', 'primaryFocus', 'secondReviewer', 'secondFocus'))
                and item['primaryReviewer'] != item['secondReviewer'], 'Separate editorial readings required: ' + ref)
        old, new = row_sha(before[ref]), row_sha(layers['source'][ref])
        require(item['beforeSourceSha256'] == old and item['afterSourceSha256'] == new, 'Reading row digest differs: ' + ref)
        require(item['outcome'] == ('changed' if old != new else 'retained'), 'Reading outcome differs from the reviewed row: ' + ref)
        if old != new:
            changed.append(ref)
    return {'readingRecords': len(entries), 'changedFromInitialReading': changed,
            'changedFromAcceptedPublication': [ref for ref in REFS
                                               if row_sha(accepted[ref]) != row_sha(layers['source'][ref])]}


def verify_openings(root, canonical):
    lines = read(root, 'source-vault/tanzil/quran-uthmani.txt').decode().splitlines()
    for surah in COUNTS:
        opening = next(line.split('|')[2] for line in lines if line.startswith(f'{surah}|1|'))
        require(opening.split()[:4] == canonical['1:1'], f'Opening Arabic changed: {surah}')
    fatiha = load(root, 'app/src/main/assets/fatiha-hindi.json')['verses']['1']
    require([word for c in fatiha for first, last, *_ in c['links'] for word in range(first, last + 1)] == [1, 2, 3, 4],
            'Opening word links changed')
    return {'openingAyahs': 2, 'openingArabicWords': 8,
            'openingHindiTargets': 2 * sum(runs(part[1]) for c in fatiha for part in c['hindi'] if part[0])}


def capture_inputs(root=ROOT):
    return {'schema': 1, 'baselineCommit': BASELINE,
            'reviewedAtUtc': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            'sha256': {path: sha(read(root, path)) for path in INPUT_PATHS}}


def verify_input_record(root=ROOT):
    record = load(root, INPUT_RECORD)
    require(set(record) == {'schema', 'baselineCommit', 'reviewedAtUtc', 'sha256'} and record['schema'] == 1
            and record['baselineCommit'] == BASELINE, 'Reviewed-input identity differs')
    timestamp = record['reviewedAtUtc']
    require(isinstance(timestamp, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z', timestamp),
            'Reviewed-input UTC timestamp missing')
    datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    require(record['sha256'] == capture_inputs(root)['sha256'], 'Final reviewed input bytes changed')
    return len(record['sha256'])


def verify(root=ROOT, *, check_reviewed_inputs=True):
    root = Path(root)
    immutable = verify_immutable(root)
    preserved = verify_outside_scope(root)
    canonical = canonical_words(root)
    layers = read_layers(root)
    views, metrics = verify_cards_and_targets(layers, canonical)
    fixtures = {kind: load(root, DIRECTORY + '/' + kind + '-cases.json') for kind in KINDS}
    cases = verify_oracles(views, fixtures)
    reading = verify_reading_ledger(layers, canonical, root)
    openings = verify_openings(root, canonical)
    checked_inputs = verify_input_record(root) if check_reviewed_inputs else 0
    return {'status': 'PASS', 'publicationBaseline': BASELINE, 'readingBaseline': READING_BASELINE,
            **metrics, **openings, **reading, 'independentCases': cases,
            'immutableCanonicalInputs': immutable, 'preservedOutsideScopeRows': preserved,
            'finalReviewedInputs': checked_inputs}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--json', action='store_true', help='Print compact machine-readable JSON')
    parser.add_argument('--write-reviewed-inputs', action='store_true',
                        help='After all semantic/reading checks pass, record the seven final input hashes')
    args = parser.parse_args()
    result = verify(check_reviewed_inputs=not args.write_reviewed_inputs)
    if args.write_reviewed_inputs:
        (ROOT / INPUT_RECORD).write_text(json.dumps(capture_inputs(), ensure_ascii=False, indent=2) + '\n')
        result['finalReviewedInputs'] = verify_input_record()
    print(json.dumps(result, ensure_ascii=False, indent=None if args.json else 2))


if __name__ == '__main__':
    main()
