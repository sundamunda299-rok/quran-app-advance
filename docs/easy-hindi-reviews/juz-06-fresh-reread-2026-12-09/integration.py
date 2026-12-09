#!/usr/bin/env python3
"""Authenticate Para 6, preserve other rows, and replay accepted checks unchanged.

The exact accepted Para 5 main checkout remains the authority for inherited publication
checks. The complete native suite and the new Para 6 semantic checks run on the
live successor. A sealed, independently reviewed receipt fixes every permitted
file transition; verification never derives expected hashes from the candidate.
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
BASELINE = '1f8e215ace453f1726da3cd7a26d82cb77c87a81'
BASELINE_TREE = 'a3e8b11ae27e7fbc0c8c1612bc3573560e73e93d'
BASELINE_FILE_COUNT = 3730
EDITION = '1.3.93'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
PREVIOUS = 'docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09'
PARA8 = 'docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09'
INITIAL_PARA6 = '6bfc0d570d558955474b2d05e7ef0ba879d7fe34'
INITIAL_PARA6_TREE = '2bcc17869ff35818ae7f57a11075aa0568b1f85f'
PUBLISHED_PARA6 = '2604741b7145d67af3ce1a667d7f7ac8a923f3b1'
PUBLISHED_PARA6_TREE = '24698d56f27de3cdf6719934c6f87b865c0ffd9e'
CONTENT_CHECKPOINT = 'd8a7de1a801ed62b91bf017c7f9bd28d695a77e4'
CONTENT_CHECKPOINT_TREE = '650639d537bacf3236519fdf98d96b38b1e6c3ee'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
# Seal only after the lead reviews the final data, fixtures, controls and native diff.
CONTRACT_SHA256 = '4abdbea561db206baff600fbdf3b2c2d3d79967120f06aa5f3d479b5e3af867b'
SURAHS = (4, 5)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS, WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_INPUT_ADDITIONS = (
    'data/easy-hindi/004.json', 'source-vault/easy-hindi/surah-004.json',
    'data/easy-hindi/005.json', 'source-vault/easy-hindi/surah-005.json',
    DIRECTORY + '/native-fixture-transitions.json',
)
NATIVE_ADDITIONS = {
    'juzSixFreshRereadLiteralTargetsAtBothWidths',
    'juzSixFreshRereadReverseTargetsAtBothWidthsAndLayouts',
    'juzSixFreshRereadWordCardsAtBothWidths',
    'juzSixFreshRereadRuntimeCardParity',
}
NATIVE_TRANSITIONS = {
    'reviewedJuzSixLiteralTargetsKeepCompleteContext',
    'juzSixReviewedBaseMeaningsAndNotesStayVisible',
}
METADATA_KEY = 'paraSixFreshReread'
STATUS = 'JUZ_06_FRESH_ARABIC_HINDI_REREADING_WITH_PRECISE_WORD_CARDS_AND_SHARED_OWNERS_COMPLETED'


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
    require(target.is_file() and not target.is_symlink() and all(not p.is_symlink() for p in target.parents),
            'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def clean_environment():
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    return environment


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args], env=clean_environment())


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
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256, 'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles', 'native'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after']), 'Successor lacks its exact predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'], 'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') and re.fullmatch('[0-9a-f]{64}', digest)
                for path, digest in receipt['addedFiles'].items()), 'Review evidence escaped its directory')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))), 'Review control changed')
    native = receipt['native']
    require(set(native) == {'methodTransitions', 'helpers'} and set(native['methodTransitions']) == NATIVE_TRANSITIONS,
            'Native transition scope changed')
    for item in [native['helpers'], *native['methodTransitions'].values()]:
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and all(re.fullmatch('[0-9a-f]{64}', item[k]) for k in ('before', 'after'))
                and item['before'] != item['after'], 'Native transition is not explicitly reviewed')
    return receipt


def verify_content_manifest(raw, root):
    # Retain the accepted SQLite host-serialization exception, tied to actual bytes.
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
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


def verify_scope(root=ROOT):
    preserved = reviewed = 0
    for path in sorted(SOURCES | GENERATED):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/src/main/assets/'):
            require(set(after) == set(before) and {k: v for k, v in after.items() if k != 'verses'}
                    == {k: v for k, v in before.items() if k != 'verses'}, 'Compact metadata changed: ' + path)
            require(list(after['verses']) == list(before['verses']), 'Compact verse inventory changed: ' + path)
            pairs = [(f"{before['surah']}:{a}", old, after['verses'][a]) for a, old in before['verses'].items()]
        else:
            require([v['ref'] for v in before] == [v['ref'] for v in after], 'Verse inventory changed: ' + path)
            pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
        for ref, old, new in pairs:
            if in_scope(ref):
                reviewed += 1
            else:
                require(new == old, 'Out-of-scope ayah changed: ' + path + ':' + ref)
                preserved += 1
    require((reviewed, preserved) == (110 * 3, 186 * 3), 'Para 6 three-layer coverage changed')
    return {'reviewedLayerRows': reviewed, 'preservedNeighbourLayerRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', METADATA_KEY}
    require(set(after) == set(before) | {METADATA_KEY}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after[METADATA_KEY]['edition'] == EDITION, 'Review edition differs')
    require({k: after[METADATA_KEY][k] for k in ('firstRef', 'lastRef', 'ayahCount', 'wordCount', 'openingWordCount')}
            == {'firstRef': '4:148', 'lastRef': '5:81', 'ayahCount': 110, 'wordCount': 2503, 'openingWordCount': 4},
            'Para 6 metadata boundaries differ')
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
                            alignmentGroups=sum(len(c['links']) for r in runtime['verses'].values() for c in r['clauses']))
        require(new == expected, 'Unrelated manifest surah data changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder logic changed outside metadata')
    require(set(new_values) == set(old_values) | {METADATA_KEY}, 'Builder metadata inventory changed')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Unrelated builder metadata changed: ' + key)


def verify_native(helper, receipt, root=ROOT):
    old, before_helpers = helper.native_methods(original(NATIVE))
    new, after_helpers = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 313 and set(new) == set(old) | NATIVE_ADDITIONS, 'Native test inventory changed')
    for name, body in old.items():
        if name in NATIVE_TRANSITIONS:
            transition = receipt['native']['methodTransitions'][name]
            require(sha(body.encode()) == transition['before'] and sha(new[name].encode()) == transition['after'],
                    'Reviewed native method transition differs: ' + name)
        else:
            require(new[name] == body, 'An accepted native test body changed: ' + name)
    require((before_helpers, after_helpers) == tuple(receipt['native']['helpers'][k] for k in ('before', 'after')),
            'Native helpers changed beyond the reviewed transition')
    return len(old), len(new)


def verify_runner_scope(root=ROOT):
    old_tree, new_tree = ast.parse(original(NATIVE_RUNNER)), ast.parse(safe_bytes(root, NATIVE_RUNNER))
    functions = [n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'input_hashes']
    require(len(functions) == 1, 'Native runner input function changed')
    assignments = [n for n in functions[0].body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'paths' for t in n.targets)]
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Set), 'Native runner input inventory changed')
    values = assignments[0].value.elts
    for path in NATIVE_INPUT_ADDITIONS:
        addition = ast.dump(ast.parse(f"Path('{path}')", mode='eval').body)
        matches = [i for i, item in enumerate(values) if ast.dump(item) == addition]
        require(len(matches) == 1, 'Native runner omitted a required review input: ' + path)
        values.pop(matches[0])
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Native runner changed beyond the five reviewed inputs')


def verify_parallel_reader_scope(root=ROOT):
    old_tree, new_tree = ast.parse(original(PARALLEL_TESTS)), ast.parse(safe_bytes(root, PARALLEL_TESTS))
    matches = [n for n in ast.walk(new_tree) if isinstance(n, ast.List)
               and any(isinstance(v, ast.Constant) and v.value == 'source-vault/tanzil/quran-uthmani.txt' for v in n.elts)]
    require(len(matches) == 1, 'Parallel reader setup inventory changed')
    for path in NATIVE_INPUT_ADDITIONS:
        values = [n for n in matches[0].elts if isinstance(n, ast.Constant) and n.value == path]
        require(len(values) == 1, 'Parallel fixture omitted a new reader input: ' + path)
        matches[0].elts.remove(values[0])
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Parallel reader test changed beyond the five input fixtures')


def history_preparation():
    # Each object is fetched explicitly: a shallow fetch of a merge does not
    # supply the parent trees needed by content or preservation verification.
    pins = (
        ('5d376b0c7badfb3937517aa85a1144480b0c1f09', '9a2fb64db9579e083fdd152a6e05fb85f8f8240f'),
        (INITIAL_PARA6, INITIAL_PARA6_TREE),
        (PUBLISHED_PARA6, PUBLISHED_PARA6_TREE),
        (BASELINE, BASELINE_TREE),
        (CONTENT_CHECKPOINT, CONTENT_CHECKPOINT_TREE),
    )
    return ''.join(f'          git fetch --no-tags --depth=1 origin {commit}\n'
                   f'          test "$(git rev-parse \'{commit}^{{tree}}\')" = {tree}\n'
                   for commit, tree in pins)


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare exact accepted main before the Para 6 reread
        run: |
          set -euo pipefail
{history_preparation()}\
          accepted={BASELINE}
          snapshot="$RUNNER_TEMP/accepted-para6-main5-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          python3 {DIRECTORY}/integration.py --authenticate-snapshot "$snapshot"
'''
    # Preserve every inherited shell command, argument and order. Only its cwd
    # changes to its exact predecessor; live verification has a separate step.
    for name in ('Rebuild and verify all evidence with networking disabled', 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        start = text.index(anchor)
        body = text.index("          bash -euo pipefail <<'OFFLINE'\n", start) + len("          bash -euo pipefail <<'OFFLINE'\n")
        end = text.index('          OFFLINE\n', body)
        before = f'''          # Preserve this entire accepted command block in the exact baseline.
          current_repo="$PWD"
          python3 {DIRECTORY}/integration.py --authenticate-snapshot "$RUNNER_TEMP/accepted-para6-main5-baseline"
          cd "$RUNNER_TEMP/accepted-para6-main5-baseline"
'''
        after = f'''          cd "$current_repo"
          python3 {DIRECTORY}/integration.py --authenticate-snapshot "$RUNNER_TEMP/accepted-para6-main5-baseline"
'''
        text = text[:body] + before + text[body:end] + after + text[end:]
        text = text.replace(anchor, preparation + anchor, 1)
    # The native runner still discovers and executes the complete LIVE suite.
    anchor = '      - name: Run the API 35 reader test suite\n'
    require(text.count(anchor) == 1, 'Complete native job missing')
    native_preparation = f'''      - name: Authenticate the Para 6 predecessor for live native checks
        run: |
          set -euo pipefail
{history_preparation()}\
          python3 {DIRECTORY}/integration.py
'''
    text = text.replace(anchor, native_preparation + anchor, 1)
    anchor = '            --maven-arg="-Drobolectric.dependency.dir=$work/sdk"\n'
    require(text.count(anchor) == 1, 'Complete native suite command changed')
    text = text.replace(anchor, anchor + f'          python3 {DIRECTORY}/integration.py\n', 1)
    live_step = f'''      - name: Rebuild and verify live Para 6 content with networking disabled
        run: |
          set -euo pipefail
          sudo unshare --net -- setpriv \\
            --reuid="$(id -u)" --regid="$(id -g)" --init-groups -- \\
            env PATH="$PATH" JAVA_HOME="$JAVA_HOME" HOME="$HOME" \\
            ANDROID_HOME="${{ANDROID_HOME:-}}" RUNNER_TEMP="$RUNNER_TEMP" \\
            bash -euo pipefail <<'PARA6'
          python3 {DIRECTORY}/integration.py
          python3 tools/build_content.py
          python3 {DIRECTORY}/verify.py --json
          python3 {PARA8}/verify_taps.py --preserve-from {CONTENT_CHECKPOINT}
          python3 {DIRECTORY}/test_review.py
          python3 {DIRECTORY}/test_integration.py
          python3 tools/validate_easy_hindi.py
          python3 tools/test_easy_hindi_validation.py
          git diff --exit-code HEAD -- source-vault/easy-hindi data/easy-hindi app/src/main/assets/easy-hindi app/src/main/assets/fatiha-hindi.json
          python3 tools/prepare_open_hadith_data.py
          python3 tools/build_hadith.py --source build/generated/hadith-source
          ANDROID_JAR="${{ANDROID_HOME:-}}/platforms/android-35/android.jar"
          AAPT2="${{ANDROID_HOME:-}}/build-tools/35.0.0/aapt2"
          if [[ -f "$ANDROID_JAR" && -x "$AAPT2" ]]; then
            python3 tools/check.py --android-jar "$ANDROID_JAR" --aapt2 "$AAPT2"
          else
            python3 tools/check.py
          fi
          python3 tools/check_hadith.py
          python3 tools/check_hadith_runtime.py --dependencies "$RUNNER_TEMP/hadith-host-search"
          python3 {DIRECTORY}/integration.py
          PARA6
'''
    anchor = '      - name: Verify Android debug and release packaging and lint\n'
    require(text.count(anchor) == 1, 'Current Android packaging job differs')
    return text.replace(anchor, live_step + anchor, 1).encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs from exact historical replay and full live gates')



def authenticated_layer(raw, path):
    data = read_json(raw)
    if path.startswith('app/src/main/assets/'):
        metadata = {key: value for key, value in data.items() if key != 'verses'}
        return metadata, {f"{data['surah']}:{key}": value for key, value in data['verses'].items()}
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Duplicate content checkpoint row: ' + path)
    return None, rows


def authored_row_bytes(raw):
    rows = {}
    for line in raw.splitlines(keepends=True):
        item = line.strip().rstrip(b',')
        if item.startswith(b'{"ref":'):
            ref = read_json(item)['ref']
            require(ref not in rows, 'Duplicate authored checkpoint row: ' + ref)
            rows[ref] = line
    return rows


def authenticate_content_checkpoint(root=ROOT):
    """Authenticate the independently reviewed union without using current data.

    The immutable checkpoint has the accepted main tree except for exactly six
    content files. Every row in those files is derived from one of its two
    immutable parents: published Para 6 inside the scope, accepted main outside.
    Its metadata and production code remain the accepted main bytes. This is a
    preservation reference, not the candidate publication or a skipped guard.
    """
    require(CONTENT_CHECKPOINT != '0' * 40
            and git('rev-parse', CONTENT_CHECKPOINT + '^{tree}', root=root).decode().strip() == CONTENT_CHECKPOINT_TREE,
            'Reviewed content checkpoint tree changed')
    require(git('rev-parse', PUBLISHED_PARA6 + '^{tree}', root=root).decode().strip() == PUBLISHED_PARA6_TREE,
            'Published Para 6 parent tree changed')
    header = git('cat-file', '-p', CONTENT_CHECKPOINT, root=root).split(b'\n\n', 1)[0]
    parents = [line.removeprefix(b'parent ').decode() for line in header.splitlines() if line.startswith(b'parent ')]
    require(parents == [BASELINE, PUBLISHED_PARA6], 'Content checkpoint parent lineage changed')
    checkpoint = {}
    for record in git('ls-tree', '-r', '-z', CONTENT_CHECKPOINT, root=root).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected checkpoint entry')
            checkpoint[path.decode()] = (mode, digest)
    baseline = entries()
    require(set(checkpoint) == set(baseline), 'Content checkpoint file inventory changed')
    require({path for path in checkpoint if checkpoint[path] != baseline[path]} == SOURCES | GENERATED,
            'Content checkpoint changed files outside its six reviewed data files')
    reviewed = preserved = 0
    hashes = {}
    for path in sorted(SOURCES | GENERATED):
        require(checkpoint[path][0] == baseline[path][0], 'Content checkpoint file mode changed: ' + path)
        main_raw = original(path)
        published_raw = git('show', PUBLISHED_PARA6 + ':' + path, root=root)
        checkpoint_raw = git('show', CONTENT_CHECKPOINT + ':' + path, root=root)
        main_meta, main_rows = authenticated_layer(main_raw, path)
        published_meta, published_rows = authenticated_layer(published_raw, path)
        checkpoint_meta, checkpoint_rows = authenticated_layer(checkpoint_raw, path)
        require(main_meta == published_meta == checkpoint_meta, 'Content checkpoint metadata changed: ' + path)
        require(list(main_rows) == list(published_rows) == list(checkpoint_rows),
                'Content checkpoint row inventory changed: ' + path)
        for ref, row in checkpoint_rows.items():
            expected = published_rows[ref] if in_scope(ref) else main_rows[ref]
            require(row == expected, 'Content checkpoint row differs from its reviewed parent: ' + path + ':' + ref)
            if in_scope(ref):
                reviewed += 1
            else:
                preserved += 1
        if path in SOURCES:
            main_lines, published_lines, checkpoint_lines = map(authored_row_bytes,
                                                               (main_raw, published_raw, checkpoint_raw))
            require(list(main_lines) == list(published_lines) == list(checkpoint_lines) == list(main_rows),
                    'Authored checkpoint row layout changed: ' + path)
            require(all(line == (published_lines[ref] if in_scope(ref) else main_lines[ref])
                        for ref, line in checkpoint_lines.items()), 'Authored checkpoint parent row bytes changed: ' + path)
        require(safe_bytes(root, path) == checkpoint_raw, 'Live content differs from the reviewed union: ' + path)
        hashes[path] = sha(checkpoint_raw)
    require((reviewed, preserved) == (330, 558), 'Content checkpoint layer coverage changed')
    return {'commit': CONTENT_CHECKPOINT, 'tree': CONTENT_CHECKPOINT_TREE, 'parents': parents,
            'authenticatedFiles': len(checkpoint), 'reviewedLayerRows': reviewed,
            'preservedLayerRows': preserved, 'contentSha256': hashes}


def verify_retained_para5(root=ROOT):
    """Run every unchanged Para 5 assertion with its reviewed predecessor.

    Initial Para 6 has the original Para 5 baseline rows and the exact current
    Para 6 suffix. Configuring only BASELINE therefore retains the original 26
    delta checks, all 52 outside-scope row/byte checks, and every semantic gate.
    """
    require(git('rev-parse', INITIAL_PARA6 + '^{tree}', root=root).decode().strip() == INITIAL_PARA6_TREE,
            'Initial Para 6 publication tree changed')
    path = PREVIOUS + '/verify_content.py'
    require(safe_bytes(root, path) == original(path), 'Retained Para 5 verifier changed')
    accepted = module('para6_retained_para5_semantics', Path(root) / path)
    require(accepted.BASELINE == '5d376b0c7badfb3937517aa85a1144480b0c1f09', 'Original Para 5 baseline configuration changed')
    accepted.BASELINE = INITIAL_PARA6
    audit = accepted.verify(root=Path(root))
    require(audit.get('status') == 'PASS' and audit['baseline'] == INITIAL_PARA6
            and (audit['ayahCount'], audit['wordCount'], audit['wordCardCount'],
                 audit['outsideScopeAyahCount'], audit['semanticFixtureCount'], audit['continuationCount'])
            == (124, 2579, 2579, 52, 91, 1)
            and tuple(audit[key] for key in ('changedSourceAyahCount', 'changedMainParagraphCount',
                                             'changedSummaryCount', 'changedEffectiveWordCardCount')) == (26, 10, 2, 40),
            'Retained live Para 5 complete verification failed')
    return audit


def verify_retained_para8(root=ROOT):
    """Run every unchanged Para 8 assertion, including all preservation guards."""
    checkpoint = authenticate_content_checkpoint(root)
    accepted = module('para6_retained_para8_semantics', Path(root) / PARA8 / 'verify_taps.py')
    audit = accepted.verify(root=Path(root), baseline=CONTENT_CHECKPOINT)
    require(audit.get('status') == 'passed'
            and audit['totals']['ayahs'] == 142 and audit['totals']['bodyWords'] == 2566
            and audit['totals']['continuedHindiTargets'] == 9,
            'Retained live Para 8 semantic/continuation verification failed')
    return {**{key: audit[key] for key in ('status', 'scope', 'totals', 'fixtureCounts', 'preservation')},
            'authenticatedContentCheckpoint': checkpoint}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, receipt, root)
    verify_runner_scope(root)
    verify_parallel_reader_scope(root)
    verify_workflow(root)
    audit = module('para6_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root)
    require(audit.get('status') == 'PASS', 'Current Para 6 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    five = verify_retained_para5(root)
    retained = verify_retained_para8(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'authenticatedBaselineFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethodIdentities': old_count, 'unchangedNativeMethodBodies': old_count - len(NATIVE_TRANSITIONS),
            'currentNativeMethods': new_count, 'scope': scope, 'semanticAudit': audit,
            'retainedLivePara5': five, 'retainedLivePara8': retained}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE, 'Wrong accepted replay commit')
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    module('para6_snapshot_helpers', snapshot / HELPER).verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--authenticate-snapshot', type=Path)
    args = parser.parse_args()
    result = verify()
    if args.authenticate_snapshot:
        authenticate_snapshot(args.authenticate_snapshot)
        result['acceptedSnapshotAuthentication'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
