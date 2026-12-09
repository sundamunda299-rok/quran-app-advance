#!/usr/bin/env python3
"""Verify the fresh Para 18 review against independently authored expectations.

This checks exact compiled content, Arabic/Hindi identities, manual AI reading
receipts and regression oracles. It does not perform a linguistic reading or
turn hashes into a claim of one. Authenticated publication, accepted-main replay
and the final input seal belong to integration.py.
"""
from __future__ import annotations

import argparse
import copy
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '363add2e85716f52d06115f24e80ca88079acf4e'
SURAHS = (23, 24, 25)
COUNTS = {23: 118, 24: 64, 25: 77}
REFS = ([f'23:{n}' for n in range(1, 119)]
        + [f'24:{n}' for n in range(1, 65)]
        + [f'25:{n}' for n in range(1, 21)])
REF_SET = set(REFS)
SCOPE = {'firstRef': '23:1', 'lastRef': '25:20', 'ayahs': 202,
         'arabicBodyWords': 2641, 'openingWords': 12}
CANONICAL = 'source-vault/tanzil/quran-uthmani.txt'
KINDS = ('source', 'runtime', 'expanded')
FIXTURE_KINDS = ('literal', 'reverse', 'card', 'text', 'clause')
FIXTURE_COUNTS = {'literal': 173, 'reverse': 180, 'card': 105, 'text': 23, 'clause': 11}
CONTINUATIONS = [('23:20', 'हमने बनाया', 'Q:23:19:W:1')]
OLD_DIRECTORY = 'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08'
HISTORICAL = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
OLD_FIXTURES = {OLD_DIRECTORY + '/' + filename: kind for filename, kind in (
    ('literal-cases.json', 'literal'), ('reverse-cases.json', 'reverse'),
    ('note-cases.json', 'card'), ('clause-cases.json', 'clause'))}
OLD_FIXTURE_COUNTS = {'literal': 157, 'reverse': 171, 'card': 205, 'clause': 60}
HISTORICAL_COUNT = 1527

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def row_sha(row, *, sort_keys=True):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=sort_keys,
                          separators=(',', ':')).encode())

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result

def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)

def safe_bytes(root, relative):
    require(isinstance(relative, str), 'Unsafe input path')
    path = PurePosixPath(relative)
    require(isinstance(relative, str) and relative and not path.is_absolute()
            and '..' not in path.parts and path.as_posix() == relative, 'Unsafe input path')
    target = Path(root)
    for part in path.parts:
        target /= part
        require(not target.is_symlink(), 'Redirected review input: ' + relative)
    require(target.is_file(), 'Missing review input: ' + relative)
    return target.read_bytes()

def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])

@lru_cache(maxsize=None)
def original(path, root=ROOT):
    return git('show', BASELINE + ':' + path, root=root)

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def load_builder(root):
    """Use this checkout's compiler dependencies, even in a second test checkout."""
    names = ('validate_easy_hindi', 'easy_hindi_notes', 'easy_hindi_clauses')
    saved = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    old_path = list(sys.path)
    sys.path.insert(0, str(Path(root) / 'tools'))
    try:
        return module('para18_compiler_' + sha(str(root).encode())[:12],
                      Path(root) / 'tools/build_easy_hindi.py')
    finally:
        sys.path[:] = old_path
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(saved)

def inventory(rows, refs, label):
    require(isinstance(rows, list) and all(isinstance(r, dict) and 'ref' in r for r in rows),
            label + ' row schema differs')
    require([r['ref'] for r in rows] == refs, label + ' complete canonical row inventory differs')
    return {r['ref']: r for r in rows}

def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'

def runs(text):
    return sum(bool(yes) for yes, _ in itertools.groupby(text, lexical))

def fragment_text(clause):
    return ''.join(p['text'] for p in clause['hiTokens']) if 'hiTokens' in clause else ''.join(
        p[1] for p in clause['hindi'])

def expanded_owner(identity):
    if identity is None:
        return ()
    match = re.fullmatch(r'w([1-9]\d*)', identity)
    if match:
        return (int(match[1]),)
    match = re.fullmatch(r'g([1-9]\d*)_([1-9]\d*)', identity)
    require(match is not None and int(match[1]) <= int(match[2]), 'Invalid expanded Arabic identity')
    return tuple(range(int(match[1]), int(match[2]) + 1))

def owned_ranges(row):
    require(' '.join(fragment_text(c) for c in row['clauses']) == row['fullAyahEasy'],
            'Hindi paragraph and fragment offsets differ')
    offset = 0
    for clause in row['clauses']:
        if 'hiTokens' in clause:
            for part in clause['hiTokens']:
                primary = expanded_owner(part['linkId'])
                owners = set(primary)
                for identity in part.get('sharedLinkIds', []):
                    owners.update(expanded_owner(identity))
                yield offset, offset + len(part['text']), primary, owners, part, clause
                offset += len(part['text'])
        else:
            links = {p[0]: tuple(range(p[0], p[1] + 1)) for p in clause['links']}
            require(len(links) == len(clause['links']), 'Duplicate Arabic link start')
            for part in clause['hindi']:
                shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
                starts = [part[0]] + shared
                require(all(start in links for start in starts if start), 'Hindi owner has no Arabic link')
                owners = set(itertools.chain.from_iterable(links.get(start, ()) for start in starts))
                yield offset, offset + len(part[1]), links.get(part[0], ()), owners, part, clause
                offset += len(part[1])
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Hindi paragraph offset extent differs')

def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and isinstance(fragment, str) and anchor and fragment
            and text.count(anchor) == 1 and anchor.count(fragment) == 1,
            'Semantic anchor/fragment is empty, missing, or ambiguous')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)

