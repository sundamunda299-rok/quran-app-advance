#!/usr/bin/env python3
"""Preserve the accepted main publication around the reviewed Para 18 successor.

The independent semantic reading is recorded and checked by verify.py. This
adapter authenticates publication boundaries and replays unchanged older gates
on their accepted inputs; it never rewrites their tests or expected receipts.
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
BASELINE = '363add2e85716f52d06115f24e80ca88079acf4e'
BASELINE_TREE = '4d4f105d056ad61acb2c9b4ab140452d521b6f4d'
PREVIOUS = 'docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09'
PREVIOUS_GATE = PREVIOUS + '/integration.py'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
MAIN26 = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09'
BUILDER = 'tools/build_easy_hindi.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/integration-inputs.json'
SURAHS = (23, 24, 25)
REFS = ({f'23:{verse}' for verse in range(1, 119)}
        | {f'24:{verse}' for verse in range(1, 65)}
        | {f'25:{verse}' for verse in range(1, 21)})
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{surah:03}.json' for surah in SURAHS}
GENERATED_PATHS = {f'{directory}/{surah:03}.json' for surah in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
REQUIRED_SUCCESSORS = SOURCE_PATHS | GENERATED_PATHS | {BUILDER, WORKFLOW, MANIFEST, RUNTIME_MANIFEST, NATIVE}
ALLOWED_SUCCESSORS = REQUIRED_SUCCESSORS
REQUIRED_ADDITIONS = {SELF, CONTRACT, DIRECTORY + '/verify.py', DIRECTORY + '/test_integration.py',
                      DIRECTORY + '/test_verification.py'}
# The final reviewer fills this only after accepting the exact successor bytes.
# The receipt includes this file with this single declaration normalized to zero.
INTEGRATION_INPUTS_SHA256 = '13f76e17bf864177605d605d3f59bd5e5c1ecbcf5a43bac7c5b85242bb133a19'


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def safe_relative(path):
    require(isinstance(path, str) and path, 'Empty publication path')
    parsed = PurePosixPath(path)
    require(not parsed.is_absolute() and '..' not in parsed.parts and parsed.as_posix() == path,
            'Unsafe publication path: ' + path)


def safe_bytes(root, relative, mode=None):
    safe_relative(relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path):
    safe_relative(path)
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main Git tree differs from its fixed pin')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755') and path not in entries,
                'Unsupported or duplicate accepted Git entry: ' + path)
        entries[path] = (mode, digest)
    require(entries and ALLOWED_SUCCESSORS <= set(entries), 'Accepted publication inventory differs')
    return entries


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def retained_module(name, path, root=ROOT):
    require(safe_bytes(root, path) == original(path), 'Accepted regression control changed: ' + path)
    return module(name, Path(root) / path)


def normalized_control(raw):
    pattern = rb"INTEGRATION_INPUTS_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Integration seal declaration differs')
    return re.sub(pattern, b"INTEGRATION_INPUTS_SHA256 = '" + b'0' * 64 + b"'", raw)


def validate_contract(raw, control_raw, expected_seal):
    require(expected_seal != '0' * 64 and re.fullmatch('[0-9a-f]{64}', expected_seal)
            and sha(raw) == expected_seal, 'Integration receipt is unsealed or changed')
    receipt = read_json(raw)
    require(set(receipt) == {'schemaVersion', 'baselineCommit', 'baselineTree', 'successors', 'addedFiles'}
            and receipt['schemaVersion'] == 1
            and (receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Integration receipt schema or accepted predecessor differs')
    successors, additions = receipt['successors'], receipt['addedFiles']
    require(isinstance(successors, dict) and REQUIRED_SUCCESSORS <= set(successors) <= ALLOWED_SUCCESSORS,
            'Exact reviewed successor inventory differs')
    require(isinstance(additions, dict) and REQUIRED_ADDITIONS <= set(additions),
            'Complete new review inventory is required')
    for path, item in successors.items():
        safe_relative(path)
        require(set(item) == {'beforeSha256', 'afterSha256', 'reason'}
                and isinstance(item['reason'], str) and item['reason'].strip()
                and all(isinstance(item[field], str) and re.fullmatch('[0-9a-f]{64}', item[field])
                        for field in ('beforeSha256', 'afterSha256'))
                and item['beforeSha256'] != item['afterSha256'],
                'Invalid exact successor receipt: ' + path)
        require(item['beforeSha256'] == sha(original(path)), 'Exact accepted predecessor differs: ' + path)
    for path, digest in additions.items():
        safe_relative(path)
        require(path.startswith(DIRECTORY + '/') and path not in baseline_entries(),
                'New review evidence overwrites or escapes its directory: ' + path)
        require(digest is None if path == CONTRACT else
                isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest),
                'Missing exact new review file digest: ' + path)
    require(additions[SELF] == sha(normalized_control(control_raw)),
            'Integration control changed outside its seal')
    return receipt


def load_contract(root=ROOT):
    return validate_contract(safe_bytes(root, CONTRACT), safe_bytes(root, SELF), INTEGRATION_INPUTS_SHA256)


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Content manifest changed outside the generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite digest is not authenticated')


def check_publication_file(path, raw, accepted_blob, successors):
    if path in successors:
        require(sha(raw) == successors[path]['afterSha256'], 'Exact reviewed successor changed: ' + path)
    else:
        require(blob(raw) == accepted_blob, 'Preserved accepted input changed: ' + path)


def verify_files(receipt, root=ROOT):
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        else:
            check_publication_file(path, raw, digest, receipt['successors'])
    for path, digest in receipt['addedFiles'].items():
        raw = safe_bytes(root, path, '100644')
        require(raw.strip(), 'Empty new review evidence: ' + path)
        if path not in (CONTRACT, SELF):
            require(sha(raw) == digest, 'New review evidence changed: ' + path)
    helper = retained_module('para18_publication_helper', HELPER, root)
    helper.verify_extra_paths(Path(root), set(entries) | set(receipt['addedFiles']))
    return helper, len(entries)


def check_scoped_rows(before, after, path):
    if path.startswith('app/'):
        require(set(before) == set(after) and before['format'] == after['format']
                and before['surah'] == after['surah'], 'Runtime pack shape changed: ' + path)
        prefix = str(before['surah']) + ':'
        old = {prefix + number: row for number, row in before['verses'].items()}
        new = {prefix + number: row for number, row in after['verses'].items()}
    else:
        old, new = ({row['ref']: row for row in rows} for rows in (before, after))
        require(len(old) == len(before) and len(new) == len(after), 'Duplicate ayah: ' + path)
    require(list(old) == list(new), 'Ayah inventory changed: ' + path)
    changed = {ref for ref in old if old[ref] != new[ref]}
    require(changed <= REFS, 'A row outside Para 18 changed: ' + path)
    return changed


def verify_scope(root=ROOT):
    changed = {}
    for path in sorted(SOURCE_PATHS | GENERATED_PATHS):
        changed[path] = check_scoped_rows(read_json(original(path)), read_json(safe_bytes(root, path)), path)
    for surah in SURAHS:
        expected = changed[f'source-vault/easy-hindi/surah-{surah:03}.json']
        require(expected
                and changed[f'app/src/main/assets/easy-hindi/{surah:03}.json'] == expected
                and changed[f'data/easy-hindi/{surah:03}.json'] == expected,
                'Authored/runtime/export successor ayah sets differ')
    return sorted(set().union(*(changed[path] for path in SOURCE_PATHS)),
                  key=lambda ref: tuple(map(int, ref.split(':'))))


def verify_metadata(helper, root=ROOT):
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    archive = 'paraNineteenFreshReread'
    mutable = {'version', 'reviewStatus', 'latestAudit'}
    require(old_logic == new_logic, 'Executable Hindi builder logic changed')
    require(archive not in old_values and set(new_values) == set(old_values) | {archive},
            'Builder metadata inventory changed')
    require(ast.dump(new_values[archive]) == ast.dump(old_values['latestAudit'])
            and all(ast.dump(new_values[key]) == ast.dump(value)
                    for key, value in old_values.items() if key not in mutable),
            'An accepted builder metadata entry changed')
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Runtime and exported manifests differ')
    require(set(after) == set(before) | {archive} and after[archive] == before['latestAudit']
            and after['version'] == '1.3.81', 'Current edition or archived Para 19 audit differs')
    tags = after['reviewStatus'].split('; ')
    prior_tags = before['reviewStatus'].split('; ')
    new_tags = [tag for tag in tags if tag not in prior_tags]
    require(len(new_tags) == 1 and new_tags[0].startswith('JUZ_18_')
            and [tag for tag in tags if tag != new_tags[0]] == prior_tags,
            'Review status must preserve every accepted tag and add only the Para 18 review')
    require(all(after[key] == value for key, value in before.items() if key not in mutable | {'surahs'}),
            'Unrelated accepted manifest metadata changed')
    require(len(before['surahs']) == len(after['surahs']), 'Manifest surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in SURAHS:
            number = old['surah']
            expected.update(sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json')),
                            sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json')))
        require(new == expected, 'Manifest changed beyond exact scoped pack digests')


def expected_workflow():
    """Add only the new live gate and exact accepted-363 replay routing."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted Para 19 main publication
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para19-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    plain = f'          python3 {PREVIOUS_GATE}\n'
    require(text.count(plain) == 3, 'Accepted live integration routing differs')
    text = text.replace(plain, f'          python3 {DIRECTORY}/integration.py\n')
    for filename in ('test_integration.py', 'test_verification.py'):
        old = f'          python3 {PREVIOUS}/{filename}\n'
        require(text.count(old) == 1, 'Accepted review test route differs: ' + filename)
        text = text.replace(old, f'          python3 {DIRECTORY}/{filename}\n', 1)
    old_replay = (f'python3 {PREVIOUS_GATE}'
                  ' --replay-accepted "$RUNNER_TEMP/accepted-para23-publication"')
    new_replay = (f'python3 {DIRECTORY}/integration.py'
                  ' --replay-accepted "$RUNNER_TEMP/accepted-para19-publication"'
                  ' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"')
    require(text.count(old_replay) == 3, 'Accepted historical integration routes differ')
    text = text.replace(old_replay, new_replay)
    old_comment = '          # The live integration guard also checks the accepted Para 20, 21 and 24 semantics.\n'
    require(text.count(old_comment) == 1, 'Accepted retained-semantics comment differs')
    text = text.replace(old_comment,
                        '          # Para 20, 21 and 24 inputs stay fixed; their original semantic gates replay on accepted 363add2e.\n', 1)
    adapter = retained_module('para18_workflow_inventory', MAIN26 + '/verify_integration.py')
    require(adapter.workflow_jobs(text.encode())['reader-taps']
            == adapter.workflow_jobs(original(WORKFLOW))['reader-taps'],
            'The complete accepted native reader CI job changed')
    return text.encode()


