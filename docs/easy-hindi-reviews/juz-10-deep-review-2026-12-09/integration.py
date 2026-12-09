#!/usr/bin/env python3
"""Verify Para 10 successors and replay every unchanged accepted publication gate.

The live checkout carries the reviewed Para 10 data and semantic tests. The
sealed Para 15 publication and its earlier replay arguments run on an exact,
separate checkout of accepted main; historical assertions are not rewritten.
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
BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
BASELINE_TREE = '70483e2ab008bffa55d3a263612f9bbc5e501463'
BASELINE_FILE_COUNT = 3339
EDITION = '1.3.85'
PREVIOUS = 'docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
DOCUMENTATION = 'docs/easy-hindi.md'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'eb11e552d8ec1e2cb47ddb38efed0188bd07e199c1b83ce41040ee2655588a0e'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (8, 9)}
GENERATED = {f'{directory}/{s:03}.json'
             for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in (8, 9)}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, PYTHON_TESTS, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS, DOCUMENTATION, WORKFLOW,
                                    MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}
NATIVE_ADDITIONS = {
    'juzTenFreshReviewedSelectionsAtBothWidths',
    'juzTenFreshReviewedHindiOwnersAtBothWidths',
    'juzTenFreshReviewedWordCardsAtBothWidths',
    'juzTenPublishedCardsMatchActualAndroidRuntime',
}
PYTHON_ADDITIONS = {
    'JuzTenDeepReviewGate.test_complete_paragraph_and_summary_corrections',
    'JuzTenDeepReviewGate.test_final_juz_reviewed_meanings_reach_runtime_and_export',
}
STATUS = 'JUZ_10_TWO_INDEPENDENT_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_WORDS_AND_COMPLETE_CARD_PARITY_COMPLETED'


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
    require(relative and not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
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
    require(all(path.startswith(DIRECTORY + '/') and re.fullmatch('[0-9a-f]{64}', digest)
                for path, digest in receipt['addedFiles'].items()), 'Review evidence escaped its directory')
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
    helper = module('para10_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    return (8, 41) <= tuple(map(int, ref.split(':'))) < (9, 93)


def verify_scope(root=ROOT):
    """Authenticate unchanged ayahs even inside the six reviewed surah files."""
    counts = {}
    for path in sorted(SOURCES | GENERATED):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(before) == set(after)
                    and all(before[key] == after[key] for key in before if key != 'verses')
                    and list(before['verses']) == list(after['verses']), 'Runtime surah shape changed: ' + path)
            old_rows = {f'{before["surah"]}:{number}': row for number, row in before['verses'].items()}
            new_rows = {f'{after["surah"]}:{number}': row for number, row in after['verses'].items()}
        else:
            require([r['ref'] for r in before] == [r['ref'] for r in after], 'Ayah inventory changed: ' + path)
            old_rows = {row['ref']: row for row in before}
            new_rows = {row['ref']: row for row in after}
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate ayah: ' + path)
        changed = []
        for ref, old in old_rows.items():
            new = new_rows[ref]
            if old != new:
                require(in_scope(ref), 'Ayah outside Para 10 changed: ' + ref)
                changed.append(ref)
        require(changed, 'Reviewed content successor contains no changed ayah: ' + path)
        counts[path] = len(changed)
    return counts


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraTenFreshReview'}
    require(set(after) == set(before) | {'paraTenFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after['paraTenFreshReview']['edition'] == EDITION,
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
        if old['surah'] in (8, 9):
            number = old['surah']
            runtime = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json'))
            expected.update(sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json')),
                            sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json')),
                            alignmentGroups=sum(len(c['links']) for row in runtime['verses'].values()
                                                for c in row['clauses']))
        require(new == expected, 'Unrelated manifest surah data changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside metadata')
    for key in set(old_values) | set(new_values):
        if key not in changed_keys:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)


def verify_test_inventory(helper, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    new, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 280 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the four Para 10 additions')
    require(all(new[name] == body for name, body in old.items()), 'An accepted native test body changed')
    old_python, _ = helper.python_tests(original(PYTHON_TESTS))
    new_python, _ = helper.python_tests(safe_bytes(root, PYTHON_TESTS))
    require(len(old_python) == 88 and set(new_python) == set(old_python) | PYTHON_ADDITIONS,
            'Python test inventory changed outside the Para 10 class')
    require(all(new_python[name] == body for name, body in old_python.items()),
            'An accepted Python test body changed')
    old_cases = helper.python_test_cases(original(PYTHON_TESTS))
    new_cases = helper.python_test_cases(safe_bytes(root, PYTHON_TESTS))
    require(old_cases <= new_cases and all(name.startswith('JuzTenDeepReviewGate.') for name in new_cases - old_cases),
            'Accepted inherited Python test cases changed')
    return {'acceptedNativeMethods':len(old), 'currentNativeMethods':len(new),
            'acceptedPythonMethods':len(old_python), 'currentPythonMethods':len(new_python)}


def verify_runner(root=ROOT):
    """The runner only adds hashes for the four files used by Android card parity."""
    before, after = ast.parse(original(NATIVE_RUNNER)), ast.parse(safe_bytes(root, NATIVE_RUNNER))
    functions = [node for node in after.body if isinstance(node, ast.FunctionDef) and node.name == 'input_hashes']
    require(len(functions) == 1, 'Native receipt hash function changed')
    added = SOURCES | {f'data/easy-hindi/{s:03}.json' for s in (8, 9)}
    removed = []
    for node in ast.walk(functions[0]):
        if isinstance(node, ast.Set):
            kept = []
            for item in node.elts:
                if (isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id == 'Path'
                        and len(item.args) == 1 and not item.keywords and isinstance(item.args[0], ast.Constant)
                        and item.args[0].value in added):
                    removed.append(item.args[0].value)
                else:
                    kept.append(item)
            node.elts = kept
    require(set(removed) == added and len(removed) == len(added) and ast.dump(before) == ast.dump(after),
            'Native runner changed beyond the four Para 10 receipt inputs')


def verify_documentation(root=ROOT):
    before, after = original(DOCUMENTATION), safe_bytes(root, DOCUMENTATION)
    require(after.startswith(before) and EDITION.encode() in after[len(before):],
            'Accepted documentation changed beyond the appended Para 10 edition summary')


def verify_parallel_fixture(root=ROOT):
    """Supply the four newly hashed files without changing any historical assertion."""
    before = original(PARALLEL_TESTS)
    anchor = b"                         'app/src/main/assets/easy-hindi/046.json',\n"
    addition = (b"                         'data/easy-hindi/008.json', 'source-vault/easy-hindi/surah-008.json',\n"
                b"                         'data/easy-hindi/009.json', 'source-vault/easy-hindi/surah-009.json',\n")
    require(before.count(anchor) == 1, 'Accepted parallel fixture anchor changed')
    require(safe_bytes(root, PARALLEL_TESTS) == before.replace(anchor, anchor + addition, 1),
            'Parallel controls changed beyond the four synthetic Para 10 inputs')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 10 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para10-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 11, 'Accepted Para 15 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    for script in ('verify.py', 'test_review.py', 'test_integration.py'):
        old = f'          python3 {PREVIOUS}/{script}\n'
        require(text.count(old) == 1, 'Accepted Para 15 direct test route differs: ' + script)
        text = text.replace(old, f'          python3 {DIRECTORY}/integration.py --accepted-para15-test {script}\n', 1)
    anchor = f'          python3 {DIRECTORY}/integration.py --accepted-para15-test test_integration.py\n'
    text = text.replace(anchor, anchor + f'          python3 {DIRECTORY}/test_integration.py\n', 1)
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact accepted replay preservation and Para 10 routing')


def clean_environment():
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE':'1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    return environment


def verify_semantics(root=ROOT):
    command = [sys.executable, '-B', str(Path(root) / PYTHON_TESTS), 'JuzTenDeepReviewGate']
    result = subprocess.run(command, cwd=root, env=clean_environment(), text=True, capture_output=True)
    require(result.returncode == 0, 'Live Para 10 semantic verification failed:\n' + result.stdout + result.stderr)
    match = re.search(r'Ran (\d+) tests?', result.stderr)
    require(match and int(match[1]) > 0, 'Live Para 10 semantic tests did not execute')
    return {'status':'passed', 'class':'JuzTenDeepReviewGate', 'tests':int(match[1])}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    inventory = verify_test_inventory(helper, root)
    verify_runner(root)
    verify_parallel_fixture(root)
    verify_documentation(root)
    verify_workflow(root)
    semantics = verify_semantics(root)
    return {'status':'PASS', 'baseline':BASELINE, 'preservedAcceptedFiles':count,
            'reviewedSuccessors':len(receipt['successors']), 'sealedReviewFiles':len(receipt['addedFiles']),
            'changedAyahCounts':scope, 'testInventory':inventory, 'semanticAudit':semantics}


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
    helper = module('para10_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    # This name deliberately does not consume the parent's --baseline-snapshot.
    parser.add_argument('--para10-baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para10-baseline')
    parser.add_argument('--accepted-para15-test', choices=('verify.py', 'test_review.py', 'test_integration.py'))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.accepted_para15_test),
            'Current-only cannot skip a requested replay')
    require(not args.accepted_para15_test or not forwarded, 'Accepted test cannot replace a historical replay')
    result = verify()
    if not args.current_only:
        snapshot = args.para10_baseline_snapshot.resolve()
        authenticate_snapshot(snapshot)
        command = [sys.executable, '-B', str(snapshot / PREVIOUS /
                                            (args.accepted_para15_test or 'integration.py')), *forwarded]
        try:
            subprocess.run(command, cwd=snapshot, env=clean_environment(), check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