def verify_literal(row, case):
    require(set(case) == {'ref', 'word', 'pieces'} and type(case['word']) is int
            and case['word'] > 0 and isinstance(case['pieces'], list) and case['pieces'],
            'Literal case needs an exact Arabic identity and target pieces')
    text, wanted = row['fullAyahEasy'], set()
    for piece in case['pieces']:
        require(set(piece) == {'anchor', 'text'}, 'Literal piece schema differs')
        first, last = locate(text, piece['anchor'], piece['text'])
        wanted.update(i for i in range(first, last) if lexical(text[i]))
    actual = {i for first, last, _, owners, _, _ in owned_ranges(row) if case['word'] in owners
              for i in range(first, last) if lexical(text[i])}
    require(actual == wanted and wanted, f"Exact Hindi selection differs: {case['ref']} w{case['word']}")

def verify_reverse(row, case):
    require(set(case) == {'ref', 'word', 'anchor', 'text'} and type(case['word']) is int
            and case['word'] > 0, 'Reverse case needs an exact integer Arabic identity')
    require(any(case['anchor'] in fragment_text(clause) for clause in row['clauses']),
            'Reverse anchor crosses a clause boundary: ' + case['ref'])
    first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
    found = 0
    for left, right, primary, _, _, _ in owned_ranges(row):
        for index in range(max(first, left), min(last, right)):
            if lexical(row['fullAyahEasy'][index]):
                found += 1
                require(primary == (case['word'],),
                        f"Exact primary reverse owner differs: {case['ref']} {case['text']}")
    require(found > 0, 'Reverse case has no meaningful Hindi characters')

def learning_card(row, word):
    matches = [(clause, link) for clause in row['clauses'] for link in clause['links']
               if link[0] <= word <= link[1]]
    require(len(matches) == 1, 'Missing or ambiguous individual Arabic card')
    clause, link = matches[0]
    require(len(link) == 5, 'Incomplete runtime word card')
    specific = clause.get('wordMeanings', {}).get(str(word), {})
    base = specific.get('baseMeaning', link[4])
    context = specific.get('contextMeaning', link[2])
    teacher = specific.get('teacherNote', link[3])
    # The reader deduplicates overlapping member/link/clause explanations, then
    # prepends a distinct individual context and base. This models visible notes.
    notes = []
    for candidate in (specific.get('teacherNote', ''), link[3], clause['note']):
        candidate = candidate.strip()
        if not candidate or any(candidate in note for note in notes):
            continue
        notes = [note for note in notes if note not in candidate]
        notes.append(candidate)
    visible = '\n'.join(notes)
    if specific and context and context != link[2]:
        visible = 'इस शब्द का संदर्भ में अर्थ है ' + context + '।\n' + visible
    display_base = base if specific or link[0] == link[1] else ''
    if display_base and display_base != context:
        visible = 'आम अर्थ: ' + display_base + '\n' + visible
    return {'base': base, 'context': context, 'teacher': teacher,
            'visible': visible, 'clauseNote': clause['note'], 'clause': clause}

def verify_card(row, case):
    require({'ref', 'word', 'base', 'context', 'noteContains'} <= set(case)
            <= {'ref', 'word', 'base', 'context', 'noteContains', 'noteContainsAll',
                'noteContents', 'clauseNoteContains'} and type(case['word']) is int
            and case['word'] > 0, 'Independent word-card case schema differs')
    card = learning_card(row, case['word'])
    require(card['base'] == case['base'] and card['context'] == case['context'],
            f"Exact independent word-card meaning differs: {case['ref']} w{case['word']}")
    needles = case['noteContains']
    needles = [needles] if isinstance(needles, str) else needles
    require(isinstance(needles, list) and needles, 'Word-card note expectation is empty')
    extra = case.get('noteContainsAll', [])
    require(isinstance(extra, list), 'Additional note assertions must be a list')
    require(all(isinstance(needle, str) and needle and needle in card['visible'] for needle in needles + extra),
            f"Independent teaching-note assertion differs: {case['ref']} w{case['word']}")
    if 'noteContents' in case:
        require(case['noteContents'] == card['teacher'], 'Exact individual teacher-note contents differ')
    if 'clauseNoteContains' in case:
        needle = case['clauseNoteContains']
        require(isinstance(needle, str) and needle and needle in card['clauseNote']
                and needle in card['visible'], 'Independent clause-note assertion differs: ' + case['ref'])

def verify_text(row, case):
    require(set(case) == {'ref', 'text'} and isinstance(case['text'], str) and case['text'],
            'Independent full-paragraph case schema differs')
    require(row['fullAyahEasy'] == case['text'],
            'Exact independent full paragraph or quotation differs: ' + case['ref'])

def verify_historical_case(row, case):
    require(type(case['word']) is int, 'Historical case has a noninteger Arabic identity')
    text = row['fullAyahEasy']
    actual = ''.join(text[i] for first, last, _, owners, _, _ in owned_ranges(row)
                     if case['word'] in owners for i in range(first, last) if lexical(text[i]))
    expected = ''.join(c for c in case['hindi'] if lexical(c))
    require(actual == expected and expected,
            f"Retained historical Hindi selection differs: {case['ref']} w{case['word']}")
    card = learning_card(row, case['word'])
    if 'base' in case:
        require(card['base'] == case['base'], 'Retained historical base differs: ' + case['ref'])
    if 'noteContains' in case:
        require(case['noteContains'] and all(isinstance(n, str) and n and n in card['visible']
                                            for n in case['noteContains']),
                f"Retained historical note differs: {case['ref']} w{case['word']}")
    if 'reverse' in case:
        require(case['reverse'], 'Retained historical reverse cases are empty')
        for reverse in case['reverse']:
            verify_reverse(row, {'ref': case['ref'], **reverse})
    return len(case.get('reverse', []))