PERMITTED_NATIVE_MIGRATIONS = frozenset({
    'juzEighteenReviewedClausesKeepTheirBoundariesAndNotes',
    'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds',
})


def verify_test_inventory(helper, root=ROOT):
    old_native, _ = helper.native_methods(original(NATIVE))
    current = safe_bytes(root, NATIVE)
    new_native, helpers_hash = helper.native_methods(current)
    require(len(old_native) == 257 and PERMITTED_NATIVE_MIGRATIONS <= set(old_native),
            'Accepted native reader inventory differs')
    require(set(old_native) <= set(new_native), 'An accepted native reader test was removed')
    # Only the documented Para18 clause and Para17–20 overlay procedures may
    # have reviewed body successors. The sealed whole Java file fixes those
    # exact replacements, all helper changes and every newly added procedure.
    require(all(new_native[name] == body for name, body in old_native.items()
                if name not in PERMITTED_NATIVE_MIGRATIONS),
            'An unrelated accepted native test body changed')
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), current.decode(), flags=re.S)
    require(not re.search(r'@(?:org\.junit\.)?Ignore\b', code),
            'Native reader procedures must remain enabled')
    old_python = helper.python_test_cases(original(PYTHON_TESTS))
    new_python = helper.python_test_cases(safe_bytes(root, PYTHON_TESTS))
    require(old_python <= new_python, 'An accepted validation test was removed')
    return {'preservedNativeTestMethods': len(old_native), 'currentNativeTestMethods': len(new_native),
            'currentNativeHelpersSha256': helpers_hash,
            'preservedValidationTestCases': len(old_python), 'currentValidationTestCases': len(new_python)}


