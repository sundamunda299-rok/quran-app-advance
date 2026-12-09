#!/usr/bin/env python3
"""Verify the Para 15 successor and replay its unchanged accepted predecessor.

Historical receipts stay byte-for-byte intact. Their assertions run on a
separate, authenticated accepted checkout. This gate checks the exact new
source rows, immutable outside scope, generated data, and narrow code/fixture
transitions on the current checkout before and after that historical replay.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '82cef20175e6ab9be1cbeeb500fb9602541c9904'
BASELINE_TREE = 'f4adf1086aaa91aa747ed4f51025086b8fb343a5'
READING_BASELINE = '82cef20175e6ab9be1cbeeb500fb9602541c9904'
PREVIOUS = 'docs/easy-hindi-reviews/juz-17-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ACTIVITY = 'app/src/main/java/com/aaris/quran/MainActivity.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = '487a53a895cd3b5d4b808b20e8b7576a2b3ade213e9d2e90b1e6e9f2a537f3d2'
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (17, 18)}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi') for s in (17, 18)}
REQUIRED = SOURCES | GENERATED | {BUILDER, NATIVE, ACTIVITY, WORKFLOW, MANIFEST,
                                'app/src/main/assets/easy-hindi/manifest.json'}
SCOPE = {f'17:{a}' for a in range(1, 112)} | {f'18:{a}' for a in range(1, 75)}
PARAGRAPHS = ['17:5', '17:10', '17:30', '17:38', '17:83', '18:4', '18:8', '18:19', '18:48', '18:67']
CHANGED_ROWS = 106
STATUS = 'JUZ_15_TWO_INDEPENDENT_ARABIC_HINDI_READINGS_WITH_PRECISE_OWNERS_AND_CONTINUATIONS_COMPLETED'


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
            and all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected input: ' + relative)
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
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected accepted tree entry')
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
    require(set(receipt['successors']) == REQUIRED, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after'],
                'Successor lacks its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'], 'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']), 'Evidence escaped its directory')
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
        require(path not in baseline, 'New evidence replaces accepted history: ' + path)
        raw = safe_bytes(root, path, '100644')
        if path != SELF:
            require(sha(raw) == expected, 'Review evidence changed: ' + path)
    helper = module('para15_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraFifteenFreshReview'}
    require(set(after) == set(before) | {'paraFifteenFreshReview'}, 'Unrelated manifest field added or removed')
    info = after['paraFifteenFreshReview']
    require(after['version'] == info['edition'] == '1.3.83', 'Review edition differs')
    require((info['firstRef'], info['lastRef'], info['ayahCount'], info['wordCount'], info['openingWordCount'],
             info['changedSourceAyahs'], info['changedHindiParagraphs'])
            == ('17:1', '18:74', 185, 2684, 8, CHANGED_ROWS, len(PARAGRAPHS)), 'Review metadata scope differs')
    require(info['humanScholarReviewPerformed'] is False and info['physicalDeviceTestPerformed'] is False,
            'Review metadata overclaims external validation')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, STATUS)
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in (17, 18):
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
    require(set(new_values) == set(old_values) | {'paraFifteenFreshReview'}, 'Builder metadata inventory differs')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Unrelated builder metadata changed: ' + key)
    for key in changed_keys:
        require(ast.literal_eval(new_values[key]) == after[key], 'Builder and published metadata differ: ' + key)


def verify_readings_and_changes(root=ROOT):
    ledger = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require(ledger['baselineCommit'] == READING_BASELINE, 'Changed-row reading baseline differs')
    indexed = {item['ref']: item for item in ledger['changes']}
    require(len(indexed) == len(ledger['changes']) == CHANGED_ROWS, 'Repeated or incomplete changed-row evidence')
    require(set(indexed) <= SCOPE, 'Changed-row evidence escaped Para 15')
    changed, paragraphs = [], []
    for surah, count in ((17, 111), (18, 110)):
        relative = f'source-vault/easy-hindi/surah-{surah:03}.json'
        accepted = original(relative)
        require(accepted == git('show', READING_BASELINE + ':' + relative),
                'Concurrent publication changed a Para 15 original reading input: ' + relative)
        old, new = read_json(accepted), read_json(safe_bytes(root, relative))
        expected = [f'{surah}:{a}' for a in range(1, count + 1)]
        require([row['ref'] for row in old] == [row['ref'] for row in new] == expected,
                'Missing, duplicate or reordered authored ayah')
        for before, after in zip(old, new):
            ref = before['ref']
            if before == after:
                require(ref not in indexed, 'Ledger lists an unchanged source row: ' + ref)
                continue
            require(ref in SCOPE, 'Source change escaped Para 15: ' + ref)
            require(ref in indexed and indexed[ref]['before'] == before and indexed[ref]['after'] == after,
                    'Source differs from independently reviewed before/after row: ' + ref)
            changed.append(ref)
            if before['fullAyahEasy'] != after['fullAyahEasy']:
                paragraphs.append(ref)
    require(set(changed) == set(indexed) and len(changed) == CHANGED_ROWS and paragraphs == PARAGRAPHS,
            'Changed ayah or full-paragraph scope differs')
    for relative in ('data/easy-hindi/018.json', 'app/src/main/assets/easy-hindi/018.json'):
        old, new = read_json(original(relative)), read_json(safe_bytes(root, relative))
        if isinstance(old, list):
            old = {row['ref']: row for row in old}
            new = {row['ref']: row for row in new}
            keys = [f'18:{a}' for a in range(75, 111)]
        else:
            old, new = old['verses'], new['verses']
            keys = [str(a) for a in range(75, 111)]
        require(all(old[key] == new[key] for key in keys), 'Generated content escaped Para 15: ' + relative)
    reading = read_json(safe_bytes(root, DIRECTORY + '/root-reading-ledger.json'))
    require(reading['baselineCommit'] == READING_BASELINE
            and reading['scope'] == dict(first='17:1', last='18:74', ayahs=185, bodyWords=2684, openings=8),
            'Root reading record scope differs')
    read_refs = []
    for span in reading['contiguousReadings']:
        match = re.fullmatch(r'(17|18):(\d+)–(\d+)', span['range'])
        require(match is not None and span['read'] is True and span['reviewFocus'].strip(),
                'Incomplete actual reading span')
        read_refs.extend(f'{match[1]}:{number}' for number in range(int(match[2]), int(match[3]) + 1))
    ordered_scope = [f'17:{a}' for a in range(1, 112)] + [f'18:{a}' for a in range(1, 75)]
    require(read_refs == ordered_scope, 'Root reading record misses or repeats ayahs')
    coverage = []
    for name, surah, first, last in (('isra-opening', 17, 1, 55), ('isra-closing', 17, 56, 111), ('kahf', 18, 1, 74)):
        text = safe_bytes(root, f'{DIRECTORY}/{name}-reading-ledger.md').decode()
        refs = [f'{s}:{a}' for s, a in re.findall(r'^\| (17|18):(\d+) \|', text, re.MULTILINE)]
        require(refs == [f'{surah}:{a}' for a in range(first, last + 1)],
                'Independent actual reading record is incomplete: ' + name)
        coverage.extend(refs)
    require(coverage == ordered_scope, 'Independent actual reading coverage differs')
    return changed, paragraphs


def replay_exact_replacements(raw, replacements, label):
    text = raw.decode()
    for change in replacements:
        require(change['reason'].strip() and change['before'] != change['after']
                and text.count(change['before']) == 1, label + ': ambiguous or unjustified transition')
        text = text.replace(change['before'], change['after'], 1)
    return text.encode()


def verify_code_transitions(helper, root=ROOT):
    native = read_json(safe_bytes(root, DIRECTORY + '/native-transition.json'))
    before, after = original(NATIVE), safe_bytes(root, NATIVE)
    require(sha(before) == native['baselineSha256'] and sha(after) == native['successorSha256'],
            'Native transition predecessor/successor digest differs')
    require(replay_exact_replacements(before, native['replacements'], 'Native') == after,
            'Native code differs beyond exact reviewed assertion additions')
    old_methods, _ = helper.native_methods(before)
    new_methods, _ = helper.native_methods(after)
    require(set(old_methods) <= set(new_methods), 'Accepted native test removed')
    require(set(new_methods) - set(old_methods) == set(native['addedMethods']) and len(native['addedMethods']) == 7,
            'Native test additions differ')
    require(all(new_methods[name] == body for name, body in old_methods.items()),
            'An accepted native test method body changed')
    runtime = read_json(safe_bytes(root, DIRECTORY + '/runtime-changes.json'))
    require(len(runtime) == 1 and runtime[0]['path'] == ACTIVITY, 'Runtime transition scope differs')
    require(replay_exact_replacements(original(ACTIVITY), runtime, 'Activity') == safe_bytes(root, ACTIVITY),
            'MainActivity differs beyond three exact continuation endpoints')
    before_gate = '(a.surah >= 67 && a.surah <= 77)'
    require(before_gate in runtime[0]['before'] and before_gate in runtime[0]['after']
            and '(a.surah == 30 && a.number == 18)' in runtime[0]['before']
            and '(a.surah == 30 && a.number == 18)' in runtime[0]['after']
            and '(a.surah == 17 && a.number == 51)' in runtime[0]['after']
            and '(a.surah == 18 && (a.number == 2 || a.number == 24))' in runtime[0]['after'],
            'Prior continuation gates or new exact endpoints differ')
    return len(old_methods), len(new_methods)


def expected_workflow():
    """Route every old gate through authenticated replay; retain all its args."""
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before Para 15
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para15-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 8, 'Accepted Para 17 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    old_test = f'          python3 {PREVIOUS}/test_review.py\n'
    require(text.count(old_test) == 1, 'Accepted Para 17 test route differs')
    text = text.replace(old_test, f'          python3 {DIRECTORY}/integration.py --accepted-test test_review.py\n'
                        f'          python3 {DIRECTORY}/test_review.py\n', 1)
    return text.encode()


def verify_generated(root=ROOT):
    """Reproduce both files in memory, including the untouched 18:75–110."""
    sys.path.insert(0, str(Path(root) / 'tools'))
    try:
        builder = module('para15_unchanged_builder', Path(root) / BUILDER)
        canonical = builder.canonical_words(Path(root))
        for surah in (17, 18):
            source = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
            runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
            for authored in source:
                arabic = canonical[authored['ref']]
                row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
                builder.check_row(row, canonical)
                runtime['verses'][row['ref'].split(':')[1]] = {
                    'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                    'wordCount': len(arabic),
                    'clauses': [builder.runtime_clause(clause, row.get('wordMeanings', {}), arabic)
                                for clause in row['clauses']]}
                item = builder.expanded(row, arabic)
                builder.check_row(item, canonical)
                exported.append(item)
            require(builder.encode(runtime) == safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'),
                    'Runtime is not the reproducible reviewed source build')
            require(builder.encode(exported) == safe_bytes(root, f'data/easy-hindi/{surah:03}.json'),
                    'Export is not the reproducible reviewed source build')
    finally:
        sys.path.pop(0)


def verify_current_content(root=ROOT):
    helper = module('para15_scope_helpers', Path(root) / HELPER)
    verify_metadata(helper, root)
    changed, paragraphs = verify_readings_and_changes(root)
    old_count, new_count = verify_code_transitions(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond authenticated predecessor replay and Para 15 routing')
    verify_generated(root)
    audit = module('para15_independent_review', Path(root) / DIRECTORY / 'verify_review.py').audit(Path(root))
    return dict(status='PASS', baseline=BASELINE, changedAyahs=changed, changedParagraphs=paragraphs,
                preservedNativeMethods=old_count, currentNativeMethods=new_count,
                independentCases=audit['independentCases'], **audit['totals'])


def verify(root=ROOT):
    receipt = load_contract(root)
    _, count = verify_files(receipt, root)
    result = verify_current_content(root)
    result['preservedAcceptedFiles'] = count
    return result


def seal():
    """Record already reviewed bytes after all exact scope checks pass."""
    verify_current_content()
    baseline = entries()
    successors = {}
    for path, (mode, expected) in baseline.items():
        raw = safe_bytes(ROOT, path, mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw, ROOT)
        elif path in REQUIRED:
            require(blob(raw) != expected, 'Expected successor is unchanged: ' + path)
            if path in SOURCES:
                reason = 'Exact independently reviewed Para 15 before/after rows in changes.json.'
            elif path in GENERATED:
                reason = 'Reproducible generated data; all ayahs outside Para 15 remain identical.'
            elif path in {BUILDER, MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}:
                reason = 'Para 15 edition and evidence metadata; prior metadata and builder logic retained.'
            elif path == NATIVE:
                reason = 'Exact native-transition.json replay retains prior tests and strengthens Para 15 gestures.'
            elif path == ACTIVITY:
                reason = 'Exact runtime-changes.json connects only three reviewed continuation endpoints.'
            else:
                reason = 'Exact predecessor authentication and CI routing; every historical gate argument retained.'
            successors[path] = dict(before=sha(original(path)), after=sha(raw), reason=reason)
        else:
            require(blob(raw) == expected, 'Unrelated accepted file changed: ' + path)
    added = {}
    for path in sorted(HERE.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative == CONTRACT:
            continue
        require(relative not in baseline, 'New evidence replaces accepted history')
        raw = safe_bytes(ROOT, relative, '100644')
        added[relative] = sha(normalized_control(raw) if relative == SELF else raw)
    require(SELF in added and DIRECTORY + '/README.md' in added and DIRECTORY + '/test_review.py' in added,
            'Final review explanation or regression tests missing')
    helper = module('para15_seal_helpers', ROOT / HELPER)
    helper.verify_extra_paths(ROOT, set(baseline) | set(added) | {CONTRACT})
    receipt = dict(schema=1, baseline=BASELINE, tree=BASELINE_TREE, successors=successors, addedFiles=added)
    raw = (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode()
    (ROOT / CONTRACT).write_bytes(raw)
    control = normalized_control(safe_bytes(ROOT, SELF))
    (ROOT / SELF).write_bytes(control.replace(b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'",
                                            b"CONTRACT_SHA256 = '" + sha(raw).encode() + b"'", 1))
    return dict(status='SEALED', contract=CONTRACT, sha256=sha(raw), successors=len(successors), addedFiles=len(added))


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
    helper = module('para15_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-only', action='store_true')
    parser.add_argument('--seal', action='store_true')
    parser.add_argument('--baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para15-baseline')
    parser.add_argument('--accepted-test', choices=('test_review.py',))
    args, forwarded = parser.parse_known_args()
    require(not args.current_only or not (forwarded or args.accepted_test or args.seal),
            'Current-only cannot skip a requested replay or seal')
    require(not args.accepted_test or not forwarded, 'Accepted test cannot replace another historical replay')
    if args.seal:
        require(not forwarded and not args.accepted_test, 'Sealing cannot replace historical replay')
        print(json.dumps(seal(), indent=2))
        return
    result = verify()
    if not args.current_only:
        authenticate_snapshot(args.baseline_snapshot)
        command = [sys.executable, '-B', str(args.baseline_snapshot / PREVIOUS / (args.accepted_test or 'integration.py')),
                   *forwarded]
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