def layer_path(kind, surah):
    return {'source': f'source-vault/easy-hindi/surah-{surah:03}.json',
            'runtime': f'app/src/main/assets/easy-hindi/{surah:03}.json',
            'expanded': f'data/easy-hindi/{surah:03}.json'}[kind]


def layer_rows(value, kind, surah):
    refs = [f'{surah}:{n}' for n in range(1, COUNTS[surah] + 1)]
    if kind != 'runtime':
        return inventory(value, refs, kind)
    require(isinstance(value, dict) and set(value) == {'format', 'surah', 'verses'}
            and value['format'] == 2 and value['surah'] == surah
            and isinstance(value['verses'], dict)
            and list(value['verses']) == [ref.split(':')[1] for ref in refs],
            'Runtime complete canonical row inventory differs')
    return {f'{surah}:{number}': row for number, row in value['verses'].items()}


def baseline_layers(root=ROOT):
    result = {kind: {} for kind in KINDS}
    for kind in KINDS:
        for surah in SURAHS:
            rows = layer_rows(read_json(original(layer_path(kind, surah), root)), kind, surah)
            result[kind].update({ref: row for ref, row in rows.items() if ref in REF_SET})
    return result


def compile_layers(root: Path = ROOT):
    """Compile every scoped authored row and compare both shipped representations.

    The other 57 rows in Surah 25 remain exact baseline objects in all three
    layers. The larger repository/publication boundary is integration.py's job.
    """
    root = Path(root)
    require(safe_bytes(root, CANONICAL) == original(CANONICAL, root),
            'Canonical Arabic source differs from the reviewed predecessor')
    builder = load_builder(root)
    canonical = builder.canonical_words(root)
    layers = {kind: {} for kind in KINDS}
    for surah in SURAHS:
        current = {kind: layer_rows(read_json(safe_bytes(root, layer_path(kind, surah))),
                                    kind, surah) for kind in KINDS}
        for kind in KINDS:
            old = layer_rows(read_json(original(layer_path(kind, surah), root)), kind, surah)
            for ref in old:
                if ref not in REF_SET:
                    require(current[kind][ref] == old[ref],
                            'Outside-Para-18 row changed: ' + kind + ' ' + ref)
        for ref in current['source']:
            if ref not in REF_SET:
                continue
            authored, arabic = current['source'][ref], canonical[ref]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            runtime = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                       'wordCount': len(arabic), 'clauses': [builder.runtime_clause(
                           clause, row.get('wordMeanings', {}), arabic) for clause in row['clauses']]}
            exported = builder.expanded(row, arabic)
            builder.check_row(exported, canonical)
            require(runtime == current['runtime'][ref], 'Stale generated runtime: ' + ref)
            require(exported == current['expanded'][ref], 'Stale generated expanded export: ' + ref)
            layers['source'][ref], layers['runtime'][ref], layers['expanded'][ref] = authored, runtime, exported
    require(all(list(rows) == REFS for rows in layers.values()), 'All 202 scoped ayahs are required')
    return layers, canonical


def check_changes(document, before, current):
    require(isinstance(document, dict)
            and set(document) == {'schemaVersion', 'baselineCommit', 'changes'}
            and document['schemaVersion'] == 1 and document['baselineCommit'] == BASELINE,
            'Reviewed before/after ledger identity differs')
    changes = document['changes']
    actual = [ref for ref in REFS if before[ref] != current[ref]]
    require(isinstance(changes, list) and changes
            and all(isinstance(item, dict) for item in changes)
            and len(changes) == len(actual)
            and {item.get('ref') for item in changes} == set(actual),
            'Missing, duplicated, or unreviewed changed ayah')
    for item in changes:
        require(set(item) == {'ref', 'before', 'after', 'reasons'}, 'Accepted change schema differs')
        ref = item['ref']
        require(ref in REF_SET and item['before'] == before[ref] and item['after'] == current[ref]
                and item['before'] != item['after'], 'Exact reviewed before/after row differs: ' + ref)
        require(isinstance(item['reasons'], list) and item['reasons']
                and all(isinstance(reason, str) and reason.strip() for reason in item['reasons']),
                'Accepted correction lacks a concrete reason: ' + ref)
    return changes


def verify_changes(layers, root=ROOT):
    old = baseline_layers(root)
    changes = check_changes(read_json(safe_bytes(root, DIRECTORY + '/changes.json')),
                            old['source'], layers['source'])
    changed = {item['ref'] for item in changes}
    generated = {}
    for kind in ('runtime', 'expanded'):
        refs = [ref for ref in REFS if layers[kind][ref] != old[kind][ref]]
        require(set(refs) <= changed, 'Generated change lacks an authored correction: ' + kind)
        generated[kind] = len(refs)
    changed_cards = 0
    for ref in REFS:
        cards_before = {token['id']: tuple(token[key] for key in
                        ('baseMeaning', 'contextMeaning', 'teacherNote'))
                        for clause in old['expanded'][ref]['clauses'] for token in clause['arTokens']}
        cards_after = {token['id']: tuple(token[key] for key in
                       ('baseMeaning', 'contextMeaning', 'teacherNote'))
                       for clause in layers['expanded'][ref]['clauses'] for token in clause['arTokens']}
        require(set(cards_before) == set(cards_after), 'Changed effective card inventory differs: ' + ref)
        changed_cards += sum(cards_before[key] != cards_after[key] for key in cards_before)
    result = {
        'changedSourceRows': len(changes), 'changedRuntimeRows': generated['runtime'],
        'changedExpandedRows': generated['expanded'],
        'changedParagraphs': sum(item['before']['fullAyahEasy'] != item['after']['fullAyahEasy']
                                 for item in changes),
        'changedEffectiveWordCards': changed_cards,
    }
    require(result == {'changedSourceRows': 66, 'changedRuntimeRows': 66,
                       'changedExpandedRows': 66, 'changedParagraphs': 23,
                       'changedEffectiveWordCards': 105}, 'Accepted correction measurements differ')
    return old['source'], result


