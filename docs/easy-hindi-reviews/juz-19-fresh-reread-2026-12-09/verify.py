#!/usr/bin/env python3
"""Check the independently read Para 19 content and its exact semantic oracles.

This is a regression/publication check, not a substitute for the recorded manual
Arabic/Hindi readings. Expected meanings and target pieces are authored fixtures;
none is inferred from the live selection being checked. The optional seal proposal
only binds already reviewed inputs and never writes or approves its own receipt.
The surrounding accepted-main publication boundary belongs to integration.py.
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
BASELINE = 'c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e'
BASELINE_TREE = 'd921d26b4db2054fe70476e4f8f290fd31e11c5b'
REFS = ([f'25:{v}' for v in range(21, 78)] + [f'26:{v}' for v in range(1, 228)]
        + [f'27:{v}' for v in range(1, 56)])
REF_SET = set(REFS)
SURAHS = (25, 26, 27)
COUNTS = {25: 77, 26: 227, 27: 93}
SCOPE = {'firstRef': '25:21', 'lastRef': '27:55', 'ayahs': 339,
         'arabicBodyWords': 2611, 'openingWords': 8}
CHANGED_REFS = ('25:23,25:27,25:28,25:31,25:35,25:37,25:38,25:39,25:42,25:43,'
                '25:44,25:45,25:49,25:51,25:55,25:56,25:58,25:59,25:62,25:63,'
                '25:64,25:65,25:66,25:67,25:68,25:69,25:71,25:72,25:73,25:74,'
                '25:75,25:76,26:10,26:35,26:44,26:49,26:51,26:79,26:97,26:101,'
                '26:110,26:135,26:136,26:137,26:182,26:183,26:201,26:204,'
                '26:207,26:212,26:215,26:216,26:220,26:227,27:1,27:6,27:7,27:10,27:14,'
                '27:15,27:16,27:17,27:19,27:20,27:21,27:23,27:29,27:30,27:33,27:35,'
                '27:40,27:42,27:44,27:45,27:46,27:49,27:51,27:54,27:55').split(',')
PARAGRAPH_REFS = ('25:38,25:45,25:58,25:63,25:68,25:69,26:51,26:97,26:101,'
                  '26:110,26:215,27:17,27:19,27:33').split(',')
FOLLOWUP_REFS = ('25:63,25:64,25:65,25:67,25:68,25:72,25:73,25:74,25:75,'
                 '26:51,26:97,26:110,26:215,26:227,27:19,27:33,27:49').split(',')
RECONCILED_REFS = ('25:31,25:39,25:55,25:56,25:63,25:64,25:65,25:66,25:67,25:68,'
                   '25:72,25:73,25:74,25:75,25:76,26:44,26:49,26:51,26:79,26:97,'
                   '26:101,26:110,26:136,26:137,26:183,26:215,26:220,26:227,'
                   '27:10,27:16,27:19,27:29,27:33,27:42,27:49').split(',')
FIXTURE_COUNTS = {'literal': 110, 'reverse': 121, 'card': 114, 'neutral': 3, 'text': 14}
READING_FILES = (
    'furqan-reading.json', 'furqan-independent-reading.json',
    'shuara-first-reading.json', 'shuara-first-independent-reading.json',
    'shuara-second-reading.json', 'shuara-second-independent-reading.json',
    'naml-reading.json', 'naml-independent-reading.json',
)
CANONICAL = 'source-vault/tanzil/quran-uthmani.txt'
HISTORICAL = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
HISTORICAL_SHA256 = '80d869badd499edd427c1063041e25d5810f2a0e8cad5ed689b683598d788f0a'
OLD20_TRANSITIONS = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/native-fixture-transitions.json'
OLD20_TRANSITIONS_SHA256 = '782be90da951e6cf9525826c10be4dece11d9428122e7a13ae30059cf140a5ab'
NEW19_TRANSITIONS_SHA256 = '34a69b7b2d121e6abe480d7d3808c953d3cd94a5f2288dff3a8e9bb50a156dde'
PARA20_REFS = ({f'27:{v}' for v in range(56, 94)} | {f'28:{v}' for v in range(1, 89)}
               | {f'29:{v}' for v in range(1, 46)})
# These five earlier-ayah identities were read, retained, and checked explicitly.
CONTINUATIONS = [
    ('26:30', 'मुझे क़ैद करोगे', 'Q:26:29:W:6'),
    ('26:58', 'से', 'Q:26:57:W:2'),
    ('26:134', 'से', 'Q:26:133:W:2'),
    ('26:148', 'में,', 'Q:26:147:W:1'),
    ('26:219', 'देखता है।', 'Q:26:218:W:2'),
]
NEUTRAL = [('26:10', 'याद करो'), ('27:7', 'याद करो'), ('27:54', 'याद करो,')]
SEALED_FILES = tuple(DIRECTORY + '/' + name for name in (
    'changes.json', 'pr180-followup-changes.json', 'pr180-reconciliation-reading.json',
    *READING_FILES, *(f'native-{kind}-cases.json' for kind in FIXTURE_COUNTS),
    'native-fixture-transitions.json', 'verify.py', 'test_verification.py',
)) + ('tools/build_easy_hindi.py', 'tools/easy_hindi_clauses.py',
      'tools/easy_hindi_notes.py', 'tools/validate_easy_hindi.py')
# Final integrator fills this only after accepting the complete stable receipt.
# Its own declaration is normalized to zero when the verifier file is sealed.
REVIEWED_INPUTS_SHA256 = '6f724c1878d633043337755a000bc5d4bfada36383a9e667972cfdc1a45e8a21'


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
        return module('para19_compiler_' + sha(str(root).encode())[:12],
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


def compile_layers(root: Path = ROOT):
    require(git('rev-parse', BASELINE + '^{tree}', root=root).decode().strip() == BASELINE_TREE,
            'Reviewed predecessor Git tree differs')
    require(safe_bytes(root, CANONICAL) == original(CANONICAL, root),
            'Canonical Arabic source differs from the reviewed predecessor')
    builder = load_builder(root)
    canonical = builder.canonical_words(Path(root))
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        refs = [f'{surah}:{n}' for n in range(1, COUNTS[surah] + 1)]
        source = inventory(read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json')),
                           refs, 'Authored')
        exports = inventory(read_json(safe_bytes(root, f'data/easy-hindi/{surah:03}.json')),
                            refs, 'Expanded')
        pack = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        require(set(pack) == {'format', 'surah', 'verses'} and pack['format'] == 2
                and pack['surah'] == surah and list(pack['verses']) == [r.split(':')[1] for r in refs],
                'Runtime complete canonical row inventory differs')
        for ref in refs:
            if ref not in REF_SET:
                continue
            authored, arabic = source[ref], canonical[ref]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            runtime = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                       'wordCount': len(arabic), 'clauses': [builder.runtime_clause(
                           clause, row.get('wordMeanings', {}), arabic) for clause in row['clauses']]}
            expanded = builder.expanded(row, arabic)
            builder.check_row(expanded, canonical)
            require(runtime == pack['verses'][ref.split(':')[1]], 'Stale generated runtime: ' + ref)
            require(expanded == exports[ref], 'Stale generated expanded export: ' + ref)
            for kind, value in (('source', authored), ('runtime', runtime), ('expanded', expanded)):
                layers[kind][ref] = value
    require(all(list(rows) == REFS for rows in layers.values()), 'All 339 scoped ayahs are required')
    return layers, canonical


def check_changes(changes, before, current):
    require(isinstance(changes, list) and [c.get('ref') for c in changes] == CHANGED_REFS,
            'Exactly the 79 accepted changed ayahs are required')
    for item in changes:
        require(set(item) == {'ref', 'before', 'after', 'reasons'}, 'Accepted change schema differs')
        ref = item['ref']
        require(ref in REF_SET and item['before'] != item['after']
                and item['before'] == before[ref] and item['after'] == current[ref],
                'Exact reviewed before/after source successor differs: ' + ref)
        require(isinstance(item['reasons'], list) and item['reasons']
                and all(isinstance(reason, str) and reason.strip() for reason in item['reasons']),
                'Changed ayah lacks a concrete review reason: ' + ref)
    require([ref for ref in REFS if before[ref] != current[ref]] == CHANGED_REFS,
            'Unreviewed scoped source change or reverted accepted correction')


def verify_changes(layers, root=ROOT):
    before = {}
    for surah in SURAHS:
        before.update({r['ref']: r for r in read_json(original(
            f'source-vault/easy-hindi/surah-{surah:03}.json', root)) if r['ref'] in REF_SET})
    changes = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    check_changes(changes, before, layers['source'])
    generated_changes = {}
    for kind, directory in (('runtime', 'app/src/main/assets/easy-hindi'), ('expanded', 'data/easy-hindi')):
        old = {}
        for surah in SURAHS:
            value = read_json(original(f'{directory}/{surah:03}.json', root))
            rows = ({f'{surah}:{n}': row for n, row in value['verses'].items()}
                    if kind == 'runtime' else {r['ref']: r for r in value})
            old.update({ref: row for ref, row in rows.items() if ref in REF_SET})
        changed = [ref for ref in REFS if old[ref] != layers[kind][ref]]
        require(changed == CHANGED_REFS, 'Reviewed generated change inventory differs: ' + kind)
        generated_changes[kind] = len(changed)
    # The original 26:227 clause-only correction did not affect its export.
    # Its later independently reviewed passive-verb owner fix now changes all
    # three layers, so no generated-row exception remains in the final review.
    return before, {'changedSourceRows': len(changes), 'changedRuntimeRows': generated_changes['runtime'],
                    'changedExpandedRows': generated_changes['expanded'],
                    'changedParagraphs': sum(c['before']['fullAyahEasy'] != c['after']['fullAyahEasy']
                                             for c in changes)}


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
    require(type(case['word']) is int and isinstance(case['pieces'], list) and case['pieces'],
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
    require(type(case['word']) is int, 'Reverse case needs an integer Arabic identity')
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


def verify_neutral(row, case):
    require(set(case) == {'ref', 'sourceFragment', 'anchor', 'text', 'startWord', 'endWord',
                          'seedWords', 'noteContains'}, 'Neutral case schema differs')
    require(case['seedWords'] == [1, 2] and case['startWord'] == 1
            and case['endWord'] == {'26:10': 8, '27:7': 7, '27:54': 8}.get(case['ref']),
            'Neutral clause boundary or neighboring state seeds differ')
    require(''.join(c for c in case['text'] if lexical(c)) ==
            ''.join(c for c in case['sourceFragment'] if lexical(c)), 'Neutral fixture omits supplied text')
    first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
    found = 0
    for left, right, primary, owners, part, clause in owned_ranges(row):
        for index in range(max(first, left), min(last, right)):
            if not lexical(row['fullAyahEasy'][index]):
                continue
            found += 1
            if isinstance(part, dict):
                require(not primary and not owners and 'continuedFrom' not in part
                        and part['text'].strip() == case['sourceFragment'],
                        'Supplied Hindi acquired a false local or continued Arabic owner')
            else:
                require(not primary and not owners and part[0] == 0 and len(part) == 2
                        and part[1].strip() == case['sourceFragment'],
                        'Supplied Hindi acquired a false local or continued Arabic owner')
                words = [word for link in clause['links'] for word in range(link[0], link[1] + 1)]
                require(words == list(range(case['startWord'], case['endWord'] + 1))
                        and case['noteContains'] in clause['note'], 'Supplied-Hindi clause explanation differs')
    require(found > 0, 'Neutral target is empty')


def verify_identities(layers, canonical):
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete scoped layer coverage differs')
    clauses = shared = targets = body = 0
    for ref in REFS:
        words = canonical[ref]
        runtime = layers['runtime'][ref]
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
            for first, last, _, owners, _, _ in owned_ranges(row):
                if any(lexical(character) for character in row['fullAyahEasy'][first:last]):
                    visible.update(owners)
            require(visible == set(positions), 'Invisible or unrecognized Arabic word: ' + ref)
        exported = [w for c in layers['expanded'][ref]['clauses'] for w in c['arTokens']]
        require([w['id'] for w in exported] == [f'w{n}' for n in range(1, len(words) + 1)]
                and [w['text'] for w in exported] == words, 'Canonical Arabic export identity differs: ' + ref)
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
    require(body == 2611, 'Every one of 2,611 Arabic body word cards is required')
    return {'ayahs': 339, 'arabicBodyWords': body, 'openingWords': 8, 'runtimeClauses': clauses,
            'authoredClauses': sum(len(r['clauses']) for r in layers['source'].values()),
            'localHindiBodyTargets': targets, 'sharedHindiSpans': shared}


def verify_nonlocal(layers, canonical):
    for kind in ('source', 'runtime', 'expanded'):
        neutral, continued = [], []
        for ref, row in layers[kind].items():
            for first, last, primary, owners, part, _ in owned_ranges(row):
                fragment = row['fullAyahEasy'][first:last]
                if primary or not any(lexical(c) for c in fragment):
                    continue
                require(not owners, 'Nonlocal Hindi unexpectedly has local shared owners')
                identity = part.get('continuedFrom') if isinstance(part, dict) else (part[2] if len(part) == 3 else None)
                if identity is None:
                    neutral.append((ref, fragment.strip()))
                else:
                    continued.append((ref, fragment.strip(), identity))
                    match = re.fullmatch(r'Q:(\d+):(\d+):W:([1-9]\d*)', identity)
                    require(match is not None, 'Invalid continued word identity')
                    surah, ayah, word = map(int, match.groups())
                    origin = f'{surah}:{ayah}'
                    require(origin in canonical and origin in REF_SET and word <= len(canonical[origin])
                            and surah == int(ref.split(':')[0]) and ayah < int(ref.split(':')[1]),
                            'Continuation does not identify an exact earlier canonical word')
        require(neutral == NEUTRAL, 'Exact three supplied-Hindi fragments differ: ' + kind)
        require(continued == CONTINUATIONS, 'Exact five retained continuation identities differ: ' + kind)
    return {'continuedHindiFragments': 5, 'continuedHindiTargets': sum(runs(p[1]) for p in CONTINUATIONS),
            'neutralHindiFragments': 3, 'neutralHindiTargets': sum(runs(p[1]) for p in NEUTRAL)}


def verify_semantics(layers, canonical, root=ROOT):
    result = verify_identities(layers, canonical)
    result.update(verify_nonlocal(layers, canonical))
    counts = {}
    for kind, count in FIXTURE_COUNTS.items():
        cases = read_json(safe_bytes(root, DIRECTORY + f'/native-{kind}-cases.json'))
        require(isinstance(cases, list) and len(cases) == count
                and all(c.get('ref') in REF_SET for c in cases), 'Independent case inventory differs: ' + kind)
        signatures = [row_sha(case) for case in cases]
        require(len(set(signatures)) == len(cases), 'Duplicate independent semantic case: ' + kind)
        if kind == 'text':
            require([case['ref'] for case in cases] == PARAGRAPH_REFS,
                    'All 14 changed paragraphs require exact independent text cases')
        for case in cases:
            if kind == 'card':
                verify_card(layers['runtime'][case['ref']], case)
            else:
                check = {'literal': verify_literal, 'reverse': verify_reverse,
                         'neutral': verify_neutral, 'text': verify_text}[kind]
                for layer in ('source', 'runtime', 'expanded'):
                    check(layers[layer][case['ref']], case)
        counts[kind] = len(cases)
    result['independentCases'] = counts
    return result


def verify_readings(layers, canonical, before, root=ROOT):
    groups = [REFS[:57], REFS[57:182], REFS[182:284], REFS[284:]]
    # Hash encodings and original/final phases are those actually used by the
    # separate readers. We preserve those statements instead of inventing a second
    # full generic-note reread that the two qualified receipts explicitly disclaim.
    configs = [
        ('entries', 'finding', 'sourceWords', None, None, None),
        ('ayahs', 'check', 'wordPositionsRead', 'authoredRowSha256', 'after', False),
        ('rows', 'semanticCheck', 'arabicWordsRead', 'sourceRowSha256', 'before', False),
        ('records', 'check', 'arabicWordsRead', None, None, None),
        ('ayahs', 'check', 'reviewedWordPositions', 'sourceRowSha256', 'before', False),
        ('entries', 'check', 'arabicWords', 'sourceRowSha256', 'after', True),
        ('entries', 'check', 'arabicWords', 'sourceRowSha256', 'after', True),
        ('rows', 'semanticCheck', 'arabicWordsRead', 'acceptedSourceRowSha256', 'after', False),
    ]
    readers = []
    for index, (filename, config) in enumerate(zip(READING_FILES, configs)):
        receipt = read_json(safe_bytes(root, DIRECTORY + '/' + filename))
        collection, observation, word_field, hash_field, phase, sorted_keys = config
        rows = receipt[collection]
        refs = groups[index // 2]
        require([row['ref'] for row in rows] == refs, 'Every recorded ayah is required: ' + filename)
        require(isinstance(receipt['reviewer'], str) and receipt['reviewer'].strip(), 'Missing reader identity')
        readers.append(receipt['reviewer'].removeprefix('/root/').removeprefix('/'))
        for row in rows:
            ref, n = row['ref'], len(canonical[row['ref']])
            require(isinstance(row[observation], str) and row[observation].strip(),
                    'Missing concrete per-ayah reading observation: ' + ref)
            expected = list(range(1, n + 1)) if word_field.endswith('Positions') or word_field == 'wordPositionsRead' else n
            require(row[word_field] == expected, 'Recorded word reading coverage differs: ' + ref)
            if hash_field:
                source = before[ref] if phase == 'before' else layers['source'][ref]
                require(row[hash_field] == row_sha(source, sort_keys=sorted_keys),
                        'Recorded reading input is stale: ' + filename + ' ' + ref)
            if 'acceptedSourceRowSha256' in row:
                require(row['acceptedSourceRowSha256'] == row_sha(layers['source'][ref], sort_keys=False),
                        'Recorded accepted successor reading is stale: ' + filename + ' ' + ref)
            if filename == 'naml-independent-reading.json':
                require(row['inputSourceRowSha256'] == row_sha(before[ref], sort_keys=False),
                        'Naml independent predecessor receipt differs: ' + ref)
        for count_field in ('ayahCount', 'reviewedAyahs'):
            if count_field in receipt:
                require(receipt[count_field] == len(refs), 'Recorded reading ayah total differs')
        for count_field in ('wordCardCount', 'bodyWordCount', 'reviewedWords'):
            if count_field in receipt:
                require(receipt[count_field] == sum(len(canonical[ref]) for ref in refs),
                        'Recorded reading word total differs')
    require(all(readers[i] != readers[i + 1] for i in range(0, 8, 2)), 'Independent readers must be distinct')
    return {'readingLedgers': 8, 'recordedPrimaryReadAyahs': 339, 'recordedIndependentReadAyahs': 339}


def check_reconciliation(followups, receipt, current):
    require(isinstance(followups, list) and [r.get('ref') for r in followups] == FOLLOWUP_REFS,
            'Exactly the 17 independently approved reconciliation successors are required')
    for item in followups:
        ref = item['ref']
        require(set(item) == {'ref', 'before', 'after', 'reasons'}
                and item['before']['ref'] == item['after']['ref'] == ref
                and item['before'] != item['after'] and item['after'] == current[ref]
                and isinstance(item['reasons'], list) and item['reasons']
                and all(isinstance(reason, str) and reason.strip() for reason in item['reasons']),
                'Exact reviewed reconciliation successor differs: ' + ref)
    require(receipt['reviewer'] == 'review_shuara_second'
            and receipt['olderHead'] == 'eeab9e9414ef7aecd43d8dc7033ef4f9930fb1fd'
            and receipt['oldRowsReviewed'] == 35 and receipt['acceptedIncrementalRows'] == 17
            and receipt['alreadyCoveredRows'] == 18 and receipt['newlyChangedReferences'] == 12
            and receipt['acceptedFinalChangedRows'] == 79 and receipt['acceptedFinalChangedParagraphs'] == 14,
            'Reconciled prior-review provenance or coverage differs')
    records = receipt['entries']
    require([row['ref'] for row in records] == RECONCILED_REFS
            and [row['oldChangeIndex'] for row in records] == list(range(35)),
            'Every one of the 35 older corrections needs a reconciliation decision')
    for row in records:
        ref = row['ref']
        decision = 'accepted_incremental_followup' if ref in FOLLOWUP_REFS else 'already_covered_retain_current'
        require(row['decision'] == decision and isinstance(row['check'], str) and row['check'].strip()
                and row['acceptedCurrentRowSha256'] == row_sha(current[ref]),
                'Recorded reconciliation reading is missing or stale: ' + ref)
    return {'priorReviewCorrectionsReconciled': 35, 'additionalCurrentPreservingRows': 17}


def verify_reconciliation(layers, root=ROOT):
    followups = read_json(safe_bytes(root, DIRECTORY + '/pr180-followup-changes.json'))
    receipt = read_json(safe_bytes(root, DIRECTORY + '/pr180-reconciliation-reading.json'))
    return check_reconciliation(followups, receipt, layers['source'])


def apply_historical_transitions(cases, contract, *, para):
    required = {'path', 'sourceSha256', 'caseCount', 'transitions'}
    if para == 19:
        required |= {'appliesAfter', 'inlineTransitions', 'inlineReview'}
    require(set(contract) == required and contract['path'] == HISTORICAL
            and contract['sourceSha256'] == HISTORICAL_SHA256 and contract['caseCount'] == len(cases) == 1527,
            'Historical fixture identity or inventory differs')
    allowed = REF_SET if para == 19 else PARA20_REFS
    require(para in (19, 20), 'Unreviewed historical transition scope')
    if para == 19:
        require(contract['appliesAfter'] == 'juz-20-fresh-reread-2026-12-09/native-fixture-transitions.json'
                and contract['inlineTransitions'] == [] and isinstance(contract['inlineReview'], str)
                and contract['inlineReview'].strip(), 'Historical predecessor/inline transition identity differs')
    result, changed = copy.deepcopy(cases), set()
    for item in contract['transitions']:
        require(set(item) == {'index', 'before', 'after', 'reason'}, 'Historical transition schema differs')
        index = item['index']
        require(type(index) is int and 0 <= index < len(cases) and index not in changed,
                'Historical successor index is invalid or duplicated')
        before, after = item['before'], item['after']
        require(before == cases[index] and before != after and before['ref'] in allowed
                and (before['ref'], before['word']) == (after['ref'], after['word'])
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Exact explained historical predecessor/successor differs')
        split_reverse = para == 19 and index == 597
        if split_reverse:
            require((before['ref'], before['word']) == ('25:45', 2)
                    and before.get('reverse') == [
                        {'anchor': 'ग़ौर किया कि', 'text': 'ग़ौर किया', 'word': 2}]
                    and after.get('reverse') == [
                        {'anchor': 'ग़ौर नहीं किया कि', 'text': 'ग़ौर', 'word': 2},
                        {'anchor': 'ग़ौर नहीं किया कि', 'text': 'किया', 'word': 2}],
                    'Reviewed discontinuous reverse split lost an original lexical run')
        require(set(before) == set(after)
                and all(isinstance(after[k], list) and len(before[k]) <= len(after[k])
                        for k in ('noteContains', 'reverse') if k in before)
                and ('reverse' not in before or split_reverse
                     or len(before['reverse']) == len(after['reverse']))
                and ('noteContains' not in after or len(set(after['noteContains'])) == len(after['noteContains'])),
                'Historical successor dropped an inherited assertion')
        result[index] = after
        changed.add(index)
    require(len(changed) == {19: 27, 20: 29}[para], 'Historical explained successor count differs')
    return result, len(changed)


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


def historical_cases(root=ROOT):
    raw = safe_bytes(root, HISTORICAL)
    require(sha(raw) == HISTORICAL_SHA256, 'Immutable historical fixture bytes were edited')
    old_raw = safe_bytes(root, OLD20_TRANSITIONS)
    require(sha(old_raw) == OLD20_TRANSITIONS_SHA256, 'Accepted Para 20 historical transitions changed')
    new_raw = safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json')
    require(sha(new_raw) == NEW19_TRANSITIONS_SHA256, 'Reviewed Para 19 historical transitions changed')
    cases, count20 = apply_historical_transitions(read_json(raw), read_json(old_raw), para=20)
    cases, count19 = apply_historical_transitions(cases, read_json(new_raw), para=19)
    return cases, count20, count19


def verify_historical_fixtures(root: Path = ROOT) -> dict:
    cases, count20, count19 = historical_cases(root)
    runtime = {}
    for surah in range(21, 30):
        pack = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        runtime.update({f'{surah}:{number}': row for number, row in pack['verses'].items()})
    reverse_count = sum(verify_historical_case(runtime[case['ref']], case) for case in cases)
    para20_count = sum(case['ref'] in PARA20_REFS for case in cases)
    require((len(cases), para20_count, reverse_count) == (1527, 572, 747),
            'Complete retained historical assertion inventory differs')
    return {'retainedPara17To20FixtureCases': len(cases), 'retainedPara20FixtureCases': para20_count,
            'retainedPara17To20ExplicitReverseCases': reverse_count,
            'explainedHistoricalFixtureTransitions': count20,
            'explainedPara19HistoricalFixtureTransitions': count19}


def normalized_control(raw):
    pattern = rb"REVIEWED_INPUTS_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Semantic seal declaration differs')
    return re.sub(pattern, b"REVIEWED_INPUTS_SHA256 = '" + b'0' * 64 + b"'", raw)


def sealed_digest(root, path):
    raw = safe_bytes(root, path)
    if path == DIRECTORY + '/verify.py':
        raw = normalized_control(raw)
    return sha(raw)


def check_content(root=ROOT):
    layers, canonical = compile_layers(root)
    before, result = verify_changes(layers, root)
    result.update(verify_semantics(layers, canonical, root))
    result.update(verify_readings(layers, canonical, before, root))
    result.update(verify_reconciliation(layers, root))
    result.update(verify_historical_fixtures(root))
    return layers, canonical, result


def proposed_reviewed_inputs(root: Path = ROOT) -> dict:
    """Return a proposed receipt for the final reviewer; do not write or approve it."""
    layers, canonical, coverage = check_content(root)
    return {'schemaVersion': 1, 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'scope': SCOPE, 'sourceRows': {ref: row_sha(row) for ref, row in layers['source'].items()},
            'runtimeRows': {ref: row_sha(row) for ref, row in layers['runtime'].items()},
            'expandedRows': {ref: row_sha(row) for ref, row in layers['expanded'].items()},
            'canonicalRows': {ref: row_sha(canonical[ref]) for ref in REFS},
            'inputSha256': {path: sealed_digest(root, path) for path in SEALED_FILES}, 'coverage': coverage}


def validate_receipt(raw, *, expected_sha=REVIEWED_INPUTS_SHA256):
    require(expected_sha != '0' * 64 and re.fullmatch('[0-9a-f]{64}', expected_sha)
            and sha(raw) == expected_sha, 'Final reviewed input receipt is unsealed or changed')
    receipt = read_json(raw)
    require(set(receipt) == {'schemaVersion', 'baselineCommit', 'baselineTree', 'scope', 'sourceRows',
                             'runtimeRows', 'expandedRows', 'canonicalRows', 'inputSha256', 'coverage'}
            and receipt['schemaVersion'] == 1 and receipt['baselineCommit'] == BASELINE
            and receipt['baselineTree'] == BASELINE_TREE and receipt['scope'] == SCOPE,
            'Reviewed input receipt schema, predecessor, or scope differs')
    for key in ('sourceRows', 'runtimeRows', 'expandedRows', 'canonicalRows'):
        require(list(receipt[key]) == REFS and all(isinstance(d, str) and re.fullmatch('[0-9a-f]{64}', d)
                                                  for d in receipt[key].values()),
                'Complete scoped input seals are required: ' + key)
    require(set(receipt['inputSha256']) == set(SEALED_FILES), 'Complete semantic evidence seals are required')
    return receipt


def verify(root: Path = ROOT) -> dict:
    receipt = validate_receipt(safe_bytes(root, DIRECTORY + '/reviewed-inputs.json'))
    for path, digest in receipt['inputSha256'].items():
        require(sealed_digest(root, path) == digest, 'Sealed reviewed semantic input differs: ' + path)
    layers, canonical, result = check_content(root)
    for key, rows in (('sourceRows', layers['source']), ('runtimeRows', layers['runtime']),
                      ('expandedRows', layers['expanded']), ('canonicalRows', {ref: canonical[ref] for ref in REFS})):
        require({ref: row_sha(row) for ref, row in rows.items()} == receipt[key],
                'Reviewed scoped rows differ: ' + key)
    require(result == receipt['coverage'], 'Sealed semantic coverage differs')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--propose-seal', action='store_true',
                        help='print a receipt for separate final review; does not save or approve it')
    args = parser.parse_args()
    if args.propose_seal:
        print(json.dumps(proposed_reviewed_inputs(), ensure_ascii=False, indent=2))
    else:
        print('PASS: ' + json.dumps(verify(), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
