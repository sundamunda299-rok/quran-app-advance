#!/usr/bin/env python3
"""Verify the Para 5 successor and replay every historical command unchanged.

Accepted publication checks describe an exact past tree. They execute in an
archive of that tree with independent Git metadata, never against new Para 5
bytes. Current content, unchanged files, reader tests and metadata have their
own scope checks here. No inherited verifier, assertion or fixture is edited.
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
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '42623728faa491c0e9920d131172e8d2de71662b'
BASELINE_TREE = '2d217d901c789a0ff831f1dd518fc66f22fbc559'
BASELINE_FILES = 3707
PARA_FIVE_REVIEW = '2ea5f8b9dfca4bc44a9324e7b40d5ee6db825984'
PARA_FIVE_REVIEW_TREE = '1aa90e25cac9c5bd92fd58497942ac1a55fda3ce'
PREVIOUS = 'docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
SOURCE = 'source-vault/easy-hindi/surah-004.json'
EXPORT = 'data/easy-hindi/004.json'
RUNTIME = 'app/src/main/assets/easy-hindi/004.json'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
RENDERER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
MODIFIED = {SOURCE, EXPORT, RUNTIME, BUILDER, NATIVE, RENDERER, WORKFLOW, MANIFEST, ASSET_MANIFEST}
METADATA_KEY = 'paraFiveFreshReview'
EDITION = '1.3.92'
NATIVE_CONTRACT = DIRECTORY + '/native-contract.json'
NATIVE_CONTRACT_SHA256 = '35c89ae69d70f6e63cdd22c9e034eaee144e89d327ca30d0310b4eed50c4b29f'
NATIVE_TRANSITIONS = DIRECTORY + '/native-transition-cases.json'
NATIVE_TRANSITIONS_SHA256 = 'ebe59bcfcaa307cf0ce3653dc51208bcab4c1c6be3d17b3ffceeaf6e9d3a96f0'
ADDED_METHODS = {'paraFiveDisplayedContinuationSelectsExactPriorPredicateBothWays',
                 'paraFiveContinuationWithoutPriorAyahKeepsExactFallback',
                 'paraFiveContinuationScrollKeepsNewSourceSelection',
                 'paraFiveFreshSharedPronounsSelectOnlyTheirOwnPredicates'}
ACCEPTED_SCRIPTS = {PREVIOUS + '/' + name for name in
                    ('verify_taps.py', 'test_review.py', 'test_integration.py')}


def require(value, message):
    if not value:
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
    p = PurePosixPath(relative)
    require(relative and not p.is_absolute() and '..' not in p.parts and p.as_posix() == relative,
            'Unsafe review path: ' + relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected review input: ' + relative)
    require(mode is None or mode == ('100755' if target.stat().st_mode & 0o111 else '100644'),
            'File mode changed: ' + relative)
    return target.read_bytes()


def clean_environment():
    result = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        result.pop(name, None)
    return result


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args], env=clean_environment())


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted Para 5 baseline tree differs')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted entry')
            result[path.decode()] = mode, digest
    require(len(result) == BASELINE_FILES, 'Accepted file inventory differs')
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def verify_content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after)
            and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(root=ROOT):
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path not in MODIFIED:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    additions = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            require(relative not in baseline, 'New evidence replaces accepted history: ' + relative)
            safe_bytes(root, relative, '100644')
            additions.add(relative)
    require({DIRECTORY + '/integration.py', DIRECTORY + '/test_integration.py',
             DIRECTORY + '/verify_content.py', DIRECTORY + '/test_content.py'} <= additions,
            'Missing new scope/content controls')
    helper = module('para5_preserved_publication_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | additions)
    return helper


def in_scope(ref):
    s, a = map(int, ref.split(':'))
    return s == 4 and 24 <= a <= 147


def verify_scope(root=ROOT):
    reviewed = preserved = 0
    for path in (SOURCE, EXPORT, RUNTIME):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path == RUNTIME:
            require(set(after) == set(before) and after['format'] == before['format']
                    and after['surah'] == before['surah'] == 4
                    and list(after['verses']) == list(before['verses']), 'Compact verse inventory changed')
            pairs = [(f'4:{a}', old, after['verses'][a]) for a, old in before['verses'].items()]
        else:
            require([r['ref'] for r in after] == [r['ref'] for r in before], 'Verse inventory changed')
            pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
        for ref, old, new in pairs:
            if in_scope(ref):
                reviewed += 1
            else:
                require(new == old, 'Out-of-Para5 ayah changed: ' + path + ':' + ref)
                preserved += 1
    require((reviewed, preserved) == (372, 156), 'Para 5 layer coverage differs')
    return {'reviewedLayerRows': reviewed, 'preservedNeighbourLayerRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    require(set(after) == set(before) | {METADATA_KEY}, 'Manifest metadata inventory changed')
    require(after['version'] == EDITION and after[METADATA_KEY]['edition'] == EDITION,
            'Para 5 edition differs')
    require((after[METADATA_KEY]['firstRef'], after[METADATA_KEY]['lastRef'],
             after[METADATA_KEY]['ayahCount'], after[METADATA_KEY]['wordCount'])
            == ('4:24', '4:147', 124, 2579), 'Para 5 metadata scope differs')
    for key in before:
        if key not in ('version', 'surahs'):
            require(after[key] == before[key], 'Accepted audit metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Manifest surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] == 4:
            runtime = read_json(safe_bytes(root, RUNTIME))
            expected.update(sourceSha256=sha(safe_bytes(root, SOURCE)), sha256=sha(safe_bytes(root, RUNTIME)),
                            alignmentGroups=sum(len(c['links']) for r in runtime['verses'].values() for c in r['clauses']))
        require(new == expected, 'Unrelated manifest surah data changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside metadata')
    require(set(new_values) == set(old_values) | {METADATA_KEY}, 'Builder metadata inventory changed')
    require(ast.literal_eval(new_values['version']) == EDITION
            and ast.literal_eval(new_values[METADATA_KEY]) == after[METADATA_KEY],
            'Builder Para 5 metadata differs from the published manifest')
    for key in old_values:
        if key != 'version':
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Accepted builder metadata changed: ' + key)


def expected_renderer():
    before = original(RENDERER)
    old = b'                || surah == 9 && ayah == 118 || surah == 10 && ayah == 105\n'
    new = b'                || surah == 4 && ayah == 24\n' + old
    require(before.count(old) == 1, 'Accepted renderer predecessor differs')
    result = before.replace(old, new, 1)
    old_comment = b'            // Para 11 carries verbs from the exact adjacent 9:117 and 10:104\n'
    new_comment = b'            // Para 5 carries the predicate from the exact adjacent 4:23 source.\n' + old_comment
    require(result.count(old_comment) == 1, 'Accepted continuation policy comment differs')
    return result.replace(old_comment, new_comment, 1)


def verify_native(helper, root=ROOT):
    require(sha(safe_bytes(root, NATIVE_TRANSITIONS)) == NATIVE_TRANSITIONS_SHA256,
            'Native literal successor expectations changed or are not sealed')
    raw = safe_bytes(root, NATIVE_CONTRACT)
    require(sha(raw) == NATIVE_CONTRACT_SHA256, 'Native successor receipt changed or is not sealed')
    contract = read_json(raw)
    require(set(contract['additions']) == ADDED_METHODS, 'Native additions escaped Para 5')
    require(contract['baselineMethodCount'] == 309 and contract['methodCount'] == 313,
            'Native test inventory changed outside four Para 5 additions')
    before, _ = helper.native_methods(original(NATIVE))
    current, helper_hash = helper.native_methods(safe_bytes(root, NATIVE))
    return helper.verify_test_inventory(before, current, helper_hash, contract, 309, 'native')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    prep = f'''      - name: Prepare exact accepted main before Para 5
        run: |
          set -euo pipefail
          accepted={BASELINE}
          reviewed_para5={PARA_FIVE_REVIEW}
          git fetch --no-tags --depth=1 origin "$accepted" "$reviewed_para5"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          test "$(git rev-parse "$reviewed_para5^{{tree}}")" = {PARA_FIVE_REVIEW_TREE}
          python3 {DIRECTORY}/integration.py --para5-prepare-snapshot "$RUNNER_TEMP/accepted-para5-baseline"
'''
    for name in ('Rebuild and verify all evidence with networking disabled', 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline step differs')
        text = text.replace(anchor, prep + anchor, 1)
    old_command = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_command) == 31, 'Accepted historical command inventory differs')
    text = text.replace(old_command, f'python3 {DIRECTORY}/integration.py')
    for target in sorted(ACCEPTED_SCRIPTS):
        old_test = f'          python3 {target}\n'
        require(text.count(old_test) == 1, 'Accepted Para 8 direct route differs: ' + target)
        new_test = f'          python3 {DIRECTORY}/integration.py --para5-accepted-script {target}\n'
        if target.endswith('/test_integration.py'):
            new_test += f'          python3 {DIRECTORY}/verify_content.py\n'
            new_test += f'          python3 {DIRECTORY}/test_content.py\n'
            new_test += f'          python3 {DIRECTORY}/test_integration.py\n'
        text = text.replace(old_test, new_test, 1)
    return text.encode()


def verify_live_para8(root=ROOT):
    # The published Para 5 commit supplies unchanged outside-Para8 bytes. The
    # independent outer 426 gate simultaneously pins every accepted Para8 file.
    require(git('rev-parse', PARA_FIVE_REVIEW + '^{tree}', root=root).decode().strip()
            == PARA_FIVE_REVIEW_TREE, 'Published Para 5 preservation tree differs')
    audit = module('para5_retained_live_para8', Path(root) / PREVIOUS / 'verify_taps.py').verify(
        root=root, baseline=PARA_FIVE_REVIEW)
    require(audit.get('status') == 'passed' and audit['totals']['ayahs'] == 142
            and audit['totals']['bodyWords'] == 2566, 'Retained live Para 8 semantics failed')
    return audit


def verify(root=ROOT):
    root = Path(root).resolve()
    helper = verify_files(root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    require(safe_bytes(root, RENDERER) == expected_renderer(), 'Renderer changed outside exact 4:24 binding')
    methods = verify_native(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow changed outside exact Para 5 replay routing')
    audit = module('para5_current_content_gate', root / DIRECTORY / 'verify_content.py').verify(root=root)
    require(audit.get('status') == 'PASS', 'Current Para 5 semantic gate failed')
    # The incoming Para8 implementation retains all current Para9/11/14
    # semantic assertions while its original frozen publication checks replay
    # unchanged on the exact accepted main archive.
    eight = verify_live_para8(root)
    accepted = module('para5_retained_live_gates', root / PREVIOUS / 'integration.py')
    retained = accepted.verify_retained_live_semantics(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': BASELINE_FILES,
            'reviewedSuccessorPaths': sorted(MODIFIED), 'scope': scope, 'nativeMethods': methods,
            'semanticAudit': audit, 'retainedLivePara8': 'PASS',
            'para8PreservationBaseline': PARA_FIVE_REVIEW,
            'retainedLivePara8Counts': eight['totals'],
            'retainedLivePara9': retained['para9']['status'],
            'retainedLivePara11': retained['para11']['status'],
            'retainedLivePara14': retained['para14']['status']}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and (snapshot / '.git').is_dir()
            and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs independent Git metadata in a separate archive')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Wrong accepted replay commit or tree')
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    helper = module('para5_archive_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def prepare_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT, 'Cannot prepare an archive over the current checkout')
    if snapshot.exists() and any(snapshot.iterdir()):
        authenticate_snapshot(snapshot)
        return
    entries()
    snapshot.mkdir(parents=True, exist_ok=True)
    git('init', '--quiet', str(snapshot))
    # This is an independent .git directory, not git worktree metadata. The
    # object database is borrowed read-only; HEAD/index/files belong to archive.
    objects = Path(git('rev-parse', '--git-path', 'objects').decode().strip())
    if not objects.is_absolute():
        objects = ROOT / objects
    (snapshot / '.git/objects/info/alternates').write_text(str(objects.resolve()) + '\n')
    process = subprocess.Popen(['git', '-C', str(ROOT), 'archive', BASELINE],
                               stdout=subprocess.PIPE, env=clean_environment())
    try:
        with tarfile.open(fileobj=process.stdout, mode='r|') as archive:
            archive.extractall(snapshot, filter='data')
    finally:
        process.stdout.close()
    require(process.wait() == 0, 'Cannot extract accepted Git archive')
    git('update-ref', 'HEAD', BASELINE, root=snapshot)
    git('read-tree', BASELINE, root=snapshot)
    authenticate_snapshot(snapshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--para5-current-only', action='store_true')
    parser.add_argument('--para5-baseline', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para5-baseline')
    parser.add_argument('--para5-accepted-script', choices=sorted(ACCEPTED_SCRIPTS))
    parser.add_argument('--para5-prepare-snapshot', type=Path)
    args, forwarded = parser.parse_known_args()
    if args.para5_prepare_snapshot:
        require(not forwarded and not args.para5_current_only and not args.para5_accepted_script,
                'Archive preparation cannot replace a verification or replay')
        prepare_snapshot(args.para5_prepare_snapshot)
        print('Authenticated accepted archive:', args.para5_prepare_snapshot)
        return
    require(not args.para5_current_only or not (forwarded or args.para5_accepted_script),
            'Current-only cannot skip a requested historical replay')
    require(not args.para5_accepted_script or not forwarded,
            'Accepted script cannot replace historical arguments')
    result = verify()
    if not args.para5_current_only:
        snapshot = args.para5_baseline.resolve()
        authenticate_snapshot(snapshot)
        target = args.para5_accepted_script or PREVIOUS + '/integration.py'
        try:
            subprocess.run([sys.executable, '-B', str(snapshot / target), *forwarded],
                           cwd=snapshot, env=clean_environment(), check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