def clause_range(clause):
    if 'arTokens' in clause:
        return [clause['startWord'], clause['endWord']]
    return [clause['links'][0][0], clause['links'][-1][1]]


def verify_clause(row, case):
    require({'ref', 'ranges'} <= set(case) <= {'ref', 'ranges', 'noteCases'}
            and isinstance(case['ranges'], list) and case['ranges'],
            'Independent clause fixture schema differs')
    require(all(isinstance(pair, list) and len(pair) == 2
                and all(type(word) is int and word > 0 for word in pair)
                and pair[0] <= pair[1] for pair in case['ranges']),
            'Independent clause ranges are invalid')
    require([clause_range(clause) for clause in row['clauses']] == case['ranges'],
            'Exact independently reviewed clause boundaries differ: ' + case['ref'])
    notes = case.get('noteCases', [])
    require(isinstance(notes, list), 'Clause-note expectations must be a list')
    for note in notes:
        require(set(note) == {'start', 'end', 'contains'} and isinstance(note['contains'], str)
                and note['contains'].strip(), 'Independent clause-note case schema differs')
        matches = [clause for clause in row['clauses']
                   if clause_range(clause) == [note['start'], note['end']]]
        require(len(matches) == 1, 'Clause-note expectation lacks its exact clause')
        # The export intentionally has no clause-note field. Its boundaries are
        # asserted here and its complete byte-equivalent compilation above.
        if 'arTokens' not in matches[0]:
            require(note['contains'] in matches[0]['note'],
                    'Independent clause-note excerpt differs: ' + case['ref'])


def verify_identities(layers, canonical):
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete scoped layer coverage differs')
    clauses = shared = targets = body = 0
    for ref in REFS:
        words, runtime = canonical[ref], layers['runtime'][ref]
        require(runtime['wordCount'] == len(words), 'Canonical Arabic body count differs: ' + ref)
        body += len(words)
        for kind in ('source', 'runtime'):
            row = layers[kind][ref]
            positions = [word for c in row['clauses'] for first, last, *_ in c['links']
                         for word in range(first, last + 1)]
            require(positions == list(range(1, len(words) + 1))
                    and all(link[0] == link[1] for c in row['clauses'] for link in c['links']),
                    'Missing, grouped, or duplicate canonical Arabic identity: ' + ref)
            visible = set()
            for first, last, primary, owners, _, _ in owned_ranges(row):
                if any(lexical(character) for character in row['fullAyahEasy'][first:last]):
                    require(len(primary) <= 1, 'Hindi target has a grouped reverse owner: ' + ref)
                    visible.update(owners)
            require(visible == set(positions), 'Invisible or unrecognized Arabic word: ' + ref)
        exported = [word for clause in layers['expanded'][ref]['clauses'] for word in clause['arTokens']]
        require([word['id'] for word in exported] == [f'w{n}' for n in range(1, len(words) + 1)]
                and [word['text'] for word in exported] == words,
                'Canonical Arabic export identity differs: ' + ref)
        for position, token in enumerate(exported, 1):
            card = learning_card(runtime, position)
            require(all(isinstance(card[key], str) and card[key].strip()
                        for key in ('base', 'context', 'teacher', 'clauseNote')),
                    'Incomplete individual word explanation: ' + ref)
            require(tuple(card[key] for key in ('base', 'context', 'teacher')) ==
                    tuple(token[key] for key in ('baseMeaning', 'contextMeaning', 'teacherNote')),
                    'Runtime/export individual card differs: ' + ref)
        clauses += len(runtime['clauses'])
        for clause in runtime['clauses']:
            for part in clause['hindi']:
                if part[0] and runs(part[1]):
                    targets += runs(part[1])
                    shared += len(part) == 3 and isinstance(part[2], list) and bool(part[2])
    require(body == SCOPE['arabicBodyWords'], 'Every one of 2,641 Arabic body word cards is required')
    require((clauses, targets, shared) == (398, 5463, 85),
            'Reviewed runtime clause, Hindi target or shared-span measurements differ')
    return {'ayahs': len(REFS), 'arabicBodyWords': body, 'openingWords': SCOPE['openingWords'],
            'runtimeClauses': clauses,
            'authoredClauses': sum(len(row['clauses']) for row in layers['source'].values()),
            'localHindiBodyTargets': targets, 'sharedHindiSpans': shared}


def verify_nonlocal(layers, canonical):
    for kind in KINDS:
        continued = []
        for ref, row in layers[kind].items():
            for first, last, primary, owners, part, _ in owned_ranges(row):
                fragment = row['fullAyahEasy'][first:last]
                if primary or not any(lexical(character) for character in fragment):
                    continue
                require(not owners, 'Continued Hindi unexpectedly has local shared owners')
                identity = part.get('continuedFrom') if isinstance(part, dict) else (
                    part[2] if len(part) == 3 else None)
                require(isinstance(identity, str), 'Unexpected ownerless supplied Hindi: ' + ref)
                match = re.fullmatch(r'Q:(\d+):(\d+):W:([1-9]\d*)', identity)
                require(match is not None, 'Invalid continued word identity')
                surah, ayah, word = map(int, match.groups())
                origin = f'{surah}:{ayah}'
                require(origin in canonical and origin in REF_SET and word <= len(canonical[origin])
                        and surah == int(ref.split(':')[0]) and ayah < int(ref.split(':')[1]),
                        'Continuation does not identify an exact earlier canonical word')
                continued.append((ref, fragment.strip(), identity))
        require(continued == CONTINUATIONS, 'Exact retained 23:20 continued-verb identity differs: ' + kind)
    return {'continuedHindiFragments': 1, 'continuedHindiTargets': runs(CONTINUATIONS[0][1]),
            'neutralHindiFragments': 0}


