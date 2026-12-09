#!/usr/bin/env python3
"""Bind the Para 21 reading to its source, semantic cases and accepted main.

These checks authenticate recorded work; they do not perform a semantic reading.
Earlier exact-publication gates run unchanged on authenticated historical trees.
Every other accepted file and every out-of-scope ayah is still checked live.
"""
from __future__ import annotations

import ast
import copy
from functools import lru_cache
import hashlib
import importlib.util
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
BASELINE = 'd11874a4b6bab6253733fcbd065a08bb7f6c1a7a'
BASELINE_TREE = 'b56a42dca93a3f3ac60b7ba1e9b666061503c608'
EDITION = '1.3.73'
CONTRACT_SHA256 = 'c06f6a849983960704914069b83fa12b0c10f2c0b805b48ae55330ffe971e82f'
STATUS = 'JUZ_21_TWO_COMPLETE_AI_WORD_READINGS_WITH_INDEPENDENT_CORRECTION_REVIEW_AND_EXHAUSTIVE_NATIVE_TARGETS_COMPLETED'
PRIOR = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ACTIVITY = 'app/src/main/java/com/aaris/quran/MainActivity.java'
PYTHON = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
REFS = ([f'29:{n}' for n in range(46, 70)] + [f'30:{n}' for n in range(1, 61)]
        + [f'31:{n}' for n in range(1, 35)] + [f'32:{n}' for n in range(1, 31)]
        + [f'33:{n}' for n in range(1, 31)])
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in range(29, 34)}
GENERATED_PATHS = {f'{d}/{s:03}.json' for s in range(29, 34)
                   for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, ACTIVITY, PYTHON, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
NEW_METHODS = {
    'juzTwentyOneReviewedLiteralTargetsAtBothWidths',
    'juzTwentyOneIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzTwentyOneReviewedWordMeaningsAtBothWidths',
    'juzTwentyOneContinuedPraiseOpensItsExactEarlierWords',
    'juzTwentyOneOpeningWordsKeepTheirOwnIdentities',
    'juzTwentyOneSuppliedImperativePreservesSelectionAndPinState',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Review input mode differs: ' + relative)
    return current.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted-main tree differs')
    entries = {}
    for item in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if item:
            metadata, path = item.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            entries[path.decode()] = mode, digest
    return entries


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and
            {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    if raw != original(CONTENT_MANIFEST) or (Path(root) / 'app/src/main/assets/quran.sqlite').exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite pack hash differs')


def preserve_files(root=ROOT):
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper = module('para21_preserved_publication_utilities', Path(root) / HELPER)
    helper.verify_extra_paths(root, set(entries) | added)
    return helper, len(entries) - len(MUTABLE)


def check_source_rows(before, after, sealed):
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source inventory changed')
    changed = set()
    for old, new in zip(before, after):
        ref = old['ref']
        if ref in REFS:
            require(row_sha(new) == sealed[ref], 'Final independently read source differs: ' + ref)
        if old != new:
            require(ref in REFS, 'Out-of-scope source change: ' + ref)
            changed.add(ref)
    return changed


def verify_sources(contract, root=ROOT):
    require(list(contract['sourceRows']) == REFS, 'All 178 final source seals are required')
    changed, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        changed |= check_source_rows(before, after, contract['sourceRows'])
        paragraphs.update(a['ref'] for a, b in zip(before, after) if a['fullAyahEasy'] != b['fullAyahEasy'])
    require(changed == set(contract['changedRefs']) and paragraphs == set(contract['changedParagraphRefs']),
            'Recorded source/paragraph change inventory differs')
    for path in sorted(GENERATED_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(before) == set(after) and before['format'] == after['format'] == 2
                    and before['surah'] == after['surah'], 'Runtime pack structure changed')
            prefix = str(before['surah']) + ':'
            old_rows, new_rows = before['verses'], after['verses']
        else:
            prefix = ''
            old_rows, new_rows = ({r['ref']: r for r in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate expanded ayah')
        require(list(old_rows) == list(new_rows), 'Generated ayah inventory changed')
        for ref in old_rows:
            if prefix + ref not in changed:
                require(old_rows[ref] == new_rows[ref], 'Out-of-scope generated change: ' + prefix + ref)
    return len(changed), len(paragraphs)


def lexical(c):
    return unicodedata.category(c)[0] in 'LMN'


def runs(text):
    return sum(bool(yes) for yes, _ in itertools.groupby(text, lexical))


def compile_layers(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in range(29, 34):
        authored_rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        pack, exports = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in authored_rows:
            ref = authored['ref']
            arabic = canonical[ref]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            runtime = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                       'wordCount': len(arabic), 'clauses': [builder.runtime_clause(
                           c, row.get('wordMeanings', {}), arabic) for c in row['clauses']]}
            export = builder.expanded(row, arabic)
            pack['verses'][ref.split(':')[1]] = runtime
            exports.append(export)
            if ref in REFS:
                for key, value in (('source', authored), ('runtime', runtime), ('expanded', export)):
                    require(ref not in layers[key], 'Duplicate reviewed ayah')
                    layers[key][ref] = value
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', pack),
                            (f'data/easy-hindi/{surah:03}.json', exports)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale generated content: ' + path)
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete Para 21 order required')
    return layers, canonical


def owned_ranges(row):
    offset = 0
    for clause in row['clauses']:
        links = {p[0]: tuple(range(p[0], p[1] + 1)) for p in clause['links']}
        for part in clause['hindi']:
            shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            owners = set(itertools.chain.from_iterable(links.get(n, ()) for n in [part[0]] + shared))
            yield offset, offset + len(part[1]), links.get(part[0], ()), owners, part, clause
            offset += len(part[1])
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Full Hindi/fragment offsets differ')


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1 and anchor.count(fragment) == 1, 'Ambiguous semantic anchor')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def verify_literal(row, case):
    text, wanted = row['fullAyahEasy'], set()
    for piece in case['pieces']:
        start, end = locate(text, piece['anchor'], piece['text'])
        wanted.update(i for i in range(start, end) if lexical(text[i]))
    actual = {i for a, b, _, owners, _, _ in owned_ranges(row) if case['word'] in owners
              for i in range(a, b) if lexical(text[i])}
    require(actual == wanted and wanted, f"Exact Hindi selection differs: {case['ref']} w{case['word']}")


def verify_reverse(row, case, kind='reverse'):
    require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi'])
                for clause in row['clauses']),
            'Reverse anchor must survive expanded clauses: ' + case['ref'])
    start, end = locate(row['fullAyahEasy'], case['anchor'], case['text'])
    found = 0
    for a, b, primary, owners, part, clause in owned_ranges(row):
        for i in range(max(a, start), min(b, end)):
            if not lexical(row['fullAyahEasy'][i]):
                continue
            found += 1
            if kind == 'continuation':
                require(not primary and not owners and len(part) == 3 and part[2] == case['continuedFrom'],
                        'Exact previous-ayah source differs')
                require(case['noteContains'] in clause['note'], 'Continuation explanation missing')
            elif kind == 'neutral':
                require(not primary and not owners and len(part) == 2, 'Supplied grammar gained a false Arabic owner')
                explanations = {
                    '30:30': ('रहो', 5),
                    '30:35': ('सही', 7),
                    '30:41': ('अंजाम', 10),
                }
                require(case['ref'] in explanations, 'Unreviewed supplied grammar')
                text, word = explanations[case['ref']]
                needle = case['noteContains']
                note = next((link[3] for link in clause['links']
                             if link[:2] == [word, word] and len(link) >= 4), '')
                require(case['text'] == text and case['noteWord'] == word
                        and text in note and isinstance(needle, str) and needle and needle in note,
                        'Supplied grammar explanation missing')
            else:
                reviewed = ({2: [2, 3], 6: [6, 7]}.get(case['word'], [case['word']])
                            if case['ref'] == '30:38' else [case['word']])
                expected = case.get('expectedWords', [case['word']])
                require(expected == reviewed and primary == tuple(expected),
                        f"Exact primary owner differs: {case['ref']} {case['text']}")
    require(found > 0, 'Empty reverse target')


def verify_semantics(layers, canonical, root=ROOT):
    cards, groups, continued, neutral = {}, [], [], []
    local_runs = shared = clauses = 0
    for ref, row in layers['runtime'].items():
        positions, visible = [], set()
        for clause in row['clauses']:
            clauses += 1
            for first, last, context, note, base in clause['links']:
                positions.extend(range(first, last + 1))
                require(all(value.strip() for value in (context, note, base)), 'Incomplete word card')
                if first != last:
                    groups.append([ref, first, last])
                for position in range(first, last + 1):
                    override = clause.get('wordMeanings', {}).get(str(position), {})
                    cards[ref, position] = (override.get('baseMeaning', base),
                                            override.get('contextMeaning', context),
                                            override.get('teacherNote', note))
            for part in clause['hindi']:
                if not runs(part[1]):
                    continue
                if part[0]:
                    local_runs += runs(part[1])
                    owners = [part[0]] + (part[2] if len(part) == 3 else [])
                    shared += len(owners) > 1
                    for link in clause['links']:
                        if link[0] in owners:
                            visible.update(range(link[0], link[1] + 1))
                elif len(part) == 3:
                    continued.append((ref, part[1].strip(), part[2]))
                else:
                    neutral.append((ref, part[1].strip()))
        require(positions == list(range(1, len(canonical[ref]) + 1)) and visible == set(positions),
                'Canonical word coverage differs: ' + ref)
        require(row['wordCount'] == len(canonical[ref]), 'Arabic body word count differs')
        words = [w for c in layers['expanded'][ref]['clauses'] for w in c['arTokens']]
        require([w['text'] for w in words] == canonical[ref], 'Canonical Arabic text changed')
        for position, word in enumerate(words, 1):
            require(cards[ref, position] == tuple(word[k] for k in ('baseMeaning', 'contextMeaning', 'teacherNote')),
                    'Published individual word card differs')
    require(len(cards) == 2582, 'Every one of 2,582 body word cards is required')
    require(groups == [['30:38', 2, 3], ['30:38', 6, 7]],
            'Only the independently read kinship and wayfarer idioms may share an Arabic phrase')
    require(continued == [('30:18', 'उसकी', 'Q:30:17:W:2'),
                          ('30:18', 'पाकी बयान करो।', 'Q:30:17:W:1')], 'Exact continuation inventory differs')
    require(neutral == [('30:30', 'रहो'), ('30:35', 'सही'), ('30:41', 'अंजाम')],
            'Unexpected unlinked meaningful Hindi')
    counts = {}
    for kind in ('literal', 'reverse', 'meaning', 'continuation', 'neutral'):
        cases = read_json(safe_bytes(root, DIRECTORY + '/' + kind + '-cases.json'))
        require(cases and all(c['ref'] in REFS for c in cases), 'Missing/out-of-scope semantic cases')
        counts[kind] = len(cases)
        for case in cases:
            if kind == 'meaning':
                base, context, note = cards[case['ref'], case['word']]
                needles = case['noteContains']
                needles = [needles] if isinstance(needles, str) else needles
                require((base, context) == (case['base'], case['context']) and needles
                        and all(needle and needle in note for needle in needles), 'Independent word meaning differs')
            else:
                for layer in ('source', 'runtime'):
                    row = layers[layer][case['ref']]
                    if kind == 'literal':
                        verify_literal(row, case)
                    else:
                        verify_reverse(row, case, kind)
    opening = read_json(safe_bytes(root, 'app/src/main/assets/fatiha-hindi.json'))['verses']['1']
    require(sum(len(c['links']) for c in opening) == 4, 'Opening word identities differ')
    return {'ayahs': 178, 'bodyWords': len(cards), 'openingWords': 16,
            'runtimeClauses': clauses, 'authoredClauses': sum(len(r['clauses']) for r in layers['source'].values()),
            'localHindiBodyTargets': local_runs, 'openingHindiTargets': 4 * sum(
                runs(p[1]) for c in opening for p in c['hindi'] if p[0]),
            'continuedHindiTargets': sum(runs(item[1]) for item in continued),
            'neutralHindiTargets': sum(runs(item[1]) for item in neutral), 'sharedHindiSpans': shared,
            'groupedArabicLinks': groups, 'independentCases': counts}


def metadata_updates(before, audit):
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED', 'Accepted provenance changed')
    return {'version': EDITION, 'reviewStatus': '; '.join(status[:-1] + [STATUS, status[-1]]),
            'priorJuzTwentyNineFreshRereadAudit': before['latestAudit'], 'latestAudit': audit}


def verify_metadata(helper, contract, root=ROOT):
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    updates = metadata_updates(before, contract['latestAudit'])
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in range(29, 34):
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
        if entry['surah'] == 31:
            # The noun and resumptive pronoun in 31:33 now have their own links.
            require(entry['alignmentGroups'] == 545 and entry['wordCount'] == 546,
                    'Accepted Luqman alignment inventory differs')
            entry['alignmentGroups'] = 546
    require(current == expected, 'Manifest history/unaffected metadata changed')
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Published manifests differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    expected_values = {**old_values, **{k: ast.parse(repr(v), mode='eval').body for k, v in updates.items()}}
    require(old_logic == new_logic and {k: ast.dump(v) for k, v in new_values.items()} ==
            {k: ast.dump(v) for k, v in expected_values.items()}, 'Builder changed beyond reviewed metadata')


def verify_readings(contract, layers, root=ROOT):
    readings = read_json(safe_bytes(root, DIRECTORY + '/reading-coverage.json'))
    require(readings['method'] == 'ACTUAL_MANUAL_AI_READING; HASHES_ONLY_BIND_ALREADY_READ_INPUTS',
            'Reading provenance differs')
    require([r['ref'] for r in readings['ayahs']] == REFS, 'Every ayah requires reading evidence')
    receipts = {}
    for item in readings['ayahs']:
        require(item['finalSourceSha256'] == row_sha(layers['source'][item['ref']]), 'Reading input is stale')
        require(len(item['readers']) == 2 and len({r['reviewer'] for r in item['readers']}) == 2,
                'Two distinct recorded readers are required')
        for reader in item['readers']:
            require(reader['observation'].strip() and reader['receipt'] in contract['evidenceSha256'],
                    'Reading lacks its actual observation or original receipt')
            name = reader['receipt']
            if name not in receipts:
                receipts[name] = read_json(safe_bytes(root, DIRECTORY + '/' + name))
            receipt = receipts[name]
            rows = receipt[reader['entryCollection']]
            matches = [row for row in rows if row['ref'] == item['ref']]
            require(len(matches) == 1 and type(reader['hashSortKeys']) is bool,
                    'Reading receipt row identity or hash encoding differs')
            recorded = matches[0]
            raw = json.dumps(layers['source'][item['ref']], ensure_ascii=False,
                             sort_keys=reader['hashSortKeys'], separators=(',', ':')).encode()
            reviewer = receipt['reviewer']
            if not reviewer.startswith('/root'):
                reviewer = '/root/' + reviewer
            require(reader['reviewer'] == reviewer
                    and reader['observation'] == recorded[reader['observationField']]
                    and sha(raw) == recorded[reader['hashField']],
                    'Reading coverage differs from the actual independent receipt: ' + item['ref'])
    return {'recordedPrimaryReadAyahs': 178, 'recordedIndependentReadAyahs': 178}


def verify_native_count(layers, coverage, native, root=ROOT):
    before, after = {}, {}
    for surah in range(29, 34):
        pack = read_json(original(f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        for number, row in pack['verses'].items():
            ref = f'{surah}:{number}'
            if ref in REFS:
                before[ref] = sum(runs(part[1]) for c in row['clauses'] for part in c['hindi'] if part[0])
                after[ref] = sum(runs(part[1]) for c in layers['runtime'][ref]['clauses']
                                 for part in c['hindi'] if part[0])
    receipt = read_json(safe_bytes(root, DIRECTORY + '/native-aggregate-change.json'))
    require(list(before) == list(after) == REFS and receipt['baselineCommit'] == BASELINE
            and receipt['reason'].strip(), 'Native target-count provenance differs')
    require(receipt['changedAyahCounts'] == [{'ref': ref, 'before': before[ref], 'after': after[ref]}
            for ref in REFS if before[ref] != after[ref]], 'Native per-ayah target-count delta differs')
    expected = {'beforeBodyTargets': sum(before.values()), 'afterBodyTargets': sum(after.values()),
                'openingHindiTargets': coverage['openingHindiTargets'],
                'beforeTotalLocalTargets': sum(before.values()) + coverage['openingHindiTargets'],
                'afterTotalLocalTargets': sum(after.values()) + coverage['openingHindiTargets'],
                'continuedHindiTargets': coverage['continuedHindiTargets'],
                'neutralHindiTargets': coverage['neutralHindiTargets']}
    require(all(receipt[k] == value for k, value in expected.items()), 'Native aggregate counts differ')
    matches = re.findall(rb'firstSurah == 29 \? (\d+) : 5494', native)
    require(len(matches) == 1 and int(matches[0]) == expected['afterTotalLocalTargets'],
            'Native Para 21 traversal count is stale')
    return {'nativeLocalHindiTargets': expected['afterTotalLocalTargets']}


def verify_focused_execution(contract, root=ROOT):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/native-focused-results.json'))
    require(receipt['status'] == 'passed' and receipt['nativeSha256'] == contract['nativeSha256']
            and receipt['counts'] == {'tests': 8, 'passed': 8, 'failures': 0, 'errors': 0, 'skipped': 0},
            'Focused native execution is incomplete or stale')
    expected = NEW_METHODS | {'productionTapsForEveryJuzTwentyOneAndTwentyTwoWord',
                              'paraTwentyNineContinuationHighlightsBothAyahs'}
    methods = receipt['methods']
    require(len(methods) == len(expected) and {m['name'] for m in methods} == expected
            and all(m['outcome'] == 'passed' for m in methods), 'Focused native method coverage differs')
    inputs = receipt['inputsAtCompletion']
    required = {NATIVE, 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                'app/src/main/assets/easy-hindi/manifest.json'} | {
        'app/src/main/assets/easy-hindi/' + f'{s:03}.json' for s in range(29, 34)} | {
        DIRECTORY + '/' + kind + '-cases.json'
        for kind in ('literal', 'reverse', 'meaning', 'continuation', 'neutral')}
    require(required <= set(inputs), 'Focused native execution omitted required inputs')
    for path, digest in inputs.items():
        # Host SQLite serialization may differ in CI; the live pack/manifest
        # pair is authenticated separately, while every stable input is exact.
        if path in ('app/src/main/assets/quran.sqlite', CONTENT_MANIFEST):
            continue
        require(sha(safe_bytes(root, path)) == digest, 'Focused native execution input is stale: ' + path)
    return {'focusedNativeMethodsPassed': 8}


def expected_workflow():
    # Concurrent main d11874a4 already routes exact historical publication gates
    # to authenticated accepted worktrees. Preserve all that routing unchanged.
    text = original(WORKFLOW).decode()
    anchor = "      - '" + PRIOR + "/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow filters differ')
    text = text.replace(anchor, anchor + "      - '" + DIRECTORY + "/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    fetch = f'''      - name: Authenticate the accepted Para 21 baseline
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
'''
    require(text.count(anchor) == 1, 'Accepted offline verification step differs')
    text = text.replace(anchor, fetch + anchor, 1)
    anchor = '          python3 tools/build_easy_hindi.py\n'
    require(text.count(anchor) == 1, 'Accepted live build gate differs')
    addition = (f'          python3 {DIRECTORY}/verify_review.py\n'
                f'          python3 {DIRECTORY}/test_review.py\n')
    text = text.replace(anchor, anchor + addition, 1)
    anchor = '          python3 tools/build_content.py\n'
    require(text.count(anchor) == 2, 'Accepted production content builds differ')
    # The first belongs to reader-taps; only the final verify-job rebuild needs
    # another full preservation check. Native tests still exercise live assets.
    first, last = text.rsplit(anchor, 1)
    return (first + anchor + f'          python3 {DIRECTORY}/verify_review.py\n' + last).encode()


def verify(root=ROOT):
    helper, preserved = preserve_files(root)
    raw_contract = safe_bytes(root, DIRECTORY + '/review-contract.json')
    require(sha(raw_contract) == CONTRACT_SHA256, 'Pinned final review contract differs')
    contract = read_json(raw_contract)
    require((contract['baselineCommit'], contract['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Review contract baseline differs')
    for name, digest in contract['evidenceSha256'].items():
        require('/' not in name and sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Sealed independently read evidence differs: ' + name)
    changed, paragraphs = verify_sources(contract, root)
    layers, canonical = compile_layers(root)
    coverage = verify_semantics(layers, canonical, root)
    require(coverage == contract['coverage'], 'Final coverage counts differ')
    verify_metadata(helper, contract, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow changed beyond exact publication routing')
    old_activity = original(ACTIVITY)
    old_condition = b'if (previousAlignment != null && a.surah >= 67 && a.surah <= 77) {'
    new_condition = (b'if (previousAlignment != null && ((a.surah >= 67 && a.surah <= 77)\n'
                     b'                        || (a.surah == 30 && a.number == 18))) {')
    require(old_activity.count(old_condition) == 1 and safe_bytes(root, ACTIVITY) ==
            old_activity.replace(old_condition, new_condition, 1),
            'Reader changed beyond the reviewed 30:17–18 continuation connection')
    python_tests = safe_bytes(root, PYTHON)
    require(sha(python_tests) == contract['pythonTestsSha256'], 'Reviewed Python regression input differs')
    def retained_python(raw):
        tree = ast.parse(raw)
        allowed = {'test_luqman_phrase_members_all_have_individual_meanings',
                   'test_sajdah_phrase_members_all_have_individual_meanings'}
        changed = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name in allowed:
                changed.add(node.name)
                node.body = [ast.Pass()]
        require(changed == allowed, 'Reviewed Python test inventory differs')
        return ast.dump(tree)
    require(retained_python(python_tests) == retained_python(original(PYTHON)),
            'Unreviewed Python regression change')
    native = safe_bytes(root, NATIVE)
    require(sha(native) == contract['nativeSha256'], 'Reviewed native regression input differs')
    methods = lambda raw: set(re.findall(rb'@Test\s+public\s+void\s+(\w+)\s*\(', raw))
    require(methods(native) == methods(original(NATIVE)) | {m.encode() for m in NEW_METHODS},
            'Native tests were lost or added without review')
    readings = verify_readings(contract, layers, root)
    native_count = verify_native_count(layers, coverage, native, root)
    execution = verify_focused_execution(contract, root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'edition': EDITION, **coverage, **readings,
            **native_count, **execution,
            'changedSourceAyahs': changed, 'changedMainParagraphs': paragraphs,
            'preservedAcceptedFiles': preserved, 'physicalDeviceTestPerformed': False}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