def verify_workflow(raw):
    require(raw == expected_workflow(),
            'Workflow differs beyond the exact accepted-publication replay route')


def verify_retained_para19(root=ROOT):
    """Run every scoped Para19 content/reading control on the live checkout.

    Its whole-file seal and historical Para17–20 combined fixture view belong
    to accepted363 and still run unchanged in the full historical replay. The
    current file guard separately fixes every out-of-18 row and older oracle.
    """
    gate = retained_module('para18_retained_para19_semantics', PREVIOUS + '/verify.py', root)
    layers, canonical = gate.compile_layers(Path(root))
    before, changes = gate.verify_changes(layers, root)
    semantics = gate.verify_semantics(layers, canonical, root)
    readings = gate.verify_readings(layers, canonical, before, root)
    reconciliation = gate.verify_reconciliation(layers, root)
    return {'status': 'PASS', **gate.SCOPE, **changes, **semantics, **readings, **reconciliation,
            'acceptedPublicationCommit': BASELINE, 'wholePublicationReplayRequired': True}


def verify(root=ROOT, run_semantics=True):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, preserved = verify_files(receipt, root)
    changed = verify_scope(root)
    verify_metadata(helper, root)
    verify_workflow(safe_bytes(root, WORKFLOW))
    inventory = verify_test_inventory(helper, root)
    result = {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
              'preservedAcceptedFiles': preserved, 'changedPara18Refs': changed, **inventory}
    if run_semantics:
        semantic = module('para18_current_semantics', root / DIRECTORY / 'verify.py')
        result['para18'] = semantic.verify(root)
        result['retainedLivePara19'] = verify_retained_para19(root)
    return result