def verify_fixture(kind, layers, case):
    ref = case.get('ref')
    require(ref in REF_SET, 'Independent semantic fixture falls outside Para 18')
    if kind == 'card':
        verify_card(layers['runtime'][ref], case)
    elif kind == 'clause':
        for layer in ('runtime', 'expanded'):
            verify_clause(layers[layer][ref], case)
    else:
        check = {'literal': verify_literal, 'reverse': verify_reverse, 'text': verify_text}[kind]
        for layer in KINDS:
            check(layers[layer][ref], case)


def verify_semantics(layers, canonical, root=ROOT):
    result = verify_identities(layers, canonical)
    result.update(verify_nonlocal(layers, canonical))
    counts, texts = {}, set()
    old = baseline_layers(root)
    for kind in FIXTURE_KINDS:
        cases = read_json(safe_bytes(root, DIRECTORY + f'/native-{kind}-cases.json'))
        require(isinstance(cases, list) and len(cases) == FIXTURE_COUNTS[kind]
                and all(isinstance(case, dict) for case in cases),
                'Independent case inventory is empty or malformed: ' + kind)
        require(len({row_sha(case) for case in cases}) == len(cases),
                'Duplicate independent semantic case: ' + kind)
        for case in cases:
            verify_fixture(kind, layers, case)
        counts[kind] = len(cases)
        if kind == 'card':
            changed = set()
            for ref in REFS:
                old_cards = {word['id']: word for clause in old['expanded'][ref]['clauses']
                             for word in clause['arTokens']}
                for clause in layers['expanded'][ref]['clauses']:
                    for word in clause['arTokens']:
                        if any(word[key] != old_cards[word['id']][key] for key in
                               ('baseMeaning', 'contextMeaning', 'teacherNote')):
                            changed.add((ref, int(word['id'][1:])))
            require({(case['ref'], case['word']) for case in cases} == changed,
                    'Every changed effective word card needs an independent exact card expectation')
        if kind == 'text':
            texts = {case['ref'] for case in cases}
    changes = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))['changes']
    require({item['ref'] for item in changes
             if item['before']['fullAyahEasy'] != item['after']['fullAyahEasy']} == texts,
            'A changed paragraph lacks an independent exact full-text expectation')
    result['independentCases'] = counts
    return result


def verify_metadata(measurements, root=ROOT):
    expected = {
        'juzRange': [18, 18], 'firstRef': SCOPE['firstRef'], 'lastRef': SCOPE['lastRef'],
        'ayahCount': measurements['ayahs'], 'wordCount': measurements['arabicBodyWords'],
        'openingWordCount': measurements['openingWords'],
        'changedAyahCount': measurements['changedSourceRows'],
        'changedExpandedAyahCount': measurements['changedExpandedRows'],
        'changedMainParagraphCount': measurements['changedParagraphs'],
        'changedEffectiveWordCardCount': measurements['changedEffectiveWordCards'],
        'compiledClauseCount': measurements['runtimeClauses'],
        'sharedHindiFragmentCount': measurements['sharedHindiSpans'],
        'runtimeWordCardsComparedToReviewedExport': measurements['arabicBodyWords'],
        'previousAyahContinuationFragments': measurements['continuedHindiFragments'],
        'remainingGroupedArabicLinks': 0, 'readingBaselineCommit': BASELINE,
        'automatedSemanticReadingUsed': False, 'humanScholarReviewPerformed': False,
        'physicalDeviceTestPerformed': False, 'fullNativeCiRequiredBeforeMerge': True,
        'nativeFocusedWidths': [360, 510], 'nativeHindiLayouts': ['collapsed', 'expanded'],
    }
    audits = []
    for path in ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'):
        audit = read_json(safe_bytes(root, path)).get('latestAudit')
        require(isinstance(audit, dict)
                and all(key in audit and audit[key] == value and type(audit[key]) is type(value)
                        for key, value in expected.items()),
                'Published audit metadata differs from measured review coverage: ' + path)
        audits.append(audit)
    require(audits[0] == audits[1], 'Export/runtime review metadata differs')
    return {'measuredAuditManifests': len(audits)}


# Original ledgers have different honest reporting granularity. In particular,
# two record a unique observation per ayah without claiming row hashes, and the
# independent Nur pass explicitly qualifies unchanged tautological-note reading.
# Preserve those statements; neither fill missing claims nor rewrite old hashes.
READINGS = (
    ('primary-23-1-60.json', 'primary', 'audit_muminun_early', REFS[:60],
     'readingLedger', 'observation', None, None),
    ('independent-23-1-60.json', 'independent', 'audit_muminun_late', REFS[:60],
     'verses', 'observation', 'arabicWordsRead', 'runtimeClausesRead'),
    ('primary-23-61-118.json', 'primary', 'audit_muminun_late', REFS[60:118],
     'verses', 'observation', 'arabicWordsRead', 'runtimeClausesRead'),
    ('independent-23-61-118.json', 'independent', 'audit_nur', REFS[60:118],
     'verses', 'manualRead', 'arabicWords', 'runtimeClauses'),
    ('primary-24.json', 'primary', 'audit_nur', REFS[118:182],
     'verses', 'manualRead', 'arabicWordCount', 'clauseCount'),
    ('independent-24.json', 'independent', 'root', REFS[118:182],
     'verses', 'observation', 'arabicWordsRead', 'runtimeClausesRead'),
    ('primary-25.json', 'primary', 'root', REFS[182:],
     'verses', 'observation', 'arabicWordsRead', 'runtimeClausesRead'),
    ('independent-25.json', 'independent', 'audit_muminun_early', REFS[182:],
     'readingLedger', 'observation', None, None),
)


