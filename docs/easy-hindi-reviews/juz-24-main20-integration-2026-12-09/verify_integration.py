#!/usr/bin/env python3
"""Preserve the exact accepted Para 20 and published Para 24 union.

Neither linguistic publication is rewritten here. Their complete file trees,
source packs, independent expectations and historical guards remain immutable.
The six shared integration files have finite constructive merge rules; both
semantic contracts run live, and both complete publication gates replay on
authenticated detached worktrees, including their older publication chains.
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
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'd11874a4b6bab6253733fcbd065a08bb7f6c1a7a'
BASELINE_TREE = 'b56a42dca93a3f3ac60b7ba1e9b666061503c608'
MAIN = '7200dccee529bcfaae322b8278fa1da0a2737def'
MAIN_TREE = 'b363fe71b304550cf905cbca053dc980295d014c'
PUBLICATION = '5c2e1e987112bcfbe9b571cc11b8642d3613969f'
PUBLICATION_TREE = '255379f6a78c0f3e091a799976315369a28dda6b'
EARLIER_PARA24 = '8578ddd508b53b78df2295a4a92f5f7c2d316787'
VERSION = '1.3.74'
PARA20 = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
PARA24 = 'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SHARED = {BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST}
MUTABLE = SHARED | {CONTENT_MANIFEST}
PARA20_CONTENT = {f'{directory}/{prefix}{surah:03}.json'
                  for surah in (27, 28, 29)
                  for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                            ('data/easy-hindi', ''),
                                            ('app/src/main/assets/easy-hindi', ''))}
PARA24_CONTENT = {f'{directory}/{prefix}{surah:03}.json'
                  for surah in (39, 40, 41)
                  for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                            ('data/easy-hindi', ''),
                                            ('app/src/main/assets/easy-hindi', ''))}
NEW_FILES = {DIRECTORY + '/' + name for name in (
    'verify_integration.py', 'test_integration.py', 'integration-seals.json',
    'metadata.json', 'test-merge-review.json', 'content-preservation-review.json', 'README.md')}
OPTIONAL_NEW_FILES = {DIRECTORY + '/' + name for name in ('validation.json', 'native-validation.json')}
SEALED_EVIDENCE = {'metadata.json', 'test-merge-review.json',
                   'content-preservation-review.json', 'test_integration.py', 'README.md'}
NATIVE_SHA256 = '03aacb4522f49cab5e07b2c4273912e9296019c56751b324c9232c2da8fc4486'
PYTHON_SHA256 = '798e098ecc573d46896c734cbdcbb8c041af7aa21b5658011bee765d4bbaac8e'
SEALS_SHA256 = '8d4de2799dc50523a4f330b59a68f012e137ba576b6a7839742b38467672abee'
PARA24_METHODS = {
    'juzTwentyFourFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyFourFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyFourFreshRereadWordCardsAtBothWidths',
    'juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths',
}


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


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def bytes_at(commit, path):
    return git('show', commit + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Review input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@lru_cache(maxsize=None)
def authenticated_entries(commit, tree):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Authenticated integration tree differs: ' + commit)
    entries = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if not entry:
            continue
        metadata, path = entry.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported integration entry')
        require(path.decode() not in entries, 'Duplicate integration path')
        entries[path.decode()] = (mode, digest)
    return entries


def accepted_parents():
    base = authenticated_entries(BASELINE, BASELINE_TREE)
    main = authenticated_entries(MAIN, MAIN_TREE)
    published = authenticated_entries(PUBLICATION, PUBLICATION_TREE)
    for commit, expected in ((MAIN, [BASELINE]), (PUBLICATION, [EARLIER_PARA24, BASELINE])):
        # Raw commit headers retain parent identities even at shallow boundaries.
        headers = git('cat-file', '-p', commit).decode().split('\n\n', 1)[0].splitlines()
        parents = [line[len('parent '):] for line in headers if line.startswith('parent ')]
        require(parents == expected, 'Finite integration parent identities differ')
    return base, main, published


def expected_entries():
    base, main, published = accepted_parents()
    main_review = {path for path in main if path.startswith(PARA20 + '/')}
    published_review = {path for path in published if path.startswith(PARA24 + '/')}
    main_changes = {path for path in set(base) | set(main) if base.get(path) != main.get(path)}
    published_changes = {path for path in set(base) | set(published)
                         if base.get(path) != published.get(path)}
    require(len(main_review) == 18 and len(published_review) == 49
            and main_changes == PARA20_CONTENT | main_review | SHARED
            and published_changes == PARA24_CONTENT | published_review | SHARED,
            'The authenticated publications differ from their exact finite file inventories')
    require(all(main[path] == base[path] for path in PARA24_CONTENT)
            and all(published[path] == base[path] for path in PARA20_CONTENT)
            and not (set(main) & published_review) and not (set(published) & main_review),
            'A source or evidence conflict exists outside the six shared integration files')
    expected = dict(main)
    expected.update({path: published[path] for path in PARA24_CONTENT | published_review})
    return {path: value for path, value in expected.items() if path not in MUTABLE}


def check_expected_file(path, raw, entries):
    require(path in entries, 'No authenticated union identity: ' + path)
    require(blob(raw) == entries[path][1], 'Accepted parent content changed: ' + path)


def helper_module(root=ROOT):
    raw = safe_bytes(root, HELPER)
    require(raw == bytes_at(MAIN, HELPER) == bytes_at(PUBLICATION, HELPER),
            'Preserved publication utilities changed')
    return module('para24_main20_preserved_utilities', Path(root) / HELPER)


def check_content_manifest(raw, root, commit=MAIN):
    before, current = read_json(bytes_at(commit, CONTENT_MANIFEST)), read_json(raw)
    require(set(current) == set(before)
            and {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Canonical Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != bytes_at(commit, CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated canonical Quran SQLite hash differs')


def preserve_files(root=ROOT):
    entries = expected_entries()
    for path, (mode, _) in entries.items():
        check_expected_file(path, safe_bytes(root, path, mode), entries)
    main = authenticated_entries(MAIN, MAIN_TREE)
    for path in MUTABLE:
        safe_bytes(root, path, main[path][0])
    check_content_manifest(safe_bytes(root, CONTENT_MANIFEST), root)
    for path in NEW_FILES:
        safe_bytes(root, path, '100644')
    optional = {path for path in OPTIONAL_NEW_FILES if (Path(root) / path).exists()}
    for path in optional:
        safe_bytes(root, path, '100644')
    helper = helper_module(root)
    helper.verify_extra_paths(Path(root), set(entries) | MUTABLE | NEW_FILES | optional)
    return helper, entries


def expected_manifest():
    main = read_json(bytes_at(MAIN, MANIFEST))
    published = read_json(bytes_at(PUBLICATION, MANIFEST))
    base = read_json(bytes_at(BASELINE, MANIFEST))
    main_status, published_status = (value['reviewStatus'].split('; ') for value in (main, published))
    base_status = base['reviewStatus'].split('; ')
    addition = 'JUZ_20_FRESH_TWO_READINGS_AND_PRECISE_WORD_LINKS_COMPLETED'
    require(main_status == base_status[:-1] + [addition, base_status[-1]]
            and published_status[-1] == base_status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED'
            and addition not in published_status, 'Authenticated review status ancestry differs')
    expected = copy.deepcopy(published)
    expected.update(version=VERSION, priorJuzTwentyFreshRereadAudit=copy.deepcopy(main['latestAudit']),
                    reviewStatus='; '.join(published_status[:-1] + [addition, published_status[-1]]))
    replacements = {row['surah']: row for row in main['surahs'] if row['surah'] in (27, 28, 29)}
    expected['surahs'] = [copy.deepcopy(replacements.get(row['surah'], row)) for row in published['surahs']]
    return expected


def check_manifest(current):
    require(current == expected_manifest(), 'Combined manifest differs from the exact two-parent audit history')


def verify_metadata(helper, root=ROOT):
    current = read_json(safe_bytes(root, MANIFEST))
    check_manifest(current)
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Published manifests differ')
    main_logic, _ = helper.python_manifest(bytes_at(MAIN, BUILDER))
    published_logic, published_values = helper.python_manifest(bytes_at(PUBLICATION, BUILDER))
    current_logic, current_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(current_logic == published_logic == main_logic, 'Builder executable logic changed during integration')
    values = dict(published_values)
    for name in ('version', 'reviewStatus', 'priorJuzTwentyFreshRereadAudit'):
        values[name] = ast.parse(repr(current[name]), mode='eval').body
    require({key: ast.dump(value) for key, value in current_values.items()} ==
            {key: ast.dump(value) for key, value in values.items()},
            'Combined builder metadata differs from exact parent history')
    receipt = read_json(safe_bytes(root, DIRECTORY + '/metadata.json'))
    rule = ('Preserve the Para24 manifest and all its history; bump edition, add exact incoming Para20 '
            'audit/status and replace only surahs027–029 digest entries with their accepted-main '
            'counterparts. Para24 content is byte-identical to5c2; Para20 content is byte-identical to7200dc.')
    require(receipt == {'para24Publication': PUBLICATION, 'para24PublicationTree': PUBLICATION_TREE,
                        'acceptedMain': MAIN, 'acceptedMainTree': MAIN_TREE, 'commonAncestor': BASELINE,
                        'version': VERSION, 'latestAudit': current['latestAudit'],
                        'priorJuzTwentyFreshRereadAudit': current['priorJuzTwentyFreshRereadAudit'],
                        'reviewStatus': current['reviewStatus'], 'manifestMergeRule': rule},
            'Exact metadata integration receipt differs')


@lru_cache(maxsize=None)
def expected_test_file(path):
    require(path in (NATIVE, PYTHON_TESTS), 'Only the two reviewed test files use three-way integration')
    with tempfile.TemporaryDirectory(prefix='para24-main20-exact-test-merge-') as directory:
        paths = [Path(directory) / name for name in ('publication', 'baseline', 'main')]
        for target, commit in zip(paths, (PUBLICATION, BASELINE, MAIN)):
            target.write_bytes(bytes_at(commit, path))
        merged = subprocess.run(['git', 'merge-file', '--stdout', '-L', 'PUBLICATION', '-L', 'BASELINE',
                                 '-L', 'MAIN', *map(str, paths)], capture_output=True)
    if path == NATIVE:
        before = (b'<<<<<<< PUBLICATION\n'
                  b'                                        || firstJuz == 24 && lastJuz == 24\n'
                  b'=======\n'
                  b'                                        || firstJuz == 20 && lastJuz == 20\n'
                  b'>>>>>>> MAIN\n')
        after = (b'                                        || firstJuz == 20 && lastJuz == 20\n'
                 b'                                        || firstJuz == 24 && lastJuz == 24\n')
        require(merged.returncode == 1 and merged.stdout.count(before) == 1
                and merged.stdout.count(b'<<<<<<< ') == merged.stdout.count(b'>>>>>>> ') == 1,
                'Native integration differs from its sole reviewed strict-selection conflict')
        result = merged.stdout.replace(before, after, 1)
        require(sha(result) == NATIVE_SHA256, 'Constructed native union differs from the independent review')
        return result
    require(merged.returncode == 0 and sha(merged.stdout) == PYTHON_SHA256,
            'Python integration differs from its exact conflict-free union')
    return merged.stdout


def verify_tests(helper, root=ROOT, *, native_raw=None, python_raw=None):
    native_raw = safe_bytes(root, NATIVE) if native_raw is None else native_raw
    python_raw = safe_bytes(root, PYTHON_TESTS) if python_raw is None else python_raw
    require(native_raw == expected_test_file(NATIVE), 'Combined native file differs from the exact reviewed union')
    require(python_raw == expected_test_file(PYTHON_TESTS), 'Combined Python file differs from the exact reviewed union')
    main_native, _ = helper.native_methods(bytes_at(MAIN, NATIVE))
    published_native, _ = helper.native_methods(bytes_at(PUBLICATION, NATIVE))
    current_native, _ = helper.native_methods(native_raw)
    require(len(main_native) == 229 and len(published_native) == 228
            and set(current_native) == set(main_native) | PARA24_METHODS
            and all(current_native[name] == body for name, body in main_native.items())
            and all(current_native[name] == published_native[name] for name in PARA24_METHODS),
            'Accepted Para20 or published Para24 native test bodies changed')
    main_python, _ = helper.python_tests(bytes_at(MAIN, PYTHON_TESTS))
    current_python, _ = helper.python_tests(python_raw)
    require(current_python == main_python
            and helper.python_test_cases(python_raw) == helper.python_test_cases(bytes_at(MAIN, PYTHON_TESTS)),
            'Accepted Python method bodies or concrete cases changed')
    return {'nativeMethods': len(current_native), 'acceptedMainNativeMethodsPreserved': len(main_native),
            'publishedPara24MethodsPreserved': len(PARA24_METHODS),
            'pythonTests': len(helper.python_test_cases(python_raw))}


def parent_module(directory, commit, root=ROOT):
    path = directory + '/verify_integration.py'
    require(safe_bytes(root, path) == bytes_at(commit, path), 'Immutable publication guard changed: ' + path)
    return module('main20_preserved_' + directory.split('/')[-1].replace('-', '_'), Path(root) / path)


def verify_live_semantics(root=ROOT):
    para24 = parent_module(PARA24, PUBLICATION, root)
    retained = para24.verify_live_semantics(root)
    para20 = parent_module(PARA20, MAIN, root)
    para20.verify_evidence(root)
    incoming = para20.verify_baseline_transition(root)
    changed, paragraphs = para20.verify_changes(root)
    layers, counts = para20.verify_compilation(root)
    semantics = para20.verify_semantic_fixtures(layers, root)
    neutral = para20.verify_neutral_fixtures(layers, root)
    readings = para20.verify_reading_coverage(layers, root)
    reread = para20.verify_final_reread(layers, root)
    inherited = para20.verify_historical_fixtures(root)
    preserved = para20.verify_retained_semantics(root)
    require(len(changed) == reread == 63 and len(paragraphs) == 7 and readings == 171
            and semantics['changedWordCards'] == 92 and neutral == 11,
            'Accepted Para20 review inventory differs')
    return {**retained, 'para20': {**counts, **semantics, **inherited,
            'changedAyahs': len(changed), 'changedMainHindi': len(paragraphs),
            'finalCrossReviewedAyahs': reread, 'individuallyDocumentedAyahReadings': readings,
            'neutralSemanticCases': neutral, 'preservedIncomingChangedFiles': incoming,
            'retainedCurrentOtherParaSemantics': preserved}}


def expected_workflow():
    # Authenticate the exact predecessor routes before constructing this finite
    # union. Their immutable tests still assert those original workflow bytes in
    # their own publication snapshots, not against this later integration.
    para24 = parent_module(PARA24, PUBLICATION)
    para20 = parent_module(PARA20, MAIN)
    require(bytes_at(PUBLICATION, WORKFLOW) == para24.expected_workflow()
            and bytes_at(MAIN, WORKFLOW) == para20.expected_workflow(),
            'An immutable parent workflow differs from its authenticated route')
    text = bytes_at(PUBLICATION, WORKFLOW).decode()
    anchor = "      - 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09/**'\n"
    require(text.count(anchor) == 2, 'Published path filters differ')
    text = text.replace(anchor, anchor + f"      - '{PARA20}/**'\n      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Published offline boundary differs')
    preparation = f'''      - name: Fetch accepted main for the fresh Para 20 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
      - name: Prepare exact Para 20 and Para 24 publication worktrees
        run: |
          set -euo pipefail
          para20={MAIN}
          para24={PUBLICATION}
          git fetch --no-tags --depth=1 origin "$para20" "$para24"
          test "$(git rev-parse "$para20^{{tree}}")" = {MAIN_TREE}
          test "$(git rev-parse "$para24^{{tree}}")" = {PUBLICATION_TREE}
          git worktree add --detach "$RUNNER_TEMP/accepted-para20-publication" "$para20"
          git worktree add --detach "$RUNNER_TEMP/accepted-para24-integrated-publication" "$para24"
          git -C "$RUNNER_TEMP/accepted-para20-publication" diff --exit-code "$para20" --
          git -C "$RUNNER_TEMP/accepted-para24-integrated-publication" diff --exit-code "$para24" --
'''
    text = text.replace(anchor, preparation + anchor, 1)
    old = f'          python3 {PARA24}/verify_integration.py\n'
    require(text.count(old) == 2, 'Published live and post-build guard routes differ')
    text = text.replace(old, f'          python3 {DIRECTORY}/verify_integration.py\n')
    old = f'          python3 {PARA24}/test_integration.py\n'
    require(text.count(old) == 1, 'Published control route differs')
    text = text.replace(old, f'          python3 {DIRECTORY}/test_integration.py\n', 1)
    tail = ('--published-snapshot "$RUNNER_TEMP/accepted-para24-publication" '
            '--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-publication" '
            '--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline" '
            '--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
            '--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    old = f'          python3 {PARA24}/verify_integration.py ' + tail
    require(text.count(old) == 1, 'Published full historical replay route differs')
    new = (f'          python3 {DIRECTORY}/verify_integration.py '
           '--para24-snapshot "$RUNNER_TEMP/accepted-para24-integrated-publication" '
           '--para20-snapshot "$RUNNER_TEMP/accepted-para20-publication" ' + tail)
    return text.replace(old, new, 1).encode()


def check_workflow(raw):
    require(raw == expected_workflow(), 'Combined workflow differs from exact authenticated publication routing')


def load_seals(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/integration-seals.json')
    require(len(SEALS_SHA256) == 64 and sha(raw) == SEALS_SHA256, 'Independent integration seals changed')
    seals = read_json(raw)
    require(seals['acceptedMain'] == MAIN and seals['para24Publication'] == PUBLICATION
            and seals['commonAncestor'] == BASELINE and set(seals['fileSha256']) == SEALED_EVIDENCE,
            'Integration seal parents or evidence inventory differ')
    for name, digest in seals['fileSha256'].items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Sealed integration evidence changed: ' + name)
    return seals


def verify(root=ROOT):
    load_seals(root)
    helper, entries = preserve_files(root)
    verify_metadata(helper, root)
    check_workflow(safe_bytes(root, WORKFLOW))
    tests = verify_tests(helper, root)
    semantic = verify_live_semantics(root)
    return {'status': 'PASS', 'edition': VERSION, 'acceptedMain': MAIN, 'acceptedMainTree': MAIN_TREE,
            'para24Publication': PUBLICATION, 'para24PublicationTree': PUBLICATION_TREE,
            'exactParentFilesPreserved': len(entries), 'publishedPara24ReviewFilesPreserved': 49,
            'acceptedPara20ReviewFilesPreserved': 18, 'newLinguisticChanges': 0,
            'productionReaderPreservedFromBothParents': True, **tests, **semantic,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, commit, tree):
    snapshot = Path(snapshot).resolve()
    require((commit, tree) in ((PUBLICATION, PUBLICATION_TREE), (MAIN, MAIN_TREE)),
            'Only the two immutable accepted publications can be replayed')
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == commit,
            'Publication replay requires its exact independent worktree')
    entries = authenticated_entries(commit, tree)
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            check_content_manifest(raw, snapshot, commit)
        else:
            require(blob(raw) == digest, 'Immutable publication replay input changed: ' + path)
    helper_module(snapshot).verify_extra_paths(snapshot, set(entries))


def replay(para24, para20, published, accepted, para25, para27_fresh, para27_second):
    para24, para20, published, accepted, para25, para27_fresh, para27_second = (
        Path(path).resolve() for path in (para24, para20, published, accepted, para25, para27_fresh, para27_second))
    require(len({para24, para20, published, accepted, para25, para27_fresh, para27_second, ROOT}) == 8,
            'Each historical publication needs a separate authenticated worktree')
    verify()
    snapshots = [(para24, PUBLICATION, PUBLICATION_TREE), (para20, MAIN, MAIN_TREE)]
    for snapshot, commit, tree in snapshots:
        authenticate_snapshot(snapshot, commit, tree)
    commands = [
        (para24, ['tools/build_easy_hindi.py']),
        (para24, [PARA24 + '/verify_integration.py']),
        (para24, [PARA24 + '/test_integration.py']),
        (para24, [PARA24 + '/verify_integration.py', '--published-snapshot', str(published),
                  '--accepted-snapshot', str(accepted), '--para25-snapshot', str(para25),
                  '--para27-fresh-snapshot', str(para27_fresh), '--para27-second-snapshot', str(para27_second)]),
        (para24, ['tools/build_content.py']),
        (para24, [PARA24 + '/verify_integration.py']),
        (para20, ['tools/build_easy_hindi.py']),
        (para20, [PARA20 + '/verify_integration.py']),
        (para20, [PARA20 + '/test_integration.py']),
        (para20, [PARA20 + '/verify_integration.py', '--accepted-snapshot', str(accepted),
                  '--para25-fresh-snapshot', str(para25), '--para27-fresh-snapshot', str(para27_fresh),
                  '--para27-second-snapshot', str(para27_second)]),
        (para20, ['tools/build_content.py']),
        (para20, [PARA20 + '/verify_integration.py']),
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for snapshot, command in commands:
            print('Publication ' + snapshot.name + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            for snapshot, commit, tree in snapshots:
                authenticate_snapshot(snapshot, commit, tree)
        finally:
            verify()
    return {'status': 'PASS', 'para24Publication': PUBLICATION, 'acceptedMain': MAIN,
            'historicalCommands': [{'snapshot': str(snapshot), 'argv': command} for snapshot, command in commands],
            'liveAndBothPublicationInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--para24-snapshot', type=Path)
    parser.add_argument('--para20-snapshot', type=Path)
    parser.add_argument('--published-snapshot', type=Path)
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para25-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.para24_snapshot, args.para20_snapshot, args.published_snapshot, args.accepted_snapshot,
             args.para25_snapshot, args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(paths) or not any(paths), 'Historical replay requires all seven exact publication worktrees')
    print(json.dumps(replay(*paths) if all(paths) else verify(), ensure_ascii=False, indent=2))
