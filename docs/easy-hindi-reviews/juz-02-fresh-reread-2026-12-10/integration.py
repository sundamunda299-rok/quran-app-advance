#!/usr/bin/env python3
"""Authenticate Para 2 changes and replay accepted checks on their exact tree.

The current Para 2 semantic verifier and full native reader run on live data.
Historical whole-tree guards retain their original code, commands and receipts;
this boundary authenticates a separate accepted-main checkout before replay.
"""
from __future__ import annotations
import argparse
import ast
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'c438d263e56978a47503aea43fc31714f90123d1'
BASELINE_TREE = '1842ca332b85d7075311d18995acb41d953a260e'
BASELINE_FILE_COUNT = 3919
EDITION = '1.3.95'
META_FIELD = 'paraTwoFreshReview'
STATUS = 'JUZ_02_FRESH_TWO_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_OWNERS_AND_CARD_PARITY_COMPLETED'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SOURCE = 'source-vault/easy-hindi/surah-002.json'
EXPORT = 'data/easy-hindi/002.json'
RUNTIME = 'app/src/main/assets/easy-hindi/002.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'aa0ac7826215eb6d4d08e5ceb22da284cfbaf29d2088defe33f29f621b85975a'
SUCCESSORS = {SOURCE, EXPORT, RUNTIME, BUILDER, NATIVE, WORKFLOW, MANIFEST, ASSET_MANIFEST}
CURRENT_SCRIPTS = ('verify.py', 'test_review.py', 'test_integration.py')
NATIVE_ACCEPTED_COUNT = 321
NATIVE_CONTRACT = DIRECTORY + '/native-contract.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique)


def safe_bytes(root, relative, mode=None):
    path = PurePosixPath(relative)
    require(relative and not path.is_absolute() and '..' not in path.parts
            and path.as_posix() == relative, 'Unsafe review path: ' + relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'Input mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted baseline tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted file inventory changed')
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Publication seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Publication receipt changed or not yet sealed')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) ==
            (1, BASELINE, BASELINE_TREE), 'Publication receipt identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after']),
                'Successor predecessor/reason changed: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'],
            'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']),
            'New evidence escaped the Para 2 directory')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))),
            'Publication control changed')
    return receipt


