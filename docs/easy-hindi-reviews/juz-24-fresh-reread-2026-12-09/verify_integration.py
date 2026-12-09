#!/usr/bin/env python3
"""Verify the exact reviewed Para24 successors and preserve historical gates.

This checks authored expectations and compilation, not Arabic/Hindi semantics.
Para24 review scripts and fixtures retain their original reading provenance.
Their historical contracts run in an authenticated accepted checkout; only
enumerated, explained fixture successors are used for the current reader. The
live preservation boundary is the later accepted main, including its Para20
and Para29 content, runtime changes and tests.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
INTEGRATION_BASELINE = '7200dccee529bcfaae322b8278fa1da0a2737def'
INTEGRATION_BASELINE_TREE = 'b363fe71b304550cf905cbca053dc980295d014c'
EDITION = '1.3.74'
CONTRACT_SHA256 = 'f5fc7a60618d67b71d7b666f32645380d3e1043eb4ca8ec240f6d4f60a8950da'
PREVIOUS = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
EARLIER = 'docs/easy-hindi-reviews/juz-23-24-review'
PARA25 = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
PARA20 = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
PUBLICATION = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (39, 40, 41)
REFS = ([f'39:{v}' for v in range(32, 76)] + [f'40:{v}' for v in range(1, 86)]
        + [f'41:{v}' for v in range(1, 47)])
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST, NATIVE, BUILDER, WORKFLOW, PYTHON_TESTS}
NEW_NATIVE_METHODS = {
    'juzTwentyFourFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyFourFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyFourFreshRereadWordCardsAtBothWidths',
}
FIXTURE_NAMES = ('native-literal-cases.json', 'native-reverse-cases.json',
                 'native-card-cases.json', 'summary-cases.json',
                 'native-fixture-transitions.json', 'changes.json')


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


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe input path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected input: ' + relative)
    require(current.is_file(), 'Missing input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Input mode differs: ' + relative)
    return current.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def accepted(path):
    return git('show', INTEGRATION_BASELINE + ':' + path)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries(commit=INTEGRATION_BASELINE, tree=INTEGRATION_BASELINE_TREE):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted baseline tree differs')
    entries = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            entries[path.decode()] = (mode, digest)
    return entries


def contract(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(sha(raw) == CONTRACT_SHA256, 'Reviewed input seals changed')
    result = read_json(raw)
    require(result['baselineCommit'] == BASELINE and result['baselineTree'] == BASELINE_TREE,
            'Reviewed input baseline differs')
    require(result['integrationBaselineCommit'] == INTEGRATION_BASELINE and
            result['integrationBaselineTree'] == INTEGRATION_BASELINE_TREE,
            'Accepted integration baseline differs')
    require(set(result['files']) == {BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS} |
            {DIRECTORY + '/' + name for name in FIXTURE_NAMES}, 'Reviewed file seal inventory differs')
    for path, digest in result['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed input changed: ' + path)
    return result


def content_manifest(raw, root, predecessor=accepted):
    original_raw = predecessor(CONTENT_MANIFEST)
    before, after = read_json(original_raw), read_json(raw)
    require(set(before) == set(after) and
            {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Quran content changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original_raw or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match the generated database')


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    helper = module('para24_preserved_publication', Path(root) / PUBLICATION)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper.verify_extra_paths(root, set(entries) | added)
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, sealed):
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source row inventory changed')
    changed, paragraphs = set(), set()
    for old, new in zip(before, after):
        ref = old['ref']
        if old == new:
            require(ref not in sealed, 'An accepted correction disappeared: ' + ref)
            continue
        require(ref in REFS and ref in sealed, 'Unreviewed source row changed: ' + ref)
        require(set(sealed[ref]) == {'before', 'after'} and
                row_hash(old) == sealed[ref]['before'] and row_hash(new) == sealed[ref]['after'],
                'Exact reviewed predecessor/successor differs: ' + ref)
        changed.add(ref)
        if old['fullAyahEasy'] != new['fullAyahEasy']:
            paragraphs.add(ref)
    return changed, paragraphs


def verify_sources(sealed, root=ROOT):
    changed, paragraphs = set(), set()
    require(len(sealed) == 68 and set(sealed) <= set(REFS), 'Exactly68 reviewed Para24 rows required')
    for path in sorted(SOURCE_PATHS):
        require(original(path) == accepted(path),
                'Concurrent accepted main changed the manually reviewed source predecessor: ' + path)
        old, new = read_json(original(path)), read_json(safe_bytes(root, path))
        subset = {ref: value for ref, value in sealed.items() if ref in {r['ref'] for r in old}}
        delta, text_delta = check_source_transition(old, new, subset)
        changed.update(delta)
        paragraphs.update(text_delta)
    require(changed == set(sealed) and len(paragraphs) == 16, 'Reviewed source/paragraph inventory differs')
    ledger = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require(ledger['baselineCommit'] == BASELINE and ledger['evidenceKind'] == 'MECHANICAL_SOURCE_DIFF_NOT_READING_EVIDENCE',
            'Source-diff ledger must not claim to be a manual reading')
    require({row['ref']: {'before': row['beforeSha256'], 'after': row['afterSha256']}
             for row in ledger['changes']} == sealed and len(ledger['changes']) == len(sealed),
            'Mechanical source ledger differs from sealed review')
    return changed, paragraphs


def verify_metadata(receipt, root=ROOT):
    raw = safe_bytes(root, MANIFEST)
    require(raw == safe_bytes(root, RUNTIME_MANIFEST), 'Runtime/export manifests differ')
    before, after = read_json(accepted(MANIFEST)), read_json(raw)
    require(set(after) == set(before) | {'paraTwentyFourFreshRereview'}, 'Manifest fields changed unexpectedly')
    require(after['version'] == EDITION and after['paraTwentyFourFreshRereview'] == receipt['manifestMetadata'],
            'Fresh Para24 metadata differs')
    for key in before:
        if key not in ('version', 'surahs'):
            require(before[key] == after[key], 'Historical manifest metadata changed: ' + key)
    require(len(before['surahs']) == len(after['surahs']), 'Surah manifest inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        number = old['surah']
        require(set(old) == set(new), 'Surah manifest shape changed')
        expected = dict(old)
        if number in SURAHS:
            expected['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json'))
            expected['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json'))
        require(new == expected, f'Unexpected or stale surah manifest entry: {number}')


def verify_compilation(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    for number in SURAHS:
        rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json'))
        runtime, exported = {'format': 2, 'surah': number, 'verses': {}}, []
        for authored in rows:
            arabic = canonical[authored['ref']]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            runtime['verses'][authored['ref'].split(':')[1]] = {
                'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                'wordCount': len(arabic),
                'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), arabic)
                            for c in row['clauses']]}
            exported.append(builder.expanded(row, arabic))
        for path, value in ((f'app/src/main/assets/easy-hindi/{number:03}.json', runtime),
                            (f'data/easy-hindi/{number:03}.json', exported)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale compiler output: ' + path)
    old = module('para24_preserved_semantic_gate', Path(root) / PREVIOUS / 'verify_review.py')
    layers = old.read_layers(root)
    counts = old.verify_cards_and_targets(layers, canonical)
    counts.update(old.verify_opening_scope(root))
    counts['runtimeClauses'] = sum(len(row['clauses']) for row in layers['runtime'].values())
    counts['authoredClauses'] = sum(len(row['clauses']) for row in layers['source'].values())
    counts['hindiFragments'] = sum(len(c['hindi']) for r in layers['runtime'].values() for c in r['clauses'])
    return old, layers, counts


def apply_transitions(overlay, rows):
    require(overlay['baselineCommit'] == BASELINE and overlay['appliesAfter'] ==
            'juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json', 'Historical overlay order differs')
    require(len(overlay['transitions']) == 18, 'Exactly18 reviewed inherited assertions required')
    result = copy.deepcopy(rows)
    seen = set()
    for item in overlay['transitions']:
        key = f'docs/easy-hindi-reviews/{item["directory"]}/{item["file"]}'
        index = item['index']
        require(key in rows and type(index) is int and 0 <= index < len(rows[key]) and
                (key, index) not in seen, 'Unknown, duplicate or out-of-range fixture successor')
        seen.add((key, index))
        before, after = item['before'], item['after']
        require(rows[key][index] == before and item['identity'] ==
                {'ref': before['ref'], 'word': before['word']}, 'Exact inherited predecessor differs')
        require(before['ref'] in REFS and after['ref'] == before['ref'] and item['reason'].strip(),
                'Fixture successor scope/reason differs')
        if before['word'] != after['word']:
            require(key == PREVIOUS + '/reverse-cases.json' and index == 90 and
                    before == {'ref': '39:61', 'word': 1, 'anchor': 'अल्लाह उन्हें कामयाबी', 'text': 'उन्हें'} and
                    after == {**before, 'word': 3}, 'Unreviewed reverse identity change')
        result[key][index] = after
    require({key for key, _ in seen} == set(overlay['files']), 'Unused or missing fixture-file declaration')
    return result


def verify_fixtures(old, layers, root=ROOT):
    overlay = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    rows = {}
    for path, digest in overlay['files'].items():
        raw = safe_bytes(root, path)
        require(sha(raw) == digest and raw == original(path), 'Historical fixture bytes changed: ' + path)
        rows[path] = read_json(raw)
    successors = apply_transitions(overlay, rows)
    retained = {}
    for directory, label in ((PREVIOUS, 'old24'), (EARLIER, 'old23and24')):
        cases = {}
        for kind in old.KINDS:
            path = directory + f'/{kind}-cases.json'
            values = successors.get(path, read_json(safe_bytes(root, path)))
            cases[kind] = [case for case in values if case['ref'] in REFS]
        retained[label] = old.verify_oracles(layers, cases)
    continuity = old.verify_clauses_and_continuity(layers)
    regressions = old.verify_regressions(layers)
    fresh = {kind: read_json(safe_bytes(root, DIRECTORY + '/' + name)) for kind, name in (
        ('literal', 'native-literal-cases.json'), ('reverse', 'native-reverse-cases.json'),
        ('note', 'native-card-cases.json'))}
    counts = old.verify_oracles(layers, fresh)
    summaries = read_json(safe_bytes(root, DIRECTORY + '/summary-cases.json'))
    require(summaries == [
            {'ref': '39:48', 'teacherSummary': 'उनकी कमाई की बुराइयाँ सामने होंगी और जिस सज़ा का वे मज़ाक उड़ाते थे, वही उन्हें घेर लेगी।'},
            {'ref': '40:4', 'teacherSummary': 'इनकार करने वालों को शहरों में बेरोकटोक घूमते देखकर धोखा न खाओ।'}],
            'Independent summary expectation differs')
    for case in summaries:
        for name in ('source', 'runtime', 'expanded'):
            require(layers[name][case['ref']]['teacherSummary'] == case['teacherSummary'],
                    'Reviewed teacher summary differs: ' + name)
    covered = {case['ref'] for category in fresh.values() for case in category} | {c['ref'] for c in summaries}
    return {'freshCases': counts, 'retainedCases': retained, 'exactFixtureTransitions': len(overlay['transitions']),
            'summaryCases': len(summaries), **continuity, **regressions}, covered


def verify_native(helper, root=ROOT):
    before, _ = helper.native_methods(accepted(NATIVE))
    after, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(before) == 229 and set(after) == set(before) | NEW_NATIVE_METHODS,
            'All229 inherited methods and exactly3 new methods must remain')
    require(all(after[name] == body for name, body in before.items()), 'Inherited native test body changed')
    old_python, new_python = accepted(PYTHON_TESTS), safe_bytes(root, PYTHON_TESTS)
    require(helper.python_test_cases(old_python) == helper.python_test_cases(new_python)
            and len(helper.python_test_cases(new_python)) == 110, 'All110 existing Python cases must remain')
    def classes(raw):
        return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
                if isinstance(node, ast.ClassDef)}
    require(classes(old_python) == classes(new_python), 'An inherited Python test class changed')
    return len(after)


def verify_retained_para20(root=ROOT):
    preserved = module('para24_preserved_para20_semantics', Path(root) / PARA20 / 'verify_integration.py')
    layers, counts = preserved.verify_compilation(root)
    cases = preserved.verify_semantic_fixtures(layers, root)
    neutral = preserved.verify_neutral_fixtures(layers, root)
    inherited = preserved.verify_historical_fixtures(root)
    return {**counts, **cases, 'neutralSemanticCases': neutral, **inherited}


def verify(root=ROOT):
    receipt = contract(root)
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    changed, paragraphs = verify_sources(receipt['sourceRows'], root)
    verify_metadata(receipt, root)
    old, layers, counts = verify_compilation(root)
    fixtures, covered = verify_fixtures(old, layers, root)
    require(covered == changed, 'Every corrected ayah needs an independent fresh expectation')
    require(counts == receipt['coverage'], 'Published coverage differs from verified current inputs')
    methods = verify_native(helper, root)
    para20 = verify_retained_para20(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'integrationBaselineCommit': INTEGRATION_BASELINE,
            'integrationBaselineTree': INTEGRATION_BASELINE_TREE,
            'edition': EDITION, **counts, **fixtures, 'changedSourceAyahs': len(changed),
            'changedFullHindiParagraphs': len(paragraphs), 'preservedAcceptedFiles': preserved,
            'retainedCurrentPara20Semantics': para20,
            'nativeMethods': methods, 'semanticReadingPerformedByThisScript': False,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, entries, commit=BASELINE, predecessor=original):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == commit,
            'Historical replay requires the exact accepted ' + commit[:8] + ' checkout')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, predecessor=predecessor)
        else:
            require(blob(raw) == digest, 'Historical replay input changed: ' + path)
    module('para24_snapshot_publication', snapshot / PUBLICATION).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, integration=False):
    snapshot = Path(snapshot).resolve()
    commit, tree, predecessor = ((INTEGRATION_BASELINE, INTEGRATION_BASELINE_TREE, accepted)
                                if integration else (BASELINE, BASELINE_TREE, original))
    entries = baseline_entries(commit, tree)
    verify()
    authenticate_snapshot(snapshot, entries, commit, predecessor)
    commands = ([
        ['tools/build_easy_hindi.py'],
        [PARA20 + '/verify_integration.py'],
        [PARA20 + '/test_integration.py'],
    ] if integration else [
        ['tools/build_easy_hindi.py'],
        [PREVIOUS + '/verify_review.py'],
        [PREVIOUS + '/test_review_gate.py'],
        [PARA25 + '/verify_integration.py'],
        [PARA25 + '/test_integration.py'],
    ])
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + commit[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries, commit, predecessor)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': commit, 'acceptedTree': tree,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    snapshots = parser.add_mutually_exclusive_group()
    snapshots.add_argument('--accepted-snapshot', type=Path,
                           help='Exact 23dc reading baseline for the preserved Para24/25 publication gates')
    snapshots.add_argument('--integration-snapshot', type=Path,
                           help='Exact 7200 accepted main for the preserved Para20 publication gate')
    args = parser.parse_args()
    try:
        result = (replay(args.integration_snapshot, integration=True) if args.integration_snapshot
                  else replay(args.accepted_snapshot) if args.accepted_snapshot else verify())
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, FileNotFoundError) as error:
        print(json.dumps({'status': 'FAIL', 'reason': str(error)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
