#!/usr/bin/env python3
"""Replay all five immutable Para 24 gates on the authenticated accepted tree.

The live Para 27 publication is authenticated before and after the replay.
Every prior file and executable mode is reconstructed from the fixed baseline
inventory and its exact predecessor bytes, without Git or network access.
Global Hindi/core checks and all 198 native reader methods use the live app.
"""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import publication as P

COMMANDS = (
    'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/verify_review.py',
    'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/publication.py',
    'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/test_publication.py',
    'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/prior_review.py',
)
REPLAY_STEPS = ('tools/build_easy_hindi.py', *COMMANDS, 'tools/build_content.py')


def verify_command_inventory(archive):
    workflow = archive['files']['.github/workflows/verify-offline-content.yml']
    marker = "bash -euo pipefail <<'OFFLINE'\n"
    P.require(workflow.count(marker) == 1, 'Missing inherited offline command block')
    block = workflow.split(marker, 1)[1].split('\n          OFFLINE', 1)[0]
    observed = []
    for line in (line.strip() for line in block.splitlines()):
        if not line or line.startswith('#'):
            continue
        P.require(not re.match(r'^(?:cd\s|[()])', line), 'Inherited working directory changed')
        if line.startswith('python3 '):
            arguments = tuple(shlex.split(line)[1:])
            relative = arguments[0]
            if relative.startswith('docs/easy-hindi-reviews/') or relative in REPLAY_STEPS:
                observed.append(arguments)
    P.require(tuple(observed) == tuple((relative,) for relative in REPLAY_STEPS),
              'All five prior gates, arguments, ordering and both builders must remain')


def reconstruct(repo, destination, identity, archive, restored):
    repo, destination = Path(repo), Path(destination)
    P.require(identity['baseCommit'] == P.BASELINE and identity['baseTree'] == P.BASELINE_TREE
              and P.tree_sha(identity['files']) == P.BASELINE_TREE,
              'Replay requires the exact accepted-main commit and tree')
    verify_command_inventory(archive)
    P.require(set(restored) == set(archive['files']) == P.EXPECTED_TRANSITIONS,
              'Replay predecessor inventory differs')
    for relative, entry in identity['files'].items():
        path = PurePosixPath(relative)
        P.require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
                  'Unsafe replay path: ' + relative)
        P.require(entry['mode'] in ('100644', '100755'), 'Unsupported replay mode: ' + relative)
        if relative in restored:
            raw = restored[relative]
        else:
            source = repo / relative
            P.require(source.is_file() and not source.is_symlink()
                      and all(not parent.is_symlink() for parent in source.parents),
                      'Redirected replay input: ' + relative)
            raw = source.read_bytes()
        P.require(isinstance(raw, bytes) and P.sha(raw) == entry['sha256']
                  and P.git_blob(raw) == entry['gitBlob'], 'Replay bytes differ from Git object: ' + relative)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def replay(repo=ROOT):
    repo = Path(repo)
    identity, archive, restored = P.authenticate_publication(repo)
    try:
        with tempfile.TemporaryDirectory(prefix='para27-accepted-main-') as temporary:
            snapshot = Path(temporary) / 'accepted-34142914'
            reconstruct(repo, snapshot, identity, archive, restored)
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for relative in REPLAY_STEPS:
                print('Accepted ' + P.BASELINE[:8] + ': ' + relative, flush=True)
                subprocess.run([sys.executable, '-B', str(snapshot / relative)],
                               cwd=snapshot, env=environment, check=True)
    finally:
        P.authenticate_publication(repo)
    print('PASS: all five unchanged Para24 review commands, their nested historical gates, '
          'and both inherited builders ran on the complete authenticated 34142914 tree; '
          'the live Para27 publication was authenticated before and after', flush=True)


if __name__ == '__main__':
    replay()