def verify_content_manifest(raw, root):
    old, new = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(old) == set(new) and {key for key in old if old[key] != new[key]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(database.is_file() and new['sqlite_sha256'] == sha(database.read_bytes()),
                'Generated Quran database does not match its manifest')


def verify_files(receipt, root=ROOT):
    baseline = entries()
    for path, (mode, digest) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path in receipt['successors']:
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed successor changed: ' + path)
        else:
            require(blob(raw) == digest, 'Unrelated accepted file changed: ' + path)
    for path, expected in receipt['addedFiles'].items():
        require(path not in baseline, 'New evidence replaced accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Current review evidence changed: ' + path)
    helper = module('para2_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper


def indexed_rows(raw, path):
    data = read_json(raw)
    if path == RUNTIME:
        require(isinstance(data, dict) and isinstance(data.get('verses'), dict), 'Runtime envelope changed')
        rows = {f'2:{number}': row for number, row in data['verses'].items()}
        envelope = {key: value for key, value in data.items() if key != 'verses'}
    else:
        require(isinstance(data, list), 'Source/export row format changed')
        rows = {row['ref']: row for row in data}
        require(len(rows) == len(data), 'Duplicate source/export row')
        envelope = None
    require(list(rows) == [f'2:{number}' for number in range(1, 287)], 'Baqarah ayah inventory changed')
    return rows, envelope


def verify_scope(root=ROOT):
    changed, preserved = {}, 0
    for path in (SOURCE, EXPORT, RUNTIME):
        before, old_meta = indexed_rows(original(path), path)
        after, new_meta = indexed_rows(safe_bytes(root, path), path)
        require(old_meta == new_meta, 'Baqarah envelope changed: ' + path)
        changed[path] = []
        for ref, old in before.items():
            if 142 <= int(ref.split(':')[1]) <= 252:
                if after[ref] != old:
                    changed[path].append(ref)
            else:
                require(after[ref] == old, 'Out-of-scope ayah changed: ' + ref + ' in ' + path)
                preserved += 1
    require(preserved == 175 * 3, 'Adjacent para preservation inventory changed')
    return {'reviewedAyahsPerLayer': 111, 'layers': 3,
            'preservedOtherRows': preserved, 'changedRows': changed}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    require(set(after) == set(before) | {META_FIELD}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after[META_FIELD]['edition'] == EDITION,
            'Current Para 2 edition changed')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, STATUS)
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in {'version', 'reviewStatus', META_FIELD, 'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Manifest surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] == 2:
            runtime = read_json(safe_bytes(root, RUNTIME))
            expected.update(sourceSha256=sha(safe_bytes(root, SOURCE)), sha256=sha(safe_bytes(root, RUNTIME)),
                            alignmentGroups=sum(len(clause['links']) for row in runtime['verses'].values()
                                                for clause in row['clauses']))
        require(new == expected, 'Unrelated surah metadata changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside review metadata')
    for key in set(old_values) | set(new_values):
        if key not in {'version', 'reviewStatus', META_FIELD}:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)


def verify_native(helper, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    current, helpers = helper.native_methods(safe_bytes(root, NATIVE))
    contract = read_json(safe_bytes(root, NATIVE_CONTRACT))
    require(contract['additions'] and all(name.startswith('paraTwoFresh') for name in contract['additions']),
            'New native methods escaped the Para 2 review')
    allowed = {'groupDetailsKeepFullHindiSelectionAndExactArabicMembers'}
    require(all(item['method'] in allowed for item in contract['replacements']),
            'Unreviewed native method replacement')
    count = helper.verify_test_inventory(old, current, helpers, contract, NATIVE_ACCEPTED_COUNT, 'native')
    return {'preservedMethods': len(old), 'currentMethods': count,
            'addedMethods': sorted(contract['additions'])}


def replay_commands():
    commands, in_offline = [], False
    for line in original(WORKFLOW).decode().splitlines():
        if "bash -euo pipefail <<'OFFLINE'" in line:
            in_offline = True
        elif line.strip() == 'OFFLINE':
            in_offline = False
        elif in_offline:
            match = re.fullmatch(r'          python3 (docs/\S+\.py)(.*)', line)
            if match:
                commands.append((match[1], match[2]))
    require(commands, 'Accepted offline command inventory is empty')
    return commands


def expected_workflow():
    text = original(WORKFLOW).decode()
    verification_job = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
    require(text.count(verification_job) == 1, 'Accepted verification job budget changed')
    text = text.replace(verification_job, verification_job.replace('60', '120'))
    marker = "      - 'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/**'\n"
    require(text.count(marker) == 2, 'Accepted workflow filter inventory changed')
    text = text.replace(marker, marker + f"      - '{DIRECTORY}/**'\n")
    parent_preparation = ('          python3 docs/easy-hindi-reviews/'
                          'juz-06-fresh-reread-2026-12-10/integration.py '
                          '--para6-prepare-parent "$RUNNER_TEMP/accepted-para6-parent"\n')
    require(text.count(parent_preparation) == 2, 'Accepted Para 6 parent preparation inventory changed')
    text = text.replace(parent_preparation,
                        f'          python3 {DIRECTORY}/prepare_parent_snapshot.py '
                        '"$RUNNER_TEMP/accepted-para6-parent"\n')
    preparation = f'''      - name: Prepare accepted main before the fresh Para 2 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para2-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for heading in ('      - name: Rebuild and verify all evidence with networking disabled\n',
                    '      - name: Replay the exact historical offline workflow\n'):
        require(text.count(heading) == 1, 'Accepted offline job boundary changed')
        text = text.replace(heading, preparation + heading)
    lines, in_offline, blocks, observed = [], False, 0, []
    for line in text.splitlines(keepends=True):
        if "bash -euo pipefail <<'OFFLINE'" in line:
            in_offline = True
            blocks += 1
            lines.append(line)
            if blocks == 1:
                lines.append(f'          python3 {SELF} --para2-current-only\n')
                lines.extend(f'          python3 {DIRECTORY}/{script}\n' for script in CURRENT_SCRIPTS)
            continue
        if line.strip() == 'OFFLINE':
            in_offline = False
        match = re.fullmatch(r'          python3 (docs/\S+\.py)(.*)\n', line) if in_offline else None
        if match:
            observed.append((match[1], match[2]))
            line = f'          python3 {SELF} --accepted-script {match[1]} --{match[2]}\n'
        lines.append(line)
    require(blocks == 2 and observed == replay_commands(), 'An accepted offline command was skipped or changed')
    return ''.join(lines).encode()


def verify(root=ROOT):
    receipt = load_contract(root)
    helper = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    native = verify_native(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow changed beyond replay routing, snapshot preparation, verification budget and live Para 2 gates')
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': BASELINE_FILE_COUNT,
            'reviewedSuccessorFiles': len(SUCCESSORS), 'scope': scope, 'native': native,
            'retainedOfflineCommands': len(replay_commands()), 'historicalReadingCreditForCurrentRows': 0}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay requires a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Wrong accepted replay commit')
    for path, (mode, digest) in entries().items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted replay input changed: ' + path)
    helper = module('para2_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(entries()))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--para2-current-only', action='store_true')
    parser.add_argument('--para2-baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para2-baseline')
    parser.add_argument('--accepted-script', choices=sorted({path for path, _ in replay_commands()}))
    args, forwarded = parser.parse_known_args()
    if forwarded[:1] == ['--']:
        forwarded = forwarded[1:]
    require(not args.para2_current_only or not (args.accepted_script or forwarded),
            'Current-only cannot skip a requested replay')
    require(args.accepted_script or not forwarded, 'Replay arguments require an accepted script')
    result = verify()
    if args.accepted_script:
        snapshot = args.para2_baseline_snapshot.resolve()
        authenticate_snapshot(snapshot)
        command = [sys.executable, '-B', str(snapshot / args.accepted_script), *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=snapshot, env=environment, check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedReplay'] = {'script': args.accepted_script, 'arguments': forwarded, 'status': 'PASS'}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
