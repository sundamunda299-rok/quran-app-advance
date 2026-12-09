#!/usr/bin/env python3
"""Retain accepted Para 20 semantics while publishing the adjacent Para 21.

The accepted Para 20 full-publication verifier and its tests remain byte-for-byte
unchanged. Their workflow/native/metadata seals run on their exact publication
worktree. Current Para 20 rows and every retained semantic oracle also run live.
The earlier Para 25 publication keeps its separate 23dc462 identity.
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
ACCEPTED = '7200dccee529bcfaae322b8278fa1da0a2737def'
ACCEPTED_TREE = 'b363fe71b304550cf905cbca053dc980295d014c'
PARA25_PUBLICATION = '23dc4622397386c1f2b3b559bd116190f7648ad6'
PARA25_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
PRIOR = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
SEMANTICS = 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/verify.py'
HISTORICAL_CASES = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'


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
            'Unsafe retained Para 20 path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected retained Para 20 input: ' + relative)
    require(current.is_file(), 'Missing retained Para 20 input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Retained Para 20 mode differs: ' + relative)
    return current.read_bytes()


@lru_cache(maxsize=None)
def accepted_bytes(relative, root=ROOT):
    return git('show', ACCEPTED + ':' + relative, root=root)


def accepted_entries(root=ROOT):
    require(git('rev-parse', ACCEPTED + '^{tree}', root=root).decode().strip() == ACCEPTED_TREE,
            'Accepted Para 20 tree differs')
    result = {}
    for entry in git('ls-tree', '-r', '-z', ACCEPTED, root=root).split(b'\0'):
        if not entry:
            continue
        metadata, path = entry.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        relative = path.decode()
        require(kind == 'blob' and mode in ('100644', '100755') and relative not in result,
                'Unsupported or duplicate accepted Para 20 entry')
        result[relative] = mode, digest
    return result


def accepted_gate(root=ROOT):
    root = Path(root).resolve()
    entries = accepted_entries(root)
    protected = {path for path in entries if path.startswith(PRIOR + '/')}
    protected.update((HELPER, SEMANTICS, HISTORICAL_CASES))
    for path in sorted(protected):
        mode, digest = entries[path]
        require(blob(safe_bytes(root, path, mode)) == digest,
                'Accepted Para 20 evidence or semantic utility changed: ' + path)
    path = root / PRIOR / 'verify_integration.py'
    spec = importlib.util.spec_from_file_location('retained_accepted_para20', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, entries


def verify_preserved_rows(layers, gate, root=ROOT):
    expected = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in gate.SURAHS:
        source = gate.read_json(accepted_bytes(f'source-vault/easy-hindi/surah-{surah:03}.json', root))
        expanded = gate.read_json(accepted_bytes(f'data/easy-hindi/{surah:03}.json', root))
        runtime = gate.read_json(accepted_bytes(f'app/src/main/assets/easy-hindi/{surah:03}.json', root))
        for kind, rows in (('source', {row['ref']: row for row in source}),
                           ('expanded', {row['ref']: row for row in expanded}),
                           ('runtime', {f'{surah}:{number}': row for number, row in runtime['verses'].items()})):
            expected[kind].update({ref: row for ref, row in rows.items() if ref in gate.REF_SET})
    for kind in expected:
        require(list(layers[kind]) == list(expected[kind]) == gate.REFS,
                'Retained Para 20 ayah order differs: ' + kind)
        for ref in gate.REFS:
            require(layers[kind][ref] == expected[kind][ref],
                    'Accepted Para 20 row changed in live data: ' + kind + ' ' + ref)
    return {kind: len(rows) for kind, rows in expected.items()}


def verify_live(root=ROOT):
    root = Path(root).resolve()
    gate, _ = accepted_gate(root)
    gate.verify_evidence(root)
    layers, counts = gate.verify_compilation(root)
    preserved = verify_preserved_rows(layers, gate, root)
    semantics = gate.verify_semantic_fixtures(layers, root)
    neutral = gate.verify_neutral_fixtures(layers, root)
    readings = gate.verify_reading_coverage(layers, root)
    final_reread = gate.verify_final_reread(layers, root)
    historical = gate.verify_historical_fixtures(root)
    return {'status': 'PASS', 'acceptedPara20Commit': ACCEPTED, 'acceptedPara20Tree': ACCEPTED_TREE,
            'preservedAcceptedPara20Rows': preserved, **counts, **semantics, **historical,
            'neutralSemanticCases': neutral, 'individuallyDocumentedAyahReadings': readings,
            'finalCrossReviewedAyahs': final_reread}


def check_snapshot_identity(commit, tree):
    require((commit, tree) == (ACCEPTED, ACCEPTED_TREE),
            'Para 20 replay requires its exact accepted publication, not an older baseline or live successor')


def authenticate_snapshot(snapshot, gate, entries, root=ROOT):
    snapshot, root = Path(snapshot).resolve(), Path(root).resolve()
    require(snapshot != root and
            git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Para 20 replay requires a separate accepted publication worktree')
    check_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            gate.content_manifest(raw, snapshot, ACCEPTED)
        else:
            require(blob(raw) == digest, 'Accepted Para 20 replay input changed: ' + path)
    gate.preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para25_publication, root=ROOT):
    root, snapshot, para25_publication = map(lambda value: Path(value).resolve(),
                                            (root, snapshot, para25_publication))
    live_before = verify_live(root)
    gate, entries = accepted_gate(root)
    para25_entries = gate.baseline_entries(PARA25_PUBLICATION, PARA25_TREE)
    authenticate_snapshot(snapshot, gate, entries, root)
    # This calls the immutable Para 20 guard's exact 23dc462 identity check.
    # Its earlier Para 25 replay remains a separate, unchanged workflow block.
    gate.authenticate_snapshot(para25_publication, para25_entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PRIOR + '/verify_integration.py'],
        [PRIOR + '/test_integration.py'],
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
            authenticate_snapshot(snapshot, gate, entries, root)
            gate.authenticate_snapshot(para25_publication, para25_entries)
        finally:
            live_after = verify_live(root)
    require(live_before == live_after, 'Live retained Para 20 verification changed during historical replay')
    return {'status': 'PASS', 'acceptedCommit': ACCEPTED, 'acceptedTree': ACCEPTED_TREE,
            'priorPara25Publication': PARA25_PUBLICATION, 'priorPara25Tree': PARA25_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True,
            'retainedLivePara20': live_after}


def expected_workflow():
    text = accepted_bytes(WORKFLOW).decode()
    anchor = "      - '" + PRIOR + "/**'\n"
    require(text.count(anchor) == 2, 'Accepted Para 20 workflow path filters differ')
    text = text.replace(anchor, anchor + "      - '" + DIRECTORY + "/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline workflow step differs')
    preparation = f'''      - name: Prepare the accepted Para 20 publication and Para 21 baseline
        run: |
          set -euo pipefail
          accepted={ACCEPTED}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {ACCEPTED_TREE}
          snapshot="$RUNNER_TEMP/accepted-para20-fresh-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    anchor = '          python3 tools/build_easy_hindi.py\n'
    require(text.count(anchor) == 1, 'Accepted live Hindi rebuild differs')
    text = text.replace(anchor, anchor + f'          python3 {DIRECTORY}/verify_review.py\n'
                        + f'          python3 {DIRECTORY}/test_review.py\n')
    anchor = (f'          python3 {PRIOR}/verify_integration.py\n'
              f'          python3 {PRIOR}/test_integration.py\n')
    require(text.count(anchor) == 1, 'Accepted Para 20 full gate/test invocation differs')
    replay_command = (f'          python3 {DIRECTORY}/para20_integration.py \\\n'
                      '            --accepted-para20-snapshot "$RUNNER_TEMP/accepted-para20-fresh-publication" \\\n'
                      '            --para25-publication-snapshot "$RUNNER_TEMP/accepted-para25-fresh-publication"\n')
    text = text.replace(anchor, replay_command)
    anchor = ('          python3 tools/build_content.py\n'
              f'          python3 {PRIOR}/verify_integration.py\n')
    require(text.count(anchor) == 1, 'Accepted post-rebuild Para 20 verification differs')
    text = text.replace(anchor, '          python3 tools/build_content.py\n'
                        + f'          python3 {DIRECTORY}/verify_review.py\n'
                        + f'          python3 {DIRECTORY}/para20_integration.py\n')
    require('accepted=' + PARA25_PUBLICATION + '\n' in text
            and 'cd "$RUNNER_TEMP/accepted-para25-fresh-publication"' in text,
            'The previous Para 25 publication replay must retain its exact identity')
    return text.encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-para20-snapshot', type=Path)
    parser.add_argument('--para25-publication-snapshot', type=Path)
    args = parser.parse_args()
    snapshots = (args.accepted_para20_snapshot, args.para25_publication_snapshot)
    require(all(snapshots) or not any(snapshots), 'Historical routing needs both exact publication worktrees')
    print(json.dumps(replay(*snapshots) if all(snapshots) else verify_live(), ensure_ascii=False, indent=2))
