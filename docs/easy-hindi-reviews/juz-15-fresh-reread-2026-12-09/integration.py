#!/usr/bin/env python3
"""Authenticate the fresh Para 15 successor and replay accepted main unchanged.

The fixed Git tree provides predecessor identities. A sealed receipt records
only reviewed successors and new evidence. Current semantics run on current
data; the previous publication guard and all its historical routes execute on
an authenticated separate checkout, without editing old expected results.
"""
from __future__ import annotations

import argparse
import ast
import copy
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
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TEST = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'fe0ab52f94fcf4e4482b3254eeb1ca8d90395fcbc517ef287af523399f273834'
SEMANTICS = DIRECTORY + '/verify.py'
NEUTRAL_CASES = DIRECTORY + '/neutral-cases.json'
NATIVE_TRANSITIONS = DIRECTORY + '/native-fixture-transition-cases.json'
NATIVE_COUNT_METHOD = 'juzFifteenExactSuppliedTextKeepsSelectionAndPinState'
NATIVE_COUNT_BEFORE_SHA256 = 'c13f47591f6777705142b179228e2fe225d8a700dd1b6890177603cdc43684ca'
NATIVE_COUNT_ASSERTION = 'assertEquals("No extra neutral words may hide missing links", 3, neutralCount);'
PROGRESS = 'docs/easy-hindi-progress.json'
BASELINE_NATIVE_METHODS = 280
META_KEY = 'paraFifteenFreshRereview'
SURAHS = {17: 111, 18: 110}
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in SURAHS}
REQUIRED = {BUILDER, NATIVE, WORKFLOW, MANIFEST, RUNTIME_MANIFEST, RUNNER, PARALLEL_TEST}
ALLOWED = REQUIRED | SOURCE_PATHS | GENERATED_PATHS | {PROGRESS}
NEW_NATIVE_INPUTS = {'source-vault/easy-hindi/surah-017.json', 'data/easy-hindi/017.json'}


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
            and all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE, 'Accepted main tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported baseline entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted file inventory changed')
    return result


def module(name, path):
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(result)
    return result


def accepted_helper(root=ROOT):
    require(safe_bytes(root, HELPER) == original(HELPER), 'Accepted preservation helper changed')
    return module('para15_fresh_accepted_helpers', Path(root) / HELPER)


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Review seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256, 'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'edition', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree'], receipt['edition'])
            == (1, BASELINE, BASELINE_TREE, EDITION), 'Publication receipt identity changed')
    require(REQUIRED <= set(receipt['successors']) <= ALLOWED, 'Unreviewed successor scope')
    require(set(receipt['successors']) & SOURCE_PATHS, 'No reviewed source correction in publication')
    baseline = entries()
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'beforeGitBlob', 'after', 'afterGitBlob', 'reason'}
                and isinstance(item['reason'], str) and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['beforeGitBlob'] == baseline[path][1]
                and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after'])
                and re.fullmatch('[0-9a-f]{40}', item['afterGitBlob']),
                'Successor lacks exact accepted predecessor or reviewed successor: ' + path)
    require({SELF, SEMANTICS, NEUTRAL_CASES, DIRECTORY + '/test_integration.py', DIRECTORY + '/test_review.py'} <= set(receipt['addedFiles'])
            and CONTRACT not in receipt['addedFiles'], 'Review control inventory changed')
    for path, expected in receipt['addedFiles'].items():
        require(path.startswith(DIRECTORY + '/') and path not in baseline
                and isinstance(expected, str) and re.fullmatch('[0-9a-f]{64}', expected),
                'Review evidence replaces accepted history or escapes its directory: ' + path)
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))), 'Review control changed')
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
            item = receipt['successors'][path]
            require((sha(raw), blob(raw)) == (item['after'], item['afterGitBlob']), 'Reviewed successor changed: ' + path)
        else:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    for path, expected in receipt['addedFiles'].items():
        raw = safe_bytes(root, path, '100644')
        if path == SELF:
            raw = normalized_control(raw)
        require(sha(raw) == expected, 'Review evidence changed: ' + path)
    helper = accepted_helper(root)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 17 and 1 <= ayah <= 111 or surah == 18 and 1 <= ayah <= 74


