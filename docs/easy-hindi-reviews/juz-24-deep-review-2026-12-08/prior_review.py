#!/usr/bin/env python3
"""Replay c019's inherited workflow on its two exact accepted Git trees.

c019 runs the Hindi builder and four Para 23 commands in an archived 2613
checkout, then its content builder in c019 itself. Both isolated directories
are reconstructed offline from authenticated bytes. The live Para 24 content,
global checks and complete native suite run separately in the current checkout.
"""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path, PurePosixPath
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import publication as P

INHERITED_COMMIT = '2613a2d92ea421d90e00b3da9c08b08aacfc8189'
INHERITED_TREE = 'd2e7f195342ef06c42f5630ddaeb44e3732ab1b8'
INHERITED_IDENTITY = 'baseline-2613a2d9-identity.json'
INHERITED_IDENTITY_SHA256 = '9d6542339646dc829f05c6c7717a384348b2d5beec41b06dc5c17e9a91b8caf2'
RESTORE_ARCHIVE = 'restore-2613a2d9-from-c0197189.json.gz'
RESTORE_SHA256 = '8cddeaa64bfa1cd6661289fa5eaa7021b5f7827813a1ac91519a20ea21ea4464'
COMMANDS = (
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/retained_para25.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/test_retained_para25.py',
)
HINDI_BUILDER = 'tools/build_easy_hindi.py'
CONTENT_BUILDER = 'tools/build_content.py'
REPLAY_STEPS = (('para23', HINDI_BUILDER),
                *(('para23', command) for command in COMMANDS),
                ('accepted', CONTENT_BUILDER))


def verify_command_inventory(archive):
    """Authenticate inherited command arguments, ordering and working directories."""
    workflow = archive['files']['.github/workflows/verify-offline-content.yml']
    setup_marker = '      - name: Prepare the accepted Para 23 review snapshot\n'
    P.require(workflow.count(setup_marker) == 1, 'Missing exact inherited snapshot setup')
    setup = workflow.split(setup_marker, 1)[1].split('      - name:', 1)[0]
    setup_lines = tuple(line.strip() for line in setup.splitlines() if line.strip())
    P.require(setup_lines == (
        'run: |', 'set -euo pipefail', 'accepted=' + INHERITED_COMMIT,
        'git fetch --no-tags --depth=1 origin "$accepted"',
        'snapshot="$RUNNER_TEMP/accepted-para23"', 'mkdir -p "$snapshot"',
        'git archive "$accepted" | tar -x -C "$snapshot"'),
        'Inherited snapshot setup must preserve the exact parent and working directory')
    marker = "bash -euo pipefail <<'OFFLINE'\n"
    P.require(workflow.count(marker) == 1, 'Missing inherited offline command block')
    block = workflow.split(marker, 1)[1].split('\n          OFFLINE', 1)[0]
    observed = []
    in_subshell, context = False, 'accepted'
    for line in (line.strip() for line in block.splitlines()):
        if not line or line.startswith('#'):
            continue
        if line == '(':
            P.require(not in_subshell, 'Unexpected inherited nested working directory')
            in_subshell = True
        elif line == ')':
            P.require(in_subshell, 'Unexpected inherited working-directory boundary')
            in_subshell, context = False, 'accepted'
        elif line.startswith('cd '):
            P.require(in_subshell and shlex.split(line) == ['cd', '$RUNNER_TEMP/accepted-para23'],
                      'Inherited command working directory changed')
            context = 'para23'
        elif line.startswith('python3 '):
            arguments = tuple(shlex.split(line)[1:])
            relative = arguments[0]
            if relative.startswith('docs/easy-hindi-reviews/') or relative in (HINDI_BUILDER, CONTENT_BUILDER):
                observed.append((context, arguments))
    P.require(not in_subshell, 'Unclosed inherited working-directory boundary')
    reviews = tuple(args for _, args in observed if args[0].startswith('docs/easy-hindi-reviews/'))
    P.require(reviews == tuple((relative,) for relative in COMMANDS) and len(COMMANDS) == 4,
              'All four inherited Para23 review commands and arguments must remain in order')
    P.require(tuple(observed) == tuple((context, (relative,)) for context, relative in REPLAY_STEPS),
              'Inherited setup/review ordering and working directories must include the trailing content builder')


