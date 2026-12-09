#!/usr/bin/env python3
"""Verify four card/note corrections without changing published review contracts.

The accepted main publication remains immutable and replays separately. Live
checks preserve its complete content, test bodies and historical evidence except
the exact four explained source successors, their deterministic compilation, one
new independent native card test, and explicit publication metadata/routing.
This script performs no Arabic/Hindi semantic reading.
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
BASELINE = 'dd3e027c6f2488f11214347a2594b03641857771'
BASELINE_TREE = '7d9c8d198397c38a11407c8f7c5bcf070a224b6f'
VERSION = '1.3.75'
CONTRACT_SHA256 = 'd6cb7ccea054dd555a43ccf0f8979ba0b08aaecafc52808b9808ab23d2591ae1'
PREVIOUS = 'docs/easy-hindi-reviews/juz-24-main20-integration-2026-12-09'
PARA24 = 'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09'
PARA20 = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
PARA29 = 'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
REFS = {'39:42', '39:48', '41:21', '41:42'}
CARD_KEYS = {('39:42', 5), ('41:21', 6), ('41:42', 9)}
NEW_NATIVE_METHOD = 'juzTwentyFourFollowupWordCardsKeepPossessivesAndSkinSpeakerAtBothWidths'
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{surah:03}.json' for surah in (39, 41)}
GENERATED_PATHS = {f'{directory}/{surah:03}.json' for surah in (39, 41)
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}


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
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        require(('100755' if current.stat().st_mode & 0o111 else '100644') == mode,
                'Review input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main tree differs')
    value = {}
    for entry in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            value[path.decode()] = (mode, digest)
    return value


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and
            {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Canonical Quran content changed beyond host SQLite serialization')
    if raw != original(CONTENT_MANIFEST) or (Path(root) / 'app/src/main/assets/quran.sqlite').exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite hash differs')


def preserve_files(root=ROOT):
    accepted = entries()
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE:
            require(blob(raw) == digest, 'Unreviewed accepted file changed: ' + path)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected follow-up evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper = module('para24_note_preserved_utilities', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(accepted) | added)
    return helper, len(accepted) - len(MUTABLE)


def contract(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(sha(raw) == CONTRACT_SHA256, 'Independently reviewed follow-up seals changed')
    value = read_json(raw)
    require((value['baselineCommit'], value['baselineTree'], value['version']) ==
            (BASELINE, BASELINE_TREE, VERSION), 'Follow-up baseline/version differs')
    expected = {BUILDER, WORKFLOW, NATIVE, DIRECTORY + '/changes.json',
                DIRECTORY + '/native-card-cases.json', DIRECTORY + '/reconciliation-039.md'}
    require(set(value['files']) == expected, 'Follow-up sealed inventory differs')
    for path, digest in value['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed follow-up input changed: ' + path)
    return value


def verify_sources(root=ROOT):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require((receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE)
            and receipt['evidenceKind'] == 'MECHANICAL_SOURCE_DIFF_WITH_INDEPENDENT_REASONS',
            'Source successor receipt baseline/type differs')
    sealed = {item['ref']: item for item in receipt['changes']}
    require(len(receipt['changes']) == len(sealed) == 4 and set(sealed) == REFS,
            'Exactly four reviewed follow-up rows required')
    changed = set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        require([row['ref'] for row in before] == [row['ref'] for row in after], 'Canonical row order changed')
        for old, new in zip(before, after):
            ref = old['ref']
            if old == new:
                require(ref not in REFS, 'An approved correction disappeared: ' + ref)
                continue
            require(ref in REFS and sealed[ref]['before'] == old and sealed[ref]['after'] == new
                    and sealed[ref]['reason'].strip(), 'Unreviewed source successor: ' + ref)
            expected = copy.deepcopy(old)
            if ref == '39:48':
                expected['teacherSummary'] = new['teacherSummary']
                expected['clauses'][0]['note'] = new['clauses'][0]['note']
                require(new['teacherSummary'] == new['clauses'][0]['note'], 'Summary and clause explanation differ')
            else:
                word = str(next(word for reference, word in CARD_KEYS if reference == ref))
                require(set(new['wordMeanings'][word]) == {'baseMeaning', 'contextMeaning', 'teacherNote'},
                        'Unexpected follow-up word-card field: ' + ref)
                expected.setdefault('wordMeanings', {})[word] = copy.deepcopy(new['wordMeanings'][word])
            require(expected == new, 'Paragraph, owner or unrelated source field changed: ' + ref)
            changed.add(ref)
    require(changed == REFS, 'Four-row source inventory differs')
    return {'changedSourceAyahs': 4, 'changedFullHindiParagraphs': 0, 'changedOwnerMappings': 0}


def verify_metadata(helper, receipt, root=ROOT):
    updates = receipt['metadataUpdates']
    require(set(updates) == {'version', 'paraTwentyFourCardNoteFollowup'} and updates['version'] == VERSION,
            'Only edition and follow-up metadata may change')
    expected = read_json(original(MANIFEST))
    expected.update(copy.deepcopy(updates))
    for item in expected['surahs']:
        if item['surah'] in (39, 41):
            number = item['surah']
            item['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json'))
            item['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json'))
    require(read_json(safe_bytes(root, MANIFEST)) == expected and
            safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Manifest history/content differs')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in new_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()}, 'Builder metadata differs')


def verify_native(helper, root=ROOT):
    old, old_helpers = helper.native_methods(original(NATIVE))
    new, new_helpers = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 233 and set(new) == set(old) | {NEW_NATIVE_METHOD}
            and all(new[name] == body for name, body in old.items()) and old_helpers == new_helpers,
            'Existing native methods/helpers changed or the single follow-up case is missing')
    require(safe_bytes(root, PYTHON_TESTS) == original(PYTHON_TESTS)
            and len(helper.python_test_cases(original(PYTHON_TESTS))) == 110, 'Inherited Python tests changed')
    return {'nativeMethods': len(new), 'preservedNativeMethods': len(old), 'preservedPythonTests': 110}


def verify_live_semantics(root=ROOT):
    published = module('para24_note_preserved_publication', Path(root) / PARA24 / 'verify.py')
    old, layers, counts = published.verify_compilation(root)
    seals = published.load_seals(root)
    overlays, transitions = published.transitioned_fixtures(seals, root)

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
        current = {kind: cases(PARA24 + '/' + prefix + '-' + file_kind + '-cases.json')
                   for kind, file_kind in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}
        published.verify_fresh_anchors(layers, current)
        old.verify_oracles(layers, current)
        fixture_count += sum(map(len, current.values()))
    accepted_coverage = read_json(original(PARA24 + '/integration-seals.json'))['coverageCounts']
    require(counts == accepted_coverage, 'Accepted Para24 ownership/coverage changed')
    cards = old.word_map(layers)
    before_cards = {(row['ref'], int(word['id'][1:])): word for surah in (39, 41)
                    for row in read_json(original(f'data/easy-hindi/{surah:03}.json'))
                    if row['ref'] in published.REFS for clause in row['clauses'] for word in clause['arTokens']}
    fields = ('text', 'baseMeaning', 'contextMeaning', 'teacherNote')
    delta = {key for key, before in before_cards.items()
             if any(before[field] != cards[key][field] for field in fields)}
    require(delta == CARD_KEYS and all(before_cards[key]['text'] == cards[key]['text'] and
            before_cards[key]['contextMeaning'] == cards[key]['contextMeaning'] for key in delta),
            'Only the three reviewed word cards may change; Arabic/context must remain')
    require(before_cards['41:21', 6]['baseMeaning'] == cards['41:21', 6]['baseMeaning'],
            'Skin-speaker correction must preserve its accepted base meaning')
    fresh = read_json(safe_bytes(root, DIRECTORY + '/native-card-cases.json'))
    require(len(fresh) == 3 and {(case['ref'], case['word']) for case in fresh} == CARD_KEYS,
            'Exactly three independent follow-up card expectations required')
    for case in fresh:
        card = cards[case['ref'], case['word']]
        require((card['baseMeaning'], card['contextMeaning']) == (case['base'], case['context'])
                and isinstance(case['noteContains'], str) and case['noteContains']
                and case['noteContains'] in card['teacherNote'], 'Independent follow-up card expectation differs')
        forbidden = case.get('noteNotContains', [])
        forbidden = [forbidden] if isinstance(forbidden, str) else forbidden
        require(all(text and text not in cards[case['ref'], case['word']]['teacherNote'] for text in forbidden),
                'Superseded speaker wording remains in the live card')
    preserved = published.verify_retained_semantics(root)
    para20 = module('para24_note_retained_para20', Path(root) / PARA20 / 'verify_integration.py')
    para20.verify_evidence(root)
    para20.verify_baseline_transition(root)
    para20.verify_changes(root)
    twenty_layers, twenty_counts = para20.verify_compilation(root)
    twenty_cases = para20.verify_semantic_fixtures(twenty_layers, root)
    neutral = para20.verify_neutral_fixtures(twenty_layers, root)
    para20.verify_reading_coverage(twenty_layers, root)
    para20.verify_final_reread(twenty_layers, root)
    inherited_twenty = para20.verify_historical_fixtures(root)
    para29 = module('para24_note_retained_para29', Path(root) / PARA29 / 'verify_review.py')
    twenty_nine_layers = para29.read_layers(Path(root))
    twenty_nine_counts, twenty_nine_cards = para29.verify_layers(twenty_nine_layers, para29.canonical_words(Path(root)))
    twenty_nine_cases = para29.verify_oracles(twenty_nine_layers, twenty_nine_cards, Path(root) / PARA29)
    return {'para24': {**counts, 'retainedDeepCases': sum(map(len, retained.values())),
                      'retainedCombinedLiteralCases': len(combined), 'retainedFreshCases': fixture_count,
                      'existingFixtureTransitions': transitions, 'newCardCases': len(fresh)},
            'para20': {**twenty_counts, **twenty_cases, **inherited_twenty, 'neutralSemanticCases': neutral},
            'para29': {**twenty_nine_counts, 'independentCases': twenty_nine_cases}, **preserved}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted path filter routes differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    preparation = f'''      - name: Prepare accepted main for the Para 24 note follow-up
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para24-note-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    require(text.count(anchor) == 1, 'Accepted offline boundary differs')
    text = text.replace(anchor, preparation + anchor, 1)
    old = f'          python3 {PREVIOUS}/verify_integration.py\n'
    require(text.count(old) == 2, 'Accepted live and post-build gate routes differ')
    text = text.replace(old, f'          python3 {DIRECTORY}/verify_integration.py\n')
    old = f'          python3 {PREVIOUS}/test_integration.py\n'
    require(text.count(old) == 1, 'Accepted controls route differs')
    text = text.replace(old, f'          python3 {DIRECTORY}/verify_integration.py '
                        '--accepted-snapshot "$RUNNER_TEMP/accepted-para24-note-baseline"\n', 1)
    old_lines = [line for line in text.splitlines(keepends=True)
                 if line.startswith(f'          python3 {PREVIOUS}/verify_integration.py --para24-snapshot ')]
    require(len(old_lines) == 1, 'Accepted seven-snapshot replay route differs')
    old = old_lines[0]
    wrapped = ('          (\n            cd "$RUNNER_TEMP/accepted-para24-note-baseline"\n'
               + '  ' + old.replace('python3 ', 'python3 -B ', 1) + '          )\n')
    return text.replace(old, wrapped, 1).encode()


def verify(root=ROOT):
    helper, preserved = preserve_files(root)
    receipt = contract(root)
    source = verify_sources(root)
    verify_metadata(helper, receipt, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact follow-up routing')
    tests = verify_native(helper, root)
    semantics = verify_live_semantics(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'version': VERSION, **source, **tests, 'preservedAcceptedFiles': preserved,
            'liveSemantics': semantics, 'semanticReadingPerformedByThisScript': False,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay requires the exact accepted dd3e publication')
    accepted = entries()
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted publication replay input changed: ' + path)
    module('para24_note_snapshot_utilities', snapshot / HELPER).verify_extra_paths(snapshot, set(accepted))


def replay(snapshot):
    snapshot = Path(snapshot).resolve()
    verify()
    authenticate_snapshot(snapshot)
    commands = [['tools/build_easy_hindi.py'], [PREVIOUS + '/verify_integration.py'],
                [PREVIOUS + '/test_integration.py']]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted dd3e: ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-snapshot', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(replay(args.accepted_snapshot) if args.accepted_snapshot else verify(),
                         ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, FileNotFoundError) as error:
        print(json.dumps({'status': 'FAIL', 'reason': str(error)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