def layer_rows(raw, surah, runtime=False):
    value = read_json(raw)
    if runtime:
        require(isinstance(value, dict) and isinstance(value.get('verses'), dict), 'Runtime row container changed')
        rows = value['verses']
        require(set(rows) == {str(n) for n in range(1, SURAHS[surah] + 1)}, 'Runtime ayah inventory changed')
        return {f'{surah}:{n}': rows[str(n)] for n in range(1, SURAHS[surah] + 1)}, {k: v for k, v in value.items() if k != 'verses'}
    require(isinstance(value, list) and [row['ref'] for row in value]
            == [f'{surah}:{n}' for n in range(1, SURAHS[surah] + 1)], 'Source/export ayahs missing, duplicated or reordered')
    return {row['ref']: row for row in value}, None


def verify_scoped_rows(root=ROOT):
    changed = {key: [] for key in ('source', 'export', 'runtime')}
    preserved = 0
    for surah in SURAHS:
        for kind, relative in (
            ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
            ('export', f'data/easy-hindi/{surah:03}.json'),
            ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
        ):
            old, before_header = layer_rows(original(relative), surah, kind == 'runtime')
            new, after_header = layer_rows(safe_bytes(root, relative), surah, kind == 'runtime')
            require(before_header == after_header, 'Unrelated runtime format metadata changed: ' + relative)
            for ref in old:
                if not in_scope(ref):
                    require(json.dumps(old[ref], ensure_ascii=False, sort_keys=True, separators=(',', ':'))
                            == json.dumps(new[ref], ensure_ascii=False, sort_keys=True, separators=(',', ':')),
                            'Outside Para 15 row changed: ' + relative + ' ' + ref)
                    preserved += 1
                elif old[ref] != new[ref]:
                    changed[kind].append(ref)
    require(preserved == 108, 'All 36 later Kahf ayahs must be preserved in three layers')
    require(changed['source'], 'No Para 15 source correction found')
    return {'changedRows': changed, 'preservedOutsideScopeRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', META_KEY}
    require(set(after) == set(before) | {META_KEY}, 'Unrelated manifest field added or removed')
    require(after['version'] == EDITION and after[META_KEY]['edition'] == EDITION, 'Fresh review edition changed')
    record = after[META_KEY]
    require(tuple(record.get(k) for k in ('firstRef', 'lastRef', 'ayahCount', 'wordCount', 'openingWordCount'))
            == ('17:1', '18:74', 185, 2684, 8), 'Fresh review metadata scope changed')
    require(record.get('report') == DIRECTORY + '/README.md', 'Fresh review report link changed')
    old_status, new_status = before['reviewStatus'].split('; '), after['reviewStatus'].split('; ')
    require(len(new_status) == len(old_status) + 1 and new_status[:-2] == old_status[:-1]
            and new_status[-1] == old_status[-1] and new_status[-2].startswith('JUZ_15_')
            and new_status[-2] not in old_status, 'Accepted review-status history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated manifest metadata changed: ' + key)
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
    require(set(new_values) == set(old_values) | {META_KEY}, 'Unrelated builder metadata field changed')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(new_values[key]) == ast.dump(old_values[key]), 'Unrelated builder metadata changed: ' + key)
    for key in changed_keys:
        require(ast.literal_eval(new_values[key]) == after[key], 'Builder and generated review metadata differ: ' + key)


