#!/usr/bin/env python3
"""Keep accepted review gates and authenticate the fresh Para 25 corrections.

Publication receipts describe their original Git trees. They run unchanged in
authenticated historical worktrees. This gate separately checks live content:
exact reviewed successors, every preserved file/row, source compilation, all
inherited Para 25 cases, and the unaffected latest Para 27 semantic cases.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'ae01510318a6ddf82c4bb7d3606fd6d9842864d8'
BASELINE_TREE = '1908ce14b7bf2987a21ec963edc336b5b7f86433'
EDITION = '1.3.71'
STATUS_ADDITION = 'JUZ_25_FRESH_REREAD_WITH_PRECISE_SHARED_CASES_AND_COMPLETE_WORD_CARDS_COMPLETED'
PREVIOUS = 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08'
LATEST = 'docs/easy-hindi-reviews/juz-27-fresh-reread-2026-12-09'
PARA27_SECOND = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = range(41, 46)
REFS = ([f'41:{v}' for v in range(47, 55)] + [f'42:{v}' for v in range(1, 54)]
        + [f'43:{v}' for v in range(1, 90)] + [f'44:{v}' for v in range(1, 60)]
        + [f'45:{v}' for v in range(1, 38)])
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
NEW_NATIVE_METHODS = {
    'juzTwentyFiveFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyFiveFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyFiveFreshRereadWordCardsAtBothWidths',
}
# Sealed after the independent final cross-review, including the final note reread.
# These constants are not regenerated from the live source or its change ledger.
REVIEWED_ROWS = {
    '41:49': '357280f31a0a44126fe973e76b9e93c843b1ea25525d09ecd22348937465241d',
    '41:51': 'b693ba4d0712e3b0e647b894548b9136b98b5864003cc5193e8d858a7455075a',
    '42:11': '4ffa983a6c147eab8340db9f9f23fc397ba5a940ab17bb1232bb432309a6b2ea',
    '42:12': '9d1e15f505680fd4f153ed15b38f1afd0aa7f56923ac60bf469f7bee7da6d813',
    '42:26': 'd14e047d89fb1f2030e7cc2ca27ab363bbb757f22b7bd323af528f8bdebbc4f5',
    '42:29': 'ab9d27bf8d5a2b7e2d46e5c041d7ac6738efc415334b8b4c5ffbae2a500cf2e7',
    '42:41': '442f6ce2454a84bdd3e7c7595c1390a01b2562ab7edc4d003f35422cabec3f0b',
    '42:49': 'aa9d0ab5c273e862a3621f9fd99d9cd05ab68d0b0e9d3d97f469b5d726dbffa1',
    '43:9': '7ff18801a218454d343e3ab9add60209fc2934d749169731ad2222f2f7beb26a',
    '43:24': 'a804f51af49aab43f502702b4b932752a5815dad330cf5f9797bf3560a9475db',
    '43:43': '9cc2c0e6a6e045215e99da59975bd42ed4ae5725bd7b4ed812e5a91b9e80d792',
    '43:63': '72bf3940d2cfa2f390d4b620c0e6d99cc3fd4a9716da50973dca604c39bf6473',
    '43:82': 'f1baed5cf8e264000a19072d3debea973e707815220b32fe96200f75f0d6d505',
    '44:7': '39dfd9228f4f60d2f36cb781700581f0d2aa25dcdc688c97c6075967576d5b85',
    '44:49': '4faeb60e6f704380f07bae4d2a13a9e9f215f6047e7e236741421213b49662ee',
    '45:5': '411de35054d4d929506b27e2f259f9e5e12aee3392c88155bd01c9f7756ac1e8',
    '45:9': '93639b30d7213b7ce18c24bf89136965ac00fa9c67ec5e04e323a0b16c99931d',
    '45:12': 'b4d6310be9205ddeb23c9862203fdb1f5979475b6cf863872deba7953608fe75',
    '45:13': 'f8d3e074cd3326697323f89522e73e76963bfa343d82a9879349aa63e915d0d0',
    '45:17': '4ac1b944e300ac1e652e004ddb6a4e5a51bca507e3c85d6fa346e5abbc13c880',
    '45:22': '724247a0cf0c837fb357c57ea047ce1934f5f844f1e51db4852ccfb907d2a465',
    '45:27': 'f73db546c82b14695c3c567e6a061d09d2544b53a99c0939ce4fc48697d39b6f',
}
MAIN_HINDI_REFS = {'41:49', '41:51', '43:43', '43:63'}
NATIVE_SHA256 = '2fba357a060b8e7a9515df5bd4bede885917756313196c673c9a7014475ce146'
NATIVE_AGGREGATE_SHA256 = '0f4c3ddcf1b50c85e64346fee4f36ca5030e2de666bb48f90f7353f488a7ff54'
NATIVE_BEFORE_AGGREGATE_SHA256 = '9f7394eb7ee3aabc1095b20bdb8e8d97bb0e0bf6438bfe4ee6336bbc841026df'
PYTHON_TESTS_SHA256 = '7b51c8278f4a037c1101906ca270ecac84dd3420b0c47c80eb5ca63eef940db5'
LATEST_AUDIT_SHA256 = '69217192592d229585df1b0eb5d62065c1bbc3adba61eed12f147c9862cabc19'
FIXTURE_SHA256 = {
    'native-literal-cases.json': '8aa7121bc0dc77b90541ab836d1f8ec8e3eafbddec25a047faa8eb22102fdfde',
    'native-reverse-cases.json': '9c8700850abb76dd3951f6af21daa1ba5f395ca3c58e0064c4df53267fb4bc19',
    'native-card-cases.json': 'aa17f9dbfcd2c100ce020be047d3bc425da16008d31fa2d89c8fd5eb5a512f18',
    'native-fixture-transitions.json': '7e76c013a1b30bb3d1cb757e9ef10aa65f9cdafd75dddd9992b895e5ada9a2a2',
}
READING_SHA256 = {
    'root-reading.json': '3017b9e78bc73a182afb26ae761222f371aae76f6412c8a653bb77ba32e2d996',
    'reviewer-a-reading.json': '61d1f38450434b6bbe787f76c40fd3d0a588fef30611b7a69114d77a1b640acb',
    'reviewer-b-reading.json': 'c95660748852bc8fcb6cd07c187de6ac85f667bda48c37f8112f6cacb261b8a6',
    'reviewer-c-reading.json': 'e5e3a904f9ce23682a71dec6a03ded791028686377e02062b0403413a3b7ebdb',
    'final-cross-review.json': 'f6ee54415d8f096310b3245526c9ae1841b8fd53cf7b1778c529092f8369f692',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Review input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted-main tree differs')
    result = {}
    for entry in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted-main entry')
            result[path.decode()] = (mode, digest)
    return result


def content_manifest(raw, root):
    before, current = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(current) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match its generated pack')


def preserved_helper(root, entries):
    path = PARA27_SECOND + '/publication.py'
    require(blob(safe_bytes(root, path, entries[path][0])) == entries[path][1],
            'Preserved publication utilities changed')
    return module('para25_preserved_publication_utilities', Path(root) / path)


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    new_files = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            if '__pycache__' not in path.parts:
                safe_bytes(root, relative, '100644')
                new_files.add(relative)
    helper = preserved_helper(root, entries)
    helper.verify_extra_paths(root, set(entries) | new_files)
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, ledger):
    """Bind every changed row to both its accepted predecessor and sealed successor."""
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        ref = old['ref']
        if old == new:
            continue
        require(ref in REFS and ref in REVIEWED_ROWS, 'Unreviewed source ayah change: ' + ref)
        require(row_hash(new) == REVIEWED_ROWS[ref], 'Independently reviewed successor differs: ' + ref)
        item = ledger[ref]
        require(item['before'] == old and item['after'] == new and isinstance(item['reason'], str)
                and item['reason'].strip(), 'Exact explained source transition differs: ' + ref)
        changed.add(ref)
    return changed


def verify_changes(root=ROOT):
    require(len(REVIEWED_ROWS) == 22, 'Final independently read successor seals are missing')
    ledger = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require((ledger['baselineCommit'], ledger['baselineTree']) == (BASELINE, BASELINE_TREE)
            and ledger['scope'] == {'firstRef': '41:47', 'lastRef': '45:37'},
            'Para 25 change receipt has the wrong baseline/scope')
    changes = {item['ref']: item for item in ledger['changes']}
    require(len(changes) == len(ledger['changes']) and set(changes) == set(REVIEWED_ROWS),
            'Exact independently reviewed source changes are required')
    actual, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        actual |= check_source_transition(before, after, changes)
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(actual == set(REVIEWED_ROWS) and paragraphs == MAIN_HINDI_REFS,
            'Changed source rows or main Hindi paragraphs differ')
    for path in sorted(GENERATED_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(after) == set(before) and after['format'] == before['format']
                    and after['surah'] == before['surah'], 'Runtime pack shape changed')
            old_rows, new_rows = before['verses'], after['verses']
            prefix = str(before['surah']) + ':'
        else:
            old_rows, new_rows = ({row['ref']: row for row in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate expanded ayah')
            prefix = ''
        require(list(old_rows) == list(new_rows), 'Generated ayah inventory changed: ' + path)
        for ref in old_rows:
            if prefix + ref not in actual:
                require(old_rows[ref] == new_rows[ref], 'Unreviewed generated ayah changed: ' + prefix + ref)
    return actual, paragraphs


def verify_metadata(helper, root=ROOT):
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED', 'Accepted provenance marker changed')
    updates = {'version': EDITION,
               'reviewStatus': '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]),
               'priorJuzTwentySevenFreshRereadAudit': before['latestAudit'],
               'latestAudit': current['latestAudit']}
    require(row_hash(updates['latestAudit']) == LATEST_AUDIT_SHA256, 'Reviewed audit metadata differs')
    require(read_json(safe_bytes(root, DIRECTORY + '/latest-audit.json')) == updates['latestAudit'],
            'Published latest-audit receipt is stale')
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest history or unaffected surah metadata changed')
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Published manifests differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(new_logic == old_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{k: ast.parse(repr(v), mode='eval').body for k, v in updates.items()}}
    require({k: ast.dump(v) for k, v in new_values.items()} ==
            {k: ast.dump(v) for k, v in expected_values.items()}, 'Builder metadata differs from its receipt')


def verify_compilation(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            ref = authored['ref']
            arabic = canonical[ref]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            compiled = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                        'wordCount': len(arabic),
                        'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), arabic)
                                    for c in row['clauses']]}
            export = builder.expanded(row, arabic)
            runtime['verses'][ref.split(':')[1]] = compiled
            exported.append(export)
            if ref in REFS:
                for name, value in (('source', authored), ('runtime', compiled), ('expanded', export)):
                    require(ref not in layers[name], 'Duplicate Para 25 ayah')
                    layers[name][ref] = value
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                            (f'data/easy-hindi/{surah:03}.json', exported)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale generated content: ' + path)
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete 246-ayah order is required')
    words, clauses, fragments, continued = 0, 0, 0, []
    local_runs = continued_runs = 0
    for ref, row in layers['runtime'].items():
        visible, covered = set(), []
        for clause in row['clauses']:
            clauses += 1
            for part in clause['hindi']:
                runs = sum(yes for yes, _ in itertools.groupby(
                    part[1], lambda c: unicodedata.category(c)[0] in 'LMN'))
                meaningful = runs > 0
                fragments += 1
                if part[0]:
                    local_runs += runs
                    if meaningful:
                        visible.update([part[0]] + (part[2] if len(part) == 3 else []))
                elif meaningful:
                    continued_runs += runs
                    require(len(part) == 3 and isinstance(part[2], str), 'Unlinked meaningful Hindi: ' + ref)
                    continued.append((ref, part[1].strip(), part[2]))
            for first, last, context, note, base in clause['links']:
                require(first == last and all(value.strip() for value in (context, note, base)),
                        'Every canonical word needs its complete individual card: ' + ref)
                covered.append(first)
        require(covered == list(range(1, len(canonical[ref]) + 1)) and visible == set(covered),
                'Missing, grouped, duplicate, or invisible canonical word: ' + ref)
        words += len(covered)
    require(words == 2668 and continued == [('42:53', 'की ओर,', 'Q:42:52:W:25'),
            ('45:5', 'में,', 'Q:45:4:W:1'), ('45:5', 'में', 'Q:45:4:W:1'),
            ('45:5', 'में,', 'Q:45:4:W:1')], 'Canonical word/continuation inventory differs')
    return layers, {'ayahs': len(REFS), 'bodyWords': words, 'openingWords': 16,
                    'authoredClauses': sum(len(row['clauses']) for row in layers['source'].values()),
                    'clauses': clauses, 'hindiFragments': fragments, 'continuedFragments': len(continued),
                    'localHindiLexicalTargets': local_runs, 'continuedHindiLexicalTargets': continued_runs,
                    'neutralHindiLexicalTargets': 0}


def apply_transitions(contract, rows, allowed_refs):
    require(contract['baselineCommit'] == BASELINE, 'Fixture transition baseline differs')
    require(contract['appliesAfter'] == 'juz-27-fresh-reread-2026-12-09/native-fixture-transition-cases.json',
            'Fixture transitions must follow every accepted historical overlay')
    require(set(contract['files']) == set(rows), 'Fixture file transition inventory differs')
    result, seen = copy.deepcopy(rows), set()
    for item in contract['transitions']:
        path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
        index, old, new = item['index'], item['before'], item['after']
        require(path in result and type(index) is int and 0 <= index < len(result[path])
                and (path, index) not in seen, 'Invalid or duplicate fixture transition')
        seen.add((path, index))
        require(result[path][index] == old and old != new, 'Exact stale fixture predecessor differs')
        require(item['identity'] == {'ref': old['ref'], 'word': old['word']}
                and old['ref'] in allowed_refs and new['ref'] == old['ref']
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Fixture identity, scope, or explanation differs')
        require(new.get('word') == old['word'] or item['file'] == 'reverse-cases.json',
                'A non-reverse fixture changed its Arabic identity')
        result[path][index] = new
    require({path for path, _ in seen} == set(rows), 'Unused fixture file transition')
    return result


def transitioned_fixtures(root=ROOT):
    contract = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    require(set(contract['files']) == {'docs/easy-hindi-reviews/juz-25-26-review/literal-cases.json'}
            and len(contract['transitions']) == 3,
            'Exactly three reviewed assertions in the immutable Para 25/26 literal fixture may transition')
    rows = {}
    for path, digest in contract['files'].items():
        raw = safe_bytes(root, path)
        require(raw == original(path) and sha(raw) == digest, 'Historical fixture bytes changed: ' + path)
        rows[path] = read_json(raw)
    # Apply the same exact inherited layers as Java/Python before a new transition.
    for directory in (PARA27_SECOND, LATEST):
        previous = read_json(safe_bytes(root, directory + '/native-fixture-transition-cases.json'))
        for item in previous['transitions']:
            path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if path in rows:
                require(rows[path][item['index']] == item['before'], 'Inherited fixture transition order differs')
                rows[path][item['index']] = item['after']
    return apply_transitions(contract, rows, set(REVIEWED_ROWS)), len(contract['transitions'])


def verify_para25_fixtures(layers, overlays, root=ROOT):
    previous = module('retained_para25_semantic_utilities', Path(root) / PREVIOUS / 'verify.py')
    cards = {(ref, link[0]): link for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for link in clause['links']}

    def cases(path):
        return overlays[path] if path in overlays else read_json(safe_bytes(root, path))

    inherited = {kind: cases(f'docs/easy-hindi-reviews/juz-25-26-review/{kind}-cases.json')
                 for kind in ('literal', 'reverse', 'base', 'note')}
    retained = previous.verify_retained_expectations(layers, Path(root), inherited)
    deep_count = 0
    for kind in ('literal', 'reverse', 'base', 'note', 'continuation'):
        entries = cases(PREVIOUS + f'/{kind}-cases.json')
        deep_count += len(entries)
        for case in entries:
            ref = case['ref']
            require(ref in REFS, 'Historical Para 25 fixture left scope')
            if kind in ('literal', 'reverse', 'continuation'):
                check = previous.verify_literal if kind == 'literal' else previous.verify_reverse
                for layer in ('source', 'runtime'):
                    check(layers[layer][ref], case)
            else:
                card = cards[ref, case['word']]
                require(case['base'] == card[4], 'Historical base fixture differs')
                if kind == 'note':
                    require(case['context'] == card[2] and case['noteContains'] in card[3],
                            'Historical card fixture differs')
    require(deep_count == 494, 'Every previous deep-review fixture must remain active')
    fresh_count, covered, fresh_cards = 0, {}, set()
    for kind in ('literal', 'reverse', 'card'):
        entries = read_json(safe_bytes(root, DIRECTORY + f'/native-{kind}-cases.json'))
        require(entries, 'Missing new independent semantic cases')
        covered[kind] = {case['ref'] for case in entries}
        require(covered[kind] <= set(REVIEWED_ROWS), 'New semantic fixture left changed scope')
        for case in entries:
            ref, word = case['ref'], case['word']
            fresh_count += 1
            if kind in ('literal', 'reverse'):
                check = previous.verify_literal if kind == 'literal' else previous.verify_reverse
                for layer in ('source', 'runtime'):
                    check(layers[layer][ref], case)
            else:
                card = cards[ref, word]
                needles = case['noteContains']
                needles = [needles] if isinstance(needles, str) else needles
                require((case['base'], case['context']) == (card[4], card[2]) and needles
                        and all(needle and needle in card[3] for needle in needles),
                        f'New independent card fixture differs: {ref} w{word}')
                fresh_cards.add((ref, word))
    require(covered['literal'] == covered['reverse'] == set(REVIEWED_ROWS),
            'Each corrected ayah needs independent forward and reverse cases')
    old_cards = {}
    for surah in SURAHS:
        for row in read_json(original(f'data/easy-hindi/{surah:03}.json')):
            if row['ref'] in REFS:
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        old_cards[row['ref'], int(word['id'][1:])] = tuple(
                            word[field] for field in ('baseMeaning', 'contextMeaning', 'teacherNote'))
    changed_cards = {key for key, old in old_cards.items()
                     if old != (cards[key][4], cards[key][2], cards[key][3])}
    require(changed_cards <= fresh_cards, 'A changed word card lacks an independent expected meaning/note')
    receipt = read_json(safe_bytes(root, DIRECTORY + '/word-card-changes.json'))
    require(len(receipt) == len(changed_cards) and {(item['ref'], item['word']) for item in receipt} == changed_cards,
            'Effective word-card change receipt is incomplete')
    fields = ('baseMeaning', 'contextMeaning', 'teacherNote')
    for item in receipt:
        key = item['ref'], item['word']
        card = cards[key]
        require(item['before'] == dict(zip(fields, old_cards[key]))
                and item['after'] == dict(zip(fields, (card[4], card[2], card[3]))),
                'Effective word-card before/after receipt is stale')
    for ref, needle in [('42:53', '42:52'), ('43:88', '43:85'), ('45:5', '45:4')]:
        require(all(needle in clause['note'] for clause in layers['runtime'][ref]['clauses']),
                'Preserved visible continuation lesson changed: ' + ref)
    return {'retainedPara25Cases': retained, 'retainedPara25DeepCases': deep_count,
            'newSemanticCases': fresh_count, 'changedWordCards': len(changed_cards),
            'changedStandaloneBaseMeanings': sum(old_cards[key][0] != cards[key][4] for key in changed_cards)}


def verify_retained_para27(root=ROOT):
    previous = module('retained_latest_para27_semantics', Path(root) / LATEST / 'verify.py')
    semantics = previous.S
    canonical = semantics.canonical_words(Path(root))
    sources, runtime, exported = semantics.load_scope(Path(root))
    counts = semantics.verify_publication(canonical, sources, runtime, exported)
    opening_text, _ = semantics.verify_openings(Path(root))
    fixtures = semantics.load_fixtures()
    require(sum(len(cases) for _, _, _, cases in fixtures) == 232, 'Prior Para 27 cases were dropped')
    for kind, count in (('literal', 14), ('reverse', 20), ('card', 10)):
        cases = read_json(safe_bytes(root, LATEST + f'/native-{kind}-cases.json'))
        require(len(cases) == count, 'Latest Para 27 cases were dropped')
        fixtures.append((f'native-{kind}-cases.json', 'fresh', kind, cases))
    transitions = previous.verify_fixture_transitions()
    semantics.verify_fixtures(canonical, runtime, fixtures + transitions, opening_text)
    previous.verify_changes(sources, exported, Path(root))
    require(counts == {'ayahs': 399, 'bodyWords': 2528, 'clauses': 534, 'local': 5672,
                       'continued': 15, 'continuedFragments': 9, 'neutral': 6, 'neutralFragments': 3},
            'Unaffected Para 27 semantic inventory changed')
    return {'retainedPara27Cases': 232 + 44, 'retainedPara27Transitions': len(transitions)}


def verify_reading_receipts(layers, root=ROOT):
    receipts = {}
    for name, digest in READING_SHA256.items():
        raw = safe_bytes(root, DIRECTORY + '/' + name)
        require(sha(raw) == digest, 'Manually authored reading receipt changed: ' + name)
        receipts[name] = read_json(raw)
        require(receipts[name]['baselineCommit'] == BASELINE, 'Reading receipt has a different predecessor')
    primary_refs = ([row['ref'] for row in receipts['reviewer-a-reading.json']['ayahs']]
                    + [row['ref'] for row in receipts['reviewer-b-reading.json']['ayahReview']]
                    + [row['ref'] for row in receipts['reviewer-c-reading.json']['ayahReview']])
    require(primary_refs == REFS, 'The three actual reading receipts must cover every Para 25 ayah in order')
    lead = receipts['root-reading.json']
    require(lead['scope'] == {'firstRef': '41:47', 'lastRef': '45:37', 'ayahCount': 246,
                              'arabicBodyWords': 2668, 'runtimeClauses': 464}
            and len(lead['changedRows']) == len(REVIEWED_ROWS)
            and set(lead['changedRows']) == set(REVIEWED_ROWS), 'Lead reading scope or final changes differ')
    cross = receipts['final-cross-review.json']
    require(cross['verdict'] == 'accepted' and cross['blockingFindingCount'] == 0 and not cross['blockingFindings']
            and len(cross['rows']) == len(REVIEWED_ROWS)
            and {row['ref'] for row in cross['rows']} == set(REVIEWED_ROWS),
            'The independent final reread is incomplete or has unresolved findings')
    for row in cross['rows']:
        require(row['verdict'] == 'accepted', 'A changed ayah was not accepted in the final reread')
        for layer in ('source', 'expanded', 'runtime'):
            require(row[layer + 'RowSha256'] == row_hash(layers[layer][row['ref']]),
                    'Final independently reread row is stale: ' + row['ref'] + ' ' + layer)
    return {'authenticatedReadingReceipts': len(receipts), 'finalCrossReviewedAyahs': len(cross['rows'])}


def verify_test_inputs(helper, root=ROOT):
    old_native, _ = helper.native_methods(original(NATIVE))
    native_raw = safe_bytes(root, NATIVE)
    current_native, _ = helper.native_methods(native_raw)
    require(len(old_native) == 220 and set(current_native) == set(old_native) | NEW_NATIVE_METHODS,
            'All inherited native methods and exactly three new methods must remain')
    require(all(current_native[name] == body for name, body in old_native.items()),
            'An inherited native test body changed')
    require(sha(native_raw) == NATIVE_SHA256, 'Native helper/new assertion bytes differ from reviewed changes')
    old_python, _ = helper.python_tests(original(PYTHON_TESTS))
    python_raw = safe_bytes(root, PYTHON_TESTS)
    current_python, _ = helper.python_tests(python_raw)
    require(current_python == old_python and sha(python_raw) == PYTHON_TESTS_SHA256,
            'Inherited Python tests or the reviewed fixture helper changed')
    require(helper.python_test_cases(python_raw) == helper.python_test_cases(original(PYTHON_TESTS)),
            'Inherited concrete Python test inventory changed')
    return {'nativeMethods': len(current_native), 'pythonTests': len(helper.python_test_cases(python_raw))}


def local_hindi_runs(clauses):
    return sum(sum(yes for yes, _ in itertools.groupby(
        part[1], lambda c: unicodedata.category(c)[0] in 'LMN'))
        for clause in clauses for part in clause['hindi'] if part[0])


def verify_native_aggregate(layers, counts, root=ROOT, *, native_raw=None):
    raw = safe_bytes(root, DIRECTORY + '/native-aggregate-transition.json')
    require(sha(raw) == NATIVE_AGGREGATE_SHA256, 'Reviewed native aggregate transition changed')
    receipt = read_json(raw)
    require(receipt['schemaVersion'] == 1
            and (receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE)
            and receipt['path'] == NATIVE and receipt['helper'] == 'verifyTraversal'
            and receipt['scope'] == {'firstRef': '41:47', 'lastRef': '45:37', 'ayahs': 246}
            and receipt['reason'].strip(), 'Native aggregate transition identity differs')
    before_counts = {}
    for surah in SURAHS:
        packed = read_json(original(f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        before_counts.update({f'{surah}:{ayah}': local_hindi_runs(row['clauses'])
                              for ayah, row in packed['verses'].items() if f'{surah}:{ayah}' in REFS})
    after_counts = {ref: local_hindi_runs(row['clauses']) for ref, row in layers['runtime'].items()}
    require(list(before_counts) == list(after_counts) == REFS, 'Aggregate ayah coverage differs')
    changes = [{'ref': ref, 'before': before_counts[ref], 'after': after_counts[ref],
                'delta': after_counts[ref] - before_counts[ref]}
               for ref in REFS if before_counts[ref] != after_counts[ref]]
    require(changes == receipt['changedAyahCounts'] == [{'ref': '41:49', 'before': 20, 'after': 21, 'delta': 1}],
            'Native aggregate delta is not the exact reviewed 41:49 wording change')
    body = {'before': sum(before_counts.values()), 'after': sum(after_counts.values())}
    require(body == receipt['bodyLocalHindiTargets'] == {'before': 5684, 'after': 5685}
            and body['after'] == counts['localHindiLexicalTargets'], 'Native local body aggregate differs')
    opening_path = 'app/src/main/assets/fatiha-hindi.json'
    opening_raw = safe_bytes(root, opening_path)
    require(opening_raw == original(opening_path), 'Aggregate reconciliation changed an opening')
    opening = read_json(opening_raw)['verses']['1']
    opening_surahs = [int(ref.split(':')[0]) for ref in REFS if ref.split(':')[1] == '1']
    per_opening = local_hindi_runs(opening)
    opening_total = len(opening_surahs) * per_opening
    opening_text = ' '.join(''.join(part[1] for part in clause['hindi']) for clause in opening)
    require(receipt['openingHindiTargets'] == {'surahs': opening_surahs, 'text': opening_text,
            'perOpening': per_opening, 'before': opening_total, 'after': opening_total}
            and (opening_surahs, per_opening, opening_total) == ([42, 43, 44, 45], 12, 48),
            'Native opening aggregate differs')
    total = {key: count + opening_total for key, count in body.items()}
    require(receipt['totalLocalHindiTargets'] == total == {'before': 5732, 'after': 5733},
            'Native total aggregate receipt is stale')
    native_raw = safe_bytes(root, NATIVE) if native_raw is None else native_raw
    text = native_raw.decode()
    pattern = r'if \(twentyFifthJuzOnly\) assertEquals\("([^"]+)",\s*(\d+), hindiTouches\);'
    matches = re.findall(pattern, text)
    require(len(matches) == 1 and int(matches[0][1]) == total['after'],
            'Native Para 25 traversal count is stale')
    require(matches[0][0] == f"{body['after']:,} local body runs and four openings in Para 25",
            'Native Para 25 traversal label is stale')
    old, new = receipt['beforeSnippet'], receipt['afterSnippet']
    require(original(NATIVE).decode().count(old) == 1 and text.count(new) == 1
            and receipt['nativeSha256Before'] == NATIVE_BEFORE_AGGREGATE_SHA256
            and receipt['nativeSha256After'] == NATIVE_SHA256
            and sha(text.replace(new, old, 1).encode()) == NATIVE_BEFORE_AGGREGATE_SHA256,
            'Native changes exceed the exact explained aggregate transition')
    return {'nativeTraversalHindiTargets': total['after'], 'nativeTraversalOpeningTargets': opening_total,
            'nativeAggregateTransitions': 1}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline verification step changed')
    preparation = f'''      - name: Prepare accepted main for the fresh Para 25 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para25-fresh-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    old = (f'          python3 {LATEST}/verify.py\n'
           f'          python3 {LATEST}/verify.py --historical-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--prior-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    new = (f'          python3 {DIRECTORY}/verify_integration.py\n'
           f'          python3 {DIRECTORY}/test_integration.py\n'
           f'          python3 {DIRECTORY}/verify_integration.py '
           '--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline" '
           '--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    require(text.count(old) == 1, 'Accepted latest review command routing changed')
    text = text.replace(old, new, 1)
    old = f'          python3 {LATEST}/verify.py\n'
    require(text.count(old) == 1, 'Accepted post-build publication command changed')
    return text.replace(old, f'          python3 {DIRECTORY}/verify_integration.py\n', 1).encode()


def verify(root=ROOT):
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    changed, paragraphs = verify_changes(root)
    verify_metadata(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact historical routing')
    required_fixtures = {'native-literal-cases.json', 'native-reverse-cases.json',
                         'native-card-cases.json', 'native-fixture-transitions.json'}
    require(set(FIXTURE_SHA256) == required_fixtures, 'Final semantic fixture seals are missing')
    for name, digest in FIXTURE_SHA256.items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Independently reviewed fixture/transition changed: ' + name)
    layers, counts = verify_compilation(root)
    readings = verify_reading_receipts(layers, root)
    overlays, transition_count = transitioned_fixtures(root)
    para25 = verify_para25_fixtures(layers, overlays, root)
    coverage = read_json(safe_bytes(root, DIRECTORY + '/coverage-counts.json'))
    require(coverage == {'ayahs': counts['ayahs'], 'arabicBodyWords': counts['bodyWords'],
            'openingWords': counts['openingWords'], 'authoredClauses': counts['authoredClauses'],
            'runtimeClauses': counts['clauses'], 'expandedHindiSpans': counts['hindiFragments'],
            'localHindiLexicalTargets': counts['localHindiLexicalTargets'],
            'continuedHindiLexicalTargets': counts['continuedHindiLexicalTargets'],
            'neutralHindiLexicalTargets': counts['neutralHindiLexicalTargets'],
            'changedSourceAyahs': len(changed), 'changedMainParagraphs': len(paragraphs),
            'changedEffectiveWordCards': para25['changedWordCards'],
            'changedStandaloneBaseMeanings': para25['changedStandaloneBaseMeanings']},
            'Published coverage counts differ from current verified inputs')
    para27 = verify_retained_para27(root)
    tests = verify_test_inputs(helper, root)
    aggregate = verify_native_aggregate(layers, counts, root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'edition': EDITION, **counts, **readings, **para25, **para27, **tests, **aggregate,
            'changedAyahs': len(changed), 'changedMainHindi': len(paragraphs),
            'preservedAcceptedFiles': preserved, 'exactInheritedFixtureTransitions': transition_count,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay requires the exact accepted-main worktree')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted-main replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para27_fresh, para27_second):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries()
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [LATEST + '/verify.py'],
        [LATEST + '/verify.py', '--historical-snapshot', str(Path(para27_fresh).resolve()),
         '--prior-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [LATEST + '/verify.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.accepted_snapshot, args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(paths) or not any(paths), 'Historical replay needs all three accepted worktrees')
    print(json.dumps(replay(*paths) if all(paths) else verify(), ensure_ascii=False, indent=2))
