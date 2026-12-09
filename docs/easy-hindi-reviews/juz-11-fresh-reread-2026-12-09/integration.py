#!/usr/bin/env python3
"""Authenticate Para 11 changes and replay each accepted command once.

The accepted publication remains immutable. This guard checks the current
review independently, then runs the requested historical command in the exact
accepted checkout without changing or reinterpreting its arguments.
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
BASELINE = '0f71b7f554913a80c2bad45e7d4c341e3f794fe4'
BASELINE_TREE = '08282cc279c2b8846c0c7e31ac55126fc3061300'
BASELINE_FILE_COUNT = 3520
EDITION = '1.3.88'
PREVIOUS = 'docs/easy-hindi-reviews/juz-10-main13-integration-2026-12-09'
PARA_TEN = 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09'
PARA_TWELVE = 'docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09'
PARA_THIRTEEN = 'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
LINKED_READER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
# The integrating reviewer seals this only after reviewing the complete receipt.
CONTRACT_SHA256 = '34096d3381ea2cf13bcb626d34cafda104c7d4b5829b6c22167dc896ccc2a155'
SURAHS = (9, 10, 11)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {
    BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS, LINKED_READER, WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_INPUT_ADDITIONS = (
    DIRECTORY + '/native-fixture-transitions.json',
    'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json',
)
NATIVE_ADDITIONS = {
    'paraElevenFreshLiteralSelectionsAtBothWidths',
    'paraElevenFreshReverseTargetsAtBothWidthsAndLayouts',
    'paraElevenFreshIndividualMeaningsAndNotesAtBothWidths',
    'paraElevenFreshContinuationKeepsExactFallbackIdentity',
    'paraElevenFreshDisplayedContinuationPaintsOnlyExactWordsBothWays',
    'paraElevenFreshDisplayedContinuationPreservesMissingPredecessorFallback',
}
ACCEPTED_SCRIPTS = {PREVIOUS + '/test_integration.py'}
STATUS = 'JUZ_11_FRESH_COMPLETE_ARABIC_HINDI_REREADING_WITH_PRECISE_WORD_CARDS_AND_SHARED_OWNERS_COMPLETED'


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
    path = PurePosixPath(relative)
    require(relative and not path.is_absolute() and '..' not in path.parts
            and path.as_posix() == relative, 'Unsafe review path: ' + relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted main file inventory changed')
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Review seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after']),
                'Successor lacks its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'],
            'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']),
            'Review evidence escaped its directory')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))),
            'Review control changed')
    return receipt


def verify_content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(receipt, root=ROOT):
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif path in receipt['successors']:
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed successor changed: ' + path)
        else:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    for path, expected in receipt['addedFiles'].items():
        require(path not in baseline, 'Evidence replaces accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Review evidence changed: ' + path)
    helper = module('para11_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 9 and 93 <= ayah <= 129 or surah == 10 and 1 <= ayah <= 109 or surah == 11 and 1 <= ayah <= 5


def verify_scope(root=ROOT):
    preserved, reviewed = 0, 0
    for path in sorted(SOURCES | GENERATED):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/src/main/assets/'):
            require(set(after) == set(before)
                    and {k: v for k, v in after.items() if k != 'verses'}
                    == {k: v for k, v in before.items() if k != 'verses'},
                    'Compact metadata changed: ' + path)
            require(list(after['verses']) == list(before['verses']), 'Compact verse inventory changed: ' + path)
            pairs = [(f"{before['surah']}:{a}", old, after['verses'][a])
                     for a, old in before['verses'].items()]
        else:
            require([v['ref'] for v in before] == [v['ref'] for v in after],
                    'Verse inventory changed: ' + path)
            pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
        for ref, old, new in pairs:
            if in_scope(ref):
                reviewed += 1
            else:
                require(new == old, 'Out-of-scope ayah changed: ' + path + ':' + ref)
                preserved += 1
    require(reviewed == 151 * 3, 'Para 11 three-layer coverage changed')
    return {'reviewedLayerRows': reviewed, 'preservedNeighbourLayerRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraElevenFreshReview'}
    require(set(after) == set(before) | {'paraElevenFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after['paraElevenFreshReview']['edition'] == EDITION,
            'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, STATUS)
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in SURAHS:
            number = old['surah']
            runtime = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json'))
            expected.update(sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json')),
                            sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json')),
                            alignmentGroups=sum(len(clause['links']) for row in runtime['verses'].values()
                                                for clause in row['clauses']))
        require(new == expected, 'Unrelated manifest surah data changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside metadata')
    require(set(new_values) == set(old_values) | {'paraElevenFreshReview'}, 'Builder metadata inventory changed')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Unrelated builder metadata changed: ' + key)


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 11 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para11-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 21, 'Accepted Para 10 main13 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    before = f'          python3 {PREVIOUS}/test_integration.py\n'
    require(text.count(before) == 1, 'Accepted direct Para 10 main13 controls route differs')
    after = f'          python3 {DIRECTORY}/integration.py --accepted-script {PREVIOUS}/test_integration.py\n'
    # The incoming workflow already runs the unchanged Para 13 verifier live.
    # The Para 10 semantic class also selects exactly its own 127 ayahs, so
    # retain both live checks alongside the authenticated historical union.
    require(text.count(f'          python3 {PARA_THIRTEEN}/verify.py\n') == 1,
            'Accepted live Para 13 semantic route differs')
    after += '          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'
    after += ''.join(f'          python3 {DIRECTORY}/{current}\n'
                     for current in ('verify.py', 'test_review.py', 'test_integration.py'))
    text = text.replace(before, after, 1)
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact Para 10 main13 preservation and Para 11 replay routing')


def verify_native(helper, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    new, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 285 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the six Para 11 additions')
    require(all(new[name] == body for name, body in old.items()), 'An accepted native test body changed')
    return len(old), len(new)


def expected_parallel_reader_tests():
    before = original(PARALLEL_TESTS)
    anchor = b"                         'docs/easy-hindi-reviews/juz-16-fresh-reread-2026-12-09/fixture-migrations.json',\n"
    addition = ''.join(f"                         '{path}',\n" for path in NATIVE_INPUT_ADDITIONS).encode()
    require(before.count(anchor) == 1 and all(path.encode() not in before for path in NATIVE_INPUT_ADDITIONS),
            'Accepted parallel reader fixture setup differs')
    return before.replace(anchor, addition + anchor, 1)


def verify_parallel_reader_scope(root=ROOT):
    require(safe_bytes(root, PARALLEL_TESTS) == expected_parallel_reader_tests(),
            'Parallel reader test changed beyond the two reviewed setup inputs')


def verify_reader_scope(root=ROOT):
    old = original(LINKED_READER)
    before = b'''                && (surah >= 67 && surah <= 77 || surah == 30 && ayah == 18)) {
            // Preserve the existing adjacent-only policy outside Para 15.'''
    after = b'''                && (surah >= 67 && surah <= 77 || surah == 30 && ayah == 18
                || surah == 9 && ayah == 118 || surah == 10 && ayah == 105)) {
            // Para 11 carries verbs from the exact adjacent 9:117 and 10:104
            // sources. Preserve the adjacent-only policy outside Para 15.'''
    require(old.count(before) == 1 and safe_bytes(root, LINKED_READER) == old.replace(before, after, 1),
            'Reader changed beyond the two reviewed adjacent Para 11 continuations')
    old_tree, new_tree = ast.parse(original(NATIVE_RUNNER)), ast.parse(safe_bytes(root, NATIVE_RUNNER))
    functions = [n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'input_hashes']
    require(len(functions) == 1, 'Native runner input function changed')
    assignments = [n for n in functions[0].body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'paths' for t in n.targets)]
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Set),
            'Native runner input inventory changed')
    values = assignments[0].value.elts
    for path in NATIVE_INPUT_ADDITIONS:
        addition = ast.dump(ast.parse(f"Path('{path}')", mode='eval').body)
        matches = [i for i, item in enumerate(values) if ast.dump(item) == addition]
        require(len(matches) == 1, 'Native runner omitted a required review input: ' + path)
        values.pop(matches[0])
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Native runner changed beyond the two reviewed inputs')
    verify_parallel_reader_scope(root)


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, root)
    verify_reader_scope(root)
    verify_workflow(root)
    audit = module('para11_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root, baseline=BASELINE)
    require(audit.get('status') == 'passed' and not audit.get('errors'),
            'Current Para 11 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethods': old_count, 'currentNativeMethods': new_count,
            'scope': scope, 'semanticAudit': audit}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Wrong accepted replay commit')
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    helper = module('para11_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    # Distinct wrapper names forward every accepted --main13-* option, all
    # Para 10 lineage options, and all older arguments unchanged through
    # their own immutable wrappers.
    parser.add_argument('--verify-current-only', action='store_true')
    parser.add_argument('--accepted-baseline', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para11-baseline')
    parser.add_argument('--accepted-script', choices=sorted(ACCEPTED_SCRIPTS))
    args, forwarded = parser.parse_known_args()
    require(not args.verify_current_only or not (forwarded or args.accepted_script),
            'Current-only cannot skip a requested replay')
    require(not args.accepted_script or not forwarded, 'Accepted script cannot replace a historical replay')
    result = verify()
    if not args.verify_current_only:
        snapshot = args.accepted_baseline.resolve()
        authenticate_snapshot(snapshot)
        target = args.accepted_script or PREVIOUS + '/integration.py'
        command = [sys.executable, '-B', str(snapshot / target), *forwarded]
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
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
