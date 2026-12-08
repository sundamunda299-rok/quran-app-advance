#!/usr/bin/env python3
"""Replay every inherited review command on exact accepted-main 6a36f6e8 bytes.

Current Para 24 content, global Hindi/data checks and native Android interactions
run in the live checkout. This isolated replay preserves the old reviews and
their historical boundary checks without changing their scripts or archives.
"""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import publication as P

COMMANDS = (
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py',
    'tools/test_para29_publication.py',
    'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/test_prior_review.py',
    'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/prior_review.py',
    'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/test_concurrent_upstream.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/test_retained_identity.py',
    'docs/easy-hindi-reviews/juz-03-deep-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/verify.py',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_retained_identity.py',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_upstream_para3_identity.py',
    'docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/test_para6_overlay.py',
)
CONTENT_BUILDER = 'tools/build_content.py'
CONTENT_BUILDER_POSITION = 8


def reconstruct(repo, snapshot, identity, archive, restored):
    """Materialize authenticated files, never symlinks back into the live repo."""
    repo, snapshot = Path(repo), Path(snapshot)
    P.require(identity['baseCommit'] == P.BASELINE and identity['baseTree'] == P.BASELINE_TREE
              and P.tree_sha(identity['files']) == P.BASELINE_TREE,
              'Replay requires the exact accepted-main commit and tree')
    P.require(set(COMMANDS) | {CONTENT_BUILDER} <= set(identity['files']),
              'All twenty-five unchanged historical commands and the content builder are required')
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
            for index, relative in enumerate(COMMANDS):
                if index == CONTENT_BUILDER_POSITION:
                    # This is also its position in the authenticated old workflow.
                    # quran.sqlite is generated and therefore is absent from Git.
                    print('Accepted main ' + P.BASELINE[:8] + ': ' + CONTENT_BUILDER, flush=True)
                    subprocess.run([sys.executable, '-B', str(snapshot / CONTENT_BUILDER)],
                                   cwd=snapshot, env=environment, check=True)
                command = [sys.executable, '-B', str(snapshot / relative)]
                if relative.endswith('juz-02-word-review-2026-12-07/test_review_gate.py'):
                    command.extend(['--report', str(Path(temporary) / 'para2-verifier-independent-review.json')])
                print('Accepted main ' + P.BASELINE[:8] + ': ' + relative, flush=True)
                subprocess.run(command, cwd=snapshot, env=environment, check=True)
    finally:
        P.authenticate_publication(repo)
    print('PASS: all twenty-five unchanged historical review commands replayed on accepted main 6a36f6e8; '
          'Para18 also replayed its unchanged Para16/Para22 commands; '
          'the live Para24 publication was authenticated before and after', flush=True)


if __name__ == '__main__':
    replay()