def read_time_rows(layers, root=ROOT):
    snapshots = {}
    for filename in ('read-time-rows.json', 'runtime-context-sync-stages.json'):
        entries = read_json(safe_bytes(root, DIRECTORY + '/readings/' + filename))
        require(isinstance(entries, list) and entries, 'Retained read-time rows are missing')
        for item in entries:
            require(set(item) == {'ref', 'reviewer', 'stage', 'source'} and item['ref'] in REF_SET
                    and isinstance(item['reviewer'], str) and item['reviewer'].strip()
                    and isinstance(item['stage'], str) and item['stage'].strip()
                    and isinstance(item['source'], dict) and item['source'].get('ref') == item['ref'],
                    'Retained read-time row provenance is malformed')
            ref, source = item['ref'], item['source']
            require(source != layers['source'][ref], 'Read-time stage is merely the current row')
            identity = (ref, row_sha(source))
            require(identity not in snapshots, 'Duplicate retained read-time source identity')
            if filename == 'runtime-context-sync-stages.json':
                successor = copy.deepcopy(source)
                for clause in successor['clauses']:
                    for link in clause['links']:
                        custom = successor.get('wordMeanings', {}).get(str(link[0]), {})
                        if link[0] == link[1] and 'contextMeaning' in custom:
                            link[2] = custom['contextMeaning']
                require(successor == layers['source'][ref],
                        'A context-sync stage includes another unrecorded source change: ' + ref)
            snapshots[identity] = item
    return snapshots


def check_generic_note_completion(receipt, expanded, input_bytes):
    """Bind the separately performed full-note completion to its exact input.

    The earlier Nur receipt covered base/context meanings and nontrivial notes.
    This later receipt records the previously omitted full generated note text;
    it does not increase the number of independent ayah readings. The recorded
    file and row hashes bind every exact note string and Arabic word identity.
    """
    require(isinstance(receipt, dict) and set(receipt) == {
                'scope', 'reviewer', 'reviewDate', 'stage', 'method', 'inputPath',
                'inputSha256', 'verseCount', 'genericNoteCount', 'result', 'verses'}
            and receipt['scope'] == '24:1–64' and receipt['reviewer'] == 'audit_nur'
            and receipt['reviewDate'] == '2026-12-09'
            and receipt['inputPath'] == 'data/easy-hindi/024.json'
            and receipt['verseCount'] == 64 and receipt['genericNoteCount'] == 651
            and all(isinstance(receipt[field], str) and receipt[field].strip()
                    for field in ('stage', 'method', 'result')),
            'Full generic-note completion provenance or coverage differs')
    require(receipt['inputSha256'] == sha(input_bytes),
            'Full generic-note completion input file is stale')
    refs = [f'24:{number}' for number in range(1, 65)]
    entries = receipt['verses']
    require(isinstance(entries, list) and all(isinstance(entry, dict) for entry in entries)
            and [entry.get('ref') for entry in entries] == refs,
            'Every Nur ayah must retain its generic-note completion entry')
    count = 0
    for entry in entries:
        require(set(entry) == {'ref', 'expandedRowSha256', 'genericNotesRead', 'count', 'observation'}
                and isinstance(entry['observation'], str) and entry['observation'].strip(),
                'Full generic-note completion entry schema differs')
        ref, row = entry['ref'], expanded[entry['ref']]
        require(entry['expandedRowSha256'] == row_sha(row),
                'Full generic-note completion expanded row is stale: ' + ref)
        expected = [
            {'word': int(word['id'][1:]), 'arabic': word['text'], 'teacherNote': word['teacherNote']}
            for clause in row['clauses'] for word in clause['arTokens']
            if word['teacherNote'].startswith('यहाँ इस शब्द का मतलब है:')
        ]
        # This is the author's exact selector, without requiring a trailing space.
        # Compare the complete ordered set, not merely a count or a context gloss.
        require(isinstance(entry['genericNotesRead'], list)
                and entry['genericNotesRead'] == expected
                and type(entry['count']) is int and entry['count'] == len(expected),
                'Full generic-note completion is missing, duplicated, or has stale identity/text: ' + ref)
        count += len(expected)
    require(count == receipt['genericNoteCount'], 'Complete generated-note total differs')
    return {'genericNoteCompletionReceipts': 1, 'genericNoteCompletionAyahs': len(refs),
            'completedFullGenericTeacherNotes': count}


def verify_generic_note_completion(layers, root=ROOT):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/readings/primary-24-generic-note-completion.json'))
    return check_generic_note_completion(receipt, layers['expanded'],
                                         safe_bytes(root, 'data/easy-hindi/024.json'))


