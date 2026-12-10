#!/usr/bin/env python3
"""Authenticate the Para 1 publication and replay every accepted offline gate.

The accepted workflow runs unchanged in a separate, authenticated checkout.
The live tree retains its complete native suite, runs the dedicated Para 1
suite, and checks the new review alongside the unchanged surrounding content.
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
BASELINE = '328f1e3883fef6e6835d7a1538f648356152c84e'
BASELINE_TREE = '23f2b1a21e74dcd0688229e05bf5788dc695950c'
BASELINE_FILE_COUNT = 4075
CONTRACT_SHA256 = '618f1283a91105e4ba1c10dfc277b8793860ce4a67a03ce9ba71fe38da68247e'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
CHECKER = 'tools/check.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
PARA_TWO = 'docs/easy-hindi-reviews/juz-02-fresh-reread-2026-12-10'
PARA_THREE = 'docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10'
PARA_FOUR = 'docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10'
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
DATA = {'source-vault/easy-hindi/surah-002.json', 'data/easy-hindi/001.json',
        'data/easy-hindi/002.json', 'app/src/main/assets/easy-hindi/002.json',
        'app/src/main/assets/fatiha-hindi.json'}
ALLOWED_SUCCESSORS = DATA | MANIFESTS | {BUILDER, CHECKER, PYTHON_TESTS, NATIVE, WORKFLOW}
PHASES = {'verify': 'Rebuild and verify all evidence with networking disabled',
          'historical': 'Replay the exact historical offline workflow'}
NEW_PYTHON_TEST = 'AlignmentReleaseGate.test_para_one_result_particle_and_straying_verb_have_precise_individual_links'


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
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Publication receipt is unsealed or changed')
    receipt = json.loads(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'} and
            (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt schema or baseline differs')
    require(set(receipt['successors']) == ALLOWED_SUCCESSORS, 'Unreviewed changed-file scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip() and
                item['before'] == sha(original(path)) and item['before'] != item['after'] and
                re.fullmatch('[0-9a-f]{64}', item['after']), 'Invalid exact successor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'] and
            all(p.startswith(DIRECTORY + '/') for p in receipt['addedFiles']), 'Unreviewed new-file scope')
    for path, digest in receipt['addedFiles'].items():
        raw = safe_bytes(root, path, '100644')
        require(sha(normalized_control(raw) if path == SELF else raw) == digest,
                'Review evidence changed: ' + path)
    return receipt


def content_manifest(raw, root):
    before, after = json.loads(original(CONTENT_MANIFEST)), json.loads(raw)
    require(set(before) == set(after) and
            {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(database.is_file() and sha(database.read_bytes()) == after['sqlite_sha256'],
                'Generated corpus does not match its manifest')


def expected_checker():
    before = original(CHECKER)
    anchor = b'    subprocess.run([sys.executable, str(ROOT / \'tools/test_quran_gloss_mapping.py\')], check=True, cwd=ROOT)\n'
    require(before.count(anchor) == 1, 'Accepted runtime-pack gate insertion point differs')
    addition = (f"    subprocess.run([sys.executable, str(ROOT / '{DIRECTORY}/verify.py')], "
                "check=True, cwd=ROOT)\n").encode()
    return before.replace(anchor, addition + anchor, 1)


def verify_metadata(root):
    helper = module('para1_manifest_helper', Path(root) / HELPER)
    old_logic, before = helper.python_manifest(original(BUILDER))
    new_logic, after = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Hindi generation logic changed outside metadata')
    allowed = {'version', 'reviewStatus', 'latestAudit', 'paraOneFreshReview'}
    for key in set(before) | set(after):
        if key not in allowed:
            require(key in before and key in after and ast.dump(before[key]) == ast.dump(after[key]),
                    'Unrelated edition metadata changed: ' + key)
    manifests = [json.loads(safe_bytes(root, p)) for p in sorted(MANIFESTS)]
    require(manifests[0] == manifests[1], 'Asset/export manifests differ')
    current = manifests[0]
    before_manifest = json.loads(original('data/easy-hindi/manifest.json'))
    require(tuple(map(int, current['version'].split('.'))) >
            tuple(map(int, before_manifest['version'].split('.'))), 'Edition version must advance')
    require(set(before_manifest['reviewStatus'].split('; ')) <= set(current['reviewStatus'].split('; ')),
            'An earlier review status was dropped')
    review = current.get('paraOneFreshReview', {})
    require((review.get('edition'), review.get('firstRef'), review.get('lastRef'),
             review.get('ayahCount'), review.get('wordCount'), review.get('completeIndependentReadingsPerAyah')) ==
            (current['version'], '1:1', '2:141', 148, 2522, 2), 'Fresh Para 1 audit metadata differs')
    for key in set(before_manifest) | set(current):
        if key in allowed | {'surahs', 'fatihaSha256', 'fatihaExportSha256'}:
            continue
        require(before_manifest.get(key) == current.get(key), 'Unrelated manifest field changed: ' + key)
    require(len(before_manifest['surahs']) == len(current['surahs']), 'Surah manifest count changed')
    for old, new in zip(before_manifest['surahs'], current['surahs']):
        require(old['surah'] == new['surah'], 'Surah manifest inventory changed')
        if old['surah'] != 2:
            require(old == new, 'Unrelated surah manifest changed')
        else:
            require(set(old) == set(new) and {k for k in old if old[k] != new[k]} <=
                    {'alignmentGroups', 'sha256', 'sourceSha256'}, 'Surah 2 manifest scope differs')
            require(new['sha256'] == sha(safe_bytes(root, 'app/src/main/assets/easy-hindi/002.json')) and
                    new['sourceSha256'] == sha(safe_bytes(root, 'source-vault/easy-hindi/surah-002.json')),
                    'Surah 2 manifest hashes differ')
    require(current['fatihaSha256'] == sha(safe_bytes(root, 'app/src/main/assets/fatiha-hindi.json')) and
            current['fatihaExportSha256'] == sha(safe_bytes(root, 'data/easy-hindi/001.json')),
            'Fatiha asset/export metadata differs')
    return helper


def verify_test_inventories(root, helper):
    before, _ = helper.native_methods(original(NATIVE))
    after, helper_hash = helper.native_methods(safe_bytes(root, NATIVE))
    native = json.loads(safe_bytes(root, DIRECTORY + '/native-contract.json'))
    require(not native['additions'], 'The retained native class must not replace tests with new ones')
    helper.verify_test_inventory(before, after, helper_hash, native, 336, 'native')
    old_tests, _ = helper.python_tests(original(PYTHON_TESTS))
    new_tests, python_helper_hash = helper.python_tests(safe_bytes(root, PYTHON_TESTS))
    python = json.loads(safe_bytes(root, DIRECTORY + '/python-test-contract.json'))
    require(set(python['additions']) == {NEW_PYTHON_TEST}, 'Unexpected new validation regression')
    helper.verify_test_inventory(old_tests, new_tests, python_helper_hash, python, 90, 'Python test')
    old_cases, new_cases = helper.python_test_cases(original(PYTHON_TESTS)), helper.python_test_cases(safe_bytes(root, PYTHON_TESTS))
    require(len(old_cases) == 117 and old_cases <= new_cases and len(new_cases) == 118,
            'An inherited validation test was removed or replaced')
    dedicated, _ = helper.native_methods(safe_bytes(root, DIRECTORY + '/ParaOneReviewTest.java'))
    require(len(dedicated) == 10, 'The complete dedicated Para 1 suite must contain ten methods')
    return {'retainedNativeMethods': len(before), 'currentNativeMethods': len(after),
            'dedicatedParaOneMethods': len(dedicated), 'retainedValidationCases': len(old_cases),
            'currentValidationCases': len(new_cases)}


def verify_retained_para_two(root):
    """Keep all Para 2 meanings, cards, fixtures and reading identities live.

    Its old whole-file scope assertion executes unchanged in the accepted
    snapshot. This publication's stricter inventory admits only Para 1 changes
    in the shared Surah 2 files, including all three unchanged 2:142–286 tails.
    """
    audit = module('para1_retained_para2', Path(root) / PARA_TWO / 'verify.py')
    layers, before, helper = audit.load(root), audit.load(root, True), audit.helpers(root)
    validator = module('para1_retained_validator', Path(root) / 'tools/validate_easy_hindi.py')
    views, counts = audit.content_checks(layers, validator.canonical_words(root), helper)
    return {'coverage': counts, 'independentFixtures': audit.fixture_checks(root, layers, views, helper),
            'readings': audit.reading_checks(root, layers, before), 'freshReadingCredit': 0}


def verify_retained_para_four(root):
    """Keep the complete Para 4 semantics and exact inherited transitions live.

    The original gate's immutable-Fatiha assertion runs in the old snapshot;
    the newly reread Fatiha is checked by the current Para 1 gate and this seal.
    """
    audit = module('para1_retained_para4', Path(root) / PARA_FOUR / 'verify.py')
    layers = {s: [json.loads(safe_bytes(root, p)) for p in audit.paths(s)] for s in (3, 4)}
    scope = retained_rows_equal(root, audit.REFS)
    views, counters, neutral, helper = audit.content_checks(layers, root)
    return {'preservation': scope, 'coverage': dict(counters), 'neutralFragments': neutral,
            'independentFixtures': audit.fixture_checks(views, layers, helper, root),
            'inheritedFixtureTransitions': audit.inherited_transition_checks(views, helper, root),
            'freshReadingCredit': 0}


def retained_rows_equal(root, refs):
    """Compare every retained source/export/runtime row to incoming accepted main.

    Old whole-file scope assertions still execute unchanged in the authenticated
    historical checkout. This live equality checks the actual current rows,
    including neighboring work that arrived after the original Para 1 reading.
    """
    count = 0
    for surah in sorted({int(ref.split(':')[0]) for ref in refs}):
        for path in (f'source-vault/easy-hindi/surah-{surah:03}.json',
                     f'data/easy-hindi/{surah:03}.json',
                     f'app/src/main/assets/easy-hindi/{surah:03}.json'):
            old, current = json.loads(original(path)), json.loads(safe_bytes(root, path))
            for ref in refs:
                chapter, ayah = map(int, ref.split(':'))
                if chapter != surah:
                    continue
                before = old['verses'][str(ayah)] if isinstance(old, dict) else old[ayah - 1]
                after = current['verses'][str(ayah)] if isinstance(current, dict) else current[ayah - 1]
                require(before == after, 'Accepted neighboring row changed: ' + path + ' ' + ref)
                count += 1
    require(count == 3 * len(refs), 'Retained layer-row inventory differs')
    return {'acceptedBaseline': BASELINE, 'ayahs': len(refs), 'identicalLayerRows': count}


def verify_retained_para_three(root):
    """Preserve the incoming Para 3 publication without relabeling old readings."""
    audit = module('para1_retained_para3', Path(root) / PARA_THREE / 'verify.py')
    layers = audit.load(root)
    preservation = retained_rows_equal(root, audit.REFS)
    builder, helper = audit.helpers(root)
    canonical = builder.canonical_words(root)
    views = {}
    for ref in audit.REFS:
        surah, ayah = map(int, ref.split(':'))
        views[ref] = helper.verse_view(layers[surah][2]['verses'][str(ayah)])
    return {'preservation': preservation, 'independentFixtures': audit.fixture_checks(views, root),
            'readings': audit.reading_checks(layers, canonical, root), 'freshReadingCredit': 0}


def workflow_script(kind):
    """Extract the original complete heredoc, accepting no arbitrary shell code."""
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
python3 {DIRECTORY}/test_native_runner.py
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
    previous = f"      - '{PARA_FOUR}/**'\n"
    require(text.count(previous) == 2, 'Accepted path filters differ')
    text = text.replace(previous, previous + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare exact accepted main before the Para 1 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para1-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for kind, name in PHASES.items():
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted workflow step differs')
        text = text.replace(anchor, preparation + anchor, 1)
        old = ''.join('          ' + line if line.strip() else line
                      for line in workflow_script(kind).splitlines(keepends=True))
        if kind == 'verify':
            commands = f'python3 {SELF} --replay verify\n' + current_commands()
        else:
            commands = f'python3 {SELF} --replay historical --parent "${{{{ matrix.parent }}}}"\n'
        new = ''.join('          ' + line for line in commands.splitlines(keepends=True))
        require(text.count(old) == 1, 'Original offline command block is not unique')
        text = text.replace(old, new, 1)
    # The retained 336-method suite remains byte-for-byte in this job. Allow
    # its bounded batches plus the ten additional complete Para 1 methods.
    budget = '    timeout-minutes: 60\n'
    reader_header, rest = text.split('  verify:\n', 1)
    require(reader_header.count(budget) == 1, 'Accepted reader job budget differs')
    text = reader_header.replace(budget, '    timeout-minutes: 90\n', 1) + '  verify:\n' + rest
    anchor = '      - name: Show the failed native reader batch\n'
    require(text.count(anchor) == 1, 'Accepted native suite completion point differs')
    dedicated = f'''      - name: Run the complete Para 1 reader review
        run: |
          set -euo pipefail
          python3 {DIRECTORY}/run_native_review.py \\
            --repo "$PWD" --workdir "$RUNNER_TEMP/native-reader" \\
            --results-dir "$RUNNER_TEMP/para-one-native-results" \\
            --maven-arg=-s \\
            --maven-arg="$PWD/docs/easy-hindi-reviews/native-reader/ci-settings.xml" \\
            --maven-arg="-Drobolectric.dependency.dir=$RUNNER_TEMP/native-reader/sdk"
      - name: Show a failed Para 1 reader method
        if: failure()
        run: |
          for para_one_log in "$RUNNER_TEMP/para-one-native-results"/*/maven.log; do
            if [[ -f "$para_one_log" ]]; then
              tail -n 120 "$para_one_log"
            fi
          done
      - name: Preserve complete Para 1 reader verification
        if: always()
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        with:
          name: para-one-native-verification-${{{{ github.sha }}}}
          path: |
            ${{{{ runner.temp }}}}/para-one-native-results/results.json
            ${{{{ runner.temp }}}}/para-one-native-results/inputs.json
            ${{{{ runner.temp }}}}/para-one-native-results/*/receipt.json
            ${{{{ runner.temp }}}}/para-one-native-results/*/maven.log
            ${{{{ runner.temp }}}}/para-one-native-results/*/surefire/TEST-*.xml
          if-no-files-found: warn
          retention-days: 14
'''
    return text.replace(anchor, dedicated + anchor, 1).encode()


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
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Historical workflow commands, complete native suites or current gates changed')
    require(safe_bytes(root, CHECKER) == expected_checker(), 'Global checker changed beyond the mandatory Para 1 gate')
    inventories = verify_test_inventories(root, helper)
    audit = module('para1_current_audit', root / DIRECTORY / 'verify.py').run(candidate=False)
    require(audit['passed'], 'Current Para 1 audit failed: ' + json.dumps(audit.get('failures', []), ensure_ascii=False))
    retained_six = module('para1_retained_para6_wrapper', root / PARA_FOUR / 'integration.py').verify_retained_para_six(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'baselineFilesPreservedOrExplicitlySucceeded': len(baseline),
            'exactSuccessorFiles': len(receipt['successors']), 'sealedNewFiles': len(receipt['addedFiles']),
            **inventories, 'audit': audit, 'retainedParaTwo': verify_retained_para_two(root),
            'retainedParaThree': verify_retained_para_three(root),
            'retainedParaFour': verify_retained_para_four(root), 'retainedParaSix': retained_six}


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
    module('para1_snapshot_helper', snapshot / HELPER).verify_extra_paths(snapshot, set(baseline))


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
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para1-baseline')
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
