#!/usr/bin/env python3
"""Authenticate the scoped Para 4 successor and replay accepted gates unchanged.

Historical tests execute from their exact accepted Git tree. The current tree
retains all native tests and separately checks every new Para 4 row, complete
word card, independently authored selection and unrelated file identity.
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
CONTRACT_SHA256 = '21219d5b5d1250d88c465ea113ec984b11a1444f001e12a124838608ba335d92'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_CONTROLS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
PARA_SIX = 'docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
NATIVE_ADDITIONS = {'paraFourFreshLiteralSelectionsAtBothWidths',
                    'paraFourFreshReverseTargetsAtBothWidthsAndLayouts',
                    'paraFourFreshWordCardsAtBothWidths', 'paraFourFreshClausesKeepCompleteSentences',
                    'paraFourPublishedCardsMatchActualAndroidRuntime',
                    'paraFourSuppliedExplanationsNeverSelectAnUnrelatedWord'}
DATA = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (3, 4)} | {
    f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in (3, 4)}
ALLOWED_SUCCESSORS = DATA | MANIFESTS | {BUILDER, NATIVE, RUNNER, WORKFLOW, PARALLEL_CONTROLS}
PHASES = {'verify': 'Rebuild and verify all evidence with networking disabled',
          'historical': 'Replay the exact historical offline workflow'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def safe_bytes(root, path, mode=None):
    rel = PurePosixPath(path)
    require(path and not rel.is_absolute() and '..' not in rel.parts and rel.as_posix() == path,
            'Unsafe publication path: ' + path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink() and
            all(not p.is_symlink() for p in target.parents), 'Missing or redirected file: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'File mode changed: ' + path)
    return target.read_bytes()


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Publication seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted baseline tree differs')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, name = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported baseline entry')
            result[name.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted baseline inventory differs')
    return result


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256, 'Publication receipt is unsealed or changed')
    receipt = json.loads(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'} and
            (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt schema or baseline differs')
    require(DATA | MANIFESTS | {BUILDER, NATIVE, WORKFLOW, PARALLEL_CONTROLS} <= set(receipt['successors']) <= ALLOWED_SUCCESSORS,
            'Unreviewed changed-file scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip() and
                item['before'] == sha(original(path)) and item['before'] != item['after'] and
                re.fullmatch('[0-9a-f]{64}', item['after']), 'Invalid exact successor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'] and
            all(p.startswith(DIRECTORY + '/') for p in receipt['addedFiles']), 'Unreviewed new-file scope')
    for path, digest in receipt['addedFiles'].items():
        raw = safe_bytes(root, path, '100644')
        require(sha(normalized_control(raw) if path == SELF else raw) == digest, 'Review evidence changed: ' + path)
    return receipt


def content_manifest(raw, root):
    before, after = json.loads(original(CONTENT_MANIFEST)), json.loads(raw)
    require(set(before) == set(after) and
            {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'}, 'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(database.is_file() and sha(database.read_bytes()) == after['sqlite_sha256'],
                'Generated corpus does not match its manifest')


def expected_parallel_controls():
    """Add only three Para 4 inputs; retain shared 004, Para 6 and all 32 controls."""
    before = original(PARALLEL_CONTROLS)
    anchor = b"                         'data/easy-hindi/006.json', 'source-vault/easy-hindi/surah-006.json',\n"
    inserted = b"""                         'data/easy-hindi/003.json',
                         'source-vault/easy-hindi/surah-003.json',
                         'docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/native-fixture-transitions.json',
