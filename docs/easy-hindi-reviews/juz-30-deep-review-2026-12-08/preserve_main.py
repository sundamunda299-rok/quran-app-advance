#!/usr/bin/env python3
"""Preserve accepted Para 29 publication while adding the reviewed Para 30 work.

The predecessor freeze still runs unchanged on its authenticated 2b1 snapshot.
This successor checks every file in that accepted tree against the live checkout;
its exceptions are the reviewed Para 30 content, exact reconciliations, and the
independently reviewed publication/test changes below. It never updates a base,
fixture, receipt, or expected hash from the current production output.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = '2b1a19b373ae9ee49368608422a9e580db32d74c'
TREE = '5fe989b97328eb7f00a254573fd13afe75259316'
ACCEPTED_FILE_COUNT = 2645
DIRECTORY = 'docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
GENERATED = 'app/src/main/assets/content-manifest.json'
SQLITE = 'app/src/main/assets/quran.sqlite'
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
CONTENT = {f'{directory}/{prefix}{surah:03}.json'
           for directory, prefix in [('source-vault/easy-hindi', 'surah-'),
                                     ('data/easy-hindi', ''), ('app/src/main/assets/easy-hindi', '')]
           for surah in range(78, 115)}
LEGACY = {f'docs/easy-hindi-reviews/juz-29-30-review/{kind}-cases.json': kind
          for kind in ('literal', 'reverse', 'note')}
ALLOWED = CONTENT | MANIFESTS | set(LEGACY) | {NATIVE, WORKFLOW, BUILDER, GENERATED}
LEGACY_COUNTS = {'literal': (2914, 1420, 24), 'reverse': (3062, 1359, 19), 'note': (2247, 1053, 27)}

# These are fixed after the independent merge review, not calculated at runtime.
ADJUSTMENTS_SHA256 = 'ce2bc616e74baf8c39be65b90f13a1e988ab9d790b6ea6c577616f6c2baad0df'
CONTENT_REVIEW_SHA256 = '0c81031b606afc3ef58f393b1d5703a7388f9547faabdce52db4256de4165f22'
INLINE_SHA256 = '251395555ecc5cbab282919325888891aa1b9ffb86040bf91d14b180c7b9fd60'
NATIVE_SHA256 = '977952198d32086b74006c462be2931683f1933d267f23e8d0d1f883a315d66a'
HELPERS_SHA256 = '37d1ca567e038f9b5027d7049eb9fe3f5f039e3ad4d26b8acfc6c6cfe2cf11d2'
WORKFLOW_SHA256 = '25b2729d552016a2c1b8e6217a41705713608ffdd05bbef3b861c2fdec515cad'
INLINE_METHOD = 'juzTwentyToThirtyKeepsCompleteHindiMeanings'
INLINE_BEFORE = 'o(98,1,1,p("छोड़ने वाले नहीं थे","नहीं"))'
INLINE_AFTER = 'o(98,1,1,p("छोड़ने वाले नहीं थे","नहीं थे"))'
ADDED_METHODS = {
    'juzThirtyDeepReviewLiteralTargetsAtBothWidths',
    'juzThirtyDeepReviewReverseTargetsAtBothWidthsAndLayouts',
    'juzThirtyDeepReviewWordCardsAtBothWidths',
}
STATUS = 'JUZ_30_COMPLETE_WORD_NOTE_REVIEW_WITH_INDEPENDENT_AYAH_AND_CHANGED_ROW_REVIEW'
NEW_METADATA = {'paraThirtyDeepReview', 'priorJuzTwentyNineLineReviewAudit'}
PARA30_METADATA = {
    'edition': '1.3.68', 'date': '2026-12-08', 'firstRef': '78:1', 'lastRef': '114:6',
    'ayahCount': 564, 'wordCount': 2308, 'openingWordCount': 148,
    'completeWordAndNoteReading': True, 'independentFullAyahRereading': True,
    'independentChangedRowReview': True, 'readerWidthsPx': [360, 510],
    'hindiLayouts': ['collapsed', 'expanded'], 'arabicWordLinksAreSingletons': True,
    'humanScholarReviewPerformed': False, 'physicalDeviceTestPerformed': False,
    'report': DIRECTORY + '/README.md',
}
LATEST_AUDIT = {
    'date': '2026-12-08', 'juzRange': [30, 30], 'firstRef': '78:1', 'lastRef': '114:6',
    'ayahCount': 564, 'wordCount': 2308, 'openingWordCount': 148, 'changedAyahCount': 68,
    'method': 'COMPLETE_AI_WORD_AND_NOTE_REVIEW_WITH_INDEPENDENT_FULL_AYAH_AND_CHANGED_ROW_REVIEW',
    'nativeFocusedWidths': [360, 510], 'nativeHindiLayouts': ['collapsed', 'expanded'],
    'runtimeWordCardsComparedToReviewedExport': 2308, 'remainingGroupedArabicLinks': 0,
    'fullNativeCiRequiredBeforeMerge': True, 'humanScholarReviewPerformed': False,
    'physicalDeviceTestPerformed': False, 'report': DIRECTORY + '/README.md',
}
JAVA_PARTS = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


def accepted_entries(root=ROOT):
    require(git('rev-parse', BASE + '^{tree}', root=root).decode().strip() == TREE,
            'Accepted Git base/tree differs')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASE, root=root).split(b'\0'):
        if not record:
            continue
        metadata, raw_name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        name = raw_name.decode()
        require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted Git object')
        require(name not in entries, 'Duplicate accepted Git path')
        entries[name] = (mode, digest)
    require(len(entries) == ACCEPTED_FILE_COUNT, 'Accepted Git inventory incomplete')
    return entries


def verify_index(entries, staged, untracked):
    """A deleted index entry cannot be disguised by its still-present disk file."""
    current = {}
    for record in staged.split(b'\0'):
        if not record:
            continue
        metadata, raw_name = record.split(b'\t', 1)
        mode, digest, stage = metadata.decode().split()
        name = raw_name.decode()
        require(stage == '0' and name not in current, 'Unresolved or duplicate Git index entry: ' + name)
        require(mode in ('100644', '100755'), 'Unsupported current Git mode: ' + name)
        current[name] = (mode, digest)
    require(set(entries) <= set(current), 'Accepted tracked file removed from the Git index')
    for name, (mode, digest) in entries.items():
        require(current[name][0] == mode, 'Accepted index file mode changed: ' + name)
        if name not in ALLOWED:
            require(current[name][1] == digest, 'Accepted staged content outside Para 30 changed: ' + name)
    additions = (set(current) | {p.decode() for p in untracked.split(b'\0') if p}) - set(entries)
    require(all(p.startswith(DIRECTORY + '/') for p in additions),
            'New input outside the Para 30 review folder')
    return len(additions)


def regular_file(root, path):
    target = root / path
    require(target.is_file() and not target.is_symlink(), 'Accepted file missing or redirected: ' + path)
    require(not any(parent.is_symlink() for parent in target.parents if parent != root and root in parent.parents),
            'Accepted file parent redirected: ' + path)
    return target


def read_adjustments(raw):
    require(sha256(raw) == ADJUSTMENTS_SHA256, 'Independently reviewed fixture-adjustment receipt changed')
    receipt = json.loads(raw)
    require(receipt['baselineCommit'] == BASE, 'Fixture receipt does not name the accepted base')
    rows = receipt['adjustments']
    require(len(rows) == 70 and len({(r['kind'], r['index']) for r in rows}) == 70,
            'Exactly 70 distinct reviewed legacy adjustments are required')
    require(all(r['kind'] in LEGACY_COUNTS and r['indexBase'] == 0 and r['reason'].strip() for r in rows),
            'Invalid reviewed fixture adjustment')
    for kind, (_, _, count) in LEGACY_COUNTS.items():
        require(sum(r['kind'] == kind for r in rows) == count, 'Reviewed legacy adjustment count differs')
    return rows


def read_inline(raw):
    require(sha256(raw) == INLINE_SHA256, 'Independently reviewed inline receipt changed')
    return json.loads(raw)


def read_reviewed_content(raw):
    require(sha256(raw) == CONTENT_REVIEW_SHA256, 'Independent content-integration receipt changed')
    receipt = json.loads(raw)
    require(receipt['acceptedBases']['acceptedUpstreamPara29'] == {'commit': BASE, 'tree': TREE},
            'Content-integration receipt names a different accepted base')
    rows = receipt['finalReviewedPara30ProductionPreserved']['files']
    require(len(rows) == 111 and len({row['path'] for row in rows}) == 111
            and {row['path'] for row in rows} == CONTENT,
            'Exactly the 111 independently reviewed Para 30 content paths are required')
    require(all(row['sameBytes'] is True and row['acceptedSha256'] == row['currentSha256']
                and re.fullmatch(r'[0-9a-f]{64}', row['currentSha256']) for row in rows),
            'Content-integration digest or reviewed checkpoint differs')
    return {row['path']: row['currentSha256'] for row in rows}


def verify_legacy(before, after, path, ledger):
    require(path in LEGACY, 'Unapproved legacy fixture path')
    kind = LEGACY[path]
    old, new = json.loads(before), json.loads(after)
    total, para29_count, changes = LEGACY_COUNTS[kind]
    require(len(old) == len(new) == total, 'Inherited fixture inventory changed')
    expected = copy.deepcopy(old)
    seen = set()
    for row in ledger:
        if row['kind'] != kind:
            continue
        index = row['index']
        require(type(index) is int and 0 <= index < len(old) and index not in seen,
                'Duplicate/outside legacy adjustment index')
        seen.add(index)
        a, b = row['before'], row['after']
        require(old[index] == a and row['reason'].strip(), 'Original legacy fixture or review reason differs')
        require(a['ref'] == b['ref'] == row['ref'] and 78 <= int(a['ref'].split(':')[0]) <= 114,
                'Legacy adjustment outside Para 30')
        if a['word'] != b['word']:
            require((kind, index, a['ref'], a['word'], b['word']) == ('reverse', 3061, '106:2', 2, 4)
                    and a['anchor'] == b['anchor'] == 'गर्मी के सफ़र' and a['text'] == b['text'] == 'के',
                    'Unapproved legacy word identity change')
        expected[index] = b
    require(len(seen) == changes, 'Reviewed legacy adjustment count differs')
    require(new == expected, 'Unrecorded inherited fixture change or reordered case')
    old_lines, new_lines = before.splitlines(keepends=True), after.splitlines(keepends=True)
    require(len(old_lines) == len(new_lines) == total + 2
            and old_lines[0] == new_lines[0] and old_lines[-1] == new_lines[-1],
            'Legacy one-case-per-line formatting changed')
    para29 = 0
    for index, case in enumerate(old):
        if int(case['ref'].split(':')[0]) < 78:
            para29 += 1
            require(case == new[index] and old_lines[index + 1] == new_lines[index + 1],
                    'Accepted Para 29 fixture or original line changed')
        elif index not in seen:
            require(old_lines[index + 1] == new_lines[index + 1], 'Unchanged legacy case line rewritten')
    require(para29 == para29_count, 'Accepted Para 29 fixture inventory differs')
    return len(seen)


def native_methods(raw):
    text = raw.decode()
    code = JAVA_PARTS.sub(lambda match: ' ' * len(match.group()), text)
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
    helpers = text
    for start, end in reversed(ranges):
        helpers = helpers[:start] + helpers[end:]
    helpers = '\n'.join(line.strip() for line in helpers.splitlines() if line.strip())
    return methods, sha256(helpers.encode())


def method_code(body):
    # Comments added beside the one reviewed inline replacement are explanatory;
    # strings and every executable/assertion token remain part of the comparison.
    body = JAVA_PARTS.sub(lambda m: '' if m.group().startswith(('//', '/*')) else m.group(), body)
    return '\n'.join(line.strip() for line in body.splitlines() if line.strip())


def verify_native(before, after, inline):
    old, _ = native_methods(before)
    new, helpers = native_methods(after)
    require(len(old) == 208 and len(new) == 211 and set(new) == set(old) | ADDED_METHODS,
            'Native 208-plus-3 method inventory changed')
    require((inline['location'], inline['method'], inline['ref'], inline['word'], inline['before'], inline['after'])
            == (NATIVE, INLINE_METHOD, '98:1', 1, INLINE_BEFORE, INLINE_AFTER) and inline['reason'].strip(),
            'Only the exact independently reviewed 98:1 inline expression may change')
    require(old[INLINE_METHOD].count(INLINE_BEFORE) == 1, 'Accepted 98:1 inline expression differs')
    expected = dict(old)
    expected[INLINE_METHOD] = expected[INLINE_METHOD].replace(INLINE_BEFORE, INLINE_AFTER, 1)
    require(all(method_code(new[name]) == method_code(body) for name, body in expected.items()),
            'Accepted native method/assertions changed outside the exact 98:1 expression')
    require(helpers == HELPERS_SHA256, 'Shared native helpers changed after independent review freeze')
    require(sha256(after) == NATIVE_SHA256, 'Reviewed native additions or final native file changed')
    return len(new)


def expected_status(old):
    suffix = '; HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED'
    require(old.count(suffix) == 1 and old.endswith(suffix), 'Accepted review-status shape differs')
    return old[:-len(suffix)] + '; ' + STATUS + suffix


def verify_new_metadata(old, new):
    require(new['version'] == '1.3.68', 'Para 30 publication edition differs')
    require(new['reviewStatus'] == expected_status(old['reviewStatus']), 'Accepted review status changed')
    require(new['priorJuzTwentyNineLineReviewAudit'] == old['latestAudit'],
            'Accepted Para 29 latest-audit receipt not retained exactly')
    require(new['paraThirtyDeepReview'] == PARA30_METADATA and new['latestAudit'] == LATEST_AUDIT,
            'Reviewed Para 30 audit metadata differs')


def verify_manifest(before, after):
    old, new = json.loads(before), json.loads(after)
    require(set(new) == set(old) | NEW_METADATA, 'Manifest metadata key inventory changed')
    mutable = {'version', 'reviewStatus', 'latestAudit', 'surahs'}
    require(all(new[key] == value for key, value in old.items() if key not in mutable),
            'Accepted audit metadata changed')
    verify_new_metadata(old, new)
    require(len(old['surahs']) == len(new['surahs']), 'Manifest surah inventory changed')
    for a, b in zip(old['surahs'], new['surahs']):
        require(a['surah'] == b['surah'] and (a == b or 78 <= a['surah'] <= 114),
                'Manifest entry outside Para 30 changed or reordered')
        require(set(a) == set(b), 'Manifest surah-entry shape changed')


def manifest_assignment(tree):
    nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
             and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
             and node.targets[0].id == 'manifest']
    require(len(nodes) == 1 and isinstance(nodes[0].value, ast.Dict), 'Builder manifest shape changed')
    pairs = {}
    for key, value in zip(nodes[0].value.keys, nodes[0].value.values):
        require(isinstance(key, ast.Constant) and type(key.value) is str and key.value not in pairs,
                'Builder manifest key shape changed')
        pairs[key.value] = value
    return nodes[0], pairs


def verify_builder(before, after):
    original, current = ast.parse(before), ast.parse(after)
    old_node, old = manifest_assignment(original)
    new_node, new = manifest_assignment(current)
    require(set(new) == set(old) | NEW_METADATA, 'Builder manifest key inventory changed')
    mutable = {'version', 'reviewStatus', 'latestAudit'}
    require(all(ast.dump(new[key]) == ast.dump(value) for key, value in old.items() if key not in mutable),
            'Accepted builder metadata changed')
    require(ast.dump(new['priorJuzTwentyNineLineReviewAudit']) == ast.dump(old['latestAudit']),
            'Accepted builder latest-audit receipt changed')
    verify_new_metadata({k: ast.literal_eval(old[k]) for k in mutable},
                        {k: ast.literal_eval(new[k]) for k in mutable | NEW_METADATA})
    old_node.value = ast.Constant(value='REVIEW_METADATA')
    new_node.value = ast.Constant(value='REVIEW_METADATA')
    require(ast.dump(original) == ast.dump(current), 'Hindi builder logic changed outside review metadata')


def verify_workflow(before, after):
    require(before != after and sha256(after) == WORKFLOW_SHA256,
            'Reviewed workflow steps/arguments changed after freeze')


def verify_content(before, after, path, reviewed_content):
    require(path in CONTENT, 'Content path outside Para 30')
    old, new = json.loads(before), json.loads(after)
    if path.startswith('app/'):
        require({k: v for k, v in old.items() if k != 'verses'} == {k: v for k, v in new.items() if k != 'verses'}
                and list(old['verses']) == list(new['verses']), 'Runtime ayah inventory or header changed')
    else:
        require([r['ref'] for r in old] == [r['ref'] for r in new], 'Source/export ayah inventory changed')
    require(sha256(after) == reviewed_content[path], 'Independently reviewed Para 30 content changed: ' + path)


def verify_generated(before, after, sqlite_raw):
    old, new = json.loads(before), json.loads(after)
    require({k: v for k, v in old.items() if k != 'sqlite_sha256'}
            == {k: v for k, v in new.items() if k != 'sqlite_sha256'}
            and new['sqlite_sha256'] == sha256(sqlite_raw),
            'Unauthenticated generated Quran content manifest')


def verify_accepted_file(root, path, entry, baseline, ledger, reviewed_content):
    mode, digest = entry
    target = regular_file(root, path)
    require(('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'Accepted file mode changed: ' + path)
    after = target.read_bytes()
    # Authenticate every target, including files equal to the old Git blob. A
    # complete reversion to the accepted base must not bypass the reviewed fix.
    if path in CONTENT:
        verify_content(baseline(path), after, path, reviewed_content)
    if blob(after) == digest:
        return False
    require(path in ALLOWED, 'Accepted file outside Para 30 changed: ' + path)
    before = baseline(path)
    if path in MANIFESTS:
        verify_manifest(before, after)
    elif path in LEGACY:
        verify_legacy(before, after, path, ledger)
    elif path == BUILDER:
        verify_builder(before, after)
    elif path == WORKFLOW:
        verify_workflow(before, after)
    # Native and generated checks also run unconditionally below, so unchanged
    # files cannot bypass the required additions or the rebuilt SQLite binding.
    return True


def verify(root=ROOT):
    root = Path(root).resolve()
    entries = accepted_entries(root)
    added = verify_index(entries, git('ls-files', '--stage', '-z', root=root),
                         git('ls-files', '--others', '--exclude-standard', '-z', root=root))
    ledger = read_adjustments(regular_file(root, DIRECTORY + '/fixture-adjustments.json').read_bytes())
    inline = read_inline(regular_file(root, DIRECTORY + '/inline-fixture-adjustment.json').read_bytes())
    reviewed_content = read_reviewed_content(regular_file(root, DIRECTORY + '/upstream-integration-cross-review.json').read_bytes())
    def baseline(path):
        return git('show', BASE + ':' + path, root=root)
    changes = [path for path, entry in entries.items()
               if verify_accepted_file(root, path, entry, baseline, ledger, reviewed_content)]
    reconciliations = {path: verify_legacy(baseline(path), (root / path).read_bytes(), path, ledger)
                       for path in LEGACY}
    native_count = verify_native(baseline(NATIVE), (root / NATIVE).read_bytes(), inline)
    verify_builder(baseline(BUILDER), (root / BUILDER).read_bytes())
    verify_workflow(baseline(WORKFLOW), (root / WORKFLOW).read_bytes())
    for path in MANIFESTS:
        verify_manifest(baseline(path), (root / path).read_bytes())
    require(len({(root / path).read_bytes() for path in MANIFESTS}) == 1, 'Published Hindi manifests differ')
    verify_generated(baseline(GENERATED), (root / GENERATED).read_bytes(), regular_file(root, SQLITE).read_bytes())
    return {'status': 'PASS', 'acceptedCommit': BASE, 'acceptedTree': TREE, 'acceptedFiles': len(entries),
            'changedAcceptedPaths': changes, 'newReviewInputs': added,
            'legacyReconciliations': reconciliations, 'unchangedPara29LegacyCases': 3832,
            'exactReviewedPara30ContentFiles': len(reviewed_content),
            'unchangedAcceptedMethodBodies': 207, 'exactSingle98_1InlineReconciliation': True,
            'nativeMethods': native_count, 'nativeSha256': NATIVE_SHA256,
            'sharedHelpersSha256': HELPERS_SHA256, 'workflowSha256': WORKFLOW_SHA256}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
