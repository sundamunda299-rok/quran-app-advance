#!/usr/bin/env python3
"""Preserve accepted Para 29 and the exact published Para 28 followup together.

The two pinned Git trees supply the content expectations. This gate does not
derive an expected content snapshot from the candidate being tested. Only the
reviewed manifest integration, native helper combination, workflow routing and
this directory's integration documentation are allowed to differ.
"""
from __future__ import annotations

import ast
import copy
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASE = 'a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e'
MAIN = '2b1a19b373ae9ee49368608422a9e580db32d74c'
REVIEW = '4a18c3fa57c26af364aeb6b8ea1116a10c4adb7a'
TREES = {
    BASE: 'c0ae4f6645de433da1baa0b2beeade9f15a5f0e9',
    MAIN: '5fe989b97328eb7f00a254573fd13afe75259316',
    REVIEW: '231fbb299dd88977307323cb0e4fb332cdf7aaee',
}
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
VERIFY_REVIEW = DIRECTORY + '/verify_review.py'
INTEGRATION_FILES = {DIRECTORY + '/' + name for name in ('verify_integration.py', 'test_integration.py')}
CONFLICTS = MANIFESTS | {NATIVE, WORKFLOW, BUILDER}
EDITIONS = ('1.3.67', '1.3.68')
CHANGED_AYAHS = {'59:7', '59:19', '59:21', '60:1', '60:2', '62:3', '64:4', '64:9',
                 '64:11', '64:15', '65:5', '65:7', '65:11', '66:3', '66:6', '66:12'}
OLD_CONTINUATION = 'paraTwentyEightContinuationsOpenFourExactEarlierWords'
NEW_CONTINUATION = 'paraTwentyEightContinuationsOpenFiveExactEarlierWords'
ADDED_METHODS = {
    'paraTwentyEightFollowupSharedContributionsStayExactAtBothWidths',
    'paraTwentyEightFollowupHindiPrimaryOwnersStayExactAtBothWidths',
    'paraTwentyEightFollowupWordCardsKeepTheirReviewedMeanings',
}
# Independently reviewed combination: accepted Para 29 helpers plus precisely
# the published Para 28 count assertion and four-to-five-fragment report change.
HELPERS_SHA256 = 'f72b84f5870fff46164099b30b50dfed370b647e5ad16570a16f9f61153feeca'
WORKFLOW_SHA256 = '7078f93ceb2fdccae7da8658de13ecbdd6c7de1a09f967ec016a5a06500491ca'
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties',
               'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
               'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
               'app/src/main/assets/translations-manifest.json'}


def require(value, message):
    if not value:
        raise ValueError(message)


def git(*arguments):
    return subprocess.check_output(['git', '-C', str(ROOT), *arguments])


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON metadata key: ' + key)
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


@lru_cache(maxsize=None)
def original(ref, path):
    return git('show', ref + ':' + path)


def authenticate(ref, expected_tree):
    require(git('rev-parse', ref + '^{tree}').decode().strip() == expected_tree,
            'Authenticated Git tree differs: ' + ref)
    if ref != BASE:
        # Read raw commit parents: this also works in CI's shallow fetches.
        parents = re.findall(r'^parent (\w+)$', git('cat-file', '-p', ref).decode(), re.M)
        require(parents == [BASE], 'The two publications must share the authenticated base')
    entries = {}
    for record in git('ls-tree', '-r', '-z', ref).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, sha = metadata.decode().split()
        path = name.decode()
        require(kind == 'blob' and mode in ('100644', '100755')
                and not PurePosixPath(path).is_absolute() and '..' not in PurePosixPath(path).parts,
                'Unsupported authenticated Git entry: ' + path)
        entries[path] = (mode, sha)
    return entries


