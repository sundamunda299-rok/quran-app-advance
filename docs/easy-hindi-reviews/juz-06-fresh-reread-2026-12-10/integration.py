#!/usr/bin/env python3
"""Authenticate the Para 6 successor and replay the exact accepted parent.

The fresh semantic verifier checks the live Para 6 rows. Unchanged adjacent
Para 5/7 semantic checks remain live too. Historical publication guards run in
a separately authenticated clone of their accepted parent, with their complete
original arguments and evidence. No archived receipt is rewritten or bypassed.
"""
from __future__ import annotations

import argparse
import ast
from functools import lru_cache
import gzip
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
BASELINE = 'c83ce2e6da8cac3f3982211cea2a14fb8cf67980'
BASELINE_TREE = '0fb78d0fd06786b1e47566348c5d6119a1cf0849'
BASELINE_FILE_COUNT = 3889
EDITION = '1.3.94'
PREVIOUS = 'docs/easy-hindi-reviews/juz-07-reread-2026-12-09'
PARA_FIVE = 'docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
NATIVE_SUCCESSORS = DIRECTORY + '/native-code-successors.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = '063233cf022239674ba1556a087ee3fe9b29b2134790be06b8de1355767d4181'
SURAHS = (4, 5)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS,
                                    WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_ADDITIONS = {
    'juzSixFreshLiteralTargetsAtBothWidths',
    'juzSixFreshReverseTargetsAtBothWidthsAndLayouts',
    'juzSixFreshIndividualWordCardsAtBothWidths',
    'juzSixFreshPublishedCardsMatchActualAndroidRuntime',
}
NATIVE_ACCEPTED_COUNT = 317
NATIVE_ALLOWED_TEST_SUCCESSORS = {
    'productionTapsForEveryJuzSixWord',
    'reviewedJuzSixLiteralTargetsKeepCompleteContext',
    'juzSixReviewedBaseMeaningsAndNotesStayVisible',
    'juzFiveToTenRereadSuppliedWordsRemainNeutral',
}
NATIVE_ALLOWED_HELPER_SUCCESSORS = {
    'reviewedCases', 'verifyTraversal', 'verifyHindiTouches',
    'verifyExplicitReverseTouches', 'verifyReviewedReverseTargets', 'verifyReviewedWordMeanings',
}
NATIVE_NEW_HELPERS = {'applyParaSixFreshFixtureTransitions', 'attachJuzSixArabic'}
NATIVE_INPUT_ADDITIONS = (
    DIRECTORY + '/native-fixture-transitions.json',
    'source-vault/easy-hindi/surah-004.json',
    'source-vault/easy-hindi/surah-005.json',
    'data/easy-hindi/004.json',
    'data/easy-hindi/005.json',
)
META_FIELD = 'paraSixFreshReview'
STATUS = 'JUZ_06_FRESH_TWO_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_OWNERS_AND_CARD_PARITY_COMPLETED'
PARENT_SCRIPTS = tuple(PARA_FIVE + '/' + name for name in ('verify_content.py', 'test_content.py')) + \
    tuple(PREVIOUS + '/' + name for name in ('verify.py', 'test_review.py', 'verify_preservation.py',
                                            'test_preservation.py', 'test_integration.py'))
