#!/usr/bin/env python3
"""Authenticate the Para 15 reread and replay the unchanged accepted publication.

Only reviewed successors may differ from accepted main. Earlier publication
guards and their tests execute in an authenticated checkout of that exact main;
their expected data and every historical replay argument remain unchanged.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '079a7cd8834f3fbb2105a865ed2def12ebc937e3'
BASELINE_TREE = '06109b9e978da9f903a3af2af063c73dba399a46'
BASELINE_FILE_COUNT = 3251
EDITION = '1.3.84'
PRIOR_REVIEW = '85aa323bb7c45640bc77604058e84a9e75f0e253'
PRIOR_REVIEW_TREE = '6144a06dbb89738b64209defd58b6271f40e686c'
PREVIOUS = 'docs/easy-hindi-reviews/juz-16-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
MAIN_ACTIVITY = 'app/src/main/java/com/aaris/quran/MainActivity.java'
LINKED_READER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
FIXTURE_SUCCESSORS = DIRECTORY + '/fixture-successors.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = '3b93f980c6a2e4fe485014c09ae6820dee04e51ab69fa65eb6fcbb2d6d3ffa6f'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (17, 18)}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in (17, 18)}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, MAIN_ACTIVITY, LINKED_READER, WORKFLOW, MANIFEST,
                                    'app/src/main/assets/easy-hindi/manifest.json'}
NATIVE_ADDITIONS = {
    'productionTapsForEveryJuzFifteenWordAtBothWidthsAndLayouts',
    'juzFifteenReviewedLiteralTargetsAtBothWidths',
    'juzFifteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzFifteenReviewedWordMeaningsAtBothWidths',
    'juzFifteenReviewedContinuationsAtBothWidthsAndLayouts',
    'juzFifteenExactSuppliedTextKeepsSelectionAndPinState',
    'juzFifteenDisplayedContinuationsShareExactSourcesAcrossAyahs',
    'juzFifteenDisplayedContinuationsKeepMissingSourceFallback',
    'juzFifteenContinuationGraphDetachesWithoutStaleSelection',
    'continuationPageRoutingPreservesLegacyAdjacentPolicy',
    'juzFifteenContinuationScrollKeepsNewSourceSelection',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique)


def safe_bytes(root, relative, mode=None):
    path = PurePosixPath(relative)
    require(relative and not path.is_absolute() and '..' not in path.parts
            and path.as_posix() == relative, 'Unsafe review path: ' + relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted main file inventory changed')
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Review seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after']),
                'Successor lacks its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'],
            'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']),
            'Review evidence escaped its directory')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))),
            'Review control changed')
    return receipt


def verify_content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(receipt, root=ROOT):
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path in receipt['successors']:
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed successor changed: ' + path)
        else:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    for path, expected in receipt['addedFiles'].items():
        require(path not in baseline, 'Evidence replaces accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Review evidence changed: ' + path)
    helper = module('para15_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraFifteenFreshReview'}
    require(set(after) == set(before) | {'paraFifteenFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after['paraFifteenFreshReview']['edition'] == after['version'],
            'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, 'JUZ_15_FRESH_COMPLETE_ARABIC_HINDI_REREADING_WITH_PRECISE_WORD_CARDS_AND_SHARED_OWNERS_COMPLETED')
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in (17, 18):
            number = old['surah']
            runtime = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json'))
            expected.update(sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json')),
                            sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json')),
                            alignmentGroups=sum(len(clause['links']) for row in runtime['verses'].values()
                                                for clause in row['clauses']))
        require(new == expected, 'Unrelated manifest surah data changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside metadata')
    for key in set(old_values) | set(new_values):
        if key not in changed_keys:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)


def expected_workflow():
    """Preserve all accepted replay arguments while adding this publication boundary."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 15 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          prior_review={PRIOR_REVIEW}
          git fetch --no-tags --depth=1 origin "$accepted" "$prior_review"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          test "$(git rev-parse "$prior_review^{{tree}}")" = {PRIOR_REVIEW_TREE}
          snapshot="$RUNNER_TEMP/accepted-para15-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 9, 'Accepted Para 16 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    old_integration_test = f'          python3 {PREVIOUS}/test_integration.py\n'
    require(text.count(old_integration_test) == 1, 'Accepted Para 16 publication-test route differs')
    text = text.replace(old_integration_test,
                        f'          python3 {DIRECTORY}/integration.py --accepted-test test_integration.py\n', 1)
    old_test = f'          python3 {PREVIOUS}/test_review.py\n'
    require(text.count(old_test) == 1, 'Accepted Para 16 semantic-test route differs')
    text = text.replace(old_test,
                        f'          python3 {DIRECTORY}/integration.py --accepted-test test_review.py\n'
                        f'          python3 {DIRECTORY}/verify.py\n'
                        f'          python3 {DIRECTORY}/test_review.py\n'
                        f'          python3 {DIRECTORY}/test_integration.py\n', 1)
    return text.encode()


