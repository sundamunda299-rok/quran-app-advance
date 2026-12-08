#!/usr/bin/env python3
"""Replay the incompatible immutable gates on their authenticated accepted tree.

Only the old Para 27 current-content gate and the exact Para 28 integration
publication are historical here. Para 24/28/29 semantics, the complete native
reader suite, and the new Para 27 gates still exercise the live checkout.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

import publication as P

REPLAY_STEPS = (
    ('tools/build_easy_hindi.py',),
    ('docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/verify.py', '--current'),
    ('docs/easy-hindi-reviews/juz-28-followup-2026-12-08/test_integration.py',),
    ('tools/build_content.py',),
    ('docs/easy-hindi-reviews/juz-28-followup-2026-12-08/verify_integration.py',),
)


def verify_command_inventory(raw):
    text = raw.decode()
    marker = "bash -euo pipefail <<'OFFLINE'\n"
    P.require(text.count(marker) == 1, 'Accepted offline command block differs')
    block = text.split(marker, 1)[1].split('\n          OFFLINE', 1)[0]
    for arguments in REPLAY_STEPS:
        command = '          python3 ' + ' '.join(arguments) + '\n'
        P.require(block.count(command) == 1, 'Accepted replay command or arguments differ: ' + ' '.join(arguments))


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    P.require(snapshot != P.ROOT, 'Historical replay cannot use the live checkout')
    P.require(P.git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
              and P.git('rev-parse', 'HEAD', root=snapshot).decode().strip() == P.BASELINE,
              'Replay worktree must point to the authenticated accepted baseline')
    for path, (mode, digest) in entries.items():
        raw = P.safe_bytes(snapshot, path, mode)
        if path == P.CONTENT_MANIFEST:
            P.verify_content_manifest(raw, snapshot)
        else:
            P.require(P.blob(raw) == digest, 'Accepted replay file changed: ' + path)
    P.verify_extra_paths(snapshot, set(entries))


def replay(snapshot):
    snapshot = Path(snapshot).resolve()
    P.verify()
    entries = P.authenticate_baseline()
    verify_command_inventory(P.original(P.WORKFLOW))
    authenticate_snapshot(snapshot, entries)
    try:
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        environment.pop('PYTHONPATH', None)
        for arguments in REPLAY_STEPS:
            print('Accepted ' + P.BASELINE[:8] + ': ' + ' '.join(arguments), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / arguments[0]), *arguments[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            P.verify()
    return {'status': 'PASS', 'acceptedCommit': P.BASELINE, 'acceptedTree': P.BASELINE_TREE,
            'exactReplayCommands': [list(arguments) for arguments in REPLAY_STEPS],
            'liveAndAcceptedTreesAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True, type=Path,
                        help='A detached worktree at the exact accepted baseline, prepared before going offline')
    print(json.dumps(replay(parser.parse_args().snapshot), ensure_ascii=False, indent=2))