CURRENT_TESTS = ('verify.py', 'test_integration.py')
PARENT_GATE_ROUTES = 35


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
            'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def environment():
    value = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        value.pop(name, None)
    return value


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments], env=environment())


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted parent tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected parent entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted parent file inventory changed')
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
    helper = module('para6_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 4 and 148 <= ayah <= 176 or surah == 5 and 1 <= ayah <= 81


def indexed_rows(raw, path):
    value = read_json(raw)
    if path.startswith('app/'):
        require(isinstance(value, dict) and isinstance(value.get('verses'), dict),
                'Compact runtime inventory differs: ' + path)
        number = int(Path(path).stem)
        return {f'{number}:{key}': row for key, row in value['verses'].items()}, \
            {key: item for key, item in value.items() if key != 'verses'}
    require(isinstance(value, list), 'Source/export row format differs: ' + path)
    result = {row['ref']: row for row in value}
    require(len(result) == len(value), 'Duplicate ayah: ' + path)
    return result, None


def source_lines(raw):
    result = {}
    for line in raw.splitlines(keepends=True):
        item = line.strip().rstrip(b',')
        if item.startswith(b'{"ref":'):
            row = read_json(item)
            require(row['ref'] not in result, 'Duplicate authored source line')
            result[row['ref']] = line
    return result


def verify_scope(root=ROOT):
    checked, preserved, source_bytes = 0, 0, 0
    for path in sorted(SOURCES | GENERATED):
        before, old_meta = indexed_rows(original(path), path)
        current_raw = safe_bytes(root, path)
        after, new_meta = indexed_rows(current_raw, path)
        require(list(before) == list(after) and old_meta == new_meta,
                'Surah/ayah inventory changed: ' + path)
        for ref, old in before.items():
            if in_scope(ref):
                checked += 1
            else:
                require(after[ref] == old, 'Out-of-scope ayah changed: ' + ref + ' in ' + path)
                preserved += 1
        if path in SOURCES:
            old_lines, new_lines = source_lines(original(path)), source_lines(current_raw)
            require(list(old_lines) == list(new_lines) == list(before),
                    'Authored source line inventory changed: ' + path)
            for ref in before:
                if not in_scope(ref):
                    require(old_lines[ref] == new_lines[ref], 'Out-of-scope source bytes changed: ' + ref)
                    source_bytes += 1
    require((checked, preserved, source_bytes) == (110 * 3, 186 * 3, 186),
            'Para 6 exact scope inventory differs')
    return {'reviewedAyahsPerLayer': 110, 'layers': 3, 'preservedOtherRows': preserved,
            'preservedAuthoredRowBytes': source_bytes}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', META_FIELD}
    require(set(after) == set(before) | {META_FIELD}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after[META_FIELD]['edition'] == EDITION, 'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, STATUS)
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    expected_scope = {'date': '2026-12-10', 'firstRef': '4:148', 'lastRef': '5:81',
                      'ayahCount': 110, 'wordCount': 2503, 'openingWordCount': 4,
                      'automatedSemanticReadingUsed': False,
                      'runtimeExportCardParity': 'ALL_2503_BASE_CONTEXT_AND_NOTE_TRIPLETS'}
    require(all(after[META_FIELD].get(key) == value for key, value in expected_scope.items()),
            'Fresh Para 6 scope/card metadata differs')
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
    for key in set(old_values) | set(new_values):
        if key not in changed_keys:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)
        else:
            require(ast.literal_eval(new_values[key]) == after[key], 'Builder/current metadata differs: ' + key)


def java_helper_body(raw, name):
    accepted = module('para6_accepted_native_parser', ROOT / PREVIOUS / 'integration.py')
    return accepted.java_helper_body(raw, name)


def verify_native(helper, root=ROOT):
    before_raw, after_raw = original(NATIVE), safe_bytes(root, NATIVE)
    old, _ = helper.native_methods(before_raw)
    new, _ = helper.native_methods(after_raw)
    require(len(old) == NATIVE_ACCEPTED_COUNT and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the four Para 6 additions')
    record = read_json(safe_bytes(root, NATIVE_SUCCESSORS))
    require(set(record) == {'schema', 'baseline', 'path', 'beforeSha256', 'afterSha256',
                            'replacements', 'addedTests', 'addedHelpers'}
            and record['baseline'] == BASELINE and record['schema'] == 1 and record['path'] == NATIVE
            and record['addedTests'] == sorted(NATIVE_ADDITIONS)
            and set(record['addedHelpers']) == NATIVE_NEW_HELPERS,
            'Native successor evidence identity changed')
    seen, test_changes, helper_changes = set(), set(), set()
    for entry in record['replacements']:
        require(set(entry) == {'kind', 'name', 'before', 'after', 'reason'}
                and entry['kind'] in ('test', 'helper') and entry['name']
                and entry['before'] and entry['after'] and entry['before'] != entry['after']
                and entry['reason'].strip(), 'Invalid exact native successor')
        identity = entry['kind'], entry['name']
        require(identity not in seen, 'Duplicate exact native successor')
        seen.add(identity)
        allowed = NATIVE_ALLOWED_TEST_SUCCESSORS if entry['kind'] == 'test' else NATIVE_ALLOWED_HELPER_SUCCESSORS
        require(entry['name'] in allowed, 'Native successor escaped Para 6 scope: ' + entry['name'])
        before = old[entry['name']] if entry['kind'] == 'test' else java_helper_body(before_raw, entry['name'])
        after = new[entry['name']] if entry['kind'] == 'test' else java_helper_body(after_raw, entry['name'])
        require(before == entry['before'] and after == entry['after'],
                'Retained native body changed beyond its exact successor: ' + entry['name'])
        (test_changes if entry['kind'] == 'test' else helper_changes).add(entry['name'])
    for name, body in old.items():
        if name not in test_changes:
            require(new[name] == body, 'An accepted native test body changed: ' + name)
    for name in NATIVE_ALLOWED_HELPER_SUCCESSORS:
        if name not in helper_changes:
            require(java_helper_body(before_raw, name) == java_helper_body(after_raw, name),
                    'Unrecorded native helper successor: ' + name)
    require(record['beforeSha256'] == sha(before_raw) and record['afterSha256'] == sha(after_raw),
            'Native successor evidence does not name the exact complete files')
    for name in NATIVE_NEW_HELPERS:
        require(record['addedHelpers'][name] == java_helper_body(after_raw, name),
                'New native transition helper changed: ' + name)
    return {'preservedMethods': len(old), 'currentMethods': len(new),
            'exactSuccessors': len(record['replacements'])}


def remove_input_additions(tree, function, variable):
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function]
    require(len(functions) == 1, 'Native input function changed')
    assignments = [n for n in ast.walk(functions[0]) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == variable for t in n.targets)]
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Set),
            'Native runner input inventory changed')
    values = assignments[0].value.elts
    for path in NATIVE_INPUT_ADDITIONS:
        expected = ast.dump(ast.parse(f'Path({path!r})', mode='eval').body)
        matches = [i for i, item in enumerate(values) if ast.dump(item) == expected]
        require(len(matches) == 1, 'Native runner omitted a required review input: ' + path)
        values.pop(matches[0])