@lru_cache(maxsize=1)
def expected_entries():
    base, main, review = (authenticate(ref, TREES[ref]) for ref in (BASE, MAIN, REVIEW))
    require(set(base) <= set(main) and set(base) <= set(review), 'Publication deleted accepted files')
    delta = {path for path in review if review[path] != base.get(path)}
    overlap = {path for path in delta if main.get(path) != base.get(path)}
    require(len(delta) == 50 and overlap == CONFLICTS, 'Published integration scope differs')
    expected = dict(main)
    for path in delta - CONFLICTS:
        expected[path] = review[path]
    changes = set()
    for surah in range(58, 67):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        before, after = (load_json(original(ref, path)) for ref in (BASE, REVIEW))
        require([row['ref'] for row in before] == [row['ref'] for row in after],
                'Published Para 28 ayah inventory differs')
        changes.update(b['ref'] for a, b in zip(before, after) if a != b)
    require(changes == CHANGED_AYAHS, 'Exactly the 16 published Para 28 rows must change')
    return expected


def expected_metadata(base, main, review):
    """Merge only the review receipts; preserve every accepted main value."""
    expected = copy.deepcopy(main)
    for key in set(review) - set(base):
        require(key not in main or main[key] == review[key], 'Incompatible accepted audit receipt: ' + key)
        expected[key] = copy.deepcopy(review[key])
    expected['version'] = EDITIONS[1]
    expected['paraTwentyEightFollowupReview']['edition'] = EDITIONS[1]
    expected['priorJuzTwentyNineLineReviewAudit'] = copy.deepcopy(main['latestAudit'])
    expected['latestAudit'] = copy.deepcopy(review['latestAudit'])
    require(len(base['surahs']) == len(main['surahs']) == len(review['surahs']),
            'Authenticated manifest inventories differ')
    expected['surahs'] = [copy.deepcopy(r if r != b else m)
                          for b, m, r in zip(base['surahs'], main['surahs'], review['surahs'])]
    return expected


def verify_manifest(raw):
    parents = [load_json(original(ref, 'data/easy-hindi/manifest.json')) for ref in (BASE, MAIN, REVIEW)]
    require(load_json(raw) == expected_metadata(*parents),
            'Integrated manifest lost accepted metadata or changed the reviewed publication')


def python_manifest(raw):
    tree = ast.parse(raw)
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant)
                    and isinstance(key.value, str)]
            require(len(keys) == len(set(keys)), 'Duplicate Python metadata key')
    assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == 'manifest']
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Dict), 'Builder manifest shape changed')
    node = assignments[0]
    require(all(isinstance(key, ast.Constant) and isinstance(key.value, str) for key in node.value.keys),
            'Builder manifest keys must be explicit')
    values = {key.value: value for key, value in zip(node.value.keys, node.value.values)}
    node.value = ast.Constant(value='REVIEW_METADATA')
    return ast.dump(tree), values


def verify_builder(raw):
    (base_logic, base), (main_logic, main), (review_logic, review) = (
        python_manifest(original(ref, BUILDER)) for ref in (BASE, MAIN, REVIEW))
    logic, current = python_manifest(raw)
    require(logic == main_logic == base_logic == review_logic, 'Hindi builder logic changed outside metadata')
    expected = copy.deepcopy(main)
    for key in set(review) - set(base):
        require(key not in main or ast.dump(main[key]) == ast.dump(review[key]), 'Conflicting builder receipt')
        expected[key] = copy.deepcopy(review[key])
    expected['version'] = ast.Constant(value=EDITIONS[1])
    followup = expected['paraTwentyEightFollowupReview']
    for index, key in enumerate(followup.keys):
        if isinstance(key, ast.Constant) and key.value == 'edition':
            followup.values[index] = ast.Constant(value=EDITIONS[1])
    expected['priorJuzTwentyNineLineReviewAudit'] = main['latestAudit']
    expected['latestAudit'] = review['latestAudit']
    require({key: ast.dump(value) for key, value in current.items()} ==
            {key: ast.dump(value) for key, value in expected.items()},
            'Builder must preserve all accepted metadata and only the reviewed integration')