def verify_native_preservation(helper, root=ROOT):
    old, _ = helper.native_methods(original(NATIVE))
    new, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == BASELINE_NATIVE_METHODS, 'Accepted native test inventory changed')
    require(set(old) < set(new), 'Fresh tests must retain every accepted native method and add coverage')
    unchanged = {name: body for name, body in old.items() if name != NATIVE_COUNT_METHOD}
    require(all(new[name] == body for name, body in unchanged.items()), 'An accepted native test body changed')
    # The accepted method exhaustively counts meaningful neutral spans. Further
    # reviewed ellipses require one exact successor assertion. Its old
    # body still runs, unchanged, in the authenticated accepted-main replay.
    record = read_json(safe_bytes(root, NATIVE_TRANSITIONS))
    successors = record.get('methodSuccessors')
    require(isinstance(successors, list) and len(successors) == 1, 'Exactly one reviewed native count successor required')
    item = successors[0]
    fields = {'method', 'beforeSha256', 'afterSha256', 'beforeAssertion', 'afterAssertion', 'reason'}
    require(set(item) == fields and item['method'] == NATIVE_COUNT_METHOD
            and isinstance(item['reason'], str) and item['reason'].strip(), 'Unexpected native method successor')
    before = old[NATIVE_COUNT_METHOD]
    require(sha(before.encode()) == NATIVE_COUNT_BEFORE_SHA256 == item['beforeSha256']
            and before.count(NATIVE_COUNT_ASSERTION) == 1
            and item['beforeAssertion'] == NATIVE_COUNT_ASSERTION, 'Native count predecessor differs')
    cases = read_json(safe_bytes(root, NEUTRAL_CASES))
    require(isinstance(cases, list) and len(cases) > 3, 'Fresh neutral count has no independently reviewed additions')
    after_assertion = NATIVE_COUNT_ASSERTION.replace(', 3, neutralCount)', f', {len(cases)}, neutralCount)')
    after = before.replace(NATIVE_COUNT_ASSERTION, after_assertion, 1)
    require(item['afterAssertion'] == after_assertion and item['afterSha256'] == sha(after.encode())
            and new[NATIVE_COUNT_METHOD] == after, 'Native successor changed beyond the exact reviewed neutral count')
    return {'baselineNativeMethods': len(old), 'preservedNativeMethods': len(unchanged),
            'reviewedNativeMethodSuccessors': [NATIVE_COUNT_METHOD],
            'newNativeMethods': sorted(set(new) - set(old)), 'currentNativeMethods': len(new)}


def remove_recorded_additions(tree, path_calls):
    additions = set()
    changed_containers = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Set if path_calls else ast.List):
            continue
        remove = []
        for item in node.elts:
            value = None
            if path_calls:
                if isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id == 'Path' \
                        and len(item.args) == 1 and isinstance(item.args[0], ast.Constant):
                    value = item.args[0].value
            elif isinstance(item, ast.Constant):
                value = item.value
            if isinstance(value, str) and value in NEW_NATIVE_INPUTS:
                require(value not in additions, 'Repeated fresh native input: ' + value)
                additions.add(value)
                remove.append(item)
        if remove:
            node.elts = [item for item in node.elts if item not in remove]
            changed_containers += 1
    require(changed_containers == 1 and additions == NEW_NATIVE_INPUTS, 'Fresh native input recording is incomplete')
    return additions


def verify_input_recording(root=ROOT):
    actual = []
    for path, path_calls in ((RUNNER, True), (PARALLEL_TEST, False)):
        before = ast.parse(original(path))
        after = ast.parse(safe_bytes(root, path))
        additions = remove_recorded_additions(after, path_calls)
        require(ast.dump(before) == ast.dump(after), 'Native recorder/synthetic tests changed beyond new required inputs: ' + path)
        actual.append(additions)
    require(actual[0] == actual[1], 'Native recorder and synthetic fixture inputs differ')
    return sorted(actual[0])