def verify_runner_scope(root=ROOT):
    old_tree, new_tree = ast.parse(original(NATIVE_RUNNER)), ast.parse(safe_bytes(root, NATIVE_RUNNER))
    remove_input_additions(new_tree, 'input_hashes', 'paths')
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Native runner changed beyond the reviewed input additions')
    old, current = original(PARALLEL_TESTS), safe_bytes(root, PARALLEL_TESTS)
    for path in NATIVE_INPUT_ADDITIONS:
        line = f"                         '{path}',\n".encode()
        require(path.encode() not in old and current.count(line) == 1,
                'Parallel reader omitted/duplicated a review input: ' + path)
        current = current.replace(line, b'', 1)
    require(current == old, 'Parallel reader test changed beyond the reviewed input additions')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare exact accepted parent before the Para 6 reread
        run: |
          set -euo pipefail
          git fetch --no-tags --depth=1 origin {BASELINE}
          python3 {DIRECTORY}/integration.py --para6-prepare-parent "$RUNNER_TEMP/accepted-para6-parent"
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == PARENT_GATE_ROUTES, 'Accepted parent gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    for path in PARENT_SCRIPTS:
        before = f'          python3 {path}\n'
        require(text.count(before) == 1, 'Accepted direct parent route differs: ' + path)
        text = text.replace(before, f'          python3 {DIRECTORY}/integration.py --para6-parent-script {path}\n', 1)
    anchor = f'          python3 {DIRECTORY}/integration.py --para6-parent-script {PREVIOUS}/test_integration.py\n'
    require(text.count(anchor) == 1, 'Accepted parent-control route differs')
    text = text.replace(anchor, anchor + ''.join(f'          python3 {DIRECTORY}/{name}\n'
                                               for name in CURRENT_TESTS), 1)
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact accepted-command preservation and Para 6 replay routing')


