#!/usr/bin/env python3
"""Verify the Para 17 successor and replay the unchanged accepted publication.

The publication receipt binds reviewed bytes; audit_alignment and the native
literal cases separately check content. Old publication gates run unchanged on
their exact accepted checkout, never on rewritten historical expectations.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'a50724bc7840c8003a481c65a4d17259ddb44407'
BASELINE_TREE = '172c0d867c35f42147412cc1f260d4c618c7626e'
READING_BASELINE = '363add2e85716f52d06115f24e80ca88079acf4e'
PREVIOUS = 'docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PARALLEL_TEST = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'd3f18917c38a3f073b239f4b29442ddb3c037eea41428533114a07f5623502c2'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (21, 22)}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in (21, 22)}
REQUIRED = SOURCES | GENERATED | {BUILDER, NATIVE, PARALLEL_TEST, WORKFLOW, MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json',
                                'docs/easy-hindi-reviews/native-reader/run_all.py'}
ALLOWED = REQUIRED | {'tools/test_easy_hindi_validation.py'}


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
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE, 'Accepted main tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = (mode, digest)
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Review seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT)
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256, 'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt identity changed')
    require(REQUIRED <= set(receipt['successors']) <= ALLOWED, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after'],
                'Successor lacks its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'], 'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']), 'Review evidence escaped its directory')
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
            require(sha(raw) == receipt['successors'][path]['after'], 'Reviewed successor changed: ' + path)
        else:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    for path, expected in receipt['addedFiles'].items():
        require(path not in baseline, 'Evidence replaces accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Review evidence changed: ' + path)
    helper = module('para17_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraSeventeenFreshReview'}
    require(set(after) == set(before) | {'paraSeventeenFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == '1.3.82' and after['paraSeventeenFreshReview']['edition'] == after['version'], 'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, 'JUZ_17_FRESH_ARABIC_HINDI_READING_WITH_CHANGED_ROW_CROSS_REVIEW_AND_CARD_PARITY_COMPLETED')
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in (21, 22):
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


def verify_readings_and_changes(root=ROOT):
    changed, paragraphs = [], []
    for surah, count in ((21, 112), (22, 78)):
        relative = f'source-vault/easy-hindi/surah-{surah:03}.json'
        accepted = original(relative)
        require(accepted == git('show', READING_BASELINE + ':' + relative),
                'Concurrent publication changed an original Para 17 reading input: ' + relative)
        old, new = read_json(accepted), read_json(safe_bytes(root, relative))
        require([row['ref'] for row in new] == [f'{surah}:{n}' for n in range(1, count + 1)], 'Missing or reordered ayah')
        ledger = read_json(safe_bytes(root, f'{DIRECTORY}/surah-{surah}-changes.json'))
        indexed = {item['ref']: item for item in ledger['changes']}
        require(len(indexed) == len(ledger['changes']), 'Repeated changed-row evidence')
        actual = set()
        for a, b in zip(old, new):
            if a != b:
                ref = a['ref']
                require(ref in indexed and indexed[ref]['before'] == a and indexed[ref]['after'] == b,
                        'Source differs from independently reviewed before/after row: ' + ref)
                actual.add(ref)
                changed.append(ref)
                if a['fullAyahEasy'] != b['fullAyahEasy']:
                    paragraphs.append(ref)
        require(actual == set(indexed), 'Changed-row ledger is incomplete')
        reading = read_json(safe_bytes(root, f'{DIRECTORY}/surah-{surah}-review.json'))
        rows = reading['ayahs']
        require(len(rows) == count and {r['ref'] for r in rows} == {r['ref'] for r in new}, 'Incomplete actual reading coverage')
    require(len(changed) == 45 and paragraphs == ['21:84', '22:5', '22:9', '22:11', '22:53', '22:78'],
            'Review scope or full-Hindi changes differ')
    return changed, paragraphs


def verify_targets(rows):
    """Literal expectations decided during the readings, independent of live links."""
    def plain(text):
        return ' '.join(''.join(' ' if unicodedata.category(c).startswith('P') else c for c in text).split())

    cases = [
        ('21:1', 3, 'का हिसाब'), ('21:36', 13, 'हालाँकि वे'), ('21:36', 16, 'वे ख़ुद'),
        ('21:41', 6, 'घेर लिया'), ('21:41', 7, 'जिन लोगों ने उन्हें'),
        ('21:44', 14, 'ज़मीन को घटाते'), ('21:71', 7, 'जिसमें'), ('21:81', 10, 'जिसमें'),
        ('21:101', 4, 'जिनके लिए'), ('21:102', 7, 'चाही'), ('21:102', 8, 'अपनी मन'),
        ('22:11', 16, 'वह ईमान से पीछे हट जाता है'), ('22:11', 17, 'वह ईमान से पीछे हट जाता है'),
        ('22:11', 18, 'वह ईमान से पीछे हट जाता है'), ('22:35', 6, 'जिनके दिल'),
        ('22:37', 17, 'जो उस'), ('22:37', 16, 'के लिए'), ('22:40', 28, 'ज़रूर मदद करेगा'),
        ('22:40', 30, 'जो उसकी'), ('22:44', 3, 'भी झुठलाया गया'), ('22:44', 4, 'मूसा को'),
        ('22:53', 8, 'जिनके दिलों'), ('22:57', 6, 'ऐसे लोगों के लिए'),
        ('22:65', 15, 'वह थामे रखता है न'), ('22:65', 18, 'वह गिर पड़े'),
    ]
    for ref, word, expected in cases:
        row = rows[ref]
        token = next(t for c in row['clauses'] for t in c['arTokens'] if t['id'] == f'w{word}')
        identity = token.get('groupId', token['id'])
        selected = ''.join(t['text'] for c in row['clauses'] for t in c['hiTokens']
                           if t['linkId'] == identity or identity in t.get('sharedLinkIds', []))
        require(plain(selected) == expected, f'Independent Hindi selection changed at {ref} word {word}')
    return len(cases)


def verify_parallel_fixture(root=ROOT):
    """Only twelve mandatory inputs may be added to the accepted synthetic fixture."""
    before = ast.parse(original(PARALLEL_TEST))
    after = ast.parse(safe_bytes(root, PARALLEL_TEST))
    additions = SOURCES | {f'data/easy-hindi/{s:03}.json' for s in (21, 22)} | {
        DIRECTORY + '/native-retained-transitions.json',
        PREVIOUS + '/native-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/native-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/native-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09/inherited-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/inherited-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09/native-fixture-transitions.json',
        'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json'}
    test_class = next(node for node in after.body if isinstance(node, ast.ClassDef)
                      and node.name == 'ParallelReaderChecks')
    setup = next(node for node in test_class.body if isinstance(node, ast.FunctionDef) and node.name == 'setUp')
    changed_lists = 0
    for node in ast.walk(setup):
        if not isinstance(node, ast.List):
            continue
        found = [item for item in node.elts if isinstance(item, ast.Constant) and item.value in additions]
        if found:
            require(len(found) == 12 and {item.value for item in found} == additions,
                    'Synthetic fixture must add exactly the twelve actual merged-reader inputs')
            node.elts = [item for item in node.elts if item not in found]
            changed_lists += 1
    require(changed_lists == 1 and ast.dump(before) == ast.dump(after),
            'Parallel runner assertions or setup changed beyond the twelve required input fixtures')


def expected_workflow():
    """Wrap accepted Para 18 routes without changing its older replay arguments."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before Para 17
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para17-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 6, 'Accepted Para 18 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    for filename in ('test_integration.py', 'test_verification.py'):
        old = f'          python3 {PREVIOUS}/{filename}\n'
        require(text.count(old) == 1, 'Accepted Para 18 test route differs: ' + filename)
        new = f'          python3 {DIRECTORY}/integration.py --parent-test {filename}\n'
        if filename == 'test_verification.py':
            new += f'          python3 {DIRECTORY}/test_review.py\n'
        text = text.replace(old, new, 1)
    return text.encode()


