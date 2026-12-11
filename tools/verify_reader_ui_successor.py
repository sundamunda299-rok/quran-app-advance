#!/usr/bin/env python3
"""Verify the exact reader UI successor while retaining historical content gates.

The accepted publication freezes its whole source tree. Its original publication
and full semantic checks, including mutation tests, run unchanged in an
authenticated checkout. Exact live content equality makes those semantic results
applicable here. Global content checks, the native reader, Android build and lint
continue to run on the live checkout. Manual checks use an owned temporary
worktree from accepted Git objects when CI has not supplied its prepared snapshot.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '4a058cdf45e78a18c38c97396eeb0439a52830b3'
BASELINE_TREE = '689807d5d305a0eff98f1f4dd622217ccb97e86c'
BASELINE_FILE_COUNT = 4273
CONTRACT_SHA256 = '4af713d5b61fffcd927bd01d425287540340546143f2b08e39f2ec5bbe84c95d'
SELF = 'tools/verify_reader_ui_successor.py'
CONTRACT = 'tools/reader_ui_successor.json'
CONTROLS = 'tools/test_reader_ui_successor.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILD = 'app/build.gradle'
CHECKER = 'tools/check.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
HISTORICAL = 'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/integration.py'
HISTORICAL_TESTS = 'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/test_integration.py'
SEMANTIC = 'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/verify.py'
SEMANTIC_TESTS = 'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/test_review.py'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
SUCCESSORS = {WORKFLOW, BUILD, NATIVE, CHECKER,
              'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
              'app/src/main/java/com/aaris/quran/MainActivity.java'}
ADDITIONS = {SELF, CONTROLS}
NEW_NATIVE_METHODS = {
    'longAyahWordSelectionSurvivesTimeoutAndScrollingUntilChangedOrClosed',
    'persistentSelectionKeepsArabicFlipHindiToggleAndHoldDetails',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_bytes(root, path, mode='100644'):
    rel = PurePosixPath(path)
    require(path and not rel.is_absolute() and '..' not in rel.parts and rel.as_posix() == path,
            'Unsafe successor path: ' + path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink() and
            all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected file: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'File mode changed: ' + path)
    return target.read_bytes()


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Successor seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


@lru_cache(maxsize=None)
def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted reader baseline tree differs')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, name = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            result[name.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted reader baseline inventory differs')
    return result


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT)
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Reader successor receipt is unsealed or changed')
    receipt = json.loads(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'} and
            (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Reader successor receipt schema or baseline differs')
    require(set(receipt['successors']) == SUCCESSORS and set(receipt['addedFiles']) == ADDITIONS,
            'Unreviewed reader successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip() and
                item['before'] == sha(original(path)) and item['before'] != item['after'] and
                re.fullmatch('[0-9a-f]{64}', item['after']), 'Invalid exact reader successor: ' + path)
    for path, digest in receipt['addedFiles'].items():
        raw = safe_bytes(root, path)
        require(sha(normalized_control(raw) if path == SELF else raw) == digest,
                'Reader successor controls changed: ' + path)
    return receipt


def content_manifest(raw, root):
    before, after = json.loads(original(CONTENT_MANIFEST)), json.loads(raw)
    require(set(before) == set(after) and
            {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(database.is_file() and
                sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite', None)) == after['sqlite_sha256'],
                'Generated corpus does not match its manifest')


def historical_helper():
    # This helper is itself an unchanged, authenticated baseline file.
    spec = importlib.util.spec_from_file_location('reader_successor_paths', ROOT / HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


def expected_workflow():
    text = original(WORKFLOW).decode()
    preparation = f'''      - name: Prepare accepted publication for the reader UI successor
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-reader-ui-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for phase in ('Rebuild and verify all evidence with networking disabled',
                  'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + phase + '\n'
        require(text.count(anchor) == 1, 'Accepted offline phase differs')
        text = text.replace(anchor, preparation + anchor, 1)
    integration = 'python3 ' + HISTORICAL
    require(text.count(integration) == 4 and text.count('python3 ' + HISTORICAL_TESTS) == 1,
            'Accepted historical command inventory differs')
    text = text.replace(integration, 'python3 ' + SELF)
    text = text.replace('python3 ' + HISTORICAL_TESTS,
                        'python3 ' + SELF + ' --historical-tests')
    for path, option in ((SEMANTIC, '--semantic'), (SEMANTIC_TESTS, '--semantic-tests')):
        command = 'python3 ' + path
        require(text.count(command) == 1, 'Accepted semantic command inventory differs')
        text = text.replace(command, 'python3 ' + SELF + ' ' + option, 1)
    anchor = '          python3 ' + SELF + ' --replay verify\n'
    require(text.count(anchor) == 1, 'Current successor verification boundary differs')
    return text.replace(anchor, '          python3 ' + CONTROLS + '\n' + anchor, 1).encode()


def expected_checker():
    before = original(CHECKER)
    original_call = ("    subprocess.run([sys.executable, str(ROOT / '" + SEMANTIC +
                     "')], check=True, cwd=ROOT)\n").encode()
    successor_call = ("    subprocess.run([sys.executable, str(ROOT / '" + SELF +
                      "'), '--semantic'], check=True, cwd=ROOT)\n").encode()
    require(before.count(original_call) == 1, 'Accepted global semantic invocation differs')
    return before.replace(original_call, successor_call, 1)


def verify_native_inventory(root):
    pattern = rb'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\('
    before = re.findall(pattern, original(NATIVE))
    after = re.findall(pattern, safe_bytes(root, NATIVE))
    require(len(before) == len(set(before)) == 336 and len(after) == len(set(after)) == 338 and
            set(after) == set(before) | {name.encode() for name in NEW_NATIVE_METHODS},
            'Reader method inventory differs from retained methods and two new regressions')


def verify_build(root):
    before = original(BUILD)
    require(before.count(b"        versionCode 6\n") == 1 and
            before.count(b"        versionName '0.5.0'\n") == 1, 'Accepted application version differs')
    expected = before.replace(b'        versionCode 6\n', b'        versionCode 7\n', 1)
    expected = expected.replace(b"        versionName '0.5.0'\n", b"        versionName '0.5.1'\n", 1)
    require(safe_bytes(root, BUILD) == expected, 'Build changed beyond the reviewed version increment')


def verify_current(root=ROOT):
    receipt = load_contract(root)
    for path, (mode, oid) in entries().items():
        raw = safe_bytes(root, path, mode)
        if path in receipt['successors']:
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed reader successor changed: ' + path)
        elif path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        else:
            require(blob(raw) == oid, 'Unrelated accepted file changed: ' + path)
    historical_helper().verify_extra_paths(root, set(entries()) | ADDITIONS | {CONTRACT})
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Current gates or historical routing changed beyond the exact successor')
    require(safe_bytes(root, CHECKER) == expected_checker(),
            'Global checker changed beyond the exact semantic routing')
    verify_native_inventory(root)
    verify_build(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'baselineTree': BASELINE_TREE,
            'acceptedFiles': len(entries()), 'exactSuccessorFiles': len(SUCCESSORS),
            'retainedNativeMethods': 336, 'currentNativeMethods': 338,
            'contentChanges': 0, 'historicalGates': 'unchanged authenticated checkout',
            'semanticGates': 'full published checks on authenticated identical content',
            'currentGates': 'live content equality, global content checks, native reader, Android build and lint'}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical reader gates require a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE and
            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Historical reader checkout is not the exact accepted commit')
    for path, (mode, oid) in entries().items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == oid, 'Historical reader input changed: ' + path)
    historical_helper().verify_extra_paths(snapshot, set(entries()))


@contextmanager
def snapshot_checkout(requested=None):
    if requested is not None:
        yield Path(requested).resolve()
        return
    runtime = os.environ.get('RUNNER_TEMP')
    if runtime:
        yield Path(runtime).resolve() / 'accepted-reader-ui-baseline'
        return
    # Only this newly created private worktree is removed. A caller's explicit
    # checkout or CI's prepared snapshot is always retained and authenticated.
    with tempfile.TemporaryDirectory(prefix='aaris-reader-gate-') as directory:
        snapshot = Path(directory).resolve() / 'accepted'
        git('worktree', 'add', '--detach', str(snapshot), BASELINE)
        try:
            yield snapshot
        finally:
            git('worktree', 'remove', '--force', str(snapshot))


def run_historical(snapshot, replay=None, parent=None, tests=False, semantic=False, semantic_tests=False):
    require(replay in (None, 'verify', 'historical') and
            ((replay == 'historical' and parent in ('main', 'para26')) or
             (replay != 'historical' and parent is None)) and
            sum(bool(value) for value in (replay, tests, semantic, semantic_tests)) <= 1,
            'Historical reader phase or parent differs')
    snapshot = Path(snapshot).resolve()
    script = (SEMANTIC if semantic else SEMANTIC_TESTS if semantic_tests else
              HISTORICAL_TESTS if tests else HISTORICAL)
    command = [sys.executable, str(snapshot / script)]
    if replay:
        command += ['--replay', replay]
    if parent:
        command += ['--parent', parent]
    authenticate_snapshot(snapshot)
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    try:
        subprocess.run(command, cwd=snapshot, env=environment, check=True)
    finally:
        authenticate_snapshot(snapshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--replay', choices=('verify', 'historical'))
    action.add_argument('--historical-tests', action='store_true')
    action.add_argument('--semantic', action='store_true')
    action.add_argument('--semantic-tests', action='store_true')
    action.add_argument('--check-current', action='store_true')
    parser.add_argument('--parent', choices=('main', 'para26'))
    parser.add_argument('--snapshot', type=Path,
                        help='Reuse an explicit accepted checkout; otherwise reuse CI or create a private worktree')
    args = parser.parse_args()
    require(args.replay == 'historical' or args.parent is None, 'A parent requires historical replay')
    result = verify_current()
    if not args.check_current:
        with snapshot_checkout(args.snapshot) as snapshot:
            try:
                run_historical(snapshot, args.replay, args.parent, args.historical_tests,
                               args.semantic, args.semantic_tests)
            finally:
                verify_current()
        result['executedHistoricalGate'] = ('full published semantics' if args.semantic else
                                           'semantic mutation tests' if args.semantic_tests else
                                           'publication mutation tests' if args.historical_tests else
                                           args.replay or 'publication')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