def verify_adjacent_live(root=ROOT):
    """Retain live semantics while the superseded whole-file pins replay at parent.

    These unchanged functions validate every Para 5/7 row, cards and literal
    expectations. Exact parent-byte/scope checks separately preserve their
    historical reading evidence. No fresh reading credit is claimed for them.
    """
    root = Path(root)
    five = module('para6_retained_para5_semantics', root / PARA_FIVE / 'verify_content.py')
    build, validator = five.helpers(root)
    canonical = validator.canonical_words(root)
    five_counts = five.validate_layers(five.load_layers(root), canonical, build, validator)
    seven = module('para6_retained_para7_semantics', root / PREVIOUS / 'verify.py')
    layers, helper = seven.load(root), seven.helpers(root)
    for ref in seven.refs():
        s, a = map(int, ref.split(':'))
        validator.check_row(layers[s][0][a - 1], canonical)
    views, seven_counts = seven.content_checks(layers, canonical, helper)
    seven_fixtures = seven.fixture_checks(root, layers, views, helper)
    return {'para5': five_counts, 'para7': seven_counts, 'para7Fixtures': seven_fixtures,
            'freshReadingCreditForAdjacentRows': 0}


def verify_parent_receipt(root=ROOT):
    record = read_json(safe_bytes(root, DIRECTORY + '/parent-replay-results.json'))
    require(set(record) == {'schema', 'reviewDate', 'acceptedParentCommit', 'acceptedParentTree',
                            'authenticatedParentFileCount', 'parentAuthenticatedBeforeAndAfter',
                            'status', 'unchangedControlTests', 'freshParaSixSemanticReadingCredit', 'runs'}
            and (record['schema'], record['reviewDate'], record['acceptedParentCommit'], record['acceptedParentTree'],
                 record['authenticatedParentFileCount'], record['parentAuthenticatedBeforeAndAfter'],
                 record['status'], record['unchangedControlTests'], record['freshParaSixSemanticReadingCredit'])
            == (1, '2026-12-10', BASELINE, BASELINE_TREE, BASELINE_FILE_COUNT, True, 'PASS', 67, 0),
            'Parent replay receipt identity changed')
    expected = {
        'parent-publication': [PREVIOUS + '/integration.py', '--para7-current-only'],
        'para5-content': [PARA_FIVE + '/verify_content.py'],
        'para5-content-controls': [PARA_FIVE + '/test_content.py'],
        'para7-content': [PREVIOUS + '/verify.py'],
        'para7-content-controls': [PREVIOUS + '/test_review.py'],
        'para7-preservation': [PREVIOUS + '/verify_preservation.py'],
        'para7-preservation-controls': [PREVIOUS + '/test_preservation.py'],
        'para7-integration-controls': [PREVIOUS + '/test_integration.py'],
    }
    controls = {'para5-content-controls': 10, 'para7-content-controls': 12,
                'para7-preservation-controls': 14, 'para7-integration-controls': 31}
    require(len(record['runs']) == len(expected) and {run['name'] for run in record['runs']} == set(expected),
            'Parent replay route inventory changed')
    for run in record['runs']:
        require(set(run) == {'name', 'command', 'exitCode', 'seconds', 'logFile', 'logSha256'}
                and run['command'] == ['python', '-B', *expected[run['name']]] and run['exitCode'] == 0
                and isinstance(run['seconds'], (int, float)) and run['seconds'] >= 0
                and run['logFile'] == 'parent-replay-' + run['name'] + '.log.gz',
                'Parent replay command/result changed')
        raw = safe_bytes(root, DIRECTORY + '/' + run['logFile'])
        require(sha(raw) == run['logSha256'], 'Parent replay log changed')
        text = gzip.decompress(raw).decode()
        if run['name'] in controls:
            require(re.search(r'\bRan ' + str(controls[run['name']]) + r' tests in [^\n]+\n\nOK\s*$', text),
                    'Parent replay control outcome differs')
    return {'acceptedParentGates': len(expected), 'unchangedControls': sum(controls.values()),
            'freshParaSixSemanticReadingCredit': 0}


