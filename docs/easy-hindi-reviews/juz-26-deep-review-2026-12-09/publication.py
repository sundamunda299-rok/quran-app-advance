#!/usr/bin/env python3
"""Verify the exact Para 26 publication and replay unchanged historical gates.

The fixed accepted Git tree supplies predecessors. A separately reviewed, sealed
contract supplies successors; verification never learns expected hashes from the
candidate. Earlier Para 27 publication checks run unchanged on their accepted
checkout, while current semantic and reader checks continue on the live tree.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '78d1f837bf302a1491d2b22427d06a97987ff960'
BASELINE_TREE = 'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911'
BASELINE_FILES = 2704
EDITION = '1.3.70'
CONTRACT = DIRECTORY + '/publication-contract.json'
CONTRACT_SHA256 = '5a0d35bc2c31f4ab6ebddbf58725b1706d85a135b67f0a8a3f91ff4116da9ea7'
SELF = DIRECTORY + '/publication.py'
OLD = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
PRIOR_BASELINE = '0e39094e8b8f3c1006e3576400538d4b74d915b2'
PRIOR_TREE = '45e1149da22c172c2cb18152144a42c2a1c4cb4e'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
MANIFESTS = {MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = range(46, 52)
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{prefix}/{s:03}.json' for s in SURAHS
                   for prefix in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
PRIOR_FIXTURES = {f'docs/easy-hindi-reviews/juz-25-26-review/{name}-cases.json'
                  for name in ('literal', 'reverse', 'note', 'base')}
ALLOWED_TRANSITIONS = SOURCE_PATHS | GENERATED_PATHS | MANIFESTS | PRIOR_FIXTURES | {
    WORKFLOW, BUILDER, NATIVE, PYTHON_TESTS}
SELF_FILES = {SELF, CONTRACT}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties',
               'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
               'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
               'app/src/main/assets/translations-manifest.json'}
REPLAY_STEPS = (
    ('tools/build_easy_hindi.py',),
    (OLD + '/prior_review.py', '--snapshot', '{prior_baseline}'),
    ('tools/build_content.py',),
    (OLD + '/publication.py',),
    (OLD + '/test_publication.py',),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path):
    safe_relative(path)
    return git('show', BASELINE + ':' + path)


def safe_relative(path):
    p = PurePosixPath(path)
    require(isinstance(path, str) and path and not p.is_absolute() and '..' not in p.parts
            and p.as_posix() == path, 'Unsafe publication path: ' + str(path))


def safe_bytes(root, path, mode=None):
    safe_relative(path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected input: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'Accepted file mode changed: ' + path)
    return target.read_bytes()


def authenticate_baseline(expected_tree=BASELINE_TREE):
    require(expected_tree == BASELINE_TREE == git('rev-parse', BASELINE + '^{tree}').decode().strip(),
            'Authenticated baseline Git tree differs')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted Git entry: ' + path)
        entries[path] = (mode, digest)
    require(len(entries) == BASELINE_FILES, 'Accepted baseline inventory differs')
    return entries


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Publication control seal declaration differs')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(sha(raw) == CONTRACT_SHA256, 'Pinned publication contract changed or is not sealed')
    contract = load_json(raw)
    require(set(contract) == {'schema', 'baselineCommit', 'baselineTree', 'edition', 'transitions',
                              'addedFiles', 'metadataUpdates', 'controlCodeSha256'}, 'Publication contract schema differs')
    require((contract['schema'], contract['baselineCommit'], contract['baselineTree'], contract['edition']) ==
            (1, BASELINE, BASELINE_TREE, EDITION), 'Publication contract baseline or edition differs')
    transitions = contract['transitions']
    require(set(transitions) <= ALLOWED_TRANSITIONS and SOURCE_PATHS | GENERATED_PATHS | MANIFESTS <= set(transitions),
            'Exact changed-file scope differs')
    for path, item in transitions.items():
        safe_relative(path)
        require(set(item) == {'beforeGitBlob', 'sha256'}
                and re.fullmatch('[0-9a-f]{40}', item['beforeGitBlob'])
                and re.fullmatch('[0-9a-f]{64}', item['sha256']), 'Invalid publication transition: ' + path)
    require(SELF_FILES <= set(contract['addedFiles']), 'Publication controls absent from new inventory')
    for path, item in contract['addedFiles'].items():
        safe_relative(path)
        require(path.startswith(DIRECTORY + '/') and set(item) == {'mode', 'sha256'}
                and item['mode'] == '100644', 'Unexpected new publication input: ' + path)
        require((item['sha256'] is None if path in SELF_FILES else
                 isinstance(item['sha256'], str) and re.fullmatch('[0-9a-f]{64}', item['sha256'])),
                'New review input needs an exact digest: ' + path)
    require(sha(normalized_control(safe_bytes(root, SELF))) == contract['controlCodeSha256'],
            'Publication control implementation differs from its reviewed seal')
    return contract


def in_scope(ref):
    require(isinstance(ref, str) and re.fullmatch(r'\d+:\d+', ref), 'Invalid ayah reference')
    surah, ayah = map(int, ref.split(':'))
    return (46 <= surah <= 50 and ayah > 0) or (surah == 51 and 1 <= ayah <= 30)


def verify_source_scope(root=ROOT):
    changed = []
    for path in sorted(SOURCE_PATHS):
        before, after = load_json(original(path)), load_json(safe_bytes(root, path))
        require([a['ref'] for a in before] == [a['ref'] for a in after], 'Source ayah inventory differs: ' + path)
        for a, b in zip(before, after):
            if a != b:
                require(in_scope(a['ref']), 'Outside Para 26 source row changed: ' + a['ref'])
                changed.append(a['ref'])
    for path in ('data/easy-hindi/051.json', 'app/src/main/assets/easy-hindi/051.json'):
        before, after = load_json(original(path)), load_json(safe_bytes(root, path))
        if isinstance(before, list):
            require([a['ref'] for a in before] == [a['ref'] for a in after], 'Expanded ayah inventory differs')
            require([a for a in before if not in_scope(a['ref'])] ==
                    [a for a in after if not in_scope(a['ref'])], 'Preserved Para 27 expanded rows changed')
        else:
            require(set(before) == set(after) and set(before['verses']) == set(after['verses']),
                    'Runtime surah inventory differs')
            require({k: v for k, v in before['verses'].items() if int(k) > 30} ==
                    {k: v for k, v in after['verses'].items() if int(k) > 30}, 'Preserved Para 27 runtime rows changed')
    return changed


def verify_prior_fixtures(root=ROOT):
    changed = 0
    for path in sorted(PRIOR_FIXTURES):
        before, after = load_json(original(path)), load_json(safe_bytes(root, path))
        require(isinstance(before, list) and isinstance(after, list) and len(before) == len(after),
                'Inherited fixture inventory changed: ' + path)
        for a, b in zip(before, after):
            ref = a.get('ref') or f'{a.get("surah")}:{a.get("ayah")}'
            new_ref = b.get('ref') or f'{b.get("surah")}:{b.get("ayah")}'
            require(ref == new_ref, 'Inherited fixture coordinate changed: ' + path)
            if a != b:
                require(in_scope(ref), 'Outside Para 26 inherited fixture changed: ' + ref)
                changed += 1
    return changed


def python_manifest(raw):
    tree = ast.parse(raw)
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
            require(len(keys) == len(set(keys)), 'Duplicate Python metadata key')
    assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == 'manifest']
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Dict), 'Builder manifest shape changed')
    node = assignments[0]
    require(all(isinstance(key, ast.Constant) and isinstance(key.value, str) for key in node.value.keys),
            'Builder metadata keys must be explicit')
    values = {key.value: value for key, value in zip(node.value.keys, node.value.values)}
    node.value = ast.Constant(value='REVIEW_METADATA')
    return ast.dump(tree), values


def verify_builder(raw, updates):
    before_logic, before = python_manifest(original(BUILDER))
    after_logic, after = python_manifest(raw)
    require(before_logic == after_logic, 'Builder logic changed outside review metadata')
    expected = {**before, **{key: ast.parse(repr(value), mode='eval').body for key, value in updates.items()}}
    require({k: ast.dump(v) for k, v in after.items()} == {k: ast.dump(v) for k, v in expected.items()},
            'Builder metadata differs from reviewed values')


def verify_manifest(raw, updates, root=ROOT):
    before, after = load_json(original(MANIFEST)), load_json(raw)
    require(updates.get('version') == EDITION, 'Publication edition differs')
    require(set(updates) & set(before) <= {'version', 'reviewStatus', 'latestAudit'},
            'Old audit metadata cannot be replaced')
    require(any(value == before['latestAudit'] for key, value in updates.items() if key not in before),
            'Previous latest-audit receipt must be retained')
    old_status, new_status = before['reviewStatus'].split('; '), updates['reviewStatus'].split('; ')
    require(new_status[:-2] == old_status[:-1] and new_status[-1] == old_status[-1]
            and new_status[-2].startswith('JUZ_26_'), 'Accepted review-status history changed')
    expected = copy.deepcopy(before)
    expected.update(copy.deepcopy(updates))
    for item in expected['surahs']:
        if item['surah'] in SURAHS:
            item['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{item["surah"]:03}.json'))
            item['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{item["surah"]:03}.json'))
    require(after == expected, 'Manifest lost accepted metadata or changed outside Para 26')


def verify_test_inventory(root=ROOT):
    pattern = rb'@Test\s+public\s+void\s+([A-Za-z_$][\w$]*)\s*\('
    before = re.findall(pattern, original(NATIVE))
    after = re.findall(pattern, safe_bytes(root, NATIVE))
    require(len(after) == len(set(after)) and set(before) <= set(after), 'Native test inventory lost an accepted test')
    require(len(before) == 217, 'Accepted native test count differs')
    def names(raw):
        tree = ast.parse(raw)
        return {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name.startswith('test_')}
    require(names(original(PYTHON_TESTS)) <= names(safe_bytes(root, PYTHON_TESTS)),
            'Python test inventory lost an accepted test')
    return len(after)


def expected_workflow(raw):
    text = raw.decode()
    marker = "      - '" + OLD + "/**'\n"
    require(text.count(marker) == 2, 'Accepted workflow path inventory differs')
    text = text.replace(marker, marker + "      - '" + DIRECTORY + "/**'\n")
    marker = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(marker) == 1, 'Accepted offline step differs')
    preparation = '''      - name: Prepare the accepted Para 27 publication for Para 26 integration
        run: |
          set -euo pipefail
          accepted=78d1f837bf302a1491d2b22427d06a97987ff960
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{tree}")" = a3dc9ef6eb18cdee903fbfb5e034f5054d83d911
          snapshot="$RUNNER_TEMP/accepted-para27-before-para26"
          git clone --no-checkout --shared . "$snapshot"
          # A shallow clone may not retain shared alternates or unreferenced history.
          git -C "$snapshot" fetch --no-tags --depth=1 origin "$accepted" 0e39094e8b8f3c1006e3576400538d4b74d915b2 a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e 2b1a19b373ae9ee49368608422a9e580db32d74c 4a18c3fa57c26af364aeb6b8ea1116a10c4adb7a
          git -C "$snapshot" checkout --detach "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(marker, preparation + marker)
    old = f'          python3 {OLD}/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n'
    require(text.count(old) == 1, 'Accepted historical replay command differs')
    new = (f'          python3 {DIRECTORY}/verify_semantics.py\n'
           f'          python3 {DIRECTORY}/test_semantics.py\n'
           f'          python3 {DIRECTORY}/publication.py --replay "$RUNNER_TEMP/accepted-para27-before-para26" '
           '--prior-baseline "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    text = text.replace(old, new)
    for filename in ('publication.py', 'test_publication.py'):
        old = f'          python3 {OLD}/{filename}\n'
        require(text.count(old) == 1, 'Accepted publication command differs: ' + filename)
        text = text.replace(old, f'          python3 {DIRECTORY}/{filename}\n')
    return text.encode()


def verify_workflow(raw):
    require(raw == expected_workflow(original(WORKFLOW)), 'Workflow changed beyond exact historical replay and new live gates')


def verify_content_manifest(raw, root=ROOT):
    before, after = load_json(original(CONTENT_MANIFEST)), load_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Quran pack metadata changed outside generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite digest does not match the generated pack')


def verify_file(path, raw, entries, contract, root=ROOT):
    if path == CONTENT_MANIFEST:
        verify_content_manifest(raw, root)
    elif path in contract['transitions']:
        item = contract['transitions'][path]
        require(entries[path][1] == item['beforeGitBlob'] and sha(raw) == item['sha256']
                and blob(raw) != entries[path][1], 'Exact reviewed publication transition differs: ' + path)
    else:
        require(blob(raw) == entries[path][1], 'Preserved accepted input changed: ' + path)


def verify_extra_paths(root, accepted):
    root = Path(root)
    for parent, directories, files in os.walk(root, followlinks=False):
        for name in list(directories):
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            require(not path.is_symlink(), 'Redirected directory: ' + relative)
            if relative in LOCAL_DIRECTORIES:
                directories.remove(name)
        for name in files:
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            if relative in accepted or relative in LOCAL_FILES:
                continue
            bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
            if Path(parent).name == '__pycache__' and bytecode:
                source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(root).as_posix()
                if source in accepted:
                    continue
            raise ValueError('Unexpected publication input: ' + relative)


def verify_generated(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as B
    canonical = B.canonical_words(Path(root))
    for surah in SURAHS:
        rows = load_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            arabic = canonical[authored['ref']]
            row = B.enrich(B.refine(copy.deepcopy(authored)), arabic)
            B.check_row(row, canonical)
            runtime['verses'][row['ref'].split(':')[1]] = {
                'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                'wordCount': len(arabic),
                'clauses': [B.runtime_clause(c, row.get('wordMeanings', {}), arabic) for c in row['clauses']]}
            exported.append(B.expanded(row, arabic))
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                            (f'data/easy-hindi/{surah:03}.json', exported)):
            require(safe_bytes(root, path) == B.encode(value), 'Generated Hindi file is stale: ' + path)


def verify(root=ROOT):
    root = Path(root).resolve()
    entries, contract = authenticate_baseline(), load_contract(root)
    require(not set(entries) & set(contract['addedFiles']), 'New review inventory overwrites an accepted file')
    for path, (mode, _) in entries.items():
        verify_file(path, safe_bytes(root, path, mode), entries, contract, root)
    for path, item in contract['addedFiles'].items():
        raw = safe_bytes(root, path, item['mode'])
        require(raw.strip() and (path in SELF_FILES or sha(raw) == item['sha256']),
                'Reviewed evidence or verification input changed: ' + path)
    verify_extra_paths(root, set(entries) | set(contract['addedFiles']))
    changed = verify_source_scope(root)
    migrated = verify_prior_fixtures(root)
    verify_builder(safe_bytes(root, BUILDER), contract['metadataUpdates'])
    for path in MANIFESTS:
        verify_manifest(safe_bytes(root, path), contract['metadataUpdates'], root)
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Runtime and exported manifests differ')
    methods = verify_test_inventory(root)
    verify_workflow(safe_bytes(root, WORKFLOW))
    verify_generated(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE, 'edition': EDITION,
            'preservedBaselineFiles': len(entries) - len(contract['transitions']),
            'exactTransitionFiles': len(contract['transitions']), 'newReviewFiles': len(contract['addedFiles']),
            'changedSourceRows': len(changed), 'changedRefs': changed, 'inheritedFixtureMigrations': migrated,
            'nativeTestCount': methods, 'outsidePara26Preserved': True}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT.resolve() and ROOT.resolve() not in snapshot.parents,
            'Historical replay cannot use the live checkout')
    require(git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Replay checkout must point to the authenticated accepted baseline')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted replay file changed: ' + path)
    verify_extra_paths(snapshot, set(entries))


def replay(snapshot, prior_baseline):
    snapshot, prior_baseline = Path(snapshot).resolve(), Path(prior_baseline).resolve()
    require(snapshot != prior_baseline, 'Historical snapshots must be distinct')
    verify()
    entries = authenticate_baseline()
    authenticate_snapshot(snapshot, entries)
    require(git('rev-parse', 'HEAD', root=prior_baseline).decode().strip() == PRIOR_BASELINE
            and git('rev-parse', 'HEAD^{tree}', root=prior_baseline).decode().strip() == PRIOR_TREE,
            'Preceding Para 27 replay baseline differs')
    commands = [tuple(str(prior_baseline) if arg == '{prior_baseline}' else arg for arg in step)
                for step in REPLAY_STEPS]
    try:
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        environment.pop('PYTHONPATH', None)
        for arguments in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(arguments), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / arguments[0]), *arguments[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'unchangedReplayCommands': [list(step) for step in commands],
            'liveAndAcceptedTreesAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path, help='Detached accepted-baseline checkout outside the live repository')
    parser.add_argument('--prior-baseline', type=Path, help='Existing authenticated predecessor checkout for unchanged prior_review')
    args = parser.parse_args()
    require((args.replay is None) == (args.prior_baseline is None), 'Supply both historical replay checkout paths')
    print(json.dumps(replay(args.replay, args.prior_baseline) if args.replay else verify(), ensure_ascii=False, indent=2))