def verify_readings(layers, canonical, before, root=ROOT):
    old = baseline_layers(root)
    require(before == old['source'], 'Reading predecessor is not the authenticated baseline')
    snapshots, used = read_time_rows(layers, root), set()
    coverage = {'primary': {}, 'independent': {}}
    recorded_hashes = 0
    for filename, role, reviewer, refs, collection, observation, word_field, clause_field in READINGS:
        receipt = read_json(safe_bytes(root, DIRECTORY + '/readings/' + filename))
        require(isinstance(receipt, dict) and collection in receipt
                and isinstance(receipt[collection], list)
                and all(isinstance(row, dict) for row in receipt[collection])
                and [row.get('ref') for row in receipt[collection]] == refs,
                'Every recorded ayah is required in its actual reading ledger: ' + filename)
        method = receipt.get('method', receipt.get('reviewType', ''))
        require(isinstance(method, str) and method.strip(), 'Missing original reading method: ' + filename)
        if 'reviewer' in receipt:
            require(receipt['reviewer'].removeprefix('/root/') == reviewer,
                    'Original reading reviewer differs: ' + filename)
        if 'role' in receipt:
            require(receipt['role'] == role, 'Original reading role differs: ' + filename)
        if 'baselineCommit' in receipt:
            require(receipt['baselineCommit'] == BASELINE, 'Original reading baseline differs')
        for row in receipt[collection]:
            ref = row['ref']
            require(ref not in coverage[role], 'Duplicate per-pass manual reading: ' + ref)
            coverage[role][ref] = reviewer
            require(isinstance(row.get(observation), str) and row[observation].strip(),
                    'Missing original per-ayah reading observation: ' + filename + ' ' + ref)
            if word_field:
                require(row.get(word_field) == len(canonical[ref]),
                        'Recorded canonical word coverage differs: ' + ref)
            if clause_field:
                require(row.get(clause_field) == len(old['runtime'][ref]['clauses']),
                        'Recorded read-time clause coverage differs: ' + filename + ' ' + ref)
            required_hashes = ({'sourceSha256', 'canonicalSha256'} if filename == 'primary-24.json'
                               else {'sourceBeforeSha256', 'runtimeBeforeSha256', 'proposedAfterSha256'}
                               if filename == 'independent-23-61-118.json'
                               else {'sourceRowBeforeSha256', 'proposedRowSha256'}
                               if collection == 'verses' else set())
            require(required_hashes <= set(row), 'An original reading identity was removed: ' + ref)
            for field in ('fullParagraphRead', 'everyWordBaseContextAndNoteRead',
                          'bothDirectionalOwnershipTraced', 'clauseAndDialogueScopeRead'):
                if field in row:
                    require(row[field] is True, 'Original explicit reading claim was removed: ' + ref)
            hash_sources = {
                'sourceRowBeforeSha256': before[ref], 'sourceBeforeSha256': before[ref],
                'sourceSha256': before[ref],
                # The Nur author confirmed this original field name denotes the
                # expanded data/easy-hindi row actually read, not the app pack.
                # Preserve the original field/hash and validate its real input.
                'runtimeBeforeSha256': old['expanded'][ref],
                'canonicalSha256': old['expanded'][ref],
            }
            for field, source in hash_sources.items():
                if field in row:
                    require(row[field] == row_sha(source),
                            'Recorded predecessor reading identity differs: ' + filename + ' ' + ref)
                    recorded_hashes += 1
            for field in ('proposedRowSha256', 'proposedAfterSha256'):
                if field not in row:
                    continue
                digest = row[field]
                require(isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest),
                        'Recorded proposed source identity is invalid')
                identity = (ref, digest)
                require(digest == row_sha(layers['source'][ref]) or identity in snapshots,
                        'Recorded proposed reading is neither final nor retained read-time source: '
                        + filename + ' ' + ref)
                if identity in snapshots:
                    used.add(identity)
                recorded_hashes += 1
            # Only receipts that actually claim these baseline quantities are
            # checked. Missing fields are not filled with invented reread data.
            if 'hindiTokenCount' in row:
                require(row['hindiTokenCount'] == sum(len(c['hiTokens'])
                        for c in old['expanded'][ref]['clauses']), 'Read-time Hindi span count differs')
            if 'sharedTokenCount' in row:
                require(row['sharedTokenCount'] == sum(bool(t.get('sharedWordIds'))
                        for c in old['expanded'][ref]['clauses'] for t in c['hiTokens']),
                        'Read-time shared span count differs')
        word_total = sum(len(canonical[ref]) for ref in refs)
        clause_total = sum(len(old['runtime'][ref]['clauses']) for ref in refs)
        for field in ('verseCount', 'reviewedVerses'):
            if field in receipt:
                require(receipt[field] == len(refs), 'Original reading ayah total differs: ' + filename)
        for field in ('arabicWordCardCount', 'reviewedArabicWords', 'arabicWordsRead'):
            if field in receipt:
                require(receipt[field] == word_total, 'Original reading word total differs: ' + filename)
        for field in ('compiledClauseCount', 'baselineRuntimeClauseCount',
                      'runtimeClausesBefore', 'baselineClauseCount'):
            if field in receipt:
                require(receipt[field] == clause_total, 'Original reading clause total differs: ' + filename)
        if 'counts' in receipt:
            counts = receipt['counts']
            require(counts.get('verses') == len(refs) and counts.get('arabicWords') == word_total
                    and counts.get('clauses') == clause_total,
                    'Original grouped reading coverage differs: ' + filename)
    require(all(set(rows) == REF_SET for rows in coverage.values()),
            'Both manual reading passes must cover all 202 ayahs')
    require(all(coverage['primary'][ref] != coverage['independent'][ref] for ref in REFS),
            'The two actual readers must differ for each ayah')
    require(used == set(snapshots), 'An archived read-time source is not cited by any original reading')
    return {'readingLedgers': len(READINGS), 'recordedPrimaryReadAyahs': len(REFS),
            'recordedIndependentReadAyahs': len(REFS), 'checkedRecordedRowHashes': recorded_hashes,
            'retainedReadTimeSourceRows': len(snapshots),
            **verify_generic_note_completion(layers, root)}


def assertion_successor(before, after):
    require(isinstance(before, dict) and isinstance(after, dict) and before != after
            and before.get('ref') == after.get('ref') and set(before) <= set(after),
            'A historical successor drops its identity or assertion type')
    if 'word' in before:
        require(before['word'] == after['word'], 'A historical successor changes its Arabic word')
    for field in ('reverse', 'noteCases', 'noteContains'):
        if isinstance(before.get(field), list):
            require(isinstance(after.get(field), list) and len(after[field]) >= len(before[field]),
                    'A historical successor drops inherited ' + field + ' assertions')


