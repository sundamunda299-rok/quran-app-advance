#!/usr/bin/env python3
"""Authenticate the reviewed Para 26/main union and replay both parent workflows.

The two parent Git trees remain the authority for every inherited byte. This
integration never changes an old publication seal to make it accept a new tree.
Only six shared integration files have new, separately sealed successors. The
unchanged historical gates run in their exact parent checkouts; the current
Para 20, 21, 24, 25, 26, 27 and 29 semantic cases run against the live combined data.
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
MAIN = '4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2'
MAIN_TREE = '34f6cc5e516c7e96f832776c758b46836592a483'
REVIEWED = 'c25ac9e70ad5109fa8dfca226e4559770ed9f370'
REVIEWED_TREE = '21bb2ebd5d493b3c0de1d45849186a2af26ef2c6'
COMMON = '78d1f837bf302a1491d2b22427d06a97987ff960'
COMMON_TREE = 'a3dc9ef6eb18cdee903fbfb5e034f5054d83d911'
EDITION = '1.3.76'
CONTRACT_SHA256 = '3d4d5c798ddedac3e80629aab563d2a5118a2274a2945e6cf628e607bd834004'
CONTRACT = DIRECTORY + '/integration-contract.json'
SELF = DIRECTORY + '/verify_integration.py'
PARA26 = 'docs/easy-hindi-reviews/juz-26-deep-review-2026-12-09'
PARA20 = 'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09'
PARA21 = 'docs/easy-hindi-reviews/juz-21-deep-review-2026-12-09'
PARA24 = 'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09'
PARA25 = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
PARA27_SECOND = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
PARA27_FRESH = 'docs/easy-hindi-reviews/juz-27-fresh-reread-2026-12-09'
PARA29 = 'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
MANIFESTS = {MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
PREDECESSOR = DIRECTORY + '/para25-literal-predecessor.json'
LITERAL = 'docs/easy-hindi-reviews/juz-25-26-review/literal-cases.json'
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in range(46, 52)}
GENERATED_PATHS = {f'{prefix}/{s:03}.json' for s in range(46, 52)
                   for prefix in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
FIXTURE_PATHS = {f'docs/easy-hindi-reviews/juz-25-26-review/{kind}-cases.json'
                 for kind in ('literal', 'reverse', 'note')}
REVIEWED_PATHS = SOURCE_PATHS | GENERATED_PATHS | FIXTURE_PATHS
SHARED_PATHS = MANIFESTS | {BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS}
INTEGRATION_FILES = {DIRECTORY + '/' + name for name in (
    'README.md', 'verify_integration.py', 'test_integration.py',
    'seal_contract.py', 'integration-contract.json', 'para25-literal-predecessor.json',
    'run_parallel_reader.py', 'test_parallel_reader.py')}
SELF_FILES = {SELF, CONTRACT}
STATUS_ADDITION = 'JUZ_26_FRESH_WORD_CARD_AND_BIDIRECTIONAL_OWNER_REVIEW_COMPLETED'
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties',
               'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
               'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
               'app/src/main/assets/translations-manifest.json'}
PARENTS = {'main': (MAIN, MAIN_TREE), 'para26': (REVIEWED, REVIEWED_TREE)}
# These are the exact directories and immutable pins used by the two original
# workflows. accepted-para27 is their archive checkout, without a .git directory.
SNAPSHOTS = {
    'accepted-para27': ('b15599933db3cbecf4119ad4fbb7fb2b535c7391',
                        '79ab0aea5a385ac7df37f42150f282e5b95e488c', False),
    'accepted-para29': ('2b1a19b373ae9ee49368608422a9e580db32d74c',
                        '5fe989b97328eb7f00a254573fd13afe75259316', True),
    'accepted-para27-second-baseline': ('0e39094e8b8f3c1006e3576400538d4b74d915b2',
                                      '45e1149da22c172c2cb18152144a42c2a1c4cb4e', True),
    'accepted-para27-fresh-baseline': (COMMON, COMMON_TREE, True),
    'accepted-para27-before-para26': (COMMON, COMMON_TREE, True),
    'accepted-para25-fresh-baseline': ('ae01510318a6ddf82c4bb7d3606fd6d9842864d8',
                                     '1908ce14b7bf2987a21ec963edc336b5b7f86433', True),
    'accepted-para25-fresh-publication': ('23dc4622397386c1f2b3b559bd116190f7648ad6',
                                        'ea05a41690cf500a7b866c89b3c25eba6eb60b8c', True),
    'accepted-para24-publication': ('8578ddd508b53b78df2295a4a92f5f7c2d316787',
                                    '2fabbab134d11c11b663b5eae4f02b75cbb00acc', True),
    'accepted-para20-publication': ('7200dccee529bcfaae322b8278fa1da0a2737def',
                                    'b363fe71b304550cf905cbca053dc980295d014c', True),
    'accepted-para24-integrated-publication': ('5c2e1e987112bcfbe9b571cc11b8642d3613969f',
                                               '255379f6a78c0f3e091a799976315369a28dda6b', True),
    'accepted-para24-main20-publication': ('dd3e027c6f2488f11214347a2594b03641857771',
                                          '7d9c8d198397c38a11407c8f7c5bcf070a224b6f', True),
}
PARENT_SNAPSHOTS = {
    'main': ('accepted-para27', 'accepted-para29', 'accepted-para27-second-baseline',
             'accepted-para27-fresh-baseline', 'accepted-para25-fresh-baseline',
             'accepted-para25-fresh-publication', 'accepted-para24-publication',
             'accepted-para20-publication', 'accepted-para24-integrated-publication',
             'accepted-para24-main20-publication'),
    'para26': ('accepted-para27', 'accepted-para29', 'accepted-para27-second-baseline',
               'accepted-para27-before-para26'),
}


def require(condition, message):
    if not condition:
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


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(commit, path):
    safe_relative(path)
    return git('show', commit + ':' + path)


def safe_relative(path):
    require(isinstance(path, str) and path, 'Empty publication path')
    parsed = PurePosixPath(path)
    require(not parsed.is_absolute() and '..' not in parsed.parts and parsed.as_posix() == path,
            'Unsafe publication path: ' + path)


def safe_bytes(root, path, mode=None):
    safe_relative(path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected input: ' + path)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + path)
    return target.read_bytes()


@lru_cache(maxsize=None)
def entries(commit, tree):
    require(re.fullmatch('[0-9a-f]{40}', commit) is not None
            and git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Parent Git tree does not match its fixed pin')
    result = {}
    for record in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755') and path not in result,
                'Unsupported or duplicate parent Git entry: ' + path)
        result[path] = (mode, digest)
    require(result, 'Empty authenticated parent tree')
    return result


def expected_parent_files():
    accepted, reviewed = entries(MAIN, MAIN_TREE), entries(REVIEWED, REVIEWED_TREE)
    require(REVIEWED_PATHS <= set(accepted) & set(reviewed), 'Reviewed transition path is missing')
    result = {path: ('main', mode, digest) for path, (mode, digest) in accepted.items()}
    for path in sorted(REVIEWED_PATHS):
        mode, digest = reviewed[path]
        result[path] = ('para26', mode, digest)
    additions = {path for path in reviewed if path.startswith(PARA26 + '/')}
    require(len(additions) == 22 and not additions & set(accepted),
            'The complete immutable Para 26 review directory must be added')
    for path in additions:
        mode, digest = reviewed[path]
        result[path] = ('para26', mode, digest)
    require(not INTEGRATION_FILES & set(result), 'New integration evidence overwrites an existing input')
    return result


def check_parent_file(path, raw, expected):
    require(path in expected and blob(raw) == expected[path][2],
            'Input differs from its reviewed parent: ' + path)


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Integration seal declaration differs')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def validate_contract(raw, control_raw, expected_seal):
    require(sha(raw) == expected_seal and expected_seal != '0' * 64,
            'Integration contract is unsealed or changed')
    contract = read_json(raw)
    require(set(contract) == {'schema', 'parents', 'edition', 'sharedFiles', 'integrationFiles',
                              'parentOfflineSha256', 'controlCodeSha256'}, 'Integration contract schema differs')
    require(contract['schema'] == 1 and contract['edition'] == EDITION
            and contract['parents'] == {key: {'commit': value[0], 'tree': value[1]}
                                       for key, value in PARENTS.items()}, 'Integration parents or edition differ')
    require(set(contract['sharedFiles']) == SHARED_PATHS
            and set(contract['integrationFiles']) == INTEGRATION_FILES,
            'Sealed shared-file or new-file inventory differs')
    for path, item in {**contract['sharedFiles'], **contract['integrationFiles']}.items():
        require(set(item) == {'mode', 'sha256'} and item['mode'] == '100644',
                'Invalid sealed file entry: ' + path)
        require(item['sha256'] is None if path in SELF_FILES else
                isinstance(item['sha256'], str) and re.fullmatch('[0-9a-f]{64}', item['sha256']) is not None,
                'Missing exact integration file digest: ' + path)
    require(contract['controlCodeSha256'] == sha(normalized_control(control_raw)),
            'Integration control changed outside its seal')
    require(contract['parentOfflineSha256'] == {
        name: sha(parent_offline_script(name).encode()) for name in PARENTS},
        'Original parent workflow commands were changed')
    return contract


def load_contract(root=ROOT):
    return validate_contract(safe_bytes(root, CONTRACT), safe_bytes(root, SELF), CONTRACT_SHA256)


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


def verify_content_manifest(raw, commit, root):
    before, after = read_json(original(commit, CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Content manifest changed outside generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(commit, CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite digest is not authenticated')


def verify_files(root=ROOT, contract=None):
    expected = expected_parent_files()
    for path, (parent, mode, _) in expected.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, MAIN, root)
        elif path not in SHARED_PATHS:
            check_parent_file(path, raw, expected)
    require(safe_bytes(root, PREDECESSOR, '100644') == original(MAIN, LITERAL),
            'Literal predecessor archive differs from accepted main')
    if contract is not None:
        for path, item in {**contract['sharedFiles'], **contract['integrationFiles']}.items():
            raw = safe_bytes(root, path, item['mode'])
            require(raw.strip() and (path in SELF_FILES or sha(raw) == item['sha256']),
                    'Reviewed integration successor changed: ' + path)
    verify_extra_paths(root, set(expected) | INTEGRATION_FILES)
    return len(expected)


def metadata_updates():
    before, reviewed = (read_json(original(commit, MANIFEST)) for commit in (MAIN, REVIEWED))
    statuses = before['reviewStatus'].split('; ')
    require(statuses[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED' and STATUS_ADDITION not in statuses,
            'Accepted review history has changed')
    return {'version': EDITION,
            'reviewStatus': '; '.join(statuses[:-1] + [STATUS_ADDITION, statuses[-1]]),
            'latestAudit': reviewed['latestAudit'],
            'paraTwentySixDeepReview20261209': reviewed['paraTwentySixDeepReview20261209'],
            'priorJuzTwentyOneDeepReviewAudit': before['latestAudit']}


def expected_manifest(root=ROOT):
    expected = read_json(original(MAIN, MANIFEST))
    expected.update(metadata_updates())
    for item in expected['surahs']:
        if 46 <= item['surah'] <= 51:
            item['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{item["surah"]:03}.json'))
            item['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{item["surah"]:03}.json'))
    return expected


def verify_manifest(raw, root=ROOT):
    require(read_json(raw) == expected_manifest(root),
            'Manifest lost accepted review history or changed outside the exact integration')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def retained_helper(root=ROOT):
    path = PARA27_SECOND + '/publication.py'
    require(safe_bytes(root, path) == original(MAIN, path), 'Retained publication utility changed')
    return module('para26_integration_retained_utilities', Path(root) / path)


def verify_metadata(root=ROOT):
    for path in MANIFESTS:
        verify_manifest(safe_bytes(root, path), root)
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Runtime and expanded manifests differ')
    helper = retained_helper(root)
    old_logic, old_values = helper.python_manifest(original(MAIN, BUILDER))
    current_logic, current_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(current_logic == old_logic, 'Builder executable logic changed')
    expected = {**old_values, **{key: ast.parse(repr(value), mode='eval').body
                                for key, value in metadata_updates().items()}}
    require({key: ast.dump(value) for key, value in current_values.items()} ==
            {key: ast.dump(value) for key, value in expected.items()}, 'Builder metadata differs from exact merged history')


def merged_methods(base, accepted, reviewed):
    require(set(base) <= set(accepted) & set(reviewed), 'A parent removed an inherited test method')
    result = dict(accepted)
    for name, body in reviewed.items():
        if name not in base or body != base[name]:
            require(name not in accepted or accepted[name] == base.get(name) or accepted[name] == body,
                    'Both parents independently changed a test method: ' + name)
            result[name] = body
    return result


def verify_native_inventory(raw, root=ROOT):
    helper = retained_helper(root)
    before, accepted, reviewed = (helper.native_methods(original(commit, NATIVE))[0]
                                 for commit in (COMMON, MAIN, REVIEWED))
    actual, _ = helper.native_methods(raw)
    require((len(before), len(accepted), len(reviewed)) == (217, 239, 221),
            'The authenticated parent native inventories differ')
    expected = merged_methods(before, accepted, reviewed)
    require(len(expected) == 243 and actual == expected,
            'Native test methods differ from the complete reviewed parent union')
    return len(actual)


def verify_python_inventory(raw, root=ROOT):
    helper = retained_helper(root)
    before, accepted, reviewed = (helper.python_tests(original(commit, PYTHON_TESTS))[0]
                                 for commit in (COMMON, MAIN, REVIEWED))
    actual, _ = helper.python_tests(raw)
    expected = merged_methods(before, accepted, reviewed)
    require(actual == expected, 'Python test methods differ from the complete reviewed parent union')
    expected_cases = helper.python_test_cases(original(MAIN, PYTHON_TESTS)) | helper.python_test_cases(original(REVIEWED, PYTHON_TESTS))
    require(helper.python_test_cases(raw) == expected_cases,
            'Concrete inherited Python test-case inventory changed')
    return len(expected_cases)


def live_para20(root=ROOT):
    """Use the accepted adjacent-para adapter to preserve every Para 20 row and case."""
    adapter = module('para26_integration_live_para20', Path(root) / PARA21 / 'para20_integration.py')
    result = adapter.verify_live(root)
    require((result['finalCrossReviewedAyahs'], result['ayahs'], result['bodyWords'],
             result['localHindiLexicalTargets']) == (63, 171, 2554, 5353)
            and result['preservedAcceptedPara20Rows'] == {'source': 171, 'runtime': 171, 'expanded': 171},
            'Accepted Para 20 content or lexical inventory changed')
    text = safe_bytes(root, NATIVE).decode()
    require(len(re.findall(r'if \(twentiethJuzOnly\) assertEquals\("5,353 local body targets and two openings in Para 20",\s*5377, hindiTouches\);', text)) == 1,
            'Accepted Para 20 native traversal aggregate changed')
    return result


def live_para21(root=ROOT):
    """Retain the accepted Para 21 source seals, compiler, semantic cases and readings."""
    gate = module('para26_integration_live_para21', Path(root) / PARA21 / 'verify_review.py')
    raw = safe_bytes(root, PARA21 + '/review-contract.json')
    require(sha(raw) == gate.CONTRACT_SHA256, 'Accepted Para 21 review contract changed')
    contract = read_json(raw)
    require((contract['baselineCommit'], contract['baselineTree']) == (gate.BASELINE, gate.BASELINE_TREE),
            'Accepted Para 21 reading baseline changed')
    for name, digest in contract['evidenceSha256'].items():
        require('/' not in name and sha(safe_bytes(root, PARA21 + '/' + name)) == digest,
                'Accepted Para 21 reading evidence changed: ' + name)
    changed, paragraphs = gate.verify_sources(contract, root)
    layers, canonical = gate.compile_layers(root)
    coverage = gate.verify_semantics(layers, canonical, root)
    require(coverage == contract['coverage'] and (changed, paragraphs) == (150, 43),
            'Accepted Para 21 source or semantic coverage changed')
    readings = gate.verify_readings(contract, layers, root)
    native_count = gate.verify_native_count(layers, coverage, safe_bytes(root, NATIVE), root)
    return {**coverage, **readings, **native_count,
            'changedSourceAyahs': changed, 'changedMainParagraphs': paragraphs}


def live_para24(root=ROOT):
    """Run the accepted Para 24 cases without its earlier whole-publication assumptions."""
    gate = module('para26_integration_live_para24', Path(root) / PARA24 / 'verify_integration.py')
    previous = gate.load_previous(root)
    published_seals = previous.load_seals(root)
    integration_seals = gate.load_seals(root)
    additional = gate.verify_additional_changes(integration_seals, root)
    changed = set(published_seals['sourceRows'])
    require(not (changed & additional), 'Accepted Para 24 original and additional changes overlap')
    paragraphs = set(published_seals['mainHindiRefs'])
    old, layers, counts = previous.verify_compilation(root)
    overlays, transitions = previous.transitioned_fixtures(published_seals, root)
    fixtures = gate.verify_para24_cases(previous, old, layers, overlays, root)
    require(counts == integration_seals['coverageCounts']
            and (len(changed | additional), len(paragraphs), fixtures['changedWordCards'],
                 fixtures['additionalChangedWordCards']) == (91, 16, 148, 14),
            'Accepted Para 24 content or structural coverage changed')
    return {**counts, **fixtures, 'publishedChangedAyahs': len(changed),
            'additionalChangedAyahs': len(additional), 'changedAyahs': len(changed | additional),
            'changedMainHindi': len(paragraphs), 'exactHistoricalTransitions': transitions}


def live_para25_changes(gate, root=ROOT):
    """Authenticate complete main files, then retain the exact in-scope Para 25 transitions."""
    ledger = read_json(safe_bytes(root, PARA25 + '/changes.json'))
    require((ledger['baselineCommit'], ledger['baselineTree']) == (gate.BASELINE, gate.BASELINE_TREE)
            and ledger['scope'] == {'firstRef': '41:47', 'lastRef': '45:37'},
            'Para 25 change receipt has the wrong baseline/scope')
    changes = {item['ref']: item for item in ledger['changes']}
    require(len(changes) == len(ledger['changes']) == len(gate.REVIEWED_ROWS) == 22
            and set(changes) == set(gate.REVIEWED_ROWS),
            'Exact independently reviewed Para 25 source changes are required')
    changed, paragraphs = set(), set()
    for path in sorted(gate.SOURCE_PATHS):
        raw = safe_bytes(root, path)
        require(raw == original(MAIN, path), 'Complete accepted main source changed: ' + path)
        before = [row for row in read_json(gate.original(path)) if row['ref'] in gate.REFS]
        after = [row for row in read_json(raw) if row['ref'] in gate.REFS]
        changed |= gate.check_source_transition(before, after, changes)
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(changed == set(gate.REVIEWED_ROWS) and paragraphs == gate.MAIN_HINDI_REFS,
            'Exact accepted Para 25 source transitions changed')
    for path in sorted(gate.GENERATED_PATHS):
        require(safe_bytes(root, path) == original(MAIN, path),
                'Complete accepted main generated content changed: ' + path)
    return changed, paragraphs


def live_para25(root=ROOT):
    """Retain exact old/current Para 25 cases without mutating its sealed gate."""
    gate = module('para26_integration_live_para25', Path(root) / PARA25 / 'verify_integration.py')
    changed, paragraphs = live_para25_changes(gate, root)
    layers, counts = gate.verify_compilation(root)
    readings = gate.verify_reading_receipts(layers, root)
    transition = read_json(safe_bytes(root, PARA25 + '/native-fixture-transitions.json'))
    # Main's immutable predecessor bytes remain available in the separately
    # authenticated archive. Para 26 alters only other rows in the live file.
    rows = {path: read_json(original(MAIN, path)) for path in transition['files']}
    for directory in (PARA27_SECOND, PARA27_FRESH):
        previous = read_json(safe_bytes(root, directory + '/native-fixture-transition-cases.json'))
        for item in previous['transitions']:
            path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if path in rows:
                require(rows[path][item['index']] == item['before'], 'Inherited fixture layer ordering differs')
                rows[path][item['index']] = copy.deepcopy(item['after'])
    overlays = gate.apply_transitions(transition, rows, set(gate.REVIEWED_ROWS))
    cases = gate.verify_para25_fixtures(layers, overlays, root)
    para27 = gate.verify_retained_para27(root)
    require(len(changed) == 22 and len(paragraphs) == 4 and counts['localHindiLexicalTargets'] == 5685,
            'Accepted Para 25 content or lexical inventory changed')
    text = safe_bytes(root, NATIVE).decode()
    require(len(re.findall(r'if \(twentyFifthJuzOnly\) assertEquals\("5,685 local body runs and four openings in Para 25",\s*5733, hindiTouches\);', text)) == 1,
            'Accepted Para 25 native traversal aggregate changed')
    return {**counts, **readings, **cases, **para27}


def verify_live_invariants(root=ROOT):
    verify_files(root)
    verify_metadata(root)
    historical_parents = verify_replay_workflow(safe_bytes(root, WORKFLOW))
    native = verify_native_inventory(safe_bytes(root, NATIVE), root)
    python = verify_python_inventory(safe_bytes(root, PYTHON_TESTS), root)
    semantics = module('para26_integration_live_para26', Path(root) / PARA26 / 'verify_semantics.py')
    para26 = semantics.verify(semantics.load_data(Path(root)), semantics.load_cases(Path(root) / PARA26))
    publication = module('para26_integration_old_publication', Path(root) / PARA26 / 'publication.py')
    require(len(publication.verify_source_scope(root)) == 100 and publication.verify_prior_fixtures(root) == 85,
            'Exact Para 26 source/fixture migrations changed')
    para20 = live_para20(root)
    para21 = live_para21(root)
    para24 = live_para24(root)
    para25 = live_para25(root)
    para29_gate = module('para26_integration_live_para29', Path(root) / PARA29 / 'verify_review.py')
    para29_layers = para29_gate.read_layers()
    para29, para29_cards = para29_gate.verify_layers(para29_layers, para29_gate.canonical_words(Path(root)))
    para29['independentCases'] = para29_gate.verify_oracles(para29_layers, para29_cards, Path(root) / PARA29)
    return {'nativeMethods': native, 'pythonTests': python, 'historicalReplayParents': historical_parents,
            'para26': para26, 'para20': para20, 'para21': para21, 'para24': para24,
            'para25And27': para25, 'para29': para29}


def extract_offline_script(raw):
    text = raw.decode()
    start = "            bash -euo pipefail <<'OFFLINE'\n"
    end = '          OFFLINE\n'
    require(text.count(start) == 1 and text.count(end) == 1, 'Original offline workflow delimiters differ')
    body = text.split(start, 1)[1].split(end, 1)[0]
    lines = body.splitlines(keepends=True)
    require(lines and all(not line.strip() or line.startswith('          ') for line in lines),
            'Original offline workflow indentation differs')
    return ''.join(line[10:] if line.startswith('          ') else line for line in lines)


def parent_offline_script(parent):
    require(parent in PARENTS, 'Unknown historical workflow parent')
    return extract_offline_script(original(PARENTS[parent][0], WORKFLOW))


def workflow_jobs(raw):
    text = raw.decode()
    require(text.count('\njobs:\n') == 1, 'Workflow job boundary differs')
    text = text.split('\njobs:\n', 1)[1]
    headers = list(re.finditer(r'^  ([A-Za-z_][\w-]*):[ \t]*\n', text, re.M))
    require(headers and not text[:headers[0].start()].strip(), 'Workflow job declarations differ')
    names = [match[1] for match in headers]
    require(len(names) == len(set(names)), 'Duplicate workflow job')
    return {match[1]: text[match.start():headers[index + 1].start() if index + 1 < len(headers) else len(text)]
            for index, match in enumerate(headers)}


def workflow_preparation(job, step_name):
    marker = '      - name: ' + step_name + '\n'
    require(job.count('    steps:\n') == 1 and job.count(marker) == 1,
            'Historical replay preparation boundary differs')
    return job.split('    steps:\n', 1)[1].split(marker, 1)[0]


def expected_reader_workflow():
    """Preserve the accepted native job except for the reviewed wrapper and its tests."""
    job = workflow_jobs(original(MAIN, WORKFLOW))['reader-taps']
    test = '          python3 docs/easy-hindi-reviews/native-reader/test_run_all.py\n'
    old_call = ('          python3 docs/easy-hindi-reviews/native-reader/run_all.py \\\n'
                '            --repo "$PWD" --workdir "$work" --results-dir "$work/results" \\\n')
    new_call = (
        '          # Keep the exact original batch plan in two isolated Maven workspaces.\n'
        '          # Every test still runs once, in a fresh bounded JVM, with complete receipts.\n'
        '          python3 ' + DIRECTORY + '/run_parallel_reader.py \\\n'
        '            --repo "$PWD" --workdir "$work" --worker-b "$RUNNER_TEMP/native-reader-worker-b" \\\n'
        '            --results-dir "$work/results" \\\n')
    require(job.count(test) == job.count(old_call) == 1, 'Accepted native job insertion points differ')
    return job.replace(test, test + '          python3 ' + DIRECTORY + '/test_parallel_reader.py\n', 1).replace(
        old_call, new_call, 1)


def verify_reader_workflow(raw):
    actual = workflow_jobs(raw)['reader-taps']
    require(actual.rstrip() == expected_reader_workflow().rstrip(),
            'Reader workflow differs from exact accepted setup and parallel invocation')


def verify_replay_workflow(raw):
    """Require both unconditional, isolated historical jobs before accepting a new seal."""
    jobs = workflow_jobs(raw)
    require(set(jobs) == {'verify', 'reader-taps', 'historical-replays'},
            'Complete current and historical job inventory differs')
    verify_reader_workflow(raw)
    historical = jobs['historical-replays']
    prefix = historical.split('    steps:\n', 1)[0]
    lines = [line for line in prefix.splitlines() if line.strip()
             and not line.lstrip().startswith('#') and not re.match(r'^    name: ', line)]
    require(lines == ['  historical-replays:', '    runs-on: ubuntu-latest',
                      '    timeout-minutes: 60', '    strategy:', '      fail-fast: false',
                      '      matrix:', '        parent: [main, para26]'],
            'Both historical parents must have unconditional isolated runner jobs')
    require(not re.search(r'^\s*(?:-\s*)?(?:if|continue-on-error):', historical, re.M),
            'Historical replay jobs and steps must not be optional')
    prepare = workflow_preparation(historical, 'Replay the exact historical offline workflow')
    require(prepare.strip() and prepare == workflow_preparation(
        jobs['verify'], 'Rebuild and verify all evidence with networking disabled'),
        'Each historical runner must prepare every exact parent and nested snapshot')
    expected = ('python3 ' + SELF + ' --replay-parent "${{ matrix.parent }}" '
                '--main-snapshot "$RUNNER_TEMP/accepted-main-before-para26" '
                '--para26-snapshot "$RUNNER_TEMP/reviewed-para26-before-main"\n')
    require(extract_offline_script(historical.encode()) == expected
            and raw.decode().count('--replay-parent') == 1 and '--replay-both' not in raw.decode(),
            'Historical matrix must execute its selected exact parent once')
    return list(PARENTS)


def replay_plan(parent, snapshot):
    require(parent in PARENTS, 'Unknown historical workflow parent')
    commit, tree = PARENTS[parent]
    return {'parent': parent, 'commit': commit, 'tree': tree,
            'cwd': str(Path(snapshot).resolve()), 'argv': ['bash', '-euo', 'pipefail'],
            'script': parent_offline_script(parent)}


def validate_replay_plan(plan, parent, snapshot):
    require(plan == replay_plan(parent, snapshot),
            'Historical commands, arguments, order, parent or working directory changed')


def authenticate_snapshot(snapshot, commit, tree, require_git=True):
    path = Path(snapshot)
    require(path.is_absolute() and path == path.resolve() and path.is_dir(),
            'Historical snapshot must be an existing unredirected absolute directory')
    require(path != ROOT and ROOT not in path.parents and path not in ROOT.parents,
            'Historical snapshot must be separate from the live checkout')
    expected = entries(commit, tree)
    if require_git:
        require(git('rev-parse', '--show-toplevel', root=path).decode().strip() == str(path)
                and git('rev-parse', 'HEAD', root=path).decode().strip() == commit
                and git('rev-parse', 'HEAD^{tree}', root=path).decode().strip() == tree,
                'Historical snapshot checkout has the wrong fixed parent')
    else:
        require(not (path / '.git').exists(), 'Historical archive unexpectedly contains Git metadata')
    for relative, (mode, digest) in expected.items():
        raw = safe_bytes(path, relative, mode)
        if relative == CONTENT_MANIFEST:
            verify_content_manifest(raw, commit, path)
        else:
            require(blob(raw) == digest, 'Historical parent input changed: ' + relative)
    verify_extra_paths(path, set(expected))


def verify(root=ROOT):
    contract = load_contract(root)
    preserved = verify_files(root, contract)
    result = verify_live_invariants(root)
    return {'status': 'PASS', 'edition': EDITION,
            'parents': contract['parents'], 'authenticatedParentFiles': preserved,
            'exactSharedTransitions': len(SHARED_PATHS), 'newIntegrationFiles': len(INTEGRATION_FILES),
            'mainOutsidePara26Preserved': True, 'reviewedPara26Preserved': True, **result}


def validate_replay_selection(parents):
    require(tuple(parents) in (('main',), ('para26',), ('main', 'para26')),
            'Select one known historical parent or both in their original order')
    return tuple(parents)


def replay_parents(parents, main_snapshot, para26_snapshot):
    selected = validate_replay_selection(parents)
    run_temp = Path(os.environ.get('RUNNER_TEMP', ''))
    require(run_temp.is_absolute() and run_temp == run_temp.resolve(), 'RUNNER_TEMP must be an absolute unredirected directory')
    locations = {'main': Path(main_snapshot), 'para26': Path(para26_snapshot)}
    require(all(path.is_absolute() and path == path.resolve() for path in locations.values()),
            'Parent workflow snapshots must have unredirected absolute paths')
    require(locations['main'] != locations['para26'], 'Parent workflow snapshots must be distinct')
    nested = {name: run_temp / name for name in SNAPSHOTS}
    require(len({*locations.values(), *nested.values()}) == len(locations) + len(nested),
            'Historical snapshot directories overlap')
    verify()

    def authenticate_all():
        for name, location in locations.items():
            authenticate_snapshot(location, *PARENTS[name])
        for name, location in nested.items():
            authenticate_snapshot(location, *SNAPSHOTS[name])

    authenticate_all()
    environment = dict(os.environ)
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    environment['RUNNER_TEMP'] = str(run_temp)
    completed = []
    try:
        for name in selected:
            plan = replay_plan(name, locations[name])
            validate_replay_plan(plan, name, locations[name])
            print('Replaying unchanged complete offline workflow for ' + name + ' ' + plan['commit'], flush=True)
            subprocess.run(plan['argv'], input=plan['script'].encode(), cwd=plan['cwd'],
                           env=environment, check=True)
            authenticate_all()
            verify()
            completed.append({'parent': name, 'commit': plan['commit'], 'tree': plan['tree'],
                              'offlineScriptSha256': sha(plan['script'].encode()),
                              'commandsPreservedInOriginalOrder': True})
    finally:
        try:
            authenticate_all()
        finally:
            verify()
    return {'status': 'PASS', 'parentWorkflows': completed,
            'bothParentsAndLiveInputsAuthenticatedBeforeAndAfter': True,
            'nestedHistoricalSnapshotsAuthenticated': list(SNAPSHOTS)}


def replay_both(main_snapshot, para26_snapshot):
    return replay_parents(('main', 'para26'), main_snapshot, para26_snapshot)


def replay_parent(parent, main_snapshot, para26_snapshot):
    return replay_parents((parent,), main_snapshot, para26_snapshot)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    replay_options = parser.add_mutually_exclusive_group()
    replay_options.add_argument('--replay-both', action='store_true')
    replay_options.add_argument('--replay-parent', choices=tuple(PARENTS))
    parser.add_argument('--main-snapshot', type=Path)
    parser.add_argument('--para26-snapshot', type=Path)
    args = parser.parse_args()
    replay = args.replay_both or bool(args.replay_parent)
    require(replay == bool(args.main_snapshot) == bool(args.para26_snapshot),
            'Supply a replay selection and both exact parent snapshot paths together')
    result = (replay_both(args.main_snapshot, args.para26_snapshot) if args.replay_both else
              replay_parent(args.replay_parent, args.main_snapshot, args.para26_snapshot)
              if args.replay_parent else verify())
    print(json.dumps(result, ensure_ascii=False, indent=2))