def native_methods(raw):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    methods, ranges = {}, []
    for match in re.finditer(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', code):
        start = code.find('{', match.end())
        require(start >= 0, 'Missing native method body')
        end, depth = start + 1, 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0 and match[1] not in methods, 'Duplicate/incomplete native method')
        methods[match[1]] = text[match.start():end]
        ranges.append((match.start(), end))
    require(len(methods) == len(re.findall(r'@Test\b', code)), 'Unrecognized native annotation')
    for start, end in reversed(ranges):
        text = text[:start] + text[end:]
    helpers = '\n'.join(line.strip() for line in text.splitlines() if line.strip())
    return methods, hashlib.sha256(helpers.encode()).hexdigest()


def verify_native(raw):
    main, _ = native_methods(original(MAIN, NATIVE))
    review, _ = native_methods(original(REVIEW, NATIVE))
    current, helpers = native_methods(raw)
    require(len(main) == 208 and len(review) == 207, 'Authenticated native inventories differ')
    expected = dict(main)
    del expected[OLD_CONTINUATION]
    expected.update({name: review[name] for name in ADDED_METHODS | {NEW_CONTINUATION}})
    require(len(current) == 211 and current == expected,
            'Accepted native methods or exact reviewed Para 28 additions changed')
    require(helpers == HELPERS_SHA256, 'Reviewed combined native helpers changed')


def safe_bytes(root, path, mode=None):
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected input: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'Accepted file mode changed: ' + path)
    return target.read_bytes()


def verify_file(path, raw, root=ROOT):
    if path in MANIFESTS:
        verify_manifest(raw)
    elif path == BUILDER:
        verify_builder(raw)
    elif path == NATIVE:
        verify_native(raw)
    elif path == WORKFLOW:
        require(hashlib.sha256(raw).hexdigest() == WORKFLOW_SHA256, 'Reviewed workflow or inherited gates changed')
    elif path == VERIFY_REVIEW:
        before = original(REVIEW, path)
        require(before.count(b"'1.3.67'") == 1 and raw == before.replace(b"'1.3.67'", b"'1.3.68'"),
                'Followup semantic gate changed beyond the integrated edition number')
    elif path == DIRECTORY + '/README.md':
        require(raw.strip(), 'Integration documentation is missing')
    elif path == CONTENT_MANIFEST and blob(raw) != expected_entries()[path][1]:
        before, current = load_json(original(MAIN, path)), load_json(raw)
        require(set(before) == set(current) and
                {key for key in before if before[key] != current[key]} == {'sqlite_sha256'} and
                current['sqlite_sha256'] == hashlib.sha256(safe_bytes(root, 'app/src/main/assets/quran.sqlite')).hexdigest(),
                'Unauthenticated generated Quran SQLite manifest')
    else:
        require(path in expected_entries() and blob(raw) == expected_entries()[path][1],
                'Authenticated publication changed: ' + path)


def verify_extra_paths(root, accepted):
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
            if relative in accepted or relative in LOCAL_FILES or relative in INTEGRATION_FILES:
                continue
            bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
            if Path(parent).name == '__pycache__' and bytecode:
                source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(root).as_posix()
                if source in accepted or source in INTEGRATION_FILES:
                    continue
            raise ValueError('Unexpected integration file: ' + relative)


def verify(root=ROOT):
    root = Path(root).resolve()
    entries = expected_entries()
    for path, (mode, _) in entries.items():
        verify_file(path, safe_bytes(root, path, mode), root)
    for path in INTEGRATION_FILES:
        require(safe_bytes(root, path, '100644').strip(), 'Missing integration control: ' + path)
    require(safe_bytes(root, 'data/easy-hindi/manifest.json') ==
            safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'), 'Published manifests differ')
    verify_extra_paths(root, set(entries))
    return {'status': 'PASS', 'acceptedMain': MAIN, 'acceptedMainTree': TREES[MAIN],
            'publishedPara28': REVIEW, 'publishedPara28Tree': TREES[REVIEW],
            'preservedPublicationFiles': len(entries), 'exactChangedPara28Ayahs': len(CHANGED_AYAHS),
            'unchangedAcceptedNativeMethods': 207, 'exactReplacedContinuationMethods': 1,
            'exactAdditionalNativeMethods': 3, 'nativeMethods': 211, 'integratedEdition': EDITIONS[1]}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
