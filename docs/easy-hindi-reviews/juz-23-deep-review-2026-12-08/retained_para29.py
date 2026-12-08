#!/usr/bin/env python3
"""Replay both exact published parents after checking the live combined app.

Original publication gates retain their own immutable inputs and expectations.
The separate current Hindi, core, Android build and full185 native gates still
exercise the combined production tree.
"""
import argparse
import importlib.util
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import para23_29_integration as integration

P23 = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
P16 = 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08'
P18 = 'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08'
P22 = 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08'
COMMANDS = {
    'para23': tuple(P23 + '/' + name for name in (
        'verify.py', 'test_review_gate.py', 'retained_para18.py', 'test_retained_para18.py')),
    'para29': (P16 + '/verify.py', P16 + '/test_review_gate.py', P16 + '/historical_review.py',
        'tools/test_para29_publication.py', P18 + '/verify.py', P18 + '/test_review_gate.py',
        P18 + '/test_prior_review.py', P18 + '/prior_review.py',
        P22 + '/verify.py', P22 + '/test_review_gate.py'),
}
require = integration.require


def verify_live_oracles(repo=ROOT):
    repo = Path(repo)
    spec = importlib.util.spec_from_file_location('retained_para18_live_inherited',
                                                 repo / P23 / 'retained_para18.py')
    retained = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retained)
    retained.verify_live_oracles(repo)
    # The complete accepted Para29 source, runtime, expanded data, reading
    # evidence and oracles are also bound to its authenticated parent tree.
    # Their current behavior is exercised by the live108 Hindi and185 native tests.
    print('PASS: live inherited Para18/22 oracles; exact accepted Para29 data and evidence')


def reconstruct(repo, snapshot, label, baseline, restored):
    repo, snapshot = Path(repo), Path(snapshot)
    value = integration.record(repo)
    commit, tree = integration.PARENTS[label]
    require(baseline['commit'] == commit and baseline['tree'] == tree
            and integration.tree_sha(baseline['files']) == tree,
            'Replay requires the exact published parent Git tree: ' + label)
    require(list(COMMANDS[label]) == value['replayCommands'][label]
            and set(COMMANDS[label]) <= baseline['files'].keys(),
            'Every original parent publication command is required: ' + label)
    require(set(restored) == set(value['parents'][label]['overwrittenPaths']),
            'Replay restoration inventory differs from authenticated archive: ' + label)
    for relative, entry in baseline['files'].items():
        path = PurePosixPath(relative)
        require(path.parts and not path.is_absolute() and '..' not in path.parts
                and path.as_posix() == relative, 'Unsafe published replay path')
        require(entry['mode'] in ('100644', '100755'), 'Unsupported published replay mode')
        raw = restored[relative] if relative in restored else (repo / relative).read_bytes()
        require(isinstance(raw, bytes)
                and integration.identity(raw) == (entry['sha256'], entry['gitBlob']),
                'Replay bytes differ from published Git object: ' + relative)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def replay(repo=ROOT, live_only=False):
    repo = Path(repo)
    integration.verify_integration(repo)
    baselines, restored = integration.authenticate_live(repo)
    try:
        verify_live_oracles(repo)
        if not live_only:
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for label in integration.PARENTS:
                with tempfile.TemporaryDirectory(prefix='para23-published-' + label + '-') as directory:
                    snapshot = Path(directory)
                    reconstruct(repo, snapshot, label, baselines[label], restored[label])
                    for relative in COMMANDS[label]:
                        print('Immutable ' + label + ' ' + integration.PARENTS[label][0][:7]
                              + ': ' + relative, flush=True)
                        subprocess.run([sys.executable, '-B', str(snapshot / relative)],
                                       cwd=snapshot, env=environment, check=True)
    finally:
        integration.verify_integration(repo)
    print('PASS: exact live combined publication and185 native identities; '
          + ('live inherited oracles checked' if live_only else
             'both complete original parent publication gate sets and nested replays passed'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live-only', action='store_true')
    replay(live_only=parser.parse_args().live_only)