def verify(root=ROOT):
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    verify_metadata(helper, root)
    old, _ = helper.native_methods(original(NATIVE))
    new, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(set(old) <= set(new), 'An accepted native method was removed')
    allowed = {'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds'}
    require(all(new[name] == body for name, body in old.items() if name not in allowed), 'Unrelated native test body changed')
    verify_parallel_fixture(root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact Para 18 preservation and Para 17 replay routing')
    changed, paragraphs = verify_readings_and_changes(root)
    rows = {row['ref']: row for s in (21, 22) for row in read_json(safe_bytes(root, f'data/easy-hindi/{s:03}.json'))}
    literals = verify_targets(rows)
    audit = module('para17_independent_alignment', Path(root) / DIRECTORY / 'audit_alignment.py').audit(Path(root))
    require(audit['totals']['hindiTargets'] == 5155 and audit['totals']['neutralTargets'] == 0, 'Target inventory changed')
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'changedAyahs': changed, 'changedParagraphs': paragraphs,
            'independentLiteralSelections': literals,
            'preservedNativeMethods': len(old), 'currentNativeMethods': len(new), **audit['totals']}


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
    helper = module('para17_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para17-baseline')
    parser.add_argument('--parent-test', choices=('test_integration.py', 'test_verification.py'))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.parent_test), 'Current-only cannot skip a requested replay')
    require(not args.parent_test or not forwarded, 'Parent test cannot replace a historical replay')
    result = verify()
    if not args.current_only:
        authenticate_snapshot(args.baseline_snapshot)
        command = [sys.executable, '-B', str(args.baseline_snapshot / PREVIOUS / (args.parent_test or 'integration.py')), *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=args.baseline_snapshot, env=environment, check=True)
        finally:
            authenticate_snapshot(args.baseline_snapshot)
            verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
