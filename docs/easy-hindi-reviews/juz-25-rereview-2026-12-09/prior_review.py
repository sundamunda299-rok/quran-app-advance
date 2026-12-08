#!/usr/bin/env python3
"""Preserve the accepted publication while rerunning the fresh Para 25 review.

Only three exact-publication commands move to their authenticated accepted
checkout. Their source files, arguments, relative order and workflow positions
are unchanged. Current semantic, reader and packaging checks remain live.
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


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '78d1f837bf302a1491d2b22427d06a97987ff960'
BASELINE_TREE = 'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
SCOPE = DIRECTORY + '/publication-scope.json'
# Seal only after the lead reviews the final permitted publication transitions.
SCOPE_SHA256 = 'c154f1f040765ba3598845c783b78a190015d0442c2e568540388bfdf8aa0eef'
SELF_FILES = {SCOPE, DIRECTORY + '/prior_review.py'}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
OLD_REVIEW = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
PRIOR_SNAPSHOT = '$RUNNER_TEMP/accepted-para27-second-baseline'
REPLAY_STEPS = (
    (OLD_REVIEW + '/prior_review.py', '--snapshot', PRIOR_SNAPSHOT),
    (OLD_REVIEW + '/publication.py',),
    (OLD_REVIEW + '/test_publication.py',),
)
PHASES = {'prior': REPLAY_STEPS[:1], 'publication': REPLAY_STEPS[1:]}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties',
               'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
               'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
               'app/src/main/assets/translations-manifest.json'}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_relative(path):
    parsed = PurePosixPath(path)
    require(not parsed.is_absolute() and '..' not in parsed.parts and parsed.as_posix() == path,
            'Unsafe review path: ' + path)


def safe_bytes(root, path, mode=None):
    safe_relative(path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected review input: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'Accepted file mode changed: ' + path)
    return target.read_bytes()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate review JSON key: ' + key)
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


def authenticate_baseline(expected_tree=BASELINE_TREE):
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == expected_tree == BASELINE_TREE,
            'Accepted baseline Git tree differs')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755'),
                'Unsupported accepted Git entry: ' + path)
        entries[path] = (mode, digest)
    require(len(entries) == 2704, 'Accepted baseline inventory differs')
    return entries


def load_scope(root=ROOT):
    raw = safe_bytes(root, SCOPE, '100644')
    require(sha(raw) == SCOPE_SHA256, 'Reviewed publication scope is unsealed or changed')
    scope = load_json(raw)
    require(set(scope) == {'schema', 'baselineCommit', 'baselineTree', 'transitions', 'addedFiles'},
            'Reviewed publication scope schema differs')
    require((scope['schema'], scope['baselineCommit'], scope['baselineTree']) ==
            (1, BASELINE, BASELINE_TREE), 'Reviewed publication baseline differs')
    require(CONTENT_MANIFEST not in scope['transitions'],
            'Generated SQLite metadata must use its bounded digest verification')
    for path, entry in scope['transitions'].items():
        safe_relative(path)
        require(set(entry) == {'beforeGitBlob', 'sha256'}
                and re.fullmatch('[0-9a-f]{40}', entry['beforeGitBlob'])
                and re.fullmatch('[0-9a-f]{64}', entry['sha256']),
                'Invalid reviewed transition: ' + path)
    require(SELF_FILES <= set(scope['addedFiles']), 'New scope controls are absent')
    for path, entry in scope['addedFiles'].items():
        safe_relative(path)
        require(path.startswith(DIRECTORY + '/') and set(entry) == {'mode', 'sha256'}
                and entry['mode'] == '100644', 'Unexpected new review input: ' + path)
        require((entry['sha256'] is None if path in SELF_FILES else
                 isinstance(entry['sha256'], str) and re.fullmatch('[0-9a-f]{64}', entry['sha256'])),
                'New review input needs an exact digest: ' + path)
    return scope


def verify_extra_paths(root, accepted):
    for parent, directories, files in os.walk(root, followlinks=False):
        for name in list(directories):
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            require(not path.is_symlink(), 'Redirected directory: ' + relative)
            if relative in LOCAL_DIRECTORIES:
                directories.remove(name)
        for name in files:
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            require(not path.is_symlink(), 'Redirected extra input: ' + relative)
            if relative in accepted or relative in LOCAL_FILES:
                continue
            bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
            if Path(parent).name == '__pycache__' and bytecode:
                source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(root).as_posix()
                if source in accepted:
                    continue
            raise ValueError('Unlisted publication input: ' + relative)


def verify_content_manifest(raw, root):
    before, current = load_json(original(CONTENT_MANIFEST)), load_json(raw)
    require(set(current) == set(before) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran manifest changed beyond its generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite digest differs from its database')


def accepted_command(arguments):
    return '          python3 ' + ' '.join('"' + item + '"' if item == PRIOR_SNAPSHOT else item
                                         for item in arguments) + '\n'


def verify_command_inventory(raw):
    text = raw.decode()
    marker = "bash -euo pipefail <<'OFFLINE'\n"
    require(text.count(marker) == 1, 'Accepted offline command block differs')
    block = text.split(marker, 1)[1].split('\n          OFFLINE', 1)[0]
    positions = []
    for arguments in REPLAY_STEPS:
        command = accepted_command(arguments)
        require(block.count(command) == 1, 'Accepted command or arguments differ: ' + ' '.join(arguments))
        positions.append(block.index(command))
    require(positions == sorted(positions), 'Accepted replay command order differs')


def expected_workflow(raw):
    """Describe the complete, minimal workflow delta from the pinned baseline."""
    text = raw.decode()
    anchor = "      - 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline workflow step differs')
    preparation = f'''      - name: Prepare the accepted baseline for the fresh Para 25 review
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para25-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    anchor = '          python3 tools/build_easy_hindi.py\n'
    require(text.count(anchor) == 1, 'Accepted live Hindi build command differs')
    text = text.replace(anchor, anchor +
                        f'          python3 {DIRECTORY}/verify_review.py\n' +
                        f'          python3 {DIRECTORY}/test_review_gate.py\n')
    replacements = {
        accepted_command(REPLAY_STEPS[0]):
            f'          python3 {DIRECTORY}/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para25-baseline" --phase prior\n',
        accepted_command(REPLAY_STEPS[1]) + accepted_command(REPLAY_STEPS[2]):
            f'          python3 {DIRECTORY}/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para25-baseline" --phase publication\n',
    }
    for old, new in replacements.items():
        require(text.count(old) == 1, 'Accepted inherited workflow command differs: ' + old.strip())
        text = text.replace(old, new, 1)
    return text.encode()


def verify_workflow(raw):
    require(raw == expected_workflow(original(WORKFLOW)),
            'Workflow changed beyond the reviewed paths, live gates and exact historical routing')


@contextmanager
def isolated_python_cache():
    """Read authenticated source even if a local, untracked bytecode cache exists."""
    previous_prefix, previous_flag = sys.pycache_prefix, sys.dont_write_bytecode
    with tempfile.TemporaryDirectory(prefix='para25-verified-python-') as directory:
        sys.pycache_prefix, sys.dont_write_bytecode = directory, True
        try:
            yield directory
        finally:
            sys.pycache_prefix, sys.dont_write_bytecode = previous_prefix, previous_flag


def verify_live_scope(root=ROOT):
    root = Path(root).resolve()
    require(root == ROOT, 'The live review must use its own checkout')
    entries, scope = authenticate_baseline(), load_scope(root)
    require(set(scope['transitions']) <= set(entries), 'A reviewed transition has no predecessor')
    require(not set(scope['addedFiles']) & set(entries), 'New review inventory overwrites an accepted file')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path in scope['transitions']:
            expected = scope['transitions'][path]
            require(expected['beforeGitBlob'] == digest and sha(raw) == expected['sha256']
                    and blob(raw) != digest, 'Reviewed publication transition differs: ' + path)
        else:
            require(blob(raw) == digest, 'Preserved accepted input changed: ' + path)
    for path, entry in scope['addedFiles'].items():
        raw = safe_bytes(root, path, entry['mode'])
        require(raw.strip() and (path in SELF_FILES or sha(raw) == entry['sha256']),
                'Reviewed new input changed: ' + path)
    verify_extra_paths(root, set(entries) | set(scope['addedFiles']))
    verify_workflow(safe_bytes(root, WORKFLOW))
    # Use the actual live semantic gate, not answers derived from candidate data.
    with isolated_python_cache():
        spec = importlib.util.spec_from_file_location('fresh_para25_live_review', HERE / 'verify_review.py')
        review = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(review)
        live_report = review.verify()
    return {'preservedAcceptedFiles': len(entries) - len(scope['transitions']),
            'reviewedTransitionFiles': len(scope['transitions']),
            'reviewedNewFiles': len(scope['addedFiles']), 'liveSemanticReview': live_report}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT, 'Historical replay cannot use the live checkout')
    require(git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Replay worktree must point to the authenticated accepted baseline')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted replay file changed: ' + path)
    verify_extra_paths(snapshot, set(entries))


def resolved_arguments(arguments, environment):
    result = []
    for argument in arguments:
        if argument == PRIOR_SNAPSHOT:
            require(bool(environment.get('RUNNER_TEMP')), 'RUNNER_TEMP is required for the inherited snapshot argument')
            argument = str(Path(environment['RUNNER_TEMP']) / 'accepted-para27-second-baseline')
        result.append(argument)
    return result


def replay(snapshot, phase):
    require(phase in PHASES, 'Unknown historical replay phase')
    snapshot = Path(snapshot).resolve()
    before = verify_live_scope()
    entries = authenticate_baseline()
    verify_command_inventory(original(WORKFLOW))
    authenticate_snapshot(snapshot, entries)
    steps = PHASES[phase]
    try:
        with tempfile.TemporaryDirectory(prefix='para25-historical-python-') as cache:
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPYCACHEPREFIX': cache}
            environment.pop('PYTHONPATH', None)
            for arguments in steps:
                resolved = resolved_arguments(arguments, environment)
                print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(resolved), flush=True)
                subprocess.run([sys.executable, '-B', str(snapshot / resolved[0]), *resolved[1:]],
                               cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            after = verify_live_scope()
            require(after == before, 'Live scope or semantic review changed during historical replay')
    return {'status': 'PASS', 'phase': phase, 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'exactReplayCommands': [list(arguments) for arguments in steps],
            'liveAndAcceptedTreesAuthenticatedBeforeAndAfter': True, **after}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True, type=Path,
                        help='Detached worktree at the accepted baseline, prepared before going offline')
    parser.add_argument('--phase', required=True, choices=tuple(PHASES),
                        help='Preserves the inherited commands at their original workflow positions')
    arguments = parser.parse_args()
    print(json.dumps(replay(arguments.snapshot, arguments.phase), ensure_ascii=False, indent=2))