def check_snapshot_identity(commit, tree):
    require((commit, tree) == (BASELINE, BASELINE_TREE),
            'Historical replay requires its exact accepted 363add2e Para 19 main publication')


def authenticate_snapshot(snapshot, root=ROOT):
    snapshot, root = Path(snapshot).resolve(), Path(root).resolve()
    require(snapshot != root
            and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical replay requires a separate accepted-main worktree')
    check_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted replay input changed: ' + path)
    helper = retained_module('para18_snapshot_helper', HELPER, snapshot)
    helper.verify_extra_paths(snapshot, set(entries))


SNAPSHOT_ARGUMENTS = ('accepted-publication-snapshot', 'accepted-main-snapshot', 'para24-snapshot', 'para26-publication-snapshot',
                      'previous-para24-snapshot', 'main-snapshot', 'followup-snapshot',
                      'accepted-snapshot', 'para26-snapshot')


def replay_commands(publication_checks=False, replay_parent=None, prior_accepted_snapshot=None, **snapshots):
    require(prior_accepted_snapshot is not None,
            'Accepted Para19 replay requires --prior-accepted-snapshot for its unchanged Para23 route')
    require(set(snapshots) <= set(SNAPSHOT_ARGUMENTS), 'Unrecognized historical snapshot argument')
    selected = {name for name, value in snapshots.items() if value is not None}
    require(not (publication_checks and replay_parent), 'Choose one accepted historical replay mode')
    command = [PREVIOUS_GATE, '--replay-accepted', str(Path(prior_accepted_snapshot).resolve())]
    if publication_checks:
        require(selected == set(SNAPSHOT_ARGUMENTS) - {'para26-snapshot'},
                'Publication checks require the accepted31 publication and exactly seven parent snapshots')
        command.append('--publication-checks')
    elif replay_parent is not None:
        require(replay_parent in ('main', 'para26'), 'Unrecognized accepted parent replay')
        require(selected == {'accepted-publication-snapshot', 'accepted-main-snapshot', 'para26-publication-snapshot',
                             'main-snapshot', 'para26-snapshot'},
                'Historical matrix replay requires accepted31, both publications and both original parents')
        command.extend(['--replay-parent', replay_parent])
    else:
        require(not selected, 'Historical snapshot arguments require an explicit replay mode')
    for name in SNAPSHOT_ARGUMENTS:
        if name in selected:
            command.extend(['--' + name, str(Path(snapshots[name]).resolve())])
    if selected:
        return [command]
    # These are the original complete Para19 gate and both mutation suites,
    # followed by the original complete accepted-Para23 replay. None is skipped
    # because a newer global publication seal now exists in the live tree.
    return [[PREVIOUS_GATE], [PREVIOUS + '/test_integration.py'],
            [PREVIOUS + '/test_verification.py'], command]


def replay_accepted(snapshot, publication_checks=False, replay_parent=None,
                    prior_accepted_snapshot=None, **snapshots):
    commands = replay_commands(publication_checks, replay_parent, prior_accepted_snapshot, **snapshots)
    snapshot = Path(snapshot).resolve()
    paths = [ROOT.resolve(), snapshot, Path(prior_accepted_snapshot).resolve(),
             *(Path(path).resolve() for path in snapshots.values() if path is not None)]
    require(len(paths) == len(set(paths)), 'Current and historical publication worktrees must be distinct')
    verify()
    authenticate_snapshot(snapshot)
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    try:
        for command in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay-accepted', type=Path,
                        help='Run the unchanged Para19 gate and tests on its exact accepted363 publication')
    parser.add_argument('--prior-accepted-snapshot', type=Path,
                        help='Forward the exact accepted384 Para23 worktree to the unchanged Para19 replay')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--publication-checks', action='store_true')
    selection.add_argument('--replay-parent', choices=('main', 'para26'))
    for name in SNAPSHOT_ARGUMENTS:
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    snapshots = {name: getattr(args, name.replace('-', '_')) for name in SNAPSHOT_ARGUMENTS}
    require(args.replay_accepted or not (args.prior_accepted_snapshot or args.publication_checks
                                        or args.replay_parent or any(snapshots.values())),
            'Historical replay arguments require --replay-accepted')
    result = (replay_accepted(args.replay_accepted, args.publication_checks, args.replay_parent,
                              args.prior_accepted_snapshot, **snapshots)
              if args.replay_accepted else verify())
    print(json.dumps(result, ensure_ascii=False, indent=2))