def verify_native(helper, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    new, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 269 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the eleven Para 15 additions')
    require(all(new[name] == body for name, body in old.items()), 'An accepted native test body changed')
    verify_retained_native_literal(root)
    return len(old), len(new)


def java_helper_body(raw, name):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    matches = list(re.finditer(r'\bprivate\s+void\s+' + re.escape(name) + r'\s*\(', code))
    require(len(matches) == 1, 'Retained native helper identity changed')
    start = code.find('{', matches[0].end())
    require(start >= 0, 'Retained native helper body is missing')
    end, depth = start + 1, 1
    while end < len(code) and depth:
        depth += (code[end] == '{') - (code[end] == '}')
        end += 1
    require(depth == 0, 'Retained native helper body is incomplete')
    return text[matches[0].start():end]


def verify_retained_native_literal(root=ROOT):
    record = read_json(safe_bytes(root, FIXTURE_SUCCESSORS))
    entries = record.get('nativeLiteralSuccessors', [])
    before = 'o(17, 47, 15, p("तुम तो बस", "तो"))'
    after = 'o(17, 47, 15, p("तुम तो बस", "तो बस"))'
    name = 'paraFifteenReviewedFragmentsAtBothWidths'
    require(len(entries) == 1, 'Exactly one retained native literal successor is required')
    entry = entries[0]
    require(set(entry) == {'file', 'helper', 'ref', 'word', 'before', 'after', 'reason', 'oldTestBodiesModified'}
            and (entry['file'], entry['helper'], entry['ref'], entry['word'], entry['before'], entry['after'])
            == (NATIVE, name, '17:47', 15, before, after)
            and entry['oldTestBodiesModified'] is False and entry['reason'].strip(),
            'Unreviewed retained native literal successor')
    old = java_helper_body(original(NATIVE), name)
    new = java_helper_body(safe_bytes(root, NATIVE), name)
    require(old.count(before) == 1 and new == old.replace(before, after, 1),
            'Retained native helper changed beyond the exact 17:47 successor')


def verify_fixture_successors(root=ROOT):
    """Reconstruct every earlier fixture, with only independently reviewed successors."""
    require(git('rev-parse', PRIOR_REVIEW + '^{tree}').decode().strip() == PRIOR_REVIEW_TREE,
            'Prior reviewed fixture tree changed')
    names = ('literal-cases.json', 'reverse-cases.json', 'note-cases.json',
             'continuation-cases.json', 'neutral-cases.json')
    original_cases = {name: read_json(git('show', PRIOR_REVIEW + ':' + DIRECTORY + '/' + name)) for name in names}
    expected = {name: list(cases) for name, cases in original_cases.items()}
    record = read_json(safe_bytes(root, FIXTURE_SUCCESSORS))
    require(set(record) == {'basis', 'replacements', 'added', 'nativeLiteralSuccessors'} and record['basis'].strip(),
            'Fixture successor evidence schema changed')
    require(len(record['replacements']) == 6 and len(record['added']) == 206,
            'Reviewed fixture successor counts changed')
    replaced = set()
    for item in record['replacements']:
        required = {'file', 'before', 'after', 'basis'}
        require(required <= set(item) <= required | {'reason'} and item['basis'].strip()
                and ('reason' not in item or item['reason'].strip())
                and item['file'] in names and item['before']['ref'] == item['after']['ref'],
                'Unreviewed fixture replacement scope')
        name, before, after = item['file'], item['before'], item['after']
        require(original_cases[name].count(before) == 1 and before != after,
                'Fixture replacement lost its exact reviewed predecessor')
        index = original_cases[name].index(before)
        require((name, index) not in replaced, 'A reviewed fixture was replaced more than once')
        replaced.add((name, index))
        expected[name][index] = after
    for item in record['added']:
        required = {'file', 'case', 'basis'}
        require(required <= set(item) <= required | {'reason'} and item['basis'].strip()
                and ('reason' not in item or item['reason'].strip()) and item['file'] in names,
                'Unreviewed added fixture scope')
        require(item['case'] not in expected[item['file']], 'Duplicate added fixture')
        expected[item['file']].append(item['case'])
    counts = dict(zip(names, (114, 103, 213, 8, 3)))
    def inventory(cases):
        return Counter(json.dumps(case, ensure_ascii=False, sort_keys=True, separators=(',', ':')) for case in cases)
    for name in names:
        # Fixtures are sorted for reading; every exact assertion and its
        # multiplicity must remain, regardless of execution order.
        require(len(expected[name]) == counts[name]
                and inventory(read_json(safe_bytes(root, DIRECTORY + '/' + name))) == inventory(expected[name]),
                'Current fixtures differ from retained and reviewed assertions: ' + name)
    return {'priorFixtures': sum(map(len, original_cases.values())), 'reviewedReplacements': 6,
            'independentAdditions': 206, 'currentFixtures': sum(counts.values()), 'retainedNativeLiteralSuccessors': 1}


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact Para 16 preservation and Para 15 replay routing')


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, root)
    fixture_preservation = verify_fixture_successors(root)
    verify_workflow(root)
    audit = module('para15_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root, baseline=BASELINE)
    require(audit.get('status') == 'passed' and not audit.get('errors'),
            'Current Para 15 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethods': old_count, 'currentNativeMethods': new_count,
            'fixturePreservation': fixture_preservation, 'semanticAudit': audit}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Wrong accepted replay commit')
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    helper = module('para15_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para15-baseline')
    parser.add_argument('--accepted-test', choices=('test_integration.py', 'test_review.py'))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.accepted_test),
            'Current-only cannot skip a requested replay')
    require(not args.accepted_test or not forwarded, 'Accepted test cannot replace a historical replay')
    result = verify()
    if not args.current_only:
        authenticate_snapshot(args.baseline_snapshot)
        command = [sys.executable, '-B', str(args.baseline_snapshot / PREVIOUS /
                                            (args.accepted_test or 'integration.py')), *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=args.baseline_snapshot, env=environment, check=True)
        finally:
            try:
                authenticate_snapshot(args.baseline_snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