def verify_current(root=ROOT):
    root = Path(root).resolve()
    helper = module('para6_current_helpers', root / HELPER)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    native = verify_native(helper, root)
    verify_runner_scope(root)
    verify_workflow(root)
    parent_receipt = verify_parent_receipt(root)
    adjacent = verify_adjacent_live(root)
    audit = module('para6_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root)
    require(isinstance(audit, dict) and not audit.get('errors')
            and audit.get('status', 'PASS') in ('passed', 'PASS'),
            'Current Para 6 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    return {'scope': scope, 'nativeInventory': native, 'semanticAudit': audit, 'adjacentLive': adjacent,
            'parentReplayEvidence': parent_receipt}


def verify(root=ROOT):
    receipt = load_contract(root)
    _, count = verify_files(receipt, root)
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            **verify_current(root)}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and not snapshot.is_relative_to(ROOT)
            and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs a separate checkout')
    require((snapshot / '.git').is_dir() and not (snapshot / '.git').is_symlink(),
            'Accepted replay needs a standalone clone')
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
    helper = module('para6_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def prepare_parent(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and not snapshot.is_relative_to(ROOT), 'Parent clone must be outside the live checkout')
    require(not snapshot.exists() or snapshot.is_dir() and not any(snapshot.iterdir()),
            'Parent clone destination must be absent or empty')
    entries()
    git('clone', '--shared', '--no-checkout', str(ROOT), str(snapshot))
    git('checkout', '--detach', BASELINE, root=snapshot)
    authenticate_snapshot(snapshot)
    return {'status': 'PASS', 'parentSnapshot': str(snapshot), 'baseline': BASELINE, 'tree': BASELINE_TREE}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--para6-current-only', action='store_true')
    parser.add_argument('--para6-prepare-parent', type=Path)
    parser.add_argument('--para6-parent-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para6-parent')
    parser.add_argument('--para6-parent-script', choices=PARENT_SCRIPTS)
    args, forwarded = parser.parse_known_args()
    require(not args.para6_current_only or not (forwarded or args.para6_parent_script or args.para6_prepare_parent),
            'Current-only cannot skip a requested replay')
    require(not args.para6_parent_script or not (forwarded or args.para6_prepare_parent),
            'Accepted script cannot replace a historical replay')
    if args.para6_prepare_parent:
        require(not forwarded, 'Parent preparation cannot consume replay arguments')
        result = prepare_parent(args.para6_prepare_parent)
    else:
        result = verify()
        if not args.para6_current_only:
            snapshot = args.para6_parent_snapshot.resolve()
            authenticate_snapshot(snapshot)
            command = [sys.executable, '-B', str(snapshot / (args.para6_parent_script or PREVIOUS + '/integration.py')),
                       *forwarded]
            try:
                subprocess.run(command, cwd=snapshot, env=environment(), check=True)
            finally:
                try:
                    authenticate_snapshot(snapshot)
                finally:
                    verify()
            result['acceptedParentReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
