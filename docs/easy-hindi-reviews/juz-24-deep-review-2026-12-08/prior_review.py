#!/usr/bin/env python3
"""Replay every inherited review command on exact accepted-main 2613a2d9 bytes.

Current Para 24 content, global Hindi/data checks and native Android interactions
run in the live checkout. This isolated replay preserves the old reviews and
their historical boundary checks without changing their scripts or archives.
"""
from __future__ import annotations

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

COMMANDS = (
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/retained_para25.py',
    'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/test_retained_para25.py',
)
HINDI_BUILDER = 'tools/build_easy_hindi.py'
CONTENT_BUILDER = 'tools/build_content.py'
CONTENT_BUILDER_POSITION = 4
REPLAY_STEPS = (HINDI_BUILDER, *COMMANDS[:CONTENT_BUILDER_POSITION],
                CONTENT_BUILDER, *COMMANDS[CONTENT_BUILDER_POSITION:])


def verify_command_inventory(archive):
    """Keep setup and review order identical to the authenticated old workflow."""
    workflow = archive['files']['.github/workflows/verify-offline-content.yml']
    block = workflow.split("bash -euo pipefail <<'OFFLINE'\n", 1)[1].split('\n          OFFLINE', 1)[0]
    lines = [line.strip() for line in block.splitlines()]
    review_lines = [line for line in lines if line.startswith('python3 docs/easy-hindi-reviews/')
                    or line.startswith('python3 tools/test_para29_publication.py')]
    expected_commands = tuple(tuple(shlex.split(line)[1:]) for line in review_lines)
    P.require(tuple((relative,) for relative in COMMANDS) == expected_commands and len(COMMANDS) == 4,
              'All four inherited Para23 review commands must remain in order')
    step_lines = [line for line in lines if line in review_lines or
                  line in ('python3 ' + HINDI_BUILDER, 'python3 ' + CONTENT_BUILDER)]
    expected_steps = tuple(tuple(shlex.split(line)[1:]) for line in step_lines)
    P.require(tuple((relative,) for relative in REPLAY_STEPS) == expected_steps,
              'Inherited setup/review ordering must include the trailing content builder')


def reconstruct(repo, snapshot, identity, archive, restored):
    """Materialize authenticated files, never symlinks back into the live repo."""
    repo, snapshot = Path(repo), Path(snapshot)
    P.require(identity['baseCommit'] == P.BASELINE and identity['baseTree'] == P.BASELINE_TREE
              and P.tree_sha(identity['files']) == P.BASELINE_TREE,
              'Replay requires the exact accepted-main commit and tree')
    verify_command_inventory(archive)
    P.require(set(REPLAY_STEPS) <= set(identity['files']),
              'All four unchanged Para23 commands and both builders are required')
    P.require(set(restored) == set(archive['files']) == set(P.TRANSITIONS),
              'Replay predecessor inventory differs from the authenticated archive')
    for relative, entry in identity['files'].items():
        path = PurePosixPath(relative)
        P.require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
                  'Unsafe accepted-main replay path: ' + relative)
        P.require(entry['mode'] in ('100644', '100755'), 'Unsupported replay mode: ' + relative)
        raw = restored[relative] if relative in restored else (repo / relative).read_bytes()
        P.require(isinstance(raw, bytes) and P.sha(raw) == entry['sha256'] and
                  P.git_blob(raw) == entry['gitBlob'], 'Replay bytes differ from the accepted Git object: ' + relative)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def replay(repo=ROOT):
    repo = Path(repo)
    identity, archive, restored = P.authenticate_publication(repo)
    try:
        with tempfile.TemporaryDirectory(prefix='para24-accepted-main-') as temporary:
            snapshot = Path(temporary) / 'checkout'
            reconstruct(repo, snapshot, identity, archive, restored)
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for relative in REPLAY_STEPS:
                command = [sys.executable, '-B', str(snapshot / relative)]
                print('Accepted main ' + P.BASELINE[:8] + ': ' + relative, flush=True)
                subprocess.run(command, cwd=snapshot, env=environment, check=True)
    finally:
        P.authenticate_publication(repo)
    print('PASS: all four unchanged Para23 review commands and both setup builders replayed on accepted main 2613a2d9; '
          'both original Para23 and Para25 parent workflow sequences and all nested historical gates were retained; '
          'the live Para24 publication was authenticated before and after', flush=True)


if __name__ == '__main__':
    replay()