def inherited_legacy(root=ROOT):
    raw = safe_bytes(root, HISTORICAL)
    require(raw == original(HISTORICAL, root), 'Immutable historical fixture bytes were edited')
    cases = read_json(raw)
    require(isinstance(cases, list) and len(cases) == HISTORICAL_COUNT,
            'All 1,527 inherited Para 17–20 cases are required')
    counts = {}
    for para in (20, 19):
        path = f'docs/easy-hindi-reviews/juz-{para}-fresh-reread-2026-12-09/native-fixture-transitions.json'
        transition_raw = safe_bytes(root, path)
        require(transition_raw == original(path, root), 'An accepted earlier fixture overlay changed')
        contract = read_json(transition_raw)
        require(contract['path'] == HISTORICAL and contract['sourceSha256'] == sha(raw)
                and contract['caseCount'] == len(cases), 'Inherited fixture overlay identity differs')
        seen = set()
        for item in contract['transitions']:
            index = item['index']
            require(type(index) is int and 0 <= index < len(cases) and index not in seen
                    and item['before'] == cases[index] and isinstance(item['reason'], str)
                    and item['reason'].strip(), 'Inherited exact fixture predecessor differs')
            assertion_successor(item['before'], item['after'])
            cases[index] = item['after']
            seen.add(index)
        require(len(seen) == {20: 29, 19: 27}[para], 'Inherited fixture transition count differs')
        counts[str(para)] = len(seen)
    return cases, counts


def apply_fixture_transitions(inputs, document, raw_files):
    """Apply only exact reviewed successors, preserving every old case and type."""
    require(isinstance(document, dict)
            and set(document) == {'schemaVersion', 'baselineCommit', 'appliesAfter', 'files', 'transitions'}
            and document['schemaVersion'] == 1
            and document['baselineCommit'] == BASELINE
            and document['appliesAfter'] == {
                'reviewedCases': 'juz-23-fresh-reread-2026-12-09/inherited-fixture-transitions.json',
                'historical': 'juz-19-fresh-reread-2026-12-09/native-fixture-transitions.json'},
            'Para 18 historical transition contract differs')
    files, transitions = document['files'], document['transitions']
    require(isinstance(files, dict) and files and set(files) <= set(inputs)
            and isinstance(transitions, list) and transitions,
            'Historical transition inventory is missing or outside its reviewed files')
    for path, identity in files.items():
        require(set(identity) == {'sourceSha256', 'caseCount'}
                and identity['sourceSha256'] == sha(raw_files[path])
                and identity['caseCount'] == len(inputs[path]),
                'Immutable historical fixture digest or count differs: ' + path)
    result, seen, touched = copy.deepcopy(inputs), set(), set()
    for item in transitions:
        require(isinstance(item, dict) and set(item) == {'path', 'index', 'before', 'after', 'reason'},
                'Historical successor schema differs')
        path, index = item['path'], item['index']
        require(path in files and type(index) is int and 0 <= index < len(inputs[path])
                and (path, index) not in seen, 'Historical successor index is invalid or duplicated')
        require(item['before'] == inputs[path][index] and item['before'].get('ref') in REF_SET
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Historical successor lacks its exact scoped predecessor or reason')
        assertion_successor(item['before'], item['after'])
        result[path][index] = item['after']
        seen.add((path, index))
        touched.add(path)
    require(touched == set(files), 'A recorded historical fixture has no explained successor')
    require(all(len(result[path]) == len(inputs[path]) for path in inputs),
            'Historical fixture cases were added or removed')
    return result, len(seen)


def verify_historical_fixtures(layers=None, root=ROOT):
    if layers is None:
        layers, _ = compile_layers(root)
    historical, inherited_counts = inherited_legacy(root)
    inputs, raw_files = {HISTORICAL: historical}, {HISTORICAL: safe_bytes(root, HISTORICAL)}
    for path, kind in OLD_FIXTURES.items():
        raw = safe_bytes(root, path)
        require(raw == original(path, root), 'Immutable old Para 18 fixture bytes were edited: ' + path)
        rows = read_json(raw)
        require(isinstance(rows, list) and len(rows) == OLD_FIXTURE_COUNTS[kind],
                'Every old Para 18 fixture must remain present: ' + kind)
        inputs[path], raw_files[path] = rows, raw
    contract = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    cases, changed_count = apply_fixture_transitions(inputs, contract, raw_files)
    runtime = {}
    for surah in range(21, 30):
        pack = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        runtime.update({f'{surah}:{number}': row for number, row in pack['verses'].items()})
    reverse = sum(verify_historical_case(runtime[case['ref']], case) for case in cases[HISTORICAL])
    retained = {}
    for path, kind in OLD_FIXTURES.items():
        for case in cases[path]:
            verify_fixture(kind, layers, case)
        retained[kind] = len(cases[path])
    return {'retainedPara17To20FixtureCases': len(cases[HISTORICAL]),
            'retainedPara17To20ExplicitReverseCases': reverse,
            'retainedOldPara18Cases': retained,
            'inheritedPara20And19Transitions': inherited_counts,
            'explainedPara18FixtureTransitions': changed_count}


def verify(root: Path = ROOT):
    """Public entry point for the publication integrator; raises on any failure."""
    layers, canonical = compile_layers(root)
    before, result = verify_changes(layers, root)
    result.update(verify_semantics(layers, canonical, root))
    result.update(verify_readings(layers, canonical, before, root))
    result.update(verify_historical_fixtures(layers, root))
    result.update(verify_metadata(result, root))
    return {'baselineCommit': BASELINE, 'scope': SCOPE, **result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='repository checkout to verify')
    args = parser.parse_args()
    print(json.dumps(verify(args.root), ensure_ascii=False, indent=2))
