#!/usr/bin/env python3
"""Preserve accepted Para 21 and the four published Para 24 card/note fixes.

This finite integration does not revise either linguistic publication. Exact
source/runtime/export bytes, all historical evidence, and accepted production
code remain protected. The two complete publication gates replay unchanged on
their own authenticated worktrees; scoped compilation and independent semantic
expectations also run against the current combined data.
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
MAIN = '4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2'
MAIN_TREE = '34f6cc5e516c7e96f832776c758b46836592a483'
FOLLOWUP = 'f35f120f3577acc59d643630a4669921c804f99c'
FOLLOWUP_TREE = '34e0099fe67b867b662dd3f15170ae1b2532db94'
VERSION = '1.3.76'
CONTRACT_SHA256 = '73bc04c1828387ceab533a0c1eed5cc0f92ea356317f7df687499bb18bbaa8a4'
PARA21 = 'docs/easy-hindi-reviews/juz-21-deep-review-2026-12-09'
NOTE = 'docs/easy-hindi-reviews/juz-24-note-followup-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
METHOD = 'juzTwentyFourFollowupWordCardsKeepPossessivesAndSkinSpeakerAtBothWidths'
FOLLOWUP_CONTENT = {f'{directory}/{prefix}{surah:03}.json' for surah in (39, 41)
                    for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                              ('data/easy-hindi', ''),
                                              ('app/src/main/assets/easy-hindi', ''))}
SHARED = {BUILDER, WORKFLOW, NATIVE, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
INTEGRATION = {
    'edition': VERSION, 'date': '2026-12-09', 'acceptedMain': MAIN,
    'paraTwentyFourFollowup': FOLLOWUP, 'changedAyahs': ['39:42', '39:48', '41:21', '41:42'],
    'changedFullHindiParagraphs': 0, 'wordOwnershipChanged': False,
    'report': DIRECTORY + '/README.md',
}
PUBLICATIONS = (
    ('--accepted-main-snapshot', MAIN, MAIN_TREE, 'accepted-para21-publication'),
    ('--followup-snapshot', FOLLOWUP, FOLLOWUP_TREE, 'published-para24-note-followup'),
    ('--accepted-para24-main20-snapshot', 'dd3e027c6f2488f11214347a2594b03641857771',
     '7d9c8d198397c38a11407c8f7c5bcf070a224b6f', 'accepted-para24-main20-publication'),
    ('--para24-snapshot', '5c2e1e987112bcfbe9b571cc11b8642d3613969f',
     '255379f6a78c0f3e091a799976315369a28dda6b', 'accepted-para24-integrated-publication'),
    ('--para20-snapshot', '7200dccee529bcfaae322b8278fa1da0a2737def',
     'b363fe71b304550cf905cbca053dc980295d014c', 'accepted-para20-publication'),
    ('--published-snapshot', '8578ddd508b53b78df2295a4a92f5f7c2d316787',
     '2fabbab134d11c11b663b5eae4f02b75cbb00acc', 'accepted-para24-publication'),
    ('--accepted-snapshot', '23dc4622397386c1f2b3b559bd116190f7648ad6',
     'ea05a41690cf500a7b866c89b3c25eba6eb60b8c', 'accepted-para25-fresh-publication'),
    ('--para25-snapshot', 'ae01510318a6ddf82c4bb7d3606fd6d9842864d8',
     '1908ce14b7bf2987a21ec963edc336b5b7f86433', 'accepted-para25-fresh-baseline'),
    ('--para27-fresh-snapshot', '78d1f837bf302a1491d2b22427d06a97987ff960',
     'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911', 'accepted-para27-fresh-baseline'),
    ('--para27-second-snapshot', '0e39094e8b8f3c1006e3576400538d4b74d915b2',
     '45e1149da22c172c2cb18152144a42c2a1c4cb4e', 'accepted-para27-second-baseline'),
)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique_keys(pairs):
    value = {}
    for key, item in pairs:
        require(key not in value, 'Duplicate JSON key: ' + key)
        value[key] = item
    return value


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def bytes_at(commit, path):
    return git('show', commit + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe integration path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected integration input: ' + relative)
    require(current.is_file(), 'Missing integration input: ' + relative)
    if mode is not None:
        require(('100755' if current.stat().st_mode & 0o111 else '100644') == mode,
                'Integration input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=None)
def entries(commit, tree):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted publication tree differs: ' + commit)
    value = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            require(path.decode() not in value, 'Duplicate accepted path')
            value[path.decode()] = (mode, digest)
    return value


def content_manifest(raw, root, commit=MAIN):
    original = bytes_at(commit, CONTENT_MANIFEST)
    before, after = read_json(original), read_json(raw)
    require(set(before) == set(after) and
            {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Canonical Quran content changed beyond host SQLite serialization')
    if raw != original or (Path(root) / 'app/src/main/assets/quran.sqlite').exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite hash differs')


def preserve_files(root=ROOT):
    accepted = entries(MAIN, MAIN_TREE)
    followup = entries(FOLLOWUP, FOLLOWUP_TREE)
    added_followup = set(followup) - set(accepted)
    require(added_followup and all(path.startswith(NOTE + '/') for path in added_followup),
            'Unexpected published follow-up file scope')
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path in FOLLOWUP_CONTENT:
            require(followup[path][0] == mode and blob(raw) == followup[path][1],
                    'Published Para24 content changed or disappeared: ' + path)
        elif path not in SHARED:
            require(blob(raw) == digest, 'Accepted Para21/main file changed: ' + path)
    for path in sorted(added_followup):
        mode, digest = followup[path]
        require(blob(safe_bytes(root, path, mode)) == digest,
                'Published follow-up evidence changed: ' + path)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected integration evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper = module('main21_preserved_publication_utilities', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(accepted) | added_followup | added)
    return helper, {'preservedMainFiles': len(accepted) - len(SHARED | FOLLOWUP_CONTENT),
                    'preservedFollowupEvidenceFiles': len(added_followup),
                    'exactFollowupContentFiles': len(FOLLOWUP_CONTENT)}


def contract(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(sha(raw) == CONTRACT_SHA256, 'Reviewed integration seals changed')
    value = read_json(raw)
    require((value['acceptedMain'], value['acceptedMainTree'], value['followup'],
             value['followupTree'], value['edition']) ==
            (MAIN, MAIN_TREE, FOLLOWUP, FOLLOWUP_TREE, VERSION), 'Integration identities differ')
    require(set(value['files']) == {BUILDER, WORKFLOW, NATIVE}, 'Shared sealed inventory differs')
    for path, digest in value['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed integration input changed: ' + path)
    return value


def verify_metadata(helper, root=ROOT):
    previous = read_json(bytes_at(FOLLOWUP, MANIFEST))
    updates = {'version': VERSION, 'paraTwentyFourCardNoteFollowup': previous['paraTwentyFourCardNoteFollowup'],
               'paraTwentyFourMainTwentyOneIntegration': INTEGRATION}
    expected = read_json(bytes_at(MAIN, MANIFEST))
    expected.update(copy.deepcopy(updates))
    before_surahs = {item['surah']: item for item in previous['surahs']}
    for item in expected['surahs']:
        if item['surah'] in (39, 41):
            for key in ('sha256', 'sourceSha256'):
                item[key] = before_surahs[item['surah']][key]
    require(read_json(safe_bytes(root, MANIFEST)) == expected and
            safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST),
            'Accepted audit history or exact manifest union differs')
    old_logic, old_values = helper.python_manifest(bytes_at(MAIN, BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Accepted builder executable logic changed')
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body
                                      for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in new_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()},
            'Builder metadata differs beyond the exact publication union')


def verify_native(helper, root=ROOT):
    accepted, accepted_helpers = helper.native_methods(bytes_at(MAIN, NATIVE))
    followup, _ = helper.native_methods(bytes_at(FOLLOWUP, NATIVE))
    current, current_helpers = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(accepted) == 239 and METHOD not in accepted and METHOD in followup
            and current == {**accepted, METHOD: followup[METHOD]} and current_helpers == accepted_helpers,
            'All239 accepted native bodies/helpers plus the one published card method are required')
    require(safe_bytes(root, PYTHON) == bytes_at(MAIN, PYTHON)
            and len(helper.python_test_cases(bytes_at(MAIN, PYTHON))) == 110,
            'Accepted Para21 Python tests changed')
    return {'nativeMethods': len(current), 'preservedMainNativeMethods': len(accepted),
            'preservedFollowupNativeMethods': 1, 'preservedPythonTests': 110}


def verify_para21(root=ROOT):
    gate = module('current_accepted_para21_semantics', Path(root) / PARA21 / 'verify_review.py')
    receipt = read_json(safe_bytes(root, PARA21 + '/review-contract.json'))
    changed, paragraphs = gate.verify_sources(receipt, root)
    layers, canonical = gate.compile_layers(root)
    coverage = gate.verify_semantics(layers, canonical, root)
    require(coverage == receipt['coverage'], 'Accepted Para21 semantic coverage changed')
    readings = gate.verify_readings(receipt, layers, root)
    native = gate.verify_native_count(layers, coverage, safe_bytes(root, NATIVE), root)
    return {**coverage, **readings, **native, 'acceptedSourceChanges': changed,
            'acceptedParagraphChanges': paragraphs}


def verify_para24(note, root=ROOT):
    # Use the immutable published compiler/oracles directly. The former whole-
    # file Para20 source029 guard cannot run on the newly accepted Para21 rows;
    # its accepted scoped successor runs separately below.
    published = module('current_published_para24_helpers', Path(root) / note.PARA24 / 'verify.py')
    old, layers, counts = published.verify_compilation(root)
    overlays, transitions = published.transitioned_fixtures(published.load_seals(root), root)

    def cases(path):
        return overlays[path] if path in overlays else read_json(safe_bytes(root, path))

    retained = {kind: cases(published.PREVIOUS + '/' + kind + '-cases.json')
                for kind in old.KINDS + old.EXTRA_KINDS}
    old.verify_oracles(layers, retained)
    old.verify_clauses_and_continuity(layers, retained)
    combined = [row for row in cases('docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json')
                if row['ref'] in published.REFS]
    require(len(combined) == 284, 'An inherited combined literal case disappeared')
    old.verify_oracles(layers, {'literal': combined, 'reverse': retained['reverse'], 'note': retained['note']})
    fixture_count = 0
    for prefix in ('native', 'additional'):
        current = {kind: cases(note.PARA24 + '/' + prefix + '-' + file_kind + '-cases.json')
                   for kind, file_kind in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}
        published.verify_fresh_anchors(layers, current)
        old.verify_oracles(layers, current)
        fixture_count += sum(map(len, current.values()))
    accepted_coverage = read_json(bytes_at(MAIN, note.PARA24 + '/integration-seals.json'))['coverageCounts']
    require(counts == accepted_coverage, 'Accepted Para24 ownership/coverage changed')
    cards = old.word_map(layers)
    fresh = read_json(safe_bytes(root, NOTE + '/native-card-cases.json'))
    require(len(fresh) == 3 and {(case['ref'], case['word']) for case in fresh} == note.CARD_KEYS,
            'Exactly three published follow-up card expectations required')
    for case in fresh:
        card = cards[case['ref'], case['word']]
        require((card['baseMeaning'], card['contextMeaning']) == (case['base'], case['context'])
                and case['noteContains'] and case['noteContains'] in card['teacherNote'],
                'Published follow-up card expectation differs')
        forbidden = case.get('noteNotContains', [])
        forbidden = [forbidden] if isinstance(forbidden, str) else forbidden
        require(all(text and text not in card['teacherNote'] for text in forbidden),
                'Superseded skin-speaker wording remains')
    para29 = module('current_retained_para29', Path(root) / note.PARA29 / 'verify_review.py')
    twenty_nine_layers = para29.read_layers(Path(root))
    twenty_nine_counts, twenty_nine_cards = para29.verify_layers(twenty_nine_layers, para29.canonical_words(Path(root)))
    twenty_nine_cases = para29.verify_oracles(twenty_nine_layers, twenty_nine_cards, Path(root) / note.PARA29)
    return {'para24': {**counts, 'retainedDeepCases': sum(map(len, retained.values())),
                      'retainedCombinedLiteralCases': len(combined), 'retainedFreshCases': fixture_count,
                      'existingFixtureTransitions': transitions, 'publishedFollowupCardCases': len(fresh)},
            'para29': {**twenty_nine_counts, 'independentCases': twenty_nine_cases},
            **published.verify_retained_semantics(root)}


def expected_workflow():
    text = bytes_at(MAIN, WORKFLOW).decode()
    anchor = f"      - '{PARA21}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{NOTE}/**'\n      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    preparation = '''      - name: Prepare exact Para21 and Para24 follow-up publications
        run: |
          set -euo pipefail
'''
    for label, commit, tree, name in PUBLICATIONS[:2]:
        preparation += (f'          accepted={commit}\n'
                        '          git fetch --no-tags --depth=1 origin "$accepted"\n'
                        f'          test "$(git rev-parse "$accepted^{{tree}}")" = {tree}\n'
                        f'          snapshot="$RUNNER_TEMP/{name}"\n'
                        '          git worktree add --detach "$snapshot" "$accepted"\n'
                        '          git -C "$snapshot" diff --exit-code "$accepted" --\n')
    require(text.count(anchor) == 1, 'Accepted offline boundary differs')
    text = text.replace(anchor, preparation + anchor, 1)
    anchor = (f'          python3 {PARA21}/verify_review.py\n'
              f'          python3 {PARA21}/test_review.py\n')
    require(text.count(anchor) == 1, 'Accepted Para21 gate/control route differs')
    text = text.replace(anchor, f'          python3 {DIRECTORY}/verify_integration.py\n', 1)
    old = [f'          python3 {PARA21}/para24_integration.py']
    old.extend(f'            {flag} "$RUNNER_TEMP/{name}"' for flag, _, _, name in PUBLICATIONS[2:])
    new = [f'          python3 {DIRECTORY}/verify_integration.py']
    new.extend(f'            {flag} "$RUNNER_TEMP/{name}"' for flag, _, _, name in PUBLICATIONS)
    old_text, new_text = (' \\\n'.join(lines) + '\n' for lines in (old, new))
    require(text.count(old_text) == 1, 'Accepted nested historical replay route differs')
    text = text.replace(old_text, new_text, 1)
    anchor = (f'          python3 {PARA21}/verify_review.py\n'
              f'          python3 {PARA21}/para24_integration.py\n')
    require(text.count(anchor) == 1, 'Accepted post-build verification route differs')
    return text.replace(anchor, f'          python3 {DIRECTORY}/verify_integration.py\n', 1).encode()


def verify(root=ROOT):
    helper, preserved = preserve_files(root)
    contract(root)
    verify_metadata(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact integration routing')
    tests = verify_native(helper, root)
    note = module('unchanged_published_para24_followup', Path(root) / NOTE / 'verify_integration.py')
    source = note.verify_sources(root)
    para21 = verify_para21(root)
    para20 = module('unchanged_accepted_scoped_para20', Path(root) / PARA21 / 'para20_integration.py').verify_live(root)
    retained = verify_para24(note, root)
    return {'status': 'PASS', 'acceptedMain': MAIN, 'acceptedMainTree': MAIN_TREE,
            'followup': FOLLOWUP, 'followupTree': FOLLOWUP_TREE, 'edition': VERSION,
            **preserved, **tests, **source, 'livePara21': para21, 'livePara20': para20,
            'liveRetainedSemantics': retained, 'semanticReadingPerformedByThisScript': False,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, commit, tree):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == commit
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == tree,
            'Historical replay requires its exact separate publication: ' + commit)
    accepted = entries(commit, tree)
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, commit)
        else:
            require(blob(raw) == digest, 'Historical publication input changed: ' + path)
    # The oldest publication predates this helper. Its root-parameter-scoped
    # inventory check is already authenticated in the current accepted inputs.
    module('main21_snapshot_utilities', ROOT / HELPER).verify_extra_paths(snapshot, set(accepted))


def replay(*snapshots, parents_only=False):
    paths = tuple(Path(path).resolve() for path in snapshots)
    publications = PUBLICATIONS[:3] if parents_only else PUBLICATIONS
    require(len(paths) == len(publications) and len(set(paths) | {ROOT}) == len(paths) + 1,
            'Every requested historical publication requires an independent worktree')
    before = verify()
    for path, (_, commit, tree, _) in zip(paths, publications):
        authenticate_snapshot(path, commit, tree)
    main, followup, accepted = paths[:3]
    inherited = [value for path, (flag, _, _, _) in zip(paths[2:], PUBLICATIONS[2:])
                 for value in (flag, str(path))]
    commands = [
        (main, ['tools/build_easy_hindi.py']),
        (main, [PARA21 + '/verify_review.py']),
        (main, [PARA21 + '/test_review.py']),
        (main, [PARA21 + '/para24_integration.py', *inherited]),
        (main, ['tools/build_content.py']),
        (main, [PARA21 + '/verify_review.py']),
        (main, [PARA21 + '/para24_integration.py']),
        (followup, ['tools/build_easy_hindi.py']),
        (followup, [NOTE + '/verify_integration.py', '--accepted-snapshot', str(accepted)]),
        (followup, ['tools/build_content.py']),
        (followup, [NOTE + '/verify_integration.py']),
    ]
    if parents_only:
        # This bounded local mode does not attest the nested historical replay.
        # CI always supplies all ten snapshots and executes this command too.
        del commands[3]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for snapshot, command in commands:
            print('Exact publication ' + str(snapshot) + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            for path, (_, commit, tree, _) in zip(paths, publications):
                authenticate_snapshot(path, commit, tree)
        finally:
            after = verify()
    require(before == after, 'Current integration verification changed during historical replay')
    return {'status': 'PASS', 'acceptedMain': MAIN, 'followup': FOLLOWUP,
            'replayScope': 'PARENT_PUBLICATIONS_ONLY' if parents_only else 'COMPLETE_HISTORICAL_CHAIN',
            'nestedHistoricalReplayPerformed': not parents_only,
            'historicalCommands': [{'publication': str(path), 'arguments': args} for path, args in commands],
            'historicalIdentities': [{'argument': flag, 'commit': commit, 'tree': tree}
                                     for flag, commit, tree, _ in publications],
            'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-publications-only', action='store_true',
                        help='Replay only the three exact parent publications; CI uses the full chain')
    for flag, _, _, _ in PUBLICATIONS:
        parser.add_argument(flag, type=Path)
    args = parser.parse_args()
    paths = [getattr(args, flag[2:].replace('-', '_')) for flag, _, _, _ in PUBLICATIONS]
    if args.parent_publications_only:
        require(all(paths[:3]) and not any(paths[3:]), 'Parent-only replay needs exactly the first three publications')
        result = replay(*paths[:3], parents_only=True)
    else:
        require(all(paths) or not any(paths), 'Replay requires all ten exact publications')
        result = replay(*paths) if all(paths) else verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
