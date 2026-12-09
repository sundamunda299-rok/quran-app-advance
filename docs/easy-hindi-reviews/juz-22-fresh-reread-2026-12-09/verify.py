#!/usr/bin/env python3
"""Authenticate the fresh Para 22 corrections without replacing older reviews.

This is a publication and regression gate, not an automated semantic reading.
The accepted Para 22 semantic assertions run on an exact, explained successor
view of their immutable fixtures. Full historical publication gates still run
unchanged on authenticated accepted worktrees.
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
import tempfile
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'ff57365da24d0e55777268a089fd5726fb685173'
BASELINE_TREE = '940cca31adc4d0746741e3b5038dd8afad8dbdd2'
MAIN20_BASELINE = 'dd3e027c6f2488f11214347a2594b03641857771'
MAIN20_BASELINE_TREE = '7d9c8d198397c38a11407c8f7c5bcf070a224b6f'
PARA21_BASELINE = '4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2'
PARA21_BASELINE_TREE = '34f6cc5e516c7e96f832776c758b46836592a483'
PARA20_BASELINE = '7200dccee529bcfaae322b8278fa1da0a2737def'
PARA20_BASELINE_TREE = 'b363fe71b304550cf905cbca053dc980295d014c'
READING_BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
READING_BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
EDITION = '1.3.77'
STATUS_ADDITION = 'JUZ_22_FRESH_REREAD_WITH_PRECISE_SHARED_CASES_AND_COMPLETE_WORD_CARDS_COMPLETED'
PREVIOUS = 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08'
LATEST = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
PARA20 = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
PARA24 = 'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09'
MAIN20 = 'docs/easy-hindi-reviews/juz-24-main20-integration-2026-12-09'
PARA21 = 'docs/easy-hindi-reviews/juz-21-deep-review-2026-12-09'
PARA26 = 'docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09'
MAIN26 = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09'
PRESERVED_HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (33, 34, 35, 36)
REFS = ([f'33:{v}' for v in range(31, 74)] + [f'34:{v}' for v in range(1, 55)]
        + [f'35:{v}' for v in range(1, 46)] + [f'36:{v}' for v in range(1, 28)])
KINDS = ('literal', 'reverse', 'note', 'clause', 'continuation', 'ellipsis', 'quotation')
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
NEW_FILES = ({kind + '-cases.json' for kind in KINDS}
             | {f'review-surah-{surah:03}.md' for surah in SURAHS}
             | {'verify.py', 'test_review.py', 'reviewed-inputs.json', 'latest-audit.json',
                'coverage-counts.json', 'inherited-fixture-transitions.json', 'native-count-transitions.json', 'README.md',
                'root-reading.json', 'final-cross-review.md', 'semantic-oracles.md', 'native-execution.json',
                'native-execution.md'})
READING_FILES = {f'review-surah-{surah:03}.md' for surah in SURAHS} | {
    'root-reading.json', 'final-cross-review.md'}
# Filled only after the independent final reread accepts these exact successors.
# Verification never learns new expectations from the live source or its ledger.
REVIEWED_INPUTS_SHA256 = '67e90752ed1b26d560183b3faa0705958c9f8d529f16571a30317aab7154eecf'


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


@lru_cache(maxsize=None)
def reading_original(path):
    return git('show', READING_BASELINE + ':' + path)


@lru_cache(maxsize=None)
def para20_original(path):
    return git('show', PARA20_BASELINE + ':' + path)


@lru_cache(maxsize=None)
def main20_original(path):
    return git('show', MAIN20_BASELINE + ':' + path)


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


def baseline_entries(commit=BASELINE, tree=BASELINE_TREE):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted-main tree differs')
    result = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted-main entry')
            result[path.decode()] = (mode, digest)
    return result


def content_manifest(raw, root, *, baseline_raw=None):
    baseline_raw = original(CONTENT_MANIFEST) if baseline_raw is None else baseline_raw
    before = read_json(baseline_raw)
    current = read_json(raw)
    require(set(before) == set(current) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != baseline_raw or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match its generated pack')


def preserved_helper(root, entries):
    require(blob(safe_bytes(root, PRESERVED_HELPER, entries[PRESERVED_HELPER][0]))
            == entries[PRESERVED_HELPER][1], 'Preserved publication utilities changed')
    return module('para22_preserved_publication_utilities', Path(root) / PRESERVED_HELPER)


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
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            require(path.relative_to(Path(root) / DIRECTORY).as_posix() in NEW_FILES,
                    'Unexpected new review artifact: ' + relative)
            safe_bytes(root, relative, '100644')
            new_files.add(relative)
    helper = preserved_helper(root, entries)
    helper.verify_extra_paths(root, set(entries) | new_files)
    return helper, len(set(entries) - MUTABLE_PATHS)


def reviewed_inputs(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(re.fullmatch('[0-9a-f]{64}', REVIEWED_INPUTS_SHA256)
            and sha(raw) == REVIEWED_INPUTS_SHA256, 'Final independently reviewed input seal differs')
    receipt = read_json(raw)
    require(receipt['schemaVersion'] == 1
            and (receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE)
            and (receipt['readingBaselineCommit'], receipt['readingBaselineTree'])
            == (READING_BASELINE, READING_BASELINE_TREE)
            and receipt['scope'] == {'firstRef': '33:31', 'lastRef': '36:27', 'ayahs': 169,
                                     'arabicBodyWords': 2638, 'openingWords': 12},
            'Reviewed input receipt has the wrong predecessor or scope')
    return receipt


def check_source_transition(before, after, transitions):
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        ref = old['ref']
        if old == new:
            continue
        require(ref in REFS and ref in transitions, 'Unreviewed source ayah change: ' + ref)
        require(transitions[ref] == {'beforeSha256': row_hash(old), 'afterSha256': row_hash(new)},
                'Independently reviewed source successor differs: ' + ref)
        changed.add(ref)
    return changed


def check_reading_predecessor(path, accepted_raw, reading_raw):
    # Accepted Para 21 changed only the preceding 33:1–30 rows in shared033.
    # Para 22's predecessor rows must still be exactly those actually read.
    shared = {'source-vault/easy-hindi/surah-033.json', 'data/easy-hindi/033.json',
              'app/src/main/assets/easy-hindi/033.json'}
    if path not in shared:
        require(accepted_raw == reading_raw, 'Para 22 predecessor content changed: ' + path)
        return
    accepted, reading = read_json(accepted_raw), read_json(reading_raw)
    if path.startswith('app/'):
        require({k: v for k, v in accepted.items() if k != 'verses'} ==
                {k: v for k, v in reading.items() if k != 'verses'}, 'Shared033 runtime shape changed')
        accepted_rows = {f'33:{n}': row for n, row in accepted['verses'].items()}
        reading_rows = {f'33:{n}': row for n, row in reading['verses'].items()}
    else:
        accepted_rows, reading_rows = ({row['ref']: row for row in rows} for rows in (accepted, reading))
        require(len(accepted_rows) == len(accepted) and len(reading_rows) == len(reading),
                'Duplicate shared033 predecessor ayah')
    require(list(accepted_rows) == list(reading_rows) == [f'33:{n}' for n in range(1, 74)],
            'Shared033 predecessor ayah inventory changed')
    require(all(accepted_rows[ref] == reading_rows[ref] for ref in REFS if ref.startswith('33:')),
            'Reviewed Para 22 predecessor row changed in shared033')


def verify_changes(receipt, root=ROOT):
    for path in SOURCE_PATHS | GENERATED_PATHS:
        check_reading_predecessor(path, original(path), reading_original(path))
    require(set(receipt['sourceFiles']) == SOURCE_PATHS, 'Four exact source files are required')
    transitions, changed, paragraphs = receipt['sourceTransitions'], set(), set()
    require(transitions and set(transitions) <= set(REFS), 'Reviewed source transition scope differs')
    for path in sorted(SOURCE_PATHS):
        old_raw, new_raw = original(path), safe_bytes(root, path)
        before, after = read_json(old_raw), read_json(new_raw)
        changed |= check_source_transition(before, after, transitions)
        require(sha(new_raw) == receipt['sourceFiles'][path], 'Reviewed source file bytes differ: ' + path)
        # Source rows occupy one line each; unchanged rows and surrounding syntax
        # must retain their original bytes, not merely equivalent parsed values.
        old_lines, new_lines = old_raw.splitlines(keepends=True), new_raw.splitlines(keepends=True)
        require(len(old_lines) == len(new_lines), 'Source line inventory changed: ' + path)
        for old_line, new_line in zip(old_lines, new_lines):
            if old_line != new_line:
                old_row = read_json(old_line.strip().rstrip(b','))
                require(old_row['ref'] in changed, 'Unreviewed source line changed: ' + path)
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(changed == set(transitions) and paragraphs == set(receipt['mainHindiRefs']),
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
            if prefix + ref not in changed:
                require(old_rows[ref] == new_rows[ref], 'Unreviewed generated ayah changed: ' + prefix + ref)
    return changed, paragraphs


def metadata_updates(root=ROOT):
    before = read_json(original(MANIFEST))
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED', 'Accepted provenance marker changed')
    return {'version': EDITION,
            'reviewStatus': '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]),
            'priorJuzTwentySixDeepReviewAudit': before['latestAudit'],
            'priorJuzTwentyFourMainTwentyIntegrationAudit': before['priorJuzTwentyFourFinalRereadAudit'],
            'latestAudit': read_json(safe_bytes(root, DIRECTORY + '/latest-audit.json'))}


def verify_metadata(helper, receipt, root=ROOT):
    updates = metadata_updates(root)
    require(row_hash(updates['latestAudit']) == receipt['latestAuditSha256'], 'Reviewed audit metadata differs')
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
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
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body
                                      for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in new_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()}, 'Builder metadata differs from its receipt')


def check_compiled_bytes(path, actual, expected):
    require(actual == expected, 'Stale generated content: ' + path)


def verify_identities(layers, canonical):
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete 169-ayah order is required')
    identities = []
    for ref, row in layers['runtime'].items():
        covered = []
        visible = set()
        for clause in row['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last and all(value.strip() for value in (context, note, base)),
                        'Every canonical Arabic word needs its complete individual card: ' + ref)
                covered.append(first)
            for part in clause['hindi']:
                if part[0] and any(lexical(char) for char in part[1]):
                    visible.update([part[0]] + (part[2] if len(part) == 3 else []))
        require(covered == list(range(1, len(canonical[ref]) + 1)) and visible == set(covered),
                'Missing, grouped, duplicate, or invisible canonical Arabic word: ' + ref)
        exported = [word for clause in layers['expanded'][ref]['clauses'] for word in clause['arTokens']]
        require([(word['id'], word['text']) for word in exported]
                == [(f'w{n}', arabic) for n, arabic in enumerate(canonical[ref], 1)],
                'Canonical Arabic export identity differs: ' + ref)
        identities.extend(f'Q:{ref}:W:{n}' for n in covered)
    require(len(identities) == len(set(identities)) == 2638, 'Exactly 2,638 canonical body identities are required')


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(yes for yes, _ in itertools.groupby(text, lexical))


def compile_scope(root=ROOT, *, compare_files=True):
    sys.path.insert(0, str(Path(root) / 'tools'))
    builder = module('para22_current_builder', Path(root) / BUILDER)
    canonical = builder.canonical_words(Path(root))
    layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            ref, arabic = authored['ref'], canonical[authored['ref']]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            compiled = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                        'wordCount': len(arabic),
                        'clauses': [builder.runtime_clause(clause, row.get('wordMeanings', {}), arabic)
                                    for clause in row['clauses']]}
            export = builder.expanded(row, arabic)
            runtime['verses'][ref.split(':')[1]] = compiled
            exported.append(export)
            if ref in REFS:
                for name, value in (('source', authored), ('runtime', compiled), ('expanded', export)):
                    require(ref not in layers[name], 'Duplicate Para 22 ayah')
                    layers[name][ref] = value
        if compare_files:
            for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                                (f'data/easy-hindi/{surah:03}.json', exported)):
                check_compiled_bytes(path, safe_bytes(root, path), builder.encode(value))
    verify_identities(layers, canonical)
    counts = {'ayahs': 169, 'arabicBodyWords': 2638, 'openingWords': 12,
              'authoredClauses': sum(len(row['clauses']) for row in layers['source'].values()),
              'runtimeClauses': 0, 'hindiFragments': 0, 'localHindiLexicalTargets': 0,
              'continuedHindiLexicalTargets': 0, 'neutralHindiLexicalTargets': 0,
              'continuedFragments': 0, 'neutralFragments': 0}
    for row in layers['runtime'].values():
        for clause in row['clauses']:
            counts['runtimeClauses'] += 1
            for part in clause['hindi']:
                counts['hindiFragments'] += 1
                count = runs(part[1])
                kind = 'local' if part[0] else 'continued' if len(part) == 3 else 'neutral'
                counts[kind + 'HindiLexicalTargets'] += count
                if count and kind != 'local':
                    counts[kind + 'Fragments'] += 1
    opening_path = 'app/src/main/assets/fatiha-hindi.json'
    raw = safe_bytes(root, opening_path)
    require(raw == original(opening_path), 'Reviewed opening bytes changed')
    opening = read_json(raw)['verses']['1']
    require([(link[0], link[1]) for clause in opening for link in clause['links']]
            == [(n, n) for n in range(1, 5)] and len(canonical['1:1']) == 4,
            'Each opening needs its four independent canonical word identities')
    identities = [f'Q:{surah}:1:B:{n}' for surah in (34, 35, 36) for n in range(1, 5)]
    require(len(set(identities)) == counts['openingWords'], 'Opening identities were collapsed')
    counts['openingHindiLexicalTargets'] = 3 * sum(runs(part[1]) for clause in opening
                                                for part in clause['hindi'] if part[0])
    require(counts['openingHindiLexicalTargets'] == 36, 'Three preserved opening inventories differ')
    return layers, counts


def apply_transitions(contract, rows, allowed_refs):
    require(contract['baselineCommit'] == READING_BASELINE, 'Fixture transition baseline differs')
    require(contract['appliesAfter'] == 'juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json',
            'Fixture transitions must follow every accepted historical overlay')
    require(set(contract['files']) == set(rows), 'Fixture transition file inventory differs')
    result, seen = copy.deepcopy(rows), set()
    for item in contract['transitions']:
        path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
        index, old, new = item['index'], item['before'], item['after']
        require(path in result and type(index) is int and 0 <= index < len(result[path])
                and (path, index) not in seen, 'Invalid or duplicate fixture transition')
        seen.add((path, index))
        require(result[path][index] == old and old != new, 'Exact stale fixture predecessor differs')
        identity = {'ref': old['ref'], **({'word': old['word']} if 'word' in old else {})}
        require(item['identity'] == identity and old['ref'] in allowed_refs and new['ref'] == old['ref']
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Fixture identity, scope, or explanation differs')
        require(new.get('word') == old.get('word') or item['file'] == 'reverse-cases.json',
                'A non-reverse fixture changed its Arabic identity')
        result[path][index] = new
    require({path for path, _ in seen} == set(rows), 'Unused fixture file transition')
    return result


def transitioned_fixtures(root=ROOT):
    contract = read_json(safe_bytes(root, DIRECTORY + '/inherited-fixture-transitions.json'))
    rows = {}
    for path, digest in contract['files'].items():
        raw = safe_bytes(root, path)
        require(raw == original(path) and sha(raw) == digest, 'Historical fixture bytes changed: ' + path)
        rows[path] = read_json(raw)
    for previous in (
        'juz-27-second-review-2026-12-08/native-fixture-transition-cases.json',
        'juz-27-fresh-reread-2026-12-09/native-fixture-transition-cases.json',
        'juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json',
    ):
        earlier = read_json(safe_bytes(root, 'docs/easy-hindi-reviews/' + previous))
        for item in earlier['transitions']:
            path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if path in rows:
                require(rows[path][item['index']] == item['before'], 'Inherited fixture transition order differs')
                rows[path][item['index']] = item['after']
    return apply_transitions(contract, rows, set(REFS)), len(contract['transitions'])


def verify_semantics(layers, receipt, root=ROOT):
    expected_files = ({kind + '-cases.json' for kind in KINDS}
                      | {'inherited-fixture-transitions.json', 'native-count-transitions.json', 'semantic-oracles.md'})
    require(set(receipt['fixtureFiles']) == expected_files, 'Every fresh semantic fixture must be sealed')
    for name, digest in receipt['fixtureFiles'].items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Independently reviewed fixture differs: ' + name)
    previous = module('retained_para22_semantics', Path(root) / PREVIOUS / 'verify.py')
    previous.ROOT = Path(root)
    overlays, transitions = transitioned_fixtures(root)
    combined, fresh_count, inherited_count = {}, 0, 0
    for kind in KINDS:
        path = PREVIOUS + '/' + kind + '-cases.json'
        inherited = overlays.get(path, read_json(safe_bytes(root, path)))
        fresh = read_json(safe_bytes(root, DIRECTORY + '/' + kind + '-cases.json'))
        require(isinstance(fresh, list), 'Fresh fixture set is not a list: ' + kind)
        inherited_count += len(inherited)
        fresh_count += len(fresh)
        combined[kind] = inherited + fresh
        if kind in ('continuation', 'ellipsis'):
            combined[kind].sort(key=lambda case: (REFS.index(case['ref']),
                                                layers['source'][case['ref']]['fullAyahEasy'].index(case['text'])))
    require(fresh_count > 0, 'Independent fresh semantic cases are required')
    # Reuse the entire old semantic checker. Only its fixture location changes;
    # no old publication hash, coverage receipt, or reading ledger is rewritten.
    with tempfile.TemporaryDirectory(prefix='para22-semantic-view-') as directory:
        previous.HERE = Path(directory)
        for kind, cases in combined.items():
            (previous.HERE / (kind + '-cases.json')).write_text(json.dumps(cases, ensure_ascii=False))
        result = previous.verify_oracles(layers)
    # Some even older combined-para suites also mention this passage. Any exact
    # transitioned assertion there remains active, not just the latest fixtures.
    extra = 0
    cards = {(ref, link[0]): link for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for link in clause['links']}
    for path, cases in overlays.items():
        if path.startswith(PREVIOUS + '/'):
            continue
        kind = Path(path).name.removesuffix('-cases.json')
        for case in cases:
            if case.get('ref') not in REFS:
                continue
            extra += 1
            if kind in ('literal', 'reverse'):
                check = previous.verify_literal if kind == 'literal' else previous.verify_reverse
                for layer in ('source', 'runtime'):
                    check(layers[layer][case['ref']], case)
            elif kind in ('base', 'note'):
                card = cards[case['ref'], case['word']]
                require(card[4] == case['base'], 'Earlier standalone word meaning differs')
                if kind == 'note':
                    require(card[2] == case['context'] and case['noteContains'] in card[3],
                            'Earlier complete word-card expectation differs')
            else:
                raise ValueError('Unsupported earlier semantic fixture transition: ' + path)
    old_cards = {}
    for surah in SURAHS:
        for row in read_json(original(f'data/easy-hindi/{surah:03}.json')):
            if row['ref'] in REFS:
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        old_cards[row['ref'], int(word['id'][1:])] = tuple(
                            word[field] for field in ('baseMeaning', 'contextMeaning', 'teacherNote'))
    changed_cards = {key for key, old in old_cards.items() if old != (cards[key][4], cards[key][2], cards[key][3])}
    fresh_notes = read_json(safe_bytes(root, DIRECTORY + '/note-cases.json'))
    require(changed_cards <= {(case['ref'], case['word']) for case in fresh_notes},
            'A changed word card lacks a fresh independent meaning/note expectation')
    return {'inheritedSemanticCases': inherited_count, 'freshSemanticCases': fresh_count,
            'earlierRetainedSemanticCases': extra, 'exactInheritedFixtureTransitions': transitions,
            'changedEffectiveWordCards': len(changed_cards),
            'changedStandaloneBaseMeanings': sum(old_cards[key][0] != cards[key][4] for key in changed_cards),
            'semanticCoverage': result}


def verify_readings(receipt, root=ROOT):
    require(set(receipt['readingFiles']) == READING_FILES, 'Complete actual reading receipts are required')
    for name, digest in receipt['readingFiles'].items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Manually authored reading receipt changed: ' + name)
    lead = read_json(safe_bytes(root, DIRECTORY + '/root-reading.json'))
    require((lead['baselineCommit'], lead['baselineTree']) == (READING_BASELINE, READING_BASELINE_TREE)
            and (lead['integrationBaselineCommit'], lead['integrationBaselineTree']) == (BASELINE, BASELINE_TREE)
            and lead['rootCompleteSecondPass']['refs'] == REFS
            and (lead['bodyAyahs'], lead['arabicBodyWords'], lead['additionalOpeningWords']) == (169, 2638, 12),
            'Actual complete reading scope or predecessor differs')
    return {'authenticatedReadingReceipts': len(READING_FILES)}


def row_target_counts(row):
    result = {'local': 0, 'neutral': 0, 'continued': 0}
    for clause in row['clauses']:
        for part in clause['hindi']:
            kind = 'local' if part[0] else 'continued' if len(part) == 3 else 'neutral'
            result[kind] += runs(part[1])
    return result


def verify_native_counts(layers, counts, root=ROOT, *, native_raw=None):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/native-count-transitions.json'))
    require(receipt['baselineCommit'] == READING_BASELINE and receipt['method'].strip(),
            'Native count transition predecessor or method differs')
    before = {}
    for surah in SURAHS:
        packed = read_json(original(f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        before.update({f'{surah}:{number}': row_target_counts(row)
                       for number, row in packed['verses'].items() if f'{surah}:{number}' in REFS})
    after = {ref: row_target_counts(row) for ref, row in layers['runtime'].items()}
    require(list(before) == list(after) == [item['ref'] for item in receipt['perAyah']] == REFS,
            'Native count transition needs all 169 ayahs in order')
    changed = 0
    for item in receipt['perAyah']:
        ref = item['ref']
        delta = {kind: after[ref][kind] - before[ref][kind] for kind in before[ref]}
        require((item['before'], item['after'], item['delta']) == (before[ref], after[ref], delta),
                'Exact per-ayah native target delta differs: ' + ref)
        if any(delta.values()):
            require(isinstance(item.get('reason'), str) and item['reason'].strip(),
                    'Native target count delta lacks an explanation: ' + ref)
            changed += 1
    totals = {name: {kind: sum(row[kind] for row in rows.values()) for kind in ('local', 'neutral', 'continued')}
              for name, rows in (('before', before), ('after', after))}
    opening = counts['openingHindiLexicalTargets']
    total = totals['after']['local'] + opening
    require(receipt['body'] == totals and receipt['openingHindiTargets'] == opening
            and receipt['beforeNativeLocalHindiTargets'] == totals['before']['local'] + opening
            and receipt['afterNativeLocalHindiTargets'] == total
            and receipt['neutralGestureChecks']['before'] == totals['before']['neutral'] * 8
            and receipt['neutralGestureChecks']['after'] == totals['after']['neutral'] * 8,
            'Native body/opening/neutral target totals differ')
    native_raw = safe_bytes(root, NATIVE) if native_raw is None else native_raw
    pattern = r'firstSurah == 29 \? (\d+) : (\d+), hindiTouches\);'
    matches = re.findall(pattern, native_raw.decode())
    accepted = re.findall(pattern, original(NATIVE).decode())
    require(len(accepted) == 1 and int(accepted[0][1]) == receipt['beforeNativeLocalHindiTargets']
            and len(matches) == 1 and matches[0][0] == accepted[0][0]
            and int(matches[0][1]) == total, 'Native Para 22 traversal count is stale')
    return {'nativeTraversalHindiTargets': total, 'nativeTargetDeltaAyahs': changed}


def verify_native(helper, receipt, layers, counts, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    raw = safe_bytes(root, NATIVE)
    current, _ = helper.native_methods(raw)
    native = receipt['native']
    require(len(old) == native['acceptedTestCount'] == 243
            and set(current) == set(old) | set(native['addedMethods']),
            'Inherited or added native test inventory differs')
    changed = {name for name in old if current[name] != old[name]}
    require(changed == set(native['methodTransitions'])
            <= {'juzTwentyTwoSuppliedContextIgnoresTapsAndHoldsAtBothWidths'},
            'An inherited native test body changed beyond the reviewed neutral cases')
    for name in changed:
        item = native['methodTransitions'][name]
        require(item['beforeSha256'] == sha(old[name].encode())
                and item['afterSha256'] == sha(current[name].encode())
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Exact explained inherited native test transition differs: ' + name)
    require(sha(raw) == native['sha256'], 'Native helper/new assertion bytes differ from reviewed changes')
    return {'nativeMethods': len(current), **verify_native_counts(layers, counts, root, native_raw=raw)}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f"""      - name: Prepare accepted Para 26 integration publication
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para26-main-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
"""
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job changed: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    build = '          python3 tools/build_easy_hindi.py\n'
    require(text.count(build) == 1, 'Accepted initial Hindi build command changed')
    text = text.replace(build, f'          python3 {DIRECTORY}/verify.py\n' + build
                        + f'          python3 {DIRECTORY}/verify.py\n'
                        + f'          python3 {DIRECTORY}/test_review.py\n', 1)
    prior = (f'          python3 {MAIN26}/verify_integration.py\n'
             f'          python3 {MAIN26}/test_integration.py\n')
    require(text.count(prior) == 1, 'Accepted Para 26 publication commands changed')
    text = text.replace(prior, f'          python3 {DIRECTORY}/verify.py '
                        '--para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication"\n', 1)
    after_content = ('          python3 tools/build_content.py\n'
                     f'          python3 {MAIN26}/verify_integration.py\n'
                     '          git diff --exit-code HEAD -- source-vault/easy-hindi')
    require(text.count(after_content) == 1, 'Accepted final content build command changed')
    text = text.replace(after_content, '          python3 tools/build_content.py\n'
                        + f'          python3 {DIRECTORY}/verify.py\n'
                        + '          git diff --exit-code HEAD -- source-vault/easy-hindi', 1)
    historical = (f'          python3 {MAIN26}/verify_integration.py --replay-parent "${{{{ matrix.parent }}}}" '
                  '--main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" '
                  '--para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"\n')
    require(text.count(historical) == 1, 'Accepted two-parent historical matrix route changed')
    text = text.replace(historical, f'          python3 {DIRECTORY}/verify.py '
                        '--para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication" '
                        '--replay-parent "${{ matrix.parent }}" '
                        '--main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" '
                        '--para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"\n', 1)
    incoming = module('para22_accepted_workflow_parts', ROOT / MAIN26 / 'verify_integration.py')
    require(incoming.workflow_jobs(text.encode())['reader-taps'] ==
            incoming.workflow_jobs(original(WORKFLOW))['reader-taps'],
            'Accepted parallel reader workflow changed')
    return text.encode()


def verify_retained_para21(root=ROOT):
    path = PARA21 + '/verify_review.py'
    require(safe_bytes(root, path) == original(path), 'Accepted Para 21 semantic guard changed')
    gate = module('para22_retained_para21_semantics', Path(root) / path)
    raw = safe_bytes(root, PARA21 + '/review-contract.json')
    require(sha(raw) == gate.CONTRACT_SHA256, 'Accepted Para 21 reading contract changed')
    contract = read_json(raw)
    require((contract['baselineCommit'], contract['baselineTree']) == (MAIN20_BASELINE, MAIN20_BASELINE_TREE),
            'Accepted Para 21 reading baseline differs')
    for name, digest in contract['evidenceSha256'].items():
        require('/' not in name and sha(safe_bytes(root, PARA21 + '/' + name)) == digest,
                'Accepted Para 21 reading evidence differs: ' + name)
    baseline_entries(PARA21_BASELINE, PARA21_BASELINE_TREE)
    changed, paragraphs = set(), set()
    for source in sorted(gate.SOURCE_PATHS):
        before = [row for row in read_json(gate.original(source)) if row['ref'] in gate.REFS]
        after = [row for row in read_json(safe_bytes(root, source)) if row['ref'] in gate.REFS]
        changed |= gate.check_source_rows(before, after, contract['sourceRows'])
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(changed == set(contract['changedRefs']) and paragraphs == set(contract['changedParagraphRefs'])
            and (len(changed), len(paragraphs)) == (150, 43), 'Accepted Para 21 scoped transitions differ')
    layers, canonical = gate.compile_layers(root)
    expected = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in range(29, 34):
        for kind, path in (
            ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
            ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
            ('expanded', f'data/easy-hindi/{surah:03}.json'),
        ):
            data = read_json(git('show', PARA21_BASELINE + ':' + path))
            rows = ({f'{surah}:{n}': row for n, row in data['verses'].items()} if kind == 'runtime'
                    else {row['ref']: row for row in data})
            expected[kind].update({ref: row for ref, row in rows.items() if ref in gate.REFS})
    require(all(list(rows) == gate.REFS for rows in expected.values()) and layers == expected,
            'Accepted Para 21 source/runtime/export rows changed')
    coverage = gate.verify_semantics(layers, canonical, root)
    require(coverage == contract['coverage'], 'Accepted Para 21 semantic coverage differs')
    readings = gate.verify_readings(contract, layers, root)
    # The original count receipt fixes the adjacent Para 22 branch at 5,494.
    # Authenticate that receipt on its accepted native bytes, then independently
    # check the actual combined branch against both current semantic totals.
    native_count = gate.verify_native_count(layers, coverage, original(NATIVE), root)
    matches = re.findall(r'firstSurah == 29 \? (\d+) : (\d+), hindiTouches\);', safe_bytes(root, NATIVE).decode())
    require(len(matches) == 1 and int(matches[0][0]) == native_count['nativeLocalHindiTargets']
            == coverage['localHindiBodyTargets'] + coverage['openingHindiTargets'],
            'Accepted Para 21 current native traversal count differs')
    return {**coverage, **readings, **native_count,
            'changedSourceAyahs': len(changed), 'changedMainParagraphs': len(paragraphs),
            'exactAcceptedRows': {kind: len(rows) for kind, rows in expected.items()}}


def verify_retained_semantics(root=ROOT):
    path = MAIN26 + '/verify_integration.py'
    require(safe_bytes(root, path) == original(path), 'Accepted Para 26 semantic adapter changed')
    incoming = module('para22_retained_para26_main_semantics', Path(root) / path)
    incoming.load_contract(root)
    para20 = incoming.live_para20(root)
    para21 = verify_retained_para21(root)
    para24 = incoming.live_para24(root)
    para25 = incoming.live_para25(root)
    semantics = module('para22_retained_para26_semantics', Path(root) / PARA26 / 'verify_semantics.py')
    para26 = semantics.verify(semantics.load_data(Path(root)), semantics.load_cases(Path(root) / PARA26))
    publication = module('para22_retained_para26_publication', Path(root) / PARA26 / 'publication.py')
    require(len(publication.verify_source_scope(root)) == 100 and publication.verify_prior_fixtures(root) == 85,
            'Accepted Para 26 source or fixture migrations differ')
    para29_gate = module('para22_retained_para29_semantics', Path(root) / incoming.PARA29 / 'verify_review.py')
    layers = para29_gate.read_layers(Path(root))
    para29, cards = para29_gate.verify_layers(layers, para29_gate.canonical_words(Path(root)))
    para29['independentCases'] = para29_gate.verify_oracles(layers, cards, Path(root) / incoming.PARA29)
    return {'para20': para20, 'para21': para21, 'para24': para24,
            'para25And27': para25, 'para26': para26, 'para29': para29}


def verify(root=ROOT):
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    receipt = reviewed_inputs(root)
    changed, paragraphs = verify_changes(receipt, root)
    verify_metadata(helper, receipt, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact historical routing')
    layers, counts = compile_scope(root)
    semantics = verify_semantics(layers, receipt, root)
    readings = verify_readings(receipt, root)
    coverage = {**counts, 'changedSourceAyahs': len(changed), 'changedMainParagraphs': len(paragraphs),
                'changedEffectiveWordCards': semantics['changedEffectiveWordCards'],
                'changedStandaloneBaseMeanings': semantics['changedStandaloneBaseMeanings']}
    require(coverage == receipt['coverage']
            == read_json(safe_bytes(root, DIRECTORY + '/coverage-counts.json')),
            'Published coverage counts differ from current verified inputs')
    native = verify_native(helper, receipt, layers, counts, root)
    retained = verify_retained_semantics(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'readingBaselineCommit': READING_BASELINE, 'readingBaselineTree': READING_BASELINE_TREE,
            'edition': EDITION, **coverage, **semantics, **readings, **native,
            'preservedAcceptedFiles': preserved, 'retainedAcceptedOtherParaSemantics': retained,
            'physicalDeviceTestPerformed': False}


def check_para20_snapshot_identity(commit, tree):
    require((commit, tree) == (PARA20_BASELINE, PARA20_BASELINE_TREE),
            'Historical Para 20 replay requires its exact 7200 publication')


def authenticate_para20_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical Para 20 replay requires a separate accepted publication worktree')
    check_para20_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                                   git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, baseline_raw=para20_original(CONTENT_MANIFEST))
        else:
            require(blob(raw) == digest, 'Accepted Para 20 replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay_para20(snapshot):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries(PARA20_BASELINE, PARA20_BASELINE_TREE)
    verify()
    authenticate_para20_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PARA20 + '/verify_integration.py'],
        [PARA20 + '/test_integration.py'],
        ['tools/build_content.py'],
        [PARA20 + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + PARA20_BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_para20_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': PARA20_BASELINE, 'acceptedTree': PARA20_BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


def check_main20_snapshot_identity(commit, tree):
    require((commit, tree) == (MAIN20_BASELINE, MAIN20_BASELINE_TREE),
            'Historical Para 24/20 replay requires its exact dd3 publication')


def authenticate_main20_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical Para 24/20 replay requires a separate accepted publication worktree')
    check_main20_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                                   git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, baseline_raw=main20_original(CONTENT_MANIFEST))
        else:
            require(blob(raw) == digest, 'Accepted Para 24/20 replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay_main20(snapshot, para24, para20, published, accepted, para25, para27_fresh, para27_second):
    paths = [Path(path).resolve() for path in
             (snapshot, para24, para20, published, accepted, para25, para27_fresh, para27_second)]
    require(len(set(paths + [ROOT])) == 9, 'Each publication replay needs a separate exact worktree')
    snapshot, para24, para20, published, accepted, para25, para27_fresh, para27_second = paths
    entries = baseline_entries(MAIN20_BASELINE, MAIN20_BASELINE_TREE)
    verify()
    authenticate_main20_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [MAIN20 + '/verify_integration.py'],
        [MAIN20 + '/test_integration.py'],
        [MAIN20 + '/verify_integration.py', '--para24-snapshot', str(para24),
         '--para20-snapshot', str(para20), '--published-snapshot', str(published),
         '--accepted-snapshot', str(accepted), '--para25-snapshot', str(para25),
         '--para27-fresh-snapshot', str(para27_fresh), '--para27-second-snapshot', str(para27_second)],
        ['tools/build_content.py'],
        [MAIN20 + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + MAIN20_BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_main20_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': MAIN20_BASELINE, 'acceptedTree': MAIN20_BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


def check_para26_snapshot_identity(commit, tree):
    require((commit, tree) == (BASELINE, BASELINE_TREE),
            'Historical Para 26 integration replay requires its exact ff573 publication')


def authenticate_para26_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical Para 26 replay requires a separate accepted publication worktree')
    check_para26_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                                  git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted Para 26 replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay_para26(snapshot, replay_parent=None, main_snapshot=None, para26_snapshot=None):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries()
    verify()
    authenticate_para26_snapshot(snapshot, entries)
    if replay_parent is None:
        require(main_snapshot is None and para26_snapshot is None, 'Parent paths require a replay selection')
        commands = [
            ['tools/build_easy_hindi.py'],
            [MAIN26 + '/verify_integration.py'],
            [MAIN26 + '/test_integration.py'],
            ['tools/build_content.py'],
            [MAIN26 + '/verify_integration.py'],
        ]
    else:
        require(replay_parent in ('main', 'para26') and main_snapshot and para26_snapshot,
                'Select one accepted parent with both exact parent snapshot paths')
        main_snapshot, para26_snapshot = Path(main_snapshot).resolve(), Path(para26_snapshot).resolve()
        require(len({ROOT, snapshot, main_snapshot, para26_snapshot}) == 4,
                'Current and historical publication worktrees must be distinct')
        commands = [[MAIN26 + '/verify_integration.py', '--replay-parent', replay_parent,
                     '--main-snapshot', str(main_snapshot), '--para26-snapshot', str(para26_snapshot)]]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    try:
        for command in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_para26_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'replayedParent': replay_parent, 'historicalCommands': commands,
            'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == READING_BASELINE,
            'Historical replay requires the exact accepted Para 25 publication worktree')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, baseline_raw=reading_original(CONTENT_MANIFEST))
        else:
            require(blob(raw) == digest, 'Accepted-main replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para25_fresh, para27_fresh, para27_second):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries(READING_BASELINE, READING_BASELINE_TREE)
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [LATEST + '/verify_integration.py'],
        [LATEST + '/test_integration.py'],
        [LATEST + '/verify_integration.py', '--accepted-snapshot', str(Path(para25_fresh).resolve()),
         '--para27-fresh-snapshot', str(Path(para27_fresh).resolve()),
         '--para27-second-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [LATEST + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + READING_BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': READING_BASELINE, 'acceptedTree': READING_BASELINE_TREE,
            'integrationBaselineCommit': BASELINE, 'integrationBaselineTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--para26-publication-snapshot', type=Path,
                        help='Run unchanged Para 26 publication controls on ff573')
    parser.add_argument('--replay-parent', choices=('main', 'para26'))
    parser.add_argument('--main-snapshot', type=Path)
    parser.add_argument('--para26-snapshot', type=Path)
    parser.add_argument('--main20-snapshot', type=Path,
                        help='Replay the unchanged Para 24/20 union on its exact dd3 publication')
    parser.add_argument('--para24-snapshot', type=Path)
    parser.add_argument('--published-snapshot', type=Path)
    parser.add_argument('--para25-snapshot', type=Path)
    parser.add_argument('--para20-snapshot', type=Path,
                        help='Replay the unchanged Para 20 gates on their exact 7200 publication')
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para25-fresh-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.accepted_snapshot, args.para25_fresh_snapshot,
             args.para27_fresh_snapshot, args.para27_second_snapshot)
    newer = (args.main20_snapshot, args.para24_snapshot, args.published_snapshot, args.para25_snapshot)
    if args.para26_publication_snapshot:
        require(not any(paths + newer + (args.para20_snapshot,)),
                'Para 26 publication replay cannot mix older replay arguments')
        require(bool(args.replay_parent) == bool(args.main_snapshot) == bool(args.para26_snapshot),
                'Supply a parent selection and both exact parent paths together')
        result = replay_para26(args.para26_publication_snapshot, args.replay_parent,
                               args.main_snapshot, args.para26_snapshot)
    elif args.replay_parent or args.main_snapshot or args.para26_snapshot:
        require(False, 'Parent workflow replay requires --para26-publication-snapshot')
    elif args.main20_snapshot:
        complete = (args.main20_snapshot, args.para24_snapshot, args.para20_snapshot, args.published_snapshot,
                    args.accepted_snapshot, args.para25_snapshot, args.para27_fresh_snapshot,
                    args.para27_second_snapshot)
        require(all(complete) and not args.para25_fresh_snapshot,
                'Para 24/20 replay needs all eight exact publication worktrees')
        result = replay_main20(*complete)
    else:
        require(not any(newer), 'Para 24/20 historical paths require --main20-snapshot')
        require(all(paths) or not any(paths), 'Historical replay needs all four accepted worktrees')
        require(not (args.para20_snapshot and any(paths)), 'Choose one authenticated publication replay at a time')
        result = replay_para20(args.para20_snapshot) if args.para20_snapshot else replay(*paths) if all(paths) else verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