def verify_progress(root=ROOT):
    """Permit only an exact refresh of the two scoped alignment counts.

    The accepted progress document is historical, and a new review does not
    require rewriting it. If those counts are refreshed, no other count,
    status, version, source range or earlier review record may change.
    """
    raw = safe_bytes(root, PROGRESS)
    if raw == original(PROGRESS):
        return
    before, after = read_json(original(PROGRESS)), read_json(raw)
    expected = copy.deepcopy(before)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            runtime = read_json(safe_bytes(root, f"app/src/main/assets/easy-hindi/{entry['surah']:03}.json"))
            entry['alignmentGroups'] = sum(len(c['links']) for row in runtime['verses'].values()
                                           for c in row['clauses'])
    require(after == expected, 'Progress changed beyond exact Para 15 alignment counts')


def expected_workflow():
    """Insert one wrapper, retaining every existing gate and forwarded argument."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the fresh Para 15 rereview
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para15-fresh-baseline"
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
    old_integration_test = f'          python3 {PREVIOUS}/test_integration.py\n'
    old_review_test = f'          python3 {PREVIOUS}/test_review.py\n'
    old_verifier = f'          python3 {PREVIOUS}/verify.py\n'
    require(text.count(old_integration_test) == text.count(old_review_test) == text.count(old_verifier) == 1,
            'Accepted Para 15 direct verification/test routes differ')
    # Inherited --accepted-test and --parent-review-test keep their original owners.
    # Dedicated new switches run the two immediate predecessor scripts without
    # consuming any of that wrapper's historical arguments.
    text = text.replace(old_integration_test,
                        f'          python3 {DIRECTORY}/integration.py --accepted-integration-test\n', 1)
    text = text.replace(old_verifier,
                        f'          python3 {DIRECTORY}/integration.py --accepted-verify\n', 1)
    text = text.replace(old_review_test,
                        f'          python3 {DIRECTORY}/integration.py --accepted-review-test\n'
                        f'          python3 {DIRECTORY}/verify.py\n'
                        f'          python3 {DIRECTORY}/test_review.py\n'
                        f'          python3 {DIRECTORY}/test_integration.py\n', 1)
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact accepted-main preservation and fresh Para 15 routing')


def clean_environment():
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    return environment


def run_live_semantics(root=ROOT):
    # This hook must never import an old publication verifier as a replacement
    # for reading or verifying the new source, cards and exact semantic oracles.
    require((Path(root) / SEMANTICS).is_file(), 'Missing live fresh Para 15 semantic verifier')
    subprocess.run([sys.executable, '-B', str(Path(root) / SEMANTICS)], cwd=root,
                   env=clean_environment(), check=True)


def verify(root=ROOT, *, semantics=True):
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scoped = verify_scoped_rows(root)
    verify_metadata(helper, root)
    native = verify_native_preservation(helper, root)
    inputs = verify_input_recording(root)
    verify_progress(root)
    verify_workflow(root)
    if semantics:
        run_live_semantics(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'edition': EDITION, 'preservedAcceptedFiles': count,
            **scoped, **native, 'addedNativeRecordedInputs': inputs, 'liveSemanticVerification': 'PASS' if semantics else 'not rerun'}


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
    accepted_helper(snapshot).verify_extra_paths(snapshot, set(baseline))


def replay_command(snapshot, forwarded, accepted_review_test=False, accepted_integration_test=False,
                   accepted_verify=False):
    require(sum((accepted_review_test, accepted_integration_test, accepted_verify)) <= 1,
            'Select one accepted test route')
    require(not (accepted_review_test or accepted_integration_test or accepted_verify) or not forwarded,
            'Accepted test cannot replace a historical replay')
    filename = ('verify.py' if accepted_verify else 'test_review.py' if accepted_review_test else
                'test_integration.py' if accepted_integration_test else 'integration.py')
    return [sys.executable, '-B', str(Path(snapshot) / PREVIOUS / filename), *forwarded]


def refresh_publication(root=ROOT):
    """Seal already reviewed bytes; never rewrite an inherited expectation."""
    global CONTRACT_SHA256
    baseline = entries()
    successors = {}
    for path, (mode, digest) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, root)
        elif blob(raw) != digest:
            require(path in ALLOWED, 'Unreviewed existing file changed: ' + path)
            reason = ('Fresh Para 15 Arabic/Hindi correction and exact owners' if path in SOURCE_PATHS | GENERATED_PATHS else
                      'Fresh Para 15 publication metadata' if path in {BUILDER, MANIFEST, RUNTIME_MANIFEST, PROGRESS} else
                      'Preserve accepted native cases and add exact fresh Para 15 expectations' if path == NATIVE else
                      'Record every new native input without changing runner controls' if path in {RUNNER, PARALLEL_TEST} else
                      'Run live Para 15 checks and unchanged accepted publication with all historical routes')
            successors[path] = {'before': sha(original(path)), 'beforeGitBlob': digest,
                                'after': sha(raw), 'afterGitBlob': blob(raw), 'reason': reason}
    require(REQUIRED <= set(successors), 'Required reviewed publication successors are missing')
    added = {}
    for path in sorted((Path(root) / DIRECTORY).rglob('*')):
        if path.is_dir():
            require(not path.is_symlink(), 'Redirected new review directory')
            continue
        relative = path.relative_to(root).as_posix()
        if '__pycache__' in path.parts or relative == CONTRACT:
            continue
        require(relative not in baseline, 'New evidence replaces accepted history')
        raw = safe_bytes(root, relative, '100644')
        added[relative] = sha(normalized_control(raw) if relative == SELF else raw)
    helper = accepted_helper(root)
    helper.verify_extra_paths(Path(root), set(baseline) | set(added) | {CONTRACT})
    verify_scoped_rows(root)
    verify_metadata(helper, root)
    verify_native_preservation(helper, root)
    verify_input_recording(root)
    verify_progress(root)
    verify_workflow(root)
    run_live_semantics(root)
    receipt = {'schema': 1, 'baseline': BASELINE, 'tree': BASELINE_TREE, 'edition': EDITION,
               'successors': successors, 'addedFiles': added}
    raw = (json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    (Path(root) / CONTRACT).write_bytes(raw)
    digest = sha(raw)
    control = normalized_control(safe_bytes(root, SELF)).replace(
        b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", b"CONTRACT_SHA256 = '" + digest.encode() + b"'")
    (Path(root) / SELF).write_bytes(control)
    CONTRACT_SHA256 = digest
    return verify(root, semantics=False)


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--para15-fresh-baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para15-fresh-baseline')
    parser.add_argument('--accepted-review-test', action='store_true')
    parser.add_argument('--accepted-integration-test', action='store_true')
    parser.add_argument('--accepted-verify', action='store_true')
    parser.add_argument('--refresh-publication', action='store_true')
    args, forwarded = parser.parse_known_args(argv)
    accepted_test = args.accepted_review_test or args.accepted_integration_test or args.accepted_verify
    require(sum((args.accepted_review_test, args.accepted_integration_test, args.accepted_verify)) <= 1,
            'Select one accepted test route')
    require(not args.current_only or not (forwarded or accepted_test), 'Current-only cannot skip a requested replay')
    require(not accepted_test or not forwarded, 'Accepted test cannot replace a historical replay')
    require(not args.refresh_publication or not (forwarded or args.current_only or accepted_test),
            'Publication refresh cannot replace a requested verification route')
    return args, forwarded


def main():
    args, forwarded = parse_arguments()
    if args.refresh_publication:
        result = refresh_publication()
        result['publicationRefreshed'] = CONTRACT_SHA256
    else:
        result = verify()
        if not args.current_only:
            authenticate_snapshot(args.para15_fresh_baseline_snapshot)
            try:
                subprocess.run(replay_command(args.para15_fresh_baseline_snapshot, forwarded,
                                              args.accepted_review_test, args.accepted_integration_test,
                                              args.accepted_verify),
                               cwd=args.para15_fresh_baseline_snapshot, env=clean_environment(), check=True)
            finally:
                authenticate_snapshot(args.para15_fresh_baseline_snapshot)
                verify()
            result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