"""
    require(before.count(anchor) == 1, 'Accepted synthetic input insertion point changed')
    return before.replace(anchor, inserted + anchor, 1)


def verify_runner_scope(root):
    """Keep all accepted runner logic, adding exactly the non-overlapping inputs."""
    before, after = ast.parse(original(RUNNER)), ast.parse(safe_bytes(root, RUNNER))
    additions = ('source-vault/easy-hindi/surah-003.json', 'data/easy-hindi/003.json',
                 DIRECTORY + '/native-fixture-transitions.json')
    function = next(n for n in after.body if isinstance(n, ast.FunctionDef) and n.name == 'input_hashes')
    assignments = [n for n in ast.walk(function) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'paths' for t in n.targets)]
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Set),
            'Native mandatory input inventory changed')
    values = assignments[0].value.elts
    for path in additions:
        target = ast.dump(ast.parse(f'Path({path!r})', mode='eval').body)
        matches = [i for i, node in enumerate(values) if ast.dump(node) == target]
        require(len(matches) == 1, 'Para 4 mandatory input omitted or duplicated: ' + path)
        values.pop(matches[0])
    require(ast.dump(before) == ast.dump(after), 'Native runner changed beyond the three exact new inputs')


def verify_retained_para_six(root):
    """Exercise immutable Para 6 semantic functions on the current merged data."""
    audit = module('para4_retained_para6_semantics', Path(root) / PARA_SIX / 'verify.py')
    layers, helper = audit.load(root), audit.helpers(root)
    views, coverage, canonical = audit.content_checks(root, layers, helper)
    cases, fixtures = audit.fixture_checks(root, layers, views, helper)
    # The exact version-pinned full gate is replayed on c438. Our metadata guard
    # preserves its entire review block and validates the successor edition.
    return {'coverage': coverage, 'independentFixtures': fixtures,
            'recordedReadings': audit.reading_checks(root, layers, canonical),
            'negativeControls': audit.baseline_controls(root, layers, cases, helper),
            'freshReadingCredit': 0}


def workflow_script(kind):
    """Return the exact original heredoc body; no shell code is accepted as input."""
    text = original(WORKFLOW).decode()
    anchor = '      - name: ' + PHASES[kind] + '\n'
    require(text.count(anchor) == 1, 'Accepted workflow phase differs')
    phase = text.split(anchor, 1)[1]
    start = "            bash -euo pipefail <<'OFFLINE'\n"
    require(phase.count(start) >= 1, 'Accepted offline boundary differs')
    body = phase.split(start, 1)[1].split('          OFFLINE\n', 1)[0]
    lines = body.splitlines(keepends=True)
    require(all(line.startswith('          ') or not line.strip() for line in lines), 'Offline indentation differs')
    return ''.join(line[10:] if line.startswith('          ') else line for line in lines)


def current_commands():
    return f'''python3 {SELF}
python3 tools/build_easy_hindi.py
python3 {DIRECTORY}/verify.py
python3 {DIRECTORY}/test_review.py
python3 {DIRECTORY}/test_integration.py
python3 tools/build_content.py
python3 {SELF}
git diff --exit-code HEAD -- source-vault/easy-hindi data/easy-hindi app/src/main/assets/easy-hindi app/src/main/assets/fatiha-hindi.json
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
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
'''


def expected_workflow():
    text = original(WORKFLOW).decode()
    verify_header = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
    require(text.count(verify_header) == 1, 'Accepted verify job budget differs')
    text = text.replace(verify_header, verify_header.replace('timeout-minutes: 60', 'timeout-minutes: 120'), 1)
    # Advertise the separately fetched parent to clones of a shallow CI checkout.
    parent_fetch = '          git fetch --no-tags --depth=1 origin c83ce2e6da8cac3f3982211cea2a14fb8cf67980\n'
    parent_ref = '          git update-ref refs/heads/accepted-para6-parent c83ce2e6da8cac3f3982211cea2a14fb8cf67980\n'
    require(text.count(parent_fetch) == 2, 'Accepted Para 6 parent preparation differs')
    text = text.replace(parent_fetch, parent_fetch + parent_ref)
    parent_prepare = '          python3 docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10/integration.py --para6-prepare-parent "$RUNNER_TEMP/accepted-para6-parent"\n'
    parent_objects = '          git rev-parse --path-format=absolute --git-path objects > "$RUNNER_TEMP/accepted-para6-parent/.git/objects/info/alternates"\n'
    require(text.count(parent_prepare) == 2, 'Accepted Para 6 parent helper differs')
    text = text.replace(parent_prepare, parent_prepare + parent_objects)
    previous = "      - 'docs/easy-hindi-reviews/juz-07-reread-2026-12-09/**'\n"
    require(text.count(previous) == 2, 'Accepted path filters differ')
    text = text.replace(previous, previous + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare exact accepted main before the Para 4 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para4-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for kind, name in PHASES.items():
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted workflow step differs')
        text = text.replace(anchor, preparation + anchor, 1)
        old = ''.join('          ' + line if line.strip() else line for line in workflow_script(kind).splitlines(keepends=True))
        if kind == 'verify':
            commands = f'python3 {SELF} --replay verify\n' + current_commands()
        else:
            commands = f'python3 {SELF} --replay historical --parent "${{{{ matrix.parent }}}}"\n'
        new = ''.join('          ' + line for line in commands.splitlines(keepends=True))
        require(text.count(old) == 1, 'Original offline command block is not unique')
        text = text.replace(old, new, 1)
    return text.encode()


def verify_metadata(root):
    helper = module('para4_manifest_helper', Path(root) / HELPER)
    old_logic, before = helper.python_manifest(original(BUILDER))
    new_logic, after = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Hindi generation logic changed outside metadata')
    allowed = {'version', 'reviewStatus', 'latestAudit', 'paraFourFreshReview'}
    for key in set(before) | set(after):
        if key not in allowed:
            require(key in before and key in after and ast.dump(before[key]) == ast.dump(after[key]),
                    'Unrelated edition metadata changed: ' + key)
    manifests = [json.loads(safe_bytes(root, p)) for p in sorted(MANIFESTS)]
    require(manifests[0] == manifests[1], 'Asset/export manifests differ')
    before_manifest = json.loads(original('data/easy-hindi/manifest.json'))
    require(tuple(map(int, manifests[0]['version'].split('.'))) >
            tuple(map(int, before_manifest['version'].split('.'))), 'Edition version must advance')
    require(set(before_manifest['reviewStatus'].split('; ')) <= set(manifests[0]['reviewStatus'].split('; ')),
            'An earlier review status was dropped')
    require('paraFourFreshReview' in manifests[0], 'Fresh Para 4 audit metadata is missing')
    for key in set(before_manifest) | set(manifests[0]):
        if key in allowed | {'surahs'}:
            continue
        require(before_manifest.get(key) == manifests[0].get(key), 'Unrelated manifest field changed: ' + key)
    require(len(before_manifest['surahs']) == len(manifests[0]['surahs']), 'Surah manifest count changed')
    for old, new in zip(before_manifest['surahs'], manifests[0]['surahs']):
        require(old['surah'] == new['surah'], 'Surah manifest inventory changed')
        if old['surah'] not in (3, 4):
            require(old == new, 'Unrelated surah manifest changed')
    return helper


def verify(root=ROOT):
    root = Path(root)
    baseline, receipt = entries(), load_contract(root)
    for path, (mode, oid) in baseline.items():
        raw = safe_bytes(root, path, mode)
        if path in receipt['successors']:
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed successor changed: ' + path)
        elif path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        else:
            require(blob(raw) == oid, 'Unrelated accepted file changed: ' + path)
    helper = verify_metadata(root)
    helper.verify_extra_paths(root, set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Historical workflow commands or current gates changed')
    require(safe_bytes(root, PARALLEL_CONTROLS) == expected_parallel_controls(),
            'Parallel controls changed beyond the three new mandatory synthetic input paths')
    verify_runner_scope(root)
    before, _ = helper.native_methods(original(NATIVE))
    after, helper_hash = helper.native_methods(safe_bytes(root, NATIVE))
    native = json.loads(safe_bytes(root, DIRECTORY + '/native-contract.json'))
    require(set(native['additions']) == NATIVE_ADDITIONS, 'Unexpected added native tests')
    helper.verify_test_inventory(before, after, helper_hash, native, 321, 'native')
    audit = module('para4_current_audit', root / DIRECTORY / 'verify.py').verify(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'baselineFilesPreservedOrExplicitlySucceeded': len(baseline),
            'exactSuccessorFiles': len(receipt['successors']), 'sealedNewFiles': len(receipt['addedFiles']),
            'retainedNativeMethods': len(before), 'currentNativeMethods': len(after), 'audit': audit,
            'retainedParaSix': verify_retained_para_six(root)}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical replay needs a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE and
            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE,
            'Historical replay is not the exact accepted commit')
    baseline = entries()
    for path, (mode, oid) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == oid, 'Historical replay input changed: ' + path)
    module('para4_snapshot_helper', snapshot / HELPER).verify_extra_paths(snapshot, set(baseline))


def replay(kind, parent, snapshot):
    require((kind == 'historical') == (parent is not None), 'Historical replay requires exactly one matrix parent')
    script = workflow_script(kind)
    expression = '${{ matrix.parent }}'
    if kind == 'historical':
        require(script.count(expression) == 1 and parent in ('main', 'para26'), 'Historical matrix expression differs')
        script = script.replace(expression, parent)
    else:
        require(expression not in script, 'Unexpected matrix input in verify phase')
    authenticate_snapshot(snapshot)
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    try:
        subprocess.run(['bash', '-euo', 'pipefail'], input=script.encode(), cwd=snapshot, env=environment, check=True)
    finally:
        authenticate_snapshot(snapshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--replay', choices=tuple(PHASES))
    parser.add_argument('--parent', choices=('main', 'para26'))
    parser.add_argument('--snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para4-baseline')
    args = parser.parse_args()
    require(args.replay or args.parent is None, 'A parent cannot replace the current gate')
    result = verify()
    if args.replay:
        try:
            replay(args.replay, args.parent, args.snapshot.resolve())
        finally:
            verify()
        result['unchangedAcceptedWorkflowReplay'] = args.replay + (':' + args.parent if args.parent else '')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
