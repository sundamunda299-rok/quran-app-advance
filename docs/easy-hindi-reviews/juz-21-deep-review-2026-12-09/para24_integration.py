#!/usr/bin/env python3
"""Retain accepted Para 24 and Para 20 while publishing Para 21.

The complete accepted Para 24 main20 integration checks run unchanged on their
exact dd3e027c publication. Their seven nested historical worktrees retain their
original identities. Current Para 20/24 semantics and all accepted scoped rows
are checked separately against the live combined data.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
ACCEPTED = 'dd3e027c6f2488f11214347a2594b03641857771'
ACCEPTED_TREE = '7d9c8d198397c38a11407c8f7c5bcf070a224b6f'
PRIOR = 'docs/easy-hindi-reviews/juz-24-main20-integration-2026-12-09'
FRESH = 'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09'
DEEP = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
LOCAL20 = DIRECTORY + '/para20_integration.py'
LOCAL20_SHA256 = 'f6b1cdcaf79c3b124524c94070536dcbacd189d899e496fd6eb489899384963d'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
REFS = ([f'39:{n}' for n in range(32, 76)] + [f'40:{n}' for n in range(1, 86)]
        + [f'41:{n}' for n in range(1, 47)])
SURAHS = (39, 40, 41)
HISTORICAL_SNAPSHOTS = (
    ('--para24-snapshot', '5c2e1e987112bcfbe9b571cc11b8642d3613969f',
     '255379f6a78c0f3e091a799976315369a28dda6b', 'accepted-para24-integrated-publication'),
    ('--para20-snapshot', '7200dccee529bcfaae322b8278fa1da0a2737def',
     'b363fe71b304550cf905cbca053dc980295d014c', 'accepted-para20-publication'),
    ('--published-snapshot', '8578ddd508b53b78df2295a4a92f5f7c2d316787',
     '2fabbab134d11c11b663b5eae4f02b75cbb00acc', 'accepted-para24-publication'),
    ('--accepted-snapshot', '23dc4622397386c1f2b3b559bd116190f7648ad6',
     'ea05a41690cf500a7b866c89b3c25eba6eb60b8c', 'accepted-para25-fresh-publication'),
    ('--para25-snapshot', 'ae01510318a6ddf82c4bb7d3606fd6d9842864d8',
     '1908ce14b7bf2987a21ec963edc336b5b7f86433', 'accepted-para25-fresh-baseline'),
    ('--para27-fresh-snapshot', '78d1f837bf302a1491d2b22427d06a97987ff960',
     'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911', 'accepted-para27-fresh-baseline'),
    ('--para27-second-snapshot', '0e39094e8b8f3c1006e3576400538d4b74d915b2',
     '45e1149da22c172c2cb18152144a42c2a1c4cb4e', 'accepted-para27-second-baseline'),
)


def require(value, message):
    if not value:
        raise ValueError(message)


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe retained Para 24 path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected retained Para 24 input: ' + relative)
    require(current.is_file(), 'Missing retained Para 24 input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Retained Para 24 mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@lru_cache(maxsize=None)
def accepted_bytes(relative, root=ROOT):
    return git('show', ACCEPTED + ':' + relative, root=root)


def accepted_entries(root=ROOT):
    require(git('rev-parse', ACCEPTED + '^{tree}', root=root).decode().strip() == ACCEPTED_TREE,
            'Accepted Para 24 integration tree differs')
    entries = {}
    for item in git('ls-tree', '-r', '-z', ACCEPTED, root=root).split(b'\0'):
        if not item:
            continue
        metadata, path = item.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        relative = path.decode()
        require(kind == 'blob' and mode in ('100644', '100755') and relative not in entries,
                'Unsupported or duplicate accepted Para 24 entry')
        entries[relative] = mode, digest
    return entries


def accepted_modules(root=ROOT):
    root = Path(root).resolve()
    entries = accepted_entries(root)
    protected = {path for path in entries
                 if any(path.startswith(prefix + '/') for prefix in (PRIOR, FRESH, DEEP))}
    protected.add(HELPER)
    for path in sorted(protected):
        mode, digest = entries[path]
        require(blob(safe_bytes(root, path, mode)) == digest,
                'Accepted Para 24 evidence or semantic utility changed: ' + path)
    outer = module('accepted_para24_main20_contract', root / PRIOR / 'verify_integration.py')
    lower = module('accepted_para24_fresh_live_contract', root / FRESH / 'verify_integration.py')
    return outer, lower, entries


def retained_para20(root=ROOT):
    raw = safe_bytes(root, LOCAL20, '100644')
    require(hashlib.sha256(raw).hexdigest() == LOCAL20_SHA256,
            'The already verified Para 20 scoped wrapper must remain unchanged')
    return module('unchanged_para21_para20_wrapper', Path(root) / LOCAL20).verify_live(root)


def verify_preserved_rows(layers, read_json, root=ROOT):
    expected = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        source = read_json(accepted_bytes(f'source-vault/easy-hindi/surah-{surah:03}.json', root))
        runtime = read_json(accepted_bytes(f'app/src/main/assets/easy-hindi/{surah:03}.json', root))
        expanded = read_json(accepted_bytes(f'data/easy-hindi/{surah:03}.json', root))
        for kind, rows in (('source', {row['ref']: row for row in source}),
                           ('runtime', {f'{surah}:{a}': row for a, row in runtime['verses'].items()}),
                           ('expanded', {row['ref']: row for row in expanded})):
            expected[kind].update({ref: row for ref, row in rows.items() if ref in REFS})
    for kind in expected:
        require(list(layers[kind]) == list(expected[kind]) == REFS,
                'Exactly 175 retained Para 24 rows in order are required: ' + kind)
        for ref in REFS:
            require(layers[kind][ref] == expected[kind][ref],
                    'Accepted Para 24 row changed in live data: ' + kind + ' ' + ref)
    return {kind: len(rows) for kind, rows in expected.items()}


def verify_live(root=ROOT):
    root = Path(root).resolve()
    para20 = retained_para20(root)
    _, lower, _ = accepted_modules(root)
    # The outer main20 helper calls the old Para20 whole-file change guard.
    # Our Para21 legitimately edits other rows in shared source029, so retain
    # Para20 through its exact scoped wrapper and call the lower Para24 helper.
    retained = lower.verify_live_semantics(root)
    previous = lower.load_previous(root)
    _, layers, counts = previous.verify_compilation(root)
    preserved = verify_preserved_rows(layers, lower.read_json, root)
    require(counts['ayahs'] == 175 and counts['arabicBodyWords'] == 2520
            and retained['para24']['ayahs'] == 175,
            'Retained Para 24 current semantic coverage differs')
    return {'status': 'PASS', 'acceptedPara24Commit': ACCEPTED, 'acceptedPara24Tree': ACCEPTED_TREE,
            'preservedAcceptedPara24Rows': preserved, 'retainedPara20': para20,
            'retainedPara24AndEarlier': retained}


def check_snapshot_identity(commit, tree):
    require((commit, tree) == (ACCEPTED, ACCEPTED_TREE),
            'Outer Para 24 replay requires its exact dd3e027c publication')


def authenticate_snapshot(snapshot, outer, entries, root=ROOT):
    snapshot, root = Path(snapshot).resolve(), Path(root).resolve()
    require(snapshot != root and
            git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Outer Para 24 replay requires a separate accepted publication worktree')
    check_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            outer.check_content_manifest(raw, snapshot, ACCEPTED)
        else:
            require(blob(raw) == digest, 'Accepted Para 24 replay input changed: ' + path)
    outer.helper_module(snapshot).verify_extra_paths(snapshot, set(entries))


def authenticate_historical_identities(paths, snapshot, root=ROOT):
    paths = tuple(Path(path).resolve() for path in paths)
    require(len(paths) == len(HISTORICAL_SNAPSHOTS)
            and len(set(paths) | {Path(snapshot).resolve(), Path(root).resolve()}) == 9,
            'All eight historical publications need separate independent worktrees')
    for path, (flag, commit, tree, _) in zip(paths, HISTORICAL_SNAPSHOTS):
        require(git('rev-parse', '--show-toplevel', root=path).decode().strip() == str(path)
                and git('rev-parse', 'HEAD', root=path).decode().strip() == commit
                and git('rev-parse', 'HEAD^{tree}', root=path).decode().strip() == tree,
                'Historical publication identity differs: ' + flag)
    return paths


def replay(snapshot, *historical, root=ROOT):
    root, snapshot = Path(root).resolve(), Path(snapshot).resolve()
    before = verify_live(root)
    outer, _, entries = accepted_modules(root)
    authenticate_snapshot(snapshot, outer, entries, root)
    paths = authenticate_historical_identities(historical, snapshot, root)
    flags = [value for path, (flag, _, _, _) in zip(paths, HISTORICAL_SNAPSHOTS)
             for value in (flag, str(path))]
    commands = [
        ['tools/build_easy_hindi.py'],
        [PRIOR + '/verify_integration.py'],
        [PRIOR + '/test_integration.py'],
        [PRIOR + '/verify_integration.py', *flags],
        ['tools/build_content.py'],
        [PRIOR + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + ACCEPTED[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, outer, entries, root)
            authenticate_historical_identities(paths, snapshot, root)
        finally:
            after = verify_live(root)
    require(before == after, 'Live retained Para 20/24 verification changed during historical replay')
    return {'status': 'PASS', 'acceptedCommit': ACCEPTED, 'acceptedTree': ACCEPTED_TREE,
            'historicalCommands': commands,
            'historicalIdentities': [{'argument': flag, 'commit': commit, 'tree': tree}
                                     for flag, commit, tree, _ in HISTORICAL_SNAPSHOTS],
            'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True, 'retainedLive': after}


def expected_workflow():
    text = accepted_bytes(WORKFLOW).decode()
    anchor = "      - '" + PRIOR + "/**'\n"
    require(text.count(anchor) == 2, 'Accepted Para 24 workflow path filters differ')
    text = text.replace(anchor, anchor + "      - '" + DIRECTORY + "/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline workflow step differs')
    preparation = f'''      - name: Prepare the accepted Para 24 integration and Para 21 baseline
        run: |
          set -euo pipefail
          accepted={ACCEPTED}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {ACCEPTED_TREE}
          snapshot="$RUNNER_TEMP/accepted-para24-main20-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    anchor = '          python3 tools/build_easy_hindi.py\n'
    require(text.count(anchor) == 1, 'Accepted live Hindi rebuild differs')
    text = text.replace(anchor, anchor + f'          python3 {DIRECTORY}/verify_review.py\n'
                        + f'          python3 {DIRECTORY}/test_review.py\n')
    inherited_flags = ' '.join(f'{flag} "$RUNNER_TEMP/{name}"'
                               for flag, _, _, name in HISTORICAL_SNAPSHOTS)
    anchor = (f'          python3 {PRIOR}/verify_integration.py\n'
              f'          python3 {PRIOR}/test_integration.py\n'
              f'          python3 {PRIOR}/verify_integration.py {inherited_flags}\n')
    require(text.count(anchor) == 1, 'Accepted Para 24 full gate/test/replay invocation differs')
    replay_lines = [f'          python3 {DIRECTORY}/para24_integration.py',
                    '            --accepted-para24-main20-snapshot "$RUNNER_TEMP/accepted-para24-main20-publication"']
    replay_lines.extend(f'            {flag} "$RUNNER_TEMP/{name}"'
                        for flag, _, _, name in HISTORICAL_SNAPSHOTS)
    text = text.replace(anchor, ' \\\n'.join(replay_lines) + '\n')
    anchor = ('          python3 tools/build_content.py\n'
              f'          python3 {PRIOR}/verify_integration.py\n')
    require(text.count(anchor) == 1, 'Accepted post-rebuild Para 24 verification differs')
    text = text.replace(anchor, '          python3 tools/build_content.py\n'
                        + f'          python3 {DIRECTORY}/verify_review.py\n'
                        + f'          python3 {DIRECTORY}/para24_integration.py\n')
    require('accepted=23dc4622397386c1f2b3b559bd116190f7648ad6\n' in text
            and 'cd "$RUNNER_TEMP/accepted-para25-fresh-publication"' in text,
            'The previous Para 25 publication replay must retain its exact identity')
    return text.encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-para24-main20-snapshot', type=Path)
    for flag, _, _, _ in HISTORICAL_SNAPSHOTS:
        parser.add_argument(flag, type=Path)
    args = parser.parse_args()
    paths = (args.accepted_para24_main20_snapshot,
             *(getattr(args, flag[2:].replace('-', '_')) for flag, _, _, _ in HISTORICAL_SNAPSHOTS))
    require(all(paths) or not any(paths), 'Historical routing needs all eight exact publication worktrees')
    print(json.dumps(replay(*paths) if all(paths) else verify_live(), ensure_ascii=False, indent=2))
