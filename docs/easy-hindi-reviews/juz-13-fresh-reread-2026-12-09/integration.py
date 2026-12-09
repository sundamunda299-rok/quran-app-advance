#!/usr/bin/env python3
"""Authenticate the Para 13 successor; replay previous gates on exact accepted main.

Old receipts and assertions stay intact. Live source/runtime semantics are
checked separately, including every inherited expectation and explicit fixes.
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
BASELINE = '68ccc016017975b207af586010ec9fc87b3f62fd'
BASELINE_TREE = '38813b9ba60e93e1fee6de7eeccc376a1f65ee73'
EDITION = '1.3.86'
PREVIOUS = 'docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'cb8fb3ba78912bea721cf06c45ef3224b487545acd6c26d4ef30cd11e5b4faae'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (12, 13, 14)}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in (12, 13, 14)}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, WORKFLOW, MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def safe_bytes(root, relative, mode=None):
    part = PurePosixPath(relative)
    require(relative and not part.is_absolute() and '..' not in part.parts and part.as_posix() == relative,
            'Unsafe review path: ' + relative)
    path = Path(root) / relative
    require(path.is_file() and not path.is_symlink() and all(not p.is_symlink() for p in path.parents),
            'Missing or redirected input: ' + relative)
    actual_mode = '100755' if path.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'Changed file mode: ' + relative)
    return path.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE, 'Accepted tree changed')
    result = {}
    for item in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if item:
            meta, path = item.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = mode, digest
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Publication seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256, 'Publication receipt changed or unsealed')
    receipt = json.loads(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'} and
            (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Successor scope changed')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip() and
                item['before'] == sha(original(path)) and item['before'] != item['after'],
                'Successor lost its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'] and
            all(p.startswith(DIRECTORY + '/') for p in receipt['addedFiles']), 'Added evidence scope changed')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))), 'Publication code changed')
    return receipt


def verify_content_manifest(raw, root):
    before, after = json.loads(original(CONTENT_MANIFEST)), json.loads(raw)
    require(set(before) == set(after) and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    db = Path(root) / 'app/src/main/assets/quran.sqlite'
    if db.exists() or raw != original(CONTENT_MANIFEST):
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')), 'SQLite hash differs')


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
        require(path not in baseline, 'New evidence replaced accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Reading or verification evidence changed: ' + path)
    helper = module('para13_publication_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_scope(root=ROOT):
    changed = {kind: [] for kind in ('source', 'runtime', 'expanded')}
    exact_source = {}
    audit = module('para13_scope_semantics', Path(root) / DIRECTORY / 'verify.py')
    old = audit.module(root)
    for s in (12, 13, 14):
        for kind, path in (('source', f'source-vault/easy-hindi/surah-{s:03}.json'),
                           ('runtime', f'app/src/main/assets/easy-hindi/{s:03}.json'),
                           ('expanded', f'data/easy-hindi/{s:03}.json')):
            before = old.rows_by_ref(original(path), path)
            after = old.rows_by_ref(safe_bytes(root, path), path)
            require(list(before) == list(after), 'Ayah inventory changed: ' + path)
            for ref in before:
                if before[ref] != after[ref]:
                    require(ref in audit.REFS, 'Outside-Para13 row changed: ' + ref)
                    require(before[ref]['fullAyahEasy'] == after[ref]['fullAyahEasy'] and
                            before[ref]['teacherSummary'] == after[ref]['teacherSummary'],
                            'Unreviewed paragraph or summary change: ' + ref)
                    changed[kind].append(ref)
                    if kind == 'source':
                        exact_source[ref] = before[ref], after[ref]
            if kind == 'source' and s == 12:
                old_lines = original(path).splitlines()
                new_lines = safe_bytes(root, path).splitlines()
                require(old_lines[:53] == new_lines[:53], 'Previous Para12 source bytes changed')
    record = json.loads(safe_bytes(root, DIRECTORY + '/changes.json'))
    require(record['changedRefs'] == changed, 'Change inventory differs from reviewed rows')
    require(record['baseline'] == BASELINE and len(record['sourceChanges']) == len(exact_source),
            'Source change record has the wrong baseline or count')
    seen = set()
    for entry in record['sourceChanges']:
        ref = entry['ref']
        require(ref in exact_source and ref not in seen, 'Unexpected or duplicate source change record')
        seen.add(ref)
        before, after = exact_source[ref]
        require(entry['before'] == before and entry['after'] == after and
                entry['beforeSha256'] == sha(audit.canonical(before)) and
                entry['afterSha256'] == sha(audit.canonical(after)), 'Before/after evidence differs: ' + ref)
    return changed


def verify_metadata(helper, root=ROOT):
    before, after = json.loads(original(MANIFEST)), json.loads(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'), 'Manifest mirrors differ')
    keys = {'version', 'reviewStatus', 'paraThirteenFreshReview'}
    require(set(after) == set(before) | {'paraThirteenFreshReview'} and after['version'] == EDITION,
            'Metadata scope or edition changed')
    review = after['paraThirteenFreshReview']
    require(tuple(review[k] for k in ('edition', 'firstRef', 'lastRef', 'ayahCount', 'wordCount', 'openingWordCount'))
            == (EDITION, '12:53', '14:52', 154, 2614, 8) and
            review['completeIndependentReadingsPerAyah'] == 2, 'Fresh review metadata differs')
    status = before['reviewStatus'].split('; ')
    status.insert(-1, 'JUZ_13_FRESH_TWO_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_OWNERS_AND_CARD_PARITY_COMPLETED')
    require(after['reviewStatus'].split('; ') == status, 'Accepted review history changed')
    for key in before:
        if key not in keys | {'surahs'}:
            require(before[key] == after[key], 'Unrelated metadata changed: ' + key)
    require(len(before['surahs']) == len(after['surahs']), 'Surah manifest inventory changed')
    for a, b in zip(before['surahs'], after['surahs']):
        expected = dict(a)
        if a['surah'] in (12, 13, 14):
            s = a['surah']
            expected.update(sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{s:03}.json')),
                            sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{s:03}.json')))
        require(expected == b, 'Unrelated surah metadata changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder changed outside review metadata')
    for key in set(old_values) | set(new_values):
        if key not in keys:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)


def verify(root=ROOT):
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    changes = verify_scope(root)
    verify_metadata(helper, root)
    before, _ = helper.native_methods(original(NATIVE))
    after, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(before) == 281 and before == after, 'An accepted native test was removed or changed')
    workflow = module('para13_workflow_transition', Path(root) / DIRECTORY / 'workflow_transition.py')
    require(safe_bytes(root, WORKFLOW) == workflow.expected_workflow(root), 'Unreviewed workflow change')
    audit = module('para13_live_semantics', Path(root) / DIRECTORY / 'verify.py').verify(root=root)
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'nativeMethodsRetained': len(after),
            'changedRefs': changes, 'semanticAudit': audit}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Accepted replay needs a separate checkout')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE and
            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip() == BASELINE_TREE, 'Wrong accepted replay commit')
    baseline = entries()
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == expected, 'Accepted replay input changed: ' + path)
    module('para13_snapshot_helpers', snapshot / HELPER).verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--accepted-check', choices=('verify.py', 'test_review.py', 'test_integration.py'))
    parser.add_argument('--snapshot', type=Path, default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para13-baseline')
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (args.accepted_check or forwarded), 'Current-only cannot discard requested replay')
    require(not args.accepted_check or not forwarded, 'Accepted check cannot replace requested replay')
    result = verify()
    if not args.current_only:
        authenticate_snapshot(args.snapshot)
        command = [sys.executable, '-B', str(args.snapshot / PREVIOUS / (args.accepted_check or 'integration.py')), *forwarded]
        env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            env.pop(name, None)
        try:
            subprocess.run(command, cwd=args.snapshot, env=env, check=True)
        finally:
            try:
                authenticate_snapshot(args.snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
