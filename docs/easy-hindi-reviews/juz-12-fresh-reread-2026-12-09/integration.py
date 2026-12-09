#!/usr/bin/env python3
"""Check the small live Para 12 successor and replay the accepted gate unchanged.

The accepted tree authenticates all earlier code, fixtures and review evidence.
This gate permits only the seven reviewed source leaves, their generated data,
one additive native test, review metadata and exact workflow routing. Earlier
gates run in their accepted checkout with every original argument preserved.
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
BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
BASELINE_TREE = '70483e2ab008bffa55d3a263612f9bbc5e501463'
BASELINE_FILE_COUNT = 3339
PREVIOUS = 'docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
METADATA_SHA256 = '7637ac4492813093dbc505ef69e05c00c1c6d8f2d897fe2cbb1ee17d3af35086'
NEW_NATIVE_METHOD = 'juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners'
NEW_NATIVE_SHA256 = 'c843cbd7be832b281b6a51f4c5ee99dae5d96ecdb4c48eb6abe7f76512fce06d'
SUCCESSORS = {BUILDER, NATIVE, WORKFLOW, MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'} | {
    f'{directory}/{name}{surah:03}.json' for surah in (11, 12) for directory, name in (
        ('source-vault/easy-hindi', 'surah-'), ('data/easy-hindi', ''),
        ('app/src/main/assets/easy-hindi', ''))}


def require(value, message):
    if not value:
        raise ValueError(message)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=None)
def original(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', BASELINE + ':' + path])


# Reuse path, JSON and hash primitives only after authenticating their code.
require((ROOT / PREVIOUS / 'integration.py').read_bytes() == original(PREVIOUS + '/integration.py'),
        'The accepted gate must remain unchanged')
legacy = module('juz12_accepted_primitives', ROOT / PREVIOUS / 'integration.py')
safe_bytes, sha, blob, read_json, git = legacy.safe_bytes, legacy.sha, legacy.blob, legacy.read_json, legacy.git


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main tree differs')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected accepted file kind')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted file inventory differs')
    return result


def verify_content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(after) == set(before) and
            {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(root):
    accepted = entries()
    for path, (mode, expected) in accepted.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path not in SUCCESSORS:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    added = {path.relative_to(root).as_posix() for path in (root / DIRECTORY).rglob('*') if path.is_file()}
    require(not added & set(accepted), 'Review evidence replaces accepted history')
    for path in added:
        if '__pycache__' not in Path(path).parts:
            safe_bytes(root, path, '100644')
    helper = module('juz12_accepted_helpers', root / HELPER)
    helper.verify_extra_paths(root, set(accepted) | added)
    return helper


def verify_metadata(helper, root):
    raw = safe_bytes(root, DIRECTORY + '/metadata.json', '100644')
    require(sha(raw) == METADATA_SHA256, 'Reviewed metadata changed')
    updates = {'version': '1.3.85', 'paraTwelveFreshReview': read_json(raw)}
    expected = copy.deepcopy(read_json(original(MANIFEST)))
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in (11, 12):
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
    raw = safe_bytes(root, MANIFEST)
    require(read_json(raw) == expected, 'Unrelated manifest or accepted review history changed')
    require(raw == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'), 'Manifest mirrors differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body
                                     for key, value in updates.items()}}
    require(old_logic == new_logic and
            {key: ast.dump(value) for key, value in new_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()},
            'Builder changed beyond the two reviewed metadata fields')


def verify_native(helper, raw):
    before, old_helpers = helper.native_methods(original(NATIVE))
    after, new_helpers = helper.native_methods(raw)
    require(len(before) == 280 and len(after) == 281 and set(after) == set(before) | {NEW_NATIVE_METHOD},
            'Native test inventory differs')
    require(old_helpers == new_helpers and all(after[name] == body for name, body in before.items()),
            'An accepted native method or helper changed')
    require(sha(after[NEW_NATIVE_METHOD].encode()) == NEW_NATIVE_SHA256, 'Reviewed native addition changed')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the fresh Para 12 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para12-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 11, 'Accepted historical gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    for name in ('verify.py', 'test_review.py', 'test_integration.py'):
        old = f'          python3 {PREVIOUS}/{name}\n'
        require(text.count(old) == 1, 'Accepted direct test route differs: ' + name)
        text = text.replace(old, f'          python3 {DIRECTORY}/integration.py --previous-script {name}\n', 1)
    anchor = f'          python3 {DIRECTORY}/integration.py --previous-script test_review.py\n'
    text = text.replace(anchor, anchor + f'          python3 {DIRECTORY}/test_review.py\n', 1)
    return text.encode()


def verify(root=ROOT):
    root = Path(root).resolve()
    helper = verify_files(root)
    verify_metadata(helper, root)
    verify_native(helper, safe_bytes(root, NATIVE))
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow changed beyond preserved historical routing and the new Para 12 gate')
    semantic = module('juz12_current_semantics', root / DIRECTORY / 'verify.py').verify(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'acceptedFiles': BASELINE_FILE_COUNT,
            'scopedSuccessors': len(SUCCESSORS), 'preservedNativeMethods': 280, 'currentNativeMethods': 281,
            'semanticAudit': semantic}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay requires a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE and
            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Wrong accepted replay commit or tree')
    accepted = entries()
    for path, (mode, expected) in accepted.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    helper = module('juz12_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(accepted))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--accepted-current-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para12-baseline')
    parser.add_argument('--previous-script', choices=('verify.py', 'test_review.py', 'test_integration.py'))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.previous_script),
            'Current-only cannot skip a requested historical replay')
    require(not args.previous_script or not forwarded, 'A direct accepted script cannot replace a replay')
    result = verify()
    if not args.current_only:
        snapshot = args.accepted_current_snapshot.resolve()
        authenticate_snapshot(snapshot)
        command = [sys.executable, '-B', str(snapshot / PREVIOUS / (args.previous_script or 'integration.py')),
                   *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=snapshot, env=environment, check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
