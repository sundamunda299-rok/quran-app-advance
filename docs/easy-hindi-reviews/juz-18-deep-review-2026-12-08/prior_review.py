#!/usr/bin/env python3
"""Replay unchanged Para 16 and Para 22 gates on authenticated accepted-main bytes.

The live Para 18 publication is authenticated before and after this replay.
Every unchanged Para 16 and Para 22 source, export, fixture, reading and gate
remains bound to accepted main. The Android suite separately tests live production.
This snapshot preserves historical evidence; it is not a native runtime test.
"""
import hashlib
import importlib.util
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = 'f13af502fe8d548843f4d1f4b8dbe600d68237b4'
BASELINE_TREE = '954d49e145d122ee9b1c875ec2ad08bf2934e79e'
PRECISION_DIRECTORY = 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08'
PARA22_DIRECTORY = 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08'
COMMANDS = (tuple(PRECISION_DIRECTORY + '/' + name for name in
                  ('verify.py', 'test_review_gate.py', 'historical_review.py'))
            + tuple(PARA22_DIRECTORY + '/' + name for name in
                    ('verify.py', 'test_review_gate.py')))
SPEC = importlib.util.spec_from_file_location('para18_live_publication', HERE / 'verify.py')
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def reconstruct(repo, snapshot, identity, archive, restored):
    """Copy the authenticated predecessor without linking back to live files."""
    repo, snapshot = Path(repo), Path(snapshot)
    require(identity['baseCommit'] == BASELINE and identity['baseTree'] == BASELINE_TREE,
            'Replay requires the exact accepted-main commit and tree')
    entries = identity['files']
    require(set(COMMANDS) <= set(entries), 'All five unchanged inherited review commands are required')
    # The original18-file archive remains unchanged. The independently pinned
    # integration archive supplies only the other overwritten f13 inputs.
    integration_paths = set(V.integration_predecessors(repo))
    require(not set(archive['files']) & integration_paths
            and set(restored) == set(archive['files']) | integration_paths
            and set(restored) <= set(entries),
            'Replay predecessor inventory differs from the authenticated archive')
    for relative, entry in entries.items():
        path = PurePosixPath(relative)
        require(not path.is_absolute() and '..' not in path.parts
                and path.as_posix() == relative,
                'Unsafe accepted-main replay path: ' + relative)
        require(entry['mode'] in ('100644', '100755'), 'Unsupported accepted-main mode: ' + relative)
        raw = restored[relative] if relative in restored else (repo / relative).read_bytes()
        require(isinstance(raw, bytes) and sha(raw) == entry['sha256']
                and git_blob(raw) == entry['gitBlob'],
                'Replay bytes differ from the accepted Git object: ' + relative)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def replay(repo=ROOT):
    """Authenticate live inputs, run all original gates, then authenticate again."""
    repo = Path(repo)
    identity, archive, restored = V.authenticate_publication(repo)
    try:
        with tempfile.TemporaryDirectory(prefix='para18-accepted-main-') as temporary:
            snapshot = Path(temporary)
            reconstruct(repo, snapshot, identity, archive, restored)
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            # No import from the current checkout may replace historical code.
            environment.pop('PYTHONPATH', None)
            for relative in COMMANDS:
                print('Accepted main ' + BASELINE[:7] + ': ' + relative, flush=True)
                subprocess.run([sys.executable, '-B', str(snapshot / relative)],
                               cwd=snapshot, env=environment, check=True)
    finally:
        # Historical success cannot conceal a concurrent live change, including
        # a change to the production renderer that is absent from this snapshot.
        V.authenticate_publication(repo)
    print('PASS: all five unchanged Para16/Para22 review commands replayed against exact accepted main; '
          'live publication authenticated before and after')


if __name__ == '__main__':
    replay()
