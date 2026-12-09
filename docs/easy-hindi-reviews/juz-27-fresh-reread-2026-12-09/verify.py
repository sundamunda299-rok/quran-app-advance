#!/usr/bin/env python3
"""Verify the five reviewed corrections while retaining accepted review evidence.

The accepted Git tree authenticates every predecessor. Five independently read
successor row hashes constrain the new content; the old and new semantic cases
exercise the live compilation. Exact historical publication checks are replayed
unchanged in their authenticated worktree, never made to bless a later tree.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
PREVIOUS_DIRECTORY = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
BASELINE = '78d1f837bf302a1491d2b22427d06a97987ff960'
BASELINE_TREE = 'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911'
EDITION = '1.3.70'
STATUS_ADDITION = 'JUZ_27_FRESH_REREAD_WITH_FIVE_TARGETED_CORRECTIONS_COMPLETED'
REVIEWED_ROWS = {
    '54:31': '1ad90c1efb1b63f346189f98f0075270649716695e5cde68c4a33e2aae8d59c9',
    '55:75': '5504ca1821f1738f6c8f9074ea9fcc9b7c66f10f9c5dd8922f0f3cbc7b27e730',
    '56:79': 'd612e6e31c2120b109090b822c2d96a30456040c1a30db1587d00e315d76ce3c',
    '56:89': '3e651dbf430b08bf3f41083c0a0627df82da486b834a45a97dcc3c1e5d4bcf3c',
    '57:21': '7171b05605973375762efe8db6a6446f85e21eb7532966ff4d2aa6ddbdda52e4',
}
CHANGED_CARDS = {('54:31', 'w7'), ('55:75', 'w2'),
                 *(('56:79', f'w{i}') for i in range(1, 5)),
                 *(('56:89', f'w{i}') for i in range(1, 4)), ('57:21', 'w4')}
NEW_NATIVE_METHODS = {
    'juzTwentySevenFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentySevenFreshRereadReverseTargetsAtBothWidths',
    'juzTwentySevenFreshRereadWordCardsAtBothWidths',
}
# Sealed after the native changes and their exact inherited transitions are read.
NATIVE_SHA256 = '301fa91a5376e0385332ecd5f5203191c4ab69c0c0f9de6931ff2baa6754019b'
PYTHON_TESTS_SHA256 = 'ccd58e86172feec08f05808150458c0a17e2d80a37ee9a707827a5cceef2463f'
LATEST_AUDIT_SHA256 = 'ee244a204ce0364e185355275062e2f7725ce8d146005beb613b1fe5ebd2500b'
FIXTURE_SHA256 = {
    'native-literal-cases.json': '829d3cb4431046f89ee70d50810d8f6794d1d1de36ca5aa06704ff4f80b390e5',
    'native-reverse-cases.json': '7166eecab9fac4592967c1d2f0aff5276ccf6f4a627cac81cafe2bcbcced0ee3',
    'native-card-cases.json': 'da9df6a9be6166cf27d07dddfc5f9db01070294db0115df3c61d030573cd0b18',
    'native-fixture-transition-cases.json': '9865a502d143f5e34ff74ccae6952338118ebc234350f31996e93c8d358acbb3',
}
SURAHS = range(54, 58)
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


S = module('retained_para27_second_semantics', ROOT / PREVIOUS_DIRECTORY / 'verify_semantics.py')
P = module('retained_para27_second_publication', ROOT / PREVIOUS_DIRECTORY / 'publication.py')
require = P.require
read = S.read
sha = P.sha
row_hash = P.row_hash


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted reread baseline tree differs')
    entries = {}
    for entry in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted Git entry')
            entries[path.decode()] = (mode, digest)
    return entries


def content_manifest(raw, root):
    before, current = P.load_json(original(CONTENT_MANIFEST)), P.load_json(raw)
    require(set(current) == set(before) and
            {k for k in before if before[k] != current[k]} <= {'sqlite_sha256'},
            'Quran pack metadata changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(P.safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match its generated pack')


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = P.safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(P.blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    new_files = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            P.safe_bytes(root, relative, '100644')
            new_files.add(relative)
    P.verify_extra_paths(root, set(entries) | new_files)
    return len(entries) - len(MUTABLE_PATHS)


def verify_changes(sources, exported, root=ROOT):
    ledger = read(Path(root) / DIRECTORY / 'changes.json')
    require((ledger['baselineCommit'], ledger['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Five-row change ledger has the wrong accepted baseline')
    changes = {item['ref']: item for item in ledger['changes']}
    require(len(changes) == len(ledger['changes']) == 5 and set(changes) == set(REVIEWED_ROWS),
            'Exactly the five reviewed source-row changes are required')
    actual, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = P.load_json(original(path)), read(Path(root) / path)
        require([r['ref'] for r in before] == [r['ref'] for r in after], 'Source ayah inventory changed')
        for old, new in zip(before, after):
            ref = old['ref']
            if old == new:
                continue
            require(ref in REVIEWED_ROWS and row_hash(new) == REVIEWED_ROWS[ref],
                    'Source row differs from its independently reviewed successor: ' + ref)
            item = changes[ref]
            require(item['before'] == old and item['after'] == new and item['reason'].strip(),
                    'Source transition evidence differs: ' + ref)
            actual.add(ref)
            if old['fullAyahEasy'] != new['fullAyahEasy']:
                paragraphs.add(ref)
    require(actual == set(REVIEWED_ROWS) and paragraphs == {'56:79', '57:21'},
            'Changed source rows or complete paragraphs differ')
    before_export = {}
    for surah in range(51, 58):
        before_export.update({r['ref']: r for r in P.load_json(original(f'data/easy-hindi/{surah:03}.json'))
                              if r['ref'] in exported})
    old_cards, new_cards = S.effective_cards(before_export), S.effective_cards(exported)
    changed_cards = {key for key in old_cards if old_cards[key] != new_cards[key]}
    require(changed_cards == CHANGED_CARDS, 'The ten reviewed effective word-card identities differ')
    for ref in exported.keys() - REVIEWED_ROWS.keys():
        require(exported[ref] == before_export[ref], 'Unreviewed Para 27 export row changed: ' + ref)
    return {'changedAyahs': len(actual), 'changedMainHindi': len(paragraphs), 'changedWordCards': len(changed_cards)}


def verify_metadata(root=ROOT):
    before, current = P.load_json(original(MANIFEST)), read(Path(root) / MANIFEST)
    status = before['reviewStatus'].split('; ')
    updates = {'version': EDITION,
               'reviewStatus': '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]),
               'priorJuzTwentySevenSecondAudit': before['latestAudit'],
               'latestAudit': current['latestAudit']}
    require(row_hash(updates['latestAudit']) == LATEST_AUDIT_SHA256,
            'Reviewed latest-audit metadata changed')
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(P.safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(P.safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest lost history or changed outside the four affected surahs')
    require(P.safe_bytes(root, MANIFEST) == P.safe_bytes(root, RUNTIME_MANIFEST), 'Runtime/export manifests differ')
    old_logic, old_values = P.python_manifest(original(BUILDER))
    new_logic, new_values = P.python_manifest(P.safe_bytes(root, BUILDER))
    require(new_logic == old_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{k: ast.parse(repr(v), mode='eval').body for k, v in updates.items()}}
    require({k: ast.dump(v) for k, v in new_values.items()} ==
            {k: ast.dump(v) for k, v in expected_values.items()}, 'Builder metadata differs from its reviewed receipt')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS_DIRECTORY}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline step changed')
    preparation = f'''      - name: Prepare the accepted baseline for the fresh Para 27 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para27-fresh-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    old = (f'          python3 {PREVIOUS_DIRECTORY}/verify_semantics.py\n'
           f'          python3 {PREVIOUS_DIRECTORY}/test_semantics.py\n'
           f'          python3 {PREVIOUS_DIRECTORY}/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    new = (f'          python3 {DIRECTORY}/verify.py\n'
           f'          python3 {DIRECTORY}/verify.py --historical-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--prior-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    require(text.count(old) == 1, 'Accepted live second-review commands changed')
    text = text.replace(old, new, 1)
    old = (f'          python3 {PREVIOUS_DIRECTORY}/publication.py\n'
           f'          python3 {PREVIOUS_DIRECTORY}/test_publication.py\n')
    require(text.count(old) == 1, 'Accepted second-review publication commands changed')
    text = text.replace(old, f'          python3 {DIRECTORY}/verify.py\n', 1)
    return text.encode()


def verify_native_and_python(root=ROOT):
    before, _ = P.native_methods(original(NATIVE))
    raw = P.safe_bytes(root, NATIVE)
    current, _ = P.native_methods(raw)
    require(len(before) == 217 and set(current) == set(before) | NEW_NATIVE_METHODS,
            'Every inherited native method and three new methods must remain')
    require(all(current[name] == body for name, body in before.items()), 'An inherited native test body changed')
    require(sha(raw) == NATIVE_SHA256, 'Native helpers or new assertions differ from reviewed changes')
    before_python, _ = P.python_tests(original(PYTHON_TESTS))
    raw_python = P.safe_bytes(root, PYTHON_TESTS)
    current_python, _ = P.python_tests(raw_python)
    require(current_python == before_python and sha(raw_python) == PYTHON_TESTS_SHA256,
            'Inherited Python tests or reviewed fixture helper changed')
    return len(current), len(P.python_test_cases(raw_python))


def verify_fixture_transitions():
    contract = read(HERE / 'native-fixture-transition-cases.json')
    previous = read(ROOT / PREVIOUS_DIRECTORY / 'native-fixture-transition-cases.json')
    require(contract['baselineCommit'] == BASELINE and
            contract['appliesAfter'] == 'juz-27-second-review-2026-12-08/native-fixture-transition-cases.json',
            'New fixture transition order/baseline changed')
    directory = 'docs/easy-hindi-reviews/juz-27-28-focused-audit-2026-12-06'
    paths = {directory + '/' + name for name in ('literal-cases.json', 'reverse-cases.json', 'note-cases.json')}
    require(set(contract['files']) == paths and len(contract['transitions']) == 16,
            'Exactly sixteen reviewed transitions across three immutable fixtures are required')
    rows = {}
    for path in paths:
        raw = P.safe_bytes(ROOT, path)
        require(raw == original(path) and sha(raw) == contract['files'][path], 'Historical fixture bytes changed: ' + path)
        rows[path] = P.load_json(raw)
    for transition in previous['transitions']:
        path = f'docs/easy-hindi-reviews/{transition["directory"]}/{transition["file"]}'
        if path in rows:
            index = transition['index']
            require(rows[path][index] == transition['before'], 'Prior exact fixture transition no longer applies')
            rows[path][index] = transition['after']
    seen, fixtures = set(), []
    for item in contract['transitions']:
        path = f'docs/easy-hindi-reviews/{item["directory"]}/{item["file"]}'
        index, old, new = item['index'], item['before'], item['after']
        require(path in rows and type(index) is int and 0 <= index < len(rows[path]) and (path, index) not in seen,
                'Invalid or duplicate inherited fixture transition')
        seen.add((path, index))
        require(rows[path][index] == old and item['identity'] == {'ref': old['ref'], 'word': old['word']},
                'Inherited fixture predecessor or identity differs')
        require(old['ref'] in {'56:79', '56:89', '57:21'} and new['ref'] == old['ref'] and item['reason'].strip(),
                'Unreviewed inherited fixture ref/reason')
        require(new['word'] == old['word'] or
                (item['file'] == 'reverse-cases.json' and old['ref'] == '56:79' and old['word'] == 1 and new['word'] == 3),
                'Unreviewed inherited Arabic owner transition')
        rows[path][index] = new
        kind = {'literal-cases.json': 'literal', 'reverse-cases.json': 'reverse', 'note-cases.json': 'card'}[item['file']]
        fixtures.append((f'inherited-{item["file"]}-{index}', 'fresh', kind, [new]))
    return fixtures


def verify():
    entries = baseline_entries()
    preserved = preserve_files(entries)
    canonical = S.canonical_words(ROOT)
    sources, runtime, exported = S.load_scope(ROOT)
    counts = S.verify_publication(canonical, sources, runtime, exported)
    opening_text, openings = S.verify_openings(ROOT)
    for name, digest in FIXTURE_SHA256.items():
        require(sha(P.safe_bytes(ROOT, DIRECTORY + '/' + name)) == digest,
                'Independent reread fixture or exact transition evidence changed: ' + name)
    fixtures = S.load_fixtures()
    inherited_count = sum(len(cases) for _, _, _, cases in fixtures)
    require(inherited_count == 232, 'All 232 previous semantic cases must remain active')
    for kind, count in (('literal', 14), ('reverse', 20), ('card', 10)):
        path = HERE / f'native-{kind}-cases.json'
        cases = read(path)
        require(len(cases) == count and all(case['ref'] in REVIEWED_ROWS for case in cases),
                'New independent fixture count/scope differs: ' + kind)
        if kind == 'card':
            require({(case['ref'], f'w{case["word"]}') for case in cases} == CHANGED_CARDS,
                    'Each changed word card needs its independent expected meaning/note')
        fixtures.append((path.name, 'fresh', kind, cases))
    transitions = verify_fixture_transitions()
    S.verify_fixtures(canonical, runtime, fixtures + transitions, opening_text)
    changes = verify_changes(sources, exported)
    verify_metadata()
    require(P.safe_bytes(ROOT, WORKFLOW) == expected_workflow(), 'Workflow changed beyond exact historical replay routing')
    native, python_tests = verify_native_and_python()
    require(counts == {'ayahs': 399, 'bodyWords': 2528, 'clauses': 534, 'local': 5672,
                       'continued': 15, 'continuedFragments': 9, 'neutral': 6, 'neutralFragments': 3},
            'Complete Para 27 coverage/continuation/neutral inventory differs')
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            **counts, **openings, **changes, 'preservedAcceptedFiles': preserved,
            'retainedSemanticCases': inherited_count, 'newSemanticCases': 44,
            'exactInheritedFixtureTransitions': len(transitions), 'nativeMethods': native,
            'pythonTests': python_tests, 'edition': EDITION,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay requires the exact accepted reread worktree')
    for path, (mode, digest) in entries.items():
        raw = P.safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(P.blob(raw) == digest, 'Historical replay file changed: ' + path)
    P.verify_extra_paths(snapshot, set(entries))


def replay(snapshot, prior_snapshot):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries()
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PREVIOUS_DIRECTORY + '/verify_semantics.py'],
        [PREVIOUS_DIRECTORY + '/test_semantics.py'],
        [PREVIOUS_DIRECTORY + '/prior_review.py', '--snapshot', str(Path(prior_snapshot).resolve())],
        ['tools/build_content.py'],
        [PREVIOUS_DIRECTORY + '/publication.py'],
        [PREVIOUS_DIRECTORY + '/test_publication.py'],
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
    parser.add_argument('--historical-snapshot', type=Path)
    parser.add_argument('--prior-snapshot', type=Path)
    args = parser.parse_args()
    require(bool(args.historical_snapshot) == bool(args.prior_snapshot), 'Historical replay needs both accepted snapshots')
    print(json.dumps(replay(args.historical_snapshot, args.prior_snapshot) if args.historical_snapshot else verify(),
                     ensure_ascii=False, indent=2))
