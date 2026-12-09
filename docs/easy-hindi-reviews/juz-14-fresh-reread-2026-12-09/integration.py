#!/usr/bin/env python3
"""Authenticate the Para 14 reread and replay the unchanged accepted publication.

Only reviewed successors may differ from accepted main. Earlier publication
guards and their tests execute in an authenticated checkout of that exact main;
their expected data and every historical replay argument remain unchanged.
"""
from __future__ import annotations

import argparse
import ast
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
BASELINE = '0e6b6c88084d6959e15a15cc624acd9dc6bd3a21'
BASELINE_TREE = '744d9abfb0fb7292a91b5abc8d2286b92e3cd2c6'
BASELINE_FILE_COUNT = 3553
EDITION = '1.3.89'
PREVIOUS = 'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
LINKED_READER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
FIXTURE_SUCCESSORS = DIRECTORY + '/fixture-successors.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = '3b9485a4c5adbf1f5470644a557b57cc717f0b45e5e35acb512d44455a6ce2e9'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (15, 16)}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in (15, 16)}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, LINKED_READER, WORKFLOW, MANIFEST,
                                    'app/src/main/assets/easy-hindi/manifest.json'}
NATIVE_ADDITIONS = {
    'productionTapsForEveryJuzFourteenWordAtBothWidthsAndLayouts',
    'juzFourteenReviewedLiteralTargetsAtBothWidths',
    'juzFourteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzFourteenReviewedWordMeaningsAtBothWidths',
    'juzFourteenReviewedContinuationsAtBothWidthsAndLayouts',
    'juzFourteenDisplayedContinuationsShareExactSourcesAcrossAyahs',
    'juzFourteenDisplayedContinuationsKeepMissingSourceFallback',
    'juzFourteenContinuationScrollKeepsNewSourceSelection',
}
NATIVE_REPLACEMENT_COUNT = 14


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
    helper = module('para14_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraFourteenFreshReview'}
    require(set(after) == set(before) | {'paraFourteenFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after['paraFourteenFreshReview']['edition'] == after['version'],
            'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, 'JUZ_14_FRESH_COMPLETE_ARABIC_HINDI_REREADING_WITH_PRECISE_WORD_CARDS_AND_SHARED_OWNERS_COMPLETED')
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in (15, 16):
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
    """Add the current gate while preserving every accepted replay command and argument."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 14 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para14-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 22, 'Accepted Para 11 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    # All accepted-script, baseline, dual-lineage and older arguments remain
    # with their own wrappers. The three direct Para 11 scripts run in the
    # exact accepted publication; its live Para 10/13 checks stay untouched.
    for name in ('verify.py', 'test_review.py', 'test_integration.py'):
        old_test = f'          python3 {PREVIOUS}/{name}\n'
        require(text.count(old_test) == 1, 'Accepted Para 11 direct route differs: ' + name)
        text = text.replace(old_test,
                            f'          python3 {DIRECTORY}/integration.py --para11-test {name}\n', 1)
    anchor = f'          python3 {DIRECTORY}/integration.py --para11-test test_integration.py\n'
    require(text.count(anchor) == 1, 'Accepted Para 11 control replay route differs')
    text = text.replace(anchor, anchor
                        + f'          python3 {DIRECTORY}/verify.py\n'
                        + f'          python3 {DIRECTORY}/test_review.py\n'
                        + f'          python3 {DIRECTORY}/test_integration.py\n', 1)
    return text.encode()


def java_helper_body(raw, name):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    matches = list(re.finditer(r'\bprivate\s+(?:static\s+)?(?:void|boolean|int|String)\s+'
                              + re.escape(name) + r'\s*\(', code))
    require(matches, 'Retained native helper identity changed: ' + name)
    bodies = []
    for match in matches:
        start = code.find('{', match.end())
        require(start >= 0, 'Retained native helper body is missing')
        end, depth = start + 1, 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0, 'Retained native helper body is incomplete')
        bodies.append(text[match.start():end])
    # Keep every overload in declaration order. An added or removed overload
    # cannot hide an unreviewed change to the accepted helper surface.
    return '\n'.join(bodies)


def verify_fixture_successors(root=ROOT):
    """Authenticate exact reviewed changes to embedded old Para 14 assertions.

    Every external earlier fixture file remains byte-identical under verify_files.
    Only the entries recorded here can change inside retained native methods or
    helpers. Their complete surrounding bodies are checked by verify_native.
    """
    record = read_json(safe_bytes(root, FIXTURE_SUCCESSORS))
    require(set(record) == {'schema', 'baseline', 'basis', 'replacements'}
            and record['schema'] == 1 and record['baseline'] == BASELINE
            and isinstance(record['basis'], str) and record['basis'].strip(),
            'Fixture successor evidence identity changed')
    require(len(record['replacements']) == NATIVE_REPLACEMENT_COUNT,
            'Reviewed native successor count changed')
    seen = set()
    for entry in record['replacements']:
        require(set(entry) == {'kind', 'name', 'before', 'after', 'reason', 'ref', 'word'}
                and entry['kind'] in ('test', 'helper') and entry['name']
                and isinstance(entry['before'], str) and entry['before']
                and isinstance(entry['after'], str) and entry['after']
                and entry['before'] != entry['after'] and entry['reason'].strip(),
                'Unreviewed native assertion successor')
        if entry['ref'] is None:
            require(entry['kind'] == 'helper' and entry['word'] is None
                    and entry['name'] in {'verifyHindiTouches', 'verifyExplicitReverseTouches', 'verifyTraversal'},
                    'Unscoped native helper successor')
        else:
            parts = entry['ref'].split(':')
            require(len(parts) == 2 and all(p.isdecimal() for p in parts)
                    and ((int(parts[0]) == 15 and 1 <= int(parts[1]) <= 99)
                         or (int(parts[0]) == 16 and 1 <= int(parts[1]) <= 128))
                    and isinstance(entry['word'], int) and entry['word'] > 0,
                    'Native assertion successor escaped Para 14')
        identity = (entry['kind'], entry['name'], entry['before'])
        require(identity not in seen, 'Duplicate native assertion successor')
        seen.add(identity)
    return record['replacements']


def apply_successors(body, entries):
    for entry in entries:
        require(body.count(entry['before']) == 1,
                'Native successor lost its exact accepted predecessor: ' + entry['name'])
        body = body.replace(entry['before'], entry['after'], 1)
    return body


def verify_native(helper, root=ROOT):
    before_raw, after_raw = original(NATIVE), safe_bytes(root, NATIVE)
    old, _ = helper.native_methods(before_raw)
    new, _ = helper.native_methods(after_raw)
    require(len(old) == 291 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the Para 14 additions')
    replacements = verify_fixture_successors(root)
    require(all(entry['name'] in old for entry in replacements if entry['kind'] == 'test'),
            'Reviewed successor does not name an accepted native test')
    for name, body in old.items():
        updates = [entry for entry in replacements if entry['kind'] == 'test' and entry['name'] == name]
        require(new[name] == apply_successors(body, updates),
                'An accepted native test body changed beyond reviewed successors: ' + name)
    helper_names = {entry['name'] for entry in replacements if entry['kind'] == 'helper'}
    for name in helper_names:
        updates = [entry for entry in replacements if entry['kind'] == 'helper' and entry['name'] == name]
        require(java_helper_body(after_raw, name) == apply_successors(java_helper_body(before_raw, name), updates),
                'Retained native helper changed beyond reviewed successors: ' + name)
    return len(old), len(new)


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact Para 10/11/12/13 preservation and Para 14 replay routing')


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, root)
    fixture_preservation = {'embeddedNativeSuccessors': len(verify_fixture_successors(root)),
                            'earlierExternalFixtures': 'EXACT_ACCEPTED_BYTES'}
    verify_workflow(root)
    audit = module('para14_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root, baseline=BASELINE)
    require(audit.get('status') == 'passed' and not audit.get('errors'),
            'Current Para 14 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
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
    helper = module('para14_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--para14-baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para14-baseline')
    parser.add_argument('--para11-test', choices=('verify.py', 'test_review.py', 'test_integration.py'))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.para11_test),
            'Current-only cannot skip a requested replay')
    require(not args.para11_test or not forwarded, 'Accepted test cannot replace a historical replay')
    result = verify()
    if not args.current_only:
        authenticate_snapshot(args.para14_baseline_snapshot)
        command = [sys.executable, '-B', str(args.para14_baseline_snapshot / PREVIOUS /
                                            (args.para11_test or 'integration.py')), *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=args.para14_baseline_snapshot, env=environment, check=True)
        finally:
            try:
                authenticate_snapshot(args.para14_baseline_snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