def validate_inherited(current, identity, archive, restored):
    """Prove the 29 predecessors restore the complete fixed 2613 Git tree."""
    P.require(current['baseCommit'] == P.BASELINE and current['baseTree'] == P.BASELINE_TREE
              and P.tree_sha(current['files']) == P.BASELINE_TREE,
              'Restoration requires the exact current accepted-main tree')
    P.require(identity['baseCommit'] == INHERITED_COMMIT and identity['baseTree'] == INHERITED_TREE
              and P.tree_sha(identity['files']) == INHERITED_TREE,
              'Restoration requires the fixed inherited parent commit and Git tree')
    P.require(archive['fromCommit'] == P.BASELINE and archive['fromTree'] == P.BASELINE_TREE
              and archive['toCommit'] == INHERITED_COMMIT and archive['toTree'] == INHERITED_TREE,
              'Wrong restoration parent or accepted-main tree')
    P.require(set(current['files']) == set(identity['files']) and len(identity['files']) == 2392,
              'Inherited parent file inventory differs')
    changed = {name for name in identity['files'] if identity['files'][name] != current['files'][name]}
    P.require(set(restored) == set(archive['files']) == changed and len(changed) == 29,
              'Inherited restoration must contain exactly all 29 changed predecessors')
    for name, raw in restored.items():
        entry = identity['files'][name]
        P.require(isinstance(raw, bytes) and raw == archive['files'][name].encode()
                  and P.sha(raw) == entry['sha256'] and P.git_blob(raw) == entry['gitBlob'],
                  'Restoration bytes differ from the inherited Git object: ' + name)
    methods = P.native_methods(restored[P.NATIVE_PATH])
    P.require(len(methods) == 189 and identity['baselineNativeMethods'] == methods,
              'Inherited parent native inventory differs from its Git object')


def load_inherited(repo, current):
    directory = Path(repo) / HERE.relative_to(ROOT)
    identity_raw = (directory / INHERITED_IDENTITY).read_bytes()
    P.require(P.sha(identity_raw) == INHERITED_IDENTITY_SHA256,
              'Pinned inherited parent identity changed')
    archive_raw = (directory / RESTORE_ARCHIVE).read_bytes()
    P.require(P.sha(archive_raw) == RESTORE_SHA256, 'Pinned inherited restoration archive changed')
    identity = json.loads(identity_raw)
    archive = json.loads(gzip.decompress(archive_raw))
    restored = {name: value.encode() for name, value in archive['files'].items()}
    validate_inherited(current, identity, archive, restored)
    return identity, archive, restored


def materialize(source, destination, identity, restored):
    """Copy authenticated objects and exact executable modes, never symlinks."""
    source, destination = Path(source), Path(destination)
    for relative, entry in identity['files'].items():
        path = PurePosixPath(relative)
        P.require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
                  'Unsafe accepted-main replay path: ' + relative)
        P.require(entry['mode'] in ('100644', '100755'), 'Unsupported replay mode: ' + relative)
        if relative in restored:
            raw = restored[relative]
        else:
            target = source / relative
            P.require(target.is_file() and not target.is_symlink()
                      and all(not parent.is_symlink() for parent in target.parents),
                      'Redirected replay input: ' + relative)
            raw = target.read_bytes()
        P.require(isinstance(raw, bytes) and P.sha(raw) == entry['sha256'] and
                  P.git_blob(raw) == entry['gitBlob'], 'Replay bytes differ from the accepted Git object: ' + relative)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def reconstruct(repo, snapshot, identity, archive, restored):
    P.require(identity['baseCommit'] == P.BASELINE and identity['baseTree'] == P.BASELINE_TREE
              and P.tree_sha(identity['files']) == P.BASELINE_TREE,
              'Replay requires the exact accepted-main commit and tree')
    verify_command_inventory(archive)
    P.require({relative for _, relative in REPLAY_STEPS} <= set(identity['files']),
              'All four unchanged Para23 commands and both builders are required')
    P.require(set(restored) == set(archive['files']) == set(P.TRANSITIONS),
              'Replay predecessor inventory differs from the authenticated archive')
    materialize(repo, snapshot, identity, restored)


def reconstruct_inherited(current_snapshot, inherited_snapshot, current, identity, archive, restored):
    validate_inherited(current, identity, archive, restored)
    materialize(current_snapshot, inherited_snapshot, identity, restored)


def replay(repo=ROOT):
    repo = Path(repo)
    identity, archive, restored = P.authenticate_publication(repo)
    try:
        inherited, restoration, before = load_inherited(repo, identity)
        with tempfile.TemporaryDirectory(prefix='para24-accepted-main-') as temporary:
            snapshot = Path(temporary) / 'accepted-c019'
            inherited_snapshot = Path(temporary) / 'accepted-para23'
            reconstruct(repo, snapshot, identity, archive, restored)
            reconstruct_inherited(snapshot, inherited_snapshot, identity, inherited, restoration, before)
            directories = {'accepted': snapshot, 'para23': inherited_snapshot}
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for context, relative in REPLAY_STEPS:
                cwd = directories[context]
                command = [sys.executable, '-B', str(cwd / relative)]
                print('Accepted ' + (INHERITED_COMMIT if context == 'para23' else P.BASELINE)[:8]
                      + ': ' + relative, flush=True)
                subprocess.run(command, cwd=cwd, env=environment, check=True)
    finally:
        P.authenticate_publication(repo)
    print('PASS: c019 inherited workflow replayed with exact arguments, order and working directories; '
          'the Hindi builder and all four unchanged Para23 review commands ran on authenticated 2613a2d9, '
          'then the content builder ran on authenticated c0197189; all nested historical gates were retained; '
          'the live Para24 publication was authenticated before and after', flush=True)


if __name__ == '__main__':
    replay()
