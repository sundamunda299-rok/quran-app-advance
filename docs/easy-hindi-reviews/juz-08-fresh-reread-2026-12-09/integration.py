#!/usr/bin/env python3
"""Authenticate Para 8 changes and replay each accepted command once.

The accepted publication remains immutable. This guard checks the current
review independently, then runs the requested historical command in the exact
accepted checkout without changing or reinterpreting its arguments.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import copy
import textwrap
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
BASELINE = '5d376b0c7badfb3937517aa85a1144480b0c1f09'
BASELINE_TREE = '9a2fb64db9579e083fdd152a6e05fb85f8f8240f'
BASELINE_FILE_COUNT = 3667
EDITION = '1.3.91'
PREVIOUS = 'docs/easy-hindi-reviews/juz-09-main-integration-2026-12-09'
PARA_NINE = 'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
VALIDATION_TESTS = 'tools/test_easy_hindi_validation.py'
LINKED_READER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
# The integrating reviewer seals this only after reviewing the complete receipt.
CONTRACT_SHA256 = '4cf89e9e79df1dd1a35709702a5e379e495ebdf883497ecf9e7e62d73c45595a'
SURAHS = (6, 7)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {
    BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS, VALIDATION_TESTS, LINKED_READER, WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_INPUT_ADDITIONS = (
    'data/easy-hindi/006.json',
    'source-vault/easy-hindi/surah-006.json',
    DIRECTORY + '/native-fixture-transitions.json',
)
NATIVE_ADDITIONS = {
    'juzEightFreshLiteralSelectionsAtBothWidths',
    'juzEightFreshExactReverseTargetsAtBothWidthsAndLayouts',
    'juzEightFreshIndividualMeaningsAndNotesAtBothWidths',
    'juzEightPublishedCardsMatchActualAndroidRuntime',
    'juzEightDisplayedContinuationsSelectOnlyExactEarlierWords',
    'juzEightDisplayedContinuationsKeepMissingSourceFallback',
}
ACCEPTED_SCRIPT_ARGUMENTS = {
    PARA_NINE + '/verify.py': ['--json'],
    PARA_NINE + '/test_review.py': [],
    PREVIOUS + '/test_integration.py': [],
}
ACCEPTED_SCRIPTS = set(ACCEPTED_SCRIPT_ARGUMENTS)
STATUS = 'JUZ_08_FRESH_TWO_COMPLETE_ARABIC_HINDI_WORD_READINGS_WITH_PRECISE_SHARED_OWNERS_AND_CONTINUATIONS_COMPLETED'
TRANSITIONS = DIRECTORY + '/native-fixture-transitions.json'
READING_BASELINE = '0e6b6c88084d6959e15a15cc624acd9dc6bd3a21'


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
    require(relative and not path.is_absolute() and '..' not in path.parts
            and path.as_posix() == relative, 'Unsafe review path: ' + relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected review input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or mode == actual_mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main tree changed')
    result = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unexpected baseline entry')
            result[path.decode()] = (mode, digest)
    require(len(result) == BASELINE_FILE_COUNT, 'Accepted main file inventory changed')
    return result


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def normalized_control(raw):
    pattern = rb"CONTRACT_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Review seal declaration changed')
    return re.sub(pattern, b"CONTRACT_SHA256 = '" + b'0' * 64 + b"'", raw)


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Unapproved or changed publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema', 'baseline', 'tree', 'successors', 'addedFiles'}
            and (receipt['schema'], receipt['baseline'], receipt['tree']) == (1, BASELINE, BASELINE_TREE),
            'Publication receipt identity changed')
    require(set(receipt['successors']) == SUCCESSORS, 'Unreviewed successor scope')
    for path, item in receipt['successors'].items():
        require(set(item) == {'before', 'after', 'reason'} and item['reason'].strip()
                and item['before'] == sha(original(path)) and item['before'] != item['after']
                and re.fullmatch('[0-9a-f]{64}', item['after']),
                'Successor lacks its exact accepted predecessor: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles'],
            'Review control inventory changed')
    require(all(path.startswith(DIRECTORY + '/') for path in receipt['addedFiles']),
            'Review evidence escaped its directory')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))),
            'Review control changed')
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
    helper = module('para8_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 6 and 111 <= ayah <= 165 or surah == 7 and 1 <= ayah <= 87


def verify_scope(root=ROOT):
    preserved, reviewed = 0, 0
    for path in sorted(SOURCES | GENERATED):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/src/main/assets/'):
            require(set(after) == set(before)
                    and {k: v for k, v in after.items() if k != 'verses'}
                    == {k: v for k, v in before.items() if k != 'verses'},
                    'Compact metadata changed: ' + path)
            require(list(after['verses']) == list(before['verses']), 'Compact verse inventory changed: ' + path)
            pairs = [(f"{before['surah']}:{a}", old, after['verses'][a])
                     for a, old in before['verses'].items()]
        else:
            require([v['ref'] for v in before] == [v['ref'] for v in after],
                    'Verse inventory changed: ' + path)
            pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
            if path in SOURCES:
                old_lines = original(path).splitlines(keepends=True)
                new_lines = safe_bytes(root, path).splitlines(keepends=True)
                require(len(old_lines) == len(new_lines) == len(before) + 2,
                        'Authored row-per-line format changed: ' + path)
                require(all(new_lines[index] == old_lines[index]
                            for index, row in enumerate(before, 1) if not in_scope(row['ref'])),
                        'Out-of-scope authored ayah bytes changed: ' + path)
        for ref, old, new in pairs:
            if in_scope(ref):
                reviewed += 1
            else:
                require(new == old, 'Out-of-scope ayah changed: ' + path + ':' + ref)
                preserved += 1
    require(reviewed == 142 * 3 and preserved == 687, 'Para 8 three-layer coverage changed')
    return {'reviewedLayerRows': reviewed, 'preservedNeighbourLayerRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', 'paraEightFreshReview'}
    require(set(after) == set(before) | {'paraEightFreshReview'}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after['paraEightFreshReview']['edition'] == EDITION,
            'Review edition differs')
    expected_status = before['reviewStatus'].split('; ')
    expected_status.insert(-1, STATUS)
    require(after['reviewStatus'].split('; ') == expected_status, 'Accepted review history changed')
    for key in before:
        if key not in changed_keys | {'surahs'}:
            require(after[key] == before[key], 'Unrelated metadata changed: ' + key)
    require(len(after['surahs']) == len(before['surahs']), 'Surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in SURAHS:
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
    require(set(new_values) == set(old_values) | {'paraEightFreshReview'}, 'Builder metadata inventory changed')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Unrelated builder metadata changed: ' + key)


def expected_workflow():
    """Preserve all 28 accepted routes and every argument in their original order."""
    text = original(WORKFLOW).decode()
    budget_before = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 35\n'
    budget_after = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
    require(text.count(budget_before) == 1, 'Accepted verify job budget differs')
    text = text.replace(budget_before, budget_after, 1)
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 8 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para8-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 28, 'Accepted Para 9 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    # The accepted Para9 verifier pins 7:1-87 to its pre-review state. Its full
    # verifier and controls therefore retain their original arguments in 5d;
    # current Para9 semantics run below under our stricter successor boundary.
    # Para8-prefixed flags never consume any historical wrapper option.
    for script, arguments in ACCEPTED_SCRIPT_ARGUMENTS.items():
        suffix = ''.join(' ' + value for value in arguments)
        before = f'          python3 {script}{suffix}\n'
        require(text.count(before) == 1, 'Accepted direct Para 9 route differs: ' + script)
        after = f'          python3 {DIRECTORY}/integration.py --para8-accepted-script {script}{suffix}\n'
        text = text.replace(before, after, 1)
    anchor = f'          python3 {DIRECTORY}/integration.py --para8-accepted-script {PREVIOUS}/test_integration.py\n'
    text = text.replace(anchor, anchor + ''.join(f'          python3 {DIRECTORY}/{name}\n'
                        for name in ('verify_taps.py', 'test_review.py', 'test_integration.py')), 1)
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact accepted Para 9 preservation and Para 8 replay routing')


def replace_once(text, before, after, label):
    require(before != after and text.count(before) == 1, 'Exact accepted native predecessor differs: ' + label)
    return text.replace(before, after, 1)


def java_member(raw, name):
    text = raw.decode() if isinstance(raw, bytes) else raw
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    matches = list(re.finditer(r'\bprivate\s+static\s+JSONArray\s+' + re.escape(name) + r'\s*\(', code))
    require(len(matches) == 1, 'Fresh native helper identity changed: ' + name)
    start = matches[0].start()
    cursor = code.find('{', matches[0].end()) + 1
    require(cursor > 0, 'Fresh native helper body missing')
    depth = 1
    while cursor < len(code) and depth:
        depth += (code[cursor] == '{') - (code[cursor] == '}')
        cursor += 1
    require(depth == 0, 'Fresh native helper body incomplete')
    return text[start:cursor]


def verify_fixture_successors(root=ROOT):
    record = read_json(safe_bytes(root, TRANSITIONS))
    require(set(record) == {'schema', 'baselineCommit', 'scope', 'transitionCount', 'files', 'inlineTransitions'}
            and record['schema'] == 1 and record['baselineCommit'] == READING_BASELINE
            and record['scope'] == ['6:111', '7:87'] and record['transitionCount'] == 16,
            'Fresh fixture successor identity changed')
    prefix = 'docs/easy-hindi-reviews/juz-08-10-final-audit-2026-12-07/'
    permitted = {prefix + 'literal-cases.json': (345, {15, 35, 198, 283, 290, 291}),
                 prefix + 'reverse-cases.json': (354, {16, 190, 246, 251, 252}),
                 prefix + 'base-cases.json': (323, {12, 248, 272, 273, 277})}
    require(set(record['files']) == set(permitted), 'Fresh fixture successor file scope changed')
    count = 0
    for path, (size, indices) in permitted.items():
        item = record['files'][path]
        require(set(item) == {'sha256', 'caseCount', 'replacements'}
                and item['sha256'] == sha(original(path)) and item['caseCount'] == size
                and safe_bytes(root, path) == original(path), 'Historical fixture bytes or inventory changed: ' + path)
        old = read_json(original(path))
        require(len(old) == size and len(item['replacements']) == len(indices)
                and {entry['index'] for entry in item['replacements']} == indices,
                'Fresh fixture successor indices changed: ' + path)
        for entry in item['replacements']:
            require(set(entry) == {'index', 'before', 'after', 'reason'} and entry['reason'].strip(),
                    'Fixture successor needs its exact predecessor and semantic reason')
            before, after = entry['before'], entry['after']
            require(old[entry['index']] == before and set(before) == set(after)
                    and before != after and before['ref'] == after['ref'] and before['word'] == after['word']
                    and in_scope(before['ref']), 'Fixture successor changed its ayah, word or assertion type')
            count += 1
    inline = record['inlineTransitions']
    expected = [('6:157', 1, 'या यह कहो', 'या यह न कहो', 'या', 'या'),
                ('6:157', 2, 'या यह कहो', 'या यह न कहो', 'कहो', 'कहो'),
                ('6:124', 16, 'अपना संदेश कहाँ रखना है', 'अपना संदेश किसे सौंपना है', 'कहाँ', 'किसे')]
    require(len(inline) == 3, 'Embedded fixture successor count changed')
    for entry, values in zip(inline, expected):
        require(set(entry) == {'method', 'ref', 'word', 'beforeAnchor', 'afterAnchor', 'beforeText', 'afterText', 'reason'}
                and entry['method'] == 'juzEightConnectorsAndVerbsSelectTheirOwnArabicWords'
                and entry['reason'].strip()
                and tuple(entry[key] for key in ('ref', 'word', 'beforeAnchor', 'afterAnchor', 'beforeText', 'afterText')) == values,
                'Embedded fixture successor escaped its exact reviewed anchor')
    require(count == 16, 'Fixture successor coverage changed')
    return inline


def expected_old_test(body, inline):
    for entry in inline:
        surah, ayah = map(int, entry['ref'].split(':'))
        def call(anchor, text):
            return f'verifyParaThreeFourReverseCase({surah}, {ayah}, {entry["word"]}, "{anchor}", "{text}");'
        body = replace_once(body, call(entry['beforeAnchor'], entry['beforeText']),
                            call(entry['afterAnchor'], entry['afterText']), 'three historical Para 8 anchors')
    return body


def native_helper_successors(text):
    """Every retained helper remains exact except these bounded Para 8 additions."""
    changes = [
        ('        int expectedAyah = Integer.parseInt(expected.id.split(":")[2]);\n',
         '        int expectedAyah = Integer.parseInt(expected.id.split(":")[2]);\n'
         '        boolean paraEight = requireExactArabicWords && (expectedSurah == 6 && expectedAyah >= 111\n'
         '                || expectedSurah == 7 && expectedAyah <= 87);\n'),
        ('        if (paraEleven) {\n            boolean reviewedPhrase = expectedSurah == 10',
         '''        if (paraEight) {
            JSONArray positions = oracle.getJSONArray("expectedWords");
            boolean reviewedPhrase = expectedSurah == 7 && expectedAyah == 4 && expectedPosition == 1
                    || expectedSurah == 7 && expectedAyah == 57 && expectedPosition == 6;
            assertEquals("Only two independently read Para 8 idioms have plural reverse targets",
                    reviewedPhrase ? 2 : 1, positions.length());
            assertEquals("The Para 8 target keeps its independently authored primary", expectedPosition, positions.getInt(0));
            if (reviewedPhrase) {
                assertEquals("The Para 8 idiom includes only its exact second member",
                        expectedPosition + 1, positions.getInt(1));
                ContentStore.Word second = words.stream().filter(word -> word.position == expectedPosition + 1
                        && word.id.contains(":W:")).findFirst().orElseThrow();
                expectedArabic = List.of(expected, second);
            }
        } else if (paraEleven) {
            boolean reviewedPhrase = expectedSurah == 10'''),
        ('                if (paraEleven) {\n                    for (ContentStore.Word candidate : words) {',
         '                if (paraEight || paraEleven) {\n                    for (ContentStore.Word candidate : words) {'),
        ('Fresh Para 11 reverse begins outside the entire expected Arabic target',
         'Fresh reverse begins outside the entire expected Arabic target'),
        ('        int verseNumber = Integer.parseInt(firstWordId[2]);\n',
         '        int verseNumber = Integer.parseInt(firstWordId[2]);\n'
         '        boolean paraEight = verseSurah == 6 && verseNumber >= 111\n'
         '                || verseSurah == 7 && verseNumber <= 87;\n'),
        ('boolean completeFreshGestures = paraTen ||', 'boolean completeFreshGestures = paraEight || paraTen ||'),
        ('                                        firstJuz == 11 && lastJuz == 11 && directory.equals(PARA_11_FRESH_REREAD)',
         '                                        firstJuz == 8 && lastJuz == 8 && directory.equals(PARA_8_FRESH_REREAD)\n'
         '                                        || firstJuz == 11 && lastJuz == 11 && directory.equals(PARA_11_FRESH_REREAD)'),
        ('        return applyParaElevenFreshFixtureTransitions(relative, bytes,',
         '        return applyParaEightFreshFixtureTransitions(relative, bytes,\n'
         '                applyParaElevenFreshFixtureTransitions(relative, bytes,'),
        ('applyPara27FreshFixtureTransitions(directory, file, relative, bytes, rows)))))))));',
         'applyPara27FreshFixtureTransitions(directory, file, relative, bytes, rows))))))))));'),
        ('// Includes the four opening Arabic words and their linked Hindi text before 7:1.',
         '// Includes twelve opening Bismillah runs before 7:1. The nine earlier-ayah\n'
         '        // continuation runs have separate exact-source tap and hold tests.'),
        ('if (eighthJuzOnly) assertEquals("Linked Hindi words in the eighth juz", 5686, hindiTouches);',
         'if (eighthJuzOnly) assertEquals("Linked Hindi words in the eighth juz", 5689, hindiTouches);'),
    ]
    for number, (before, after) in enumerate(changes, 1):
        text = replace_once(text, before, after, f'Para 8 helper addition {number}')
    return text


def verify_native(helper, root=ROOT):
    before, after = original(NATIVE), safe_bytes(root, NATIVE)
    old, _ = helper.native_methods(before)
    new, _ = helper.native_methods(after)
    require(len(old) == 303 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the six Para 8 additions')
    inline = verify_fixture_successors(root)
    for name, body in old.items():
        expected = expected_old_test(body, inline) if name == inline[0]['method'] else body
        require(new[name] == expected, 'An accepted native test body changed beyond exact reviewed anchors: ' + name)
    def without_tests(raw, methods):
        text = raw.decode()
        for body in methods.values():
            require(text.count(body) == 1, 'Native method is duplicated')
            text = text.replace(body, '', 1)
        return text
    old_helpers, new_helpers = without_tests(before, old), without_tests(after, new)
    constant = 'private static final String PARA_8_FRESH_REREAD = "juz-08-fresh-reread-2026-12-09";'
    require(new_helpers.count(constant) == 1, 'Fresh native fixture directory identity changed')
    new_helpers = new_helpers.replace(constant, '', 1)
    addition = java_member(new_helpers, 'applyParaEightFreshFixtureTransitions')
    new_helpers = new_helpers.replace(addition, '', 1)
    normalize = lambda text: '\n'.join(line.strip() for line in text.splitlines() if line.strip())
    require(normalize(new_helpers) == normalize(native_helper_successors(old_helpers)),
            'Retained native helper changed beyond exact Para 8 additions')
    return len(old), len(new)


def expected_parallel_reader_tests():
    before = original(PARALLEL_TESTS)
    anchor = b"                         'data/easy-hindi/007.json', 'source-vault/easy-hindi/surah-007.json',\n"
    addition = b"                         'data/easy-hindi/006.json', 'source-vault/easy-hindi/surah-006.json',\n"
    require(before.count(anchor) == 1 and addition not in before, 'Accepted parallel source setup differs')
    before = before.replace(anchor, addition + anchor, 1)
    anchor = b"                         'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json',\n"
    addition = f"                         '{TRANSITIONS}',\n".encode()
    require(before.count(anchor) == 1, 'Accepted parallel transition setup differs')
    return before.replace(anchor, addition + anchor, 1)


def verify_parallel_reader_scope(root=ROOT):
    require(safe_bytes(root, PARALLEL_TESTS) == expected_parallel_reader_tests(),
            'Parallel reader test changed beyond the three required setup inputs')


def verify_reader_scope(root=ROOT):
    old = original(LINKED_READER)
    before = '''        if (paraFourteen || paraFifteen) {
            // A source can be several ayahs earlier and can serve more than one
            // later ayah: 16:8 continues 16:5, and 18:1 serves 18:2 and 18:4.
            for (LinkedAyahTranslation source : earlierReaders) connectContinuationFrom(source);
        } else if (!earlierReaders.isEmpty()
                && (surah >= 67 && surah <= 77 || surah == 30 && ayah == 18
                || surah == 9 && ayah == 118 || surah == 10 && ayah == 105)) {
            // Para 11 carries verbs from the exact adjacent 9:117 and 10:104
            // sources. Preserve the adjacent-only policy outside Paras 14–15.'''.encode()
    after = b'''        boolean paraEightSending = surah == 7 && (ayah == 65 || ayah == 73 || ayah == 80 || ayah == 85);
        if (paraFourteen || paraFifteen || paraEightSending) {
            // A source can be several ayahs earlier and can serve more than one
            // later ayah: 16:8 continues 16:5, 18:1 serves 18:2/4, and
            // 7:59 serves 7:65/73/80/85.
            // connectContinuationFrom still requires the exact authored word ID.
            for (LinkedAyahTranslation source : earlierReaders) connectContinuationFrom(source);
        } else if (!earlierReaders.isEmpty()
                && (surah >= 67 && surah <= 77 || surah == 30 && ayah == 18
                || surah == 9 && ayah == 118 || surah == 10 && ayah == 105
                || surah == 6 && ayah == 157)) {
            // Para 11 carries verbs from the exact adjacent 9:117 and 10:104
            // sources; 6:157 carries the negative purpose from 6:156.
            // These reviewed adjacent continuations retain their narrow policy.'''
    require(old.count(before) == 1 and safe_bytes(root, LINKED_READER) == old.replace(before, after, 1),
            'Reader changed beyond the five exact Para 8 continuation destinations')
    old_tree, new_tree = ast.parse(original(NATIVE_RUNNER)), ast.parse(safe_bytes(root, NATIVE_RUNNER))
    functions = [n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'input_hashes']
    require(len(functions) == 1, 'Native runner input function changed')
    assignments = [n for n in functions[0].body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'paths' for t in n.targets)]
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Set),
            'Native runner input inventory changed')
    values = assignments[0].value.elts
    for path in NATIVE_INPUT_ADDITIONS:
        addition = ast.dump(ast.parse(f"Path('{path}')", mode='eval').body)
        matches = [i for i, item in enumerate(values) if ast.dump(item) == addition]
        require(len(matches) == 1, 'Native runner omitted a required review input: ' + path)
        values.pop(matches[0])
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Native runner changed beyond the three reviewed inputs')
    verify_parallel_reader_scope(root)



def python_member(tree, name):
    node = tree
    for part in name.split('.'):
        matches = [child for child in node.body if isinstance(child, (ast.FunctionDef, ast.ClassDef)) and child.name == part]
        require(len(matches) == 1, 'Validation member identity changed: ' + name)
        node = matches[0]
    return node


def verify_validation_scope(root=ROOT):
    """Keep all 90 defined tests (117 inherited instances) and every old assertion."""
    record = read_json(safe_bytes(root, DIRECTORY + '/validation-successors.json'))
    require(set(record) == {'schema', 'baseline', 'file', 'definedTestMethods', 'inheritedSuiteInstances', 'replacements', 'addedHelper'}
            and (record['schema'], record['baseline'], record['file'], record['definedTestMethods'], record['inheritedSuiteInstances'])
            == (1, BASELINE, VALIDATION_TESTS, 90, 117), 'Validation successor evidence identity changed')
    names = {'reviewed_fixture_rows', 'JuzEightNineTenGate.test_final_juz_boundaries_and_complete_word_notes'}
    require(len(record['replacements']) == 2 and {entry['name'] for entry in record['replacements']} == names,
            'Validation successor escaped the two reviewed members')
    before_text = original(VALIDATION_TESTS).decode()
    before, after = ast.parse(before_text), ast.parse(safe_bytes(root, VALIDATION_TESTS))
    def tests(tree):
        return {f'{cls.name}.{method.name}' for cls in tree.body if isinstance(cls, ast.ClassDef)
                for method in cls.body if isinstance(method, ast.FunctionDef) and method.name.startswith('test_')}
    require(len(tests(before)) == 90 and tests(before) == tests(after), 'Accepted validation test inventory changed')
    for entry in record['replacements']:
        require(set(entry) == {'name', 'before', 'after', 'reason'} and entry['reason'].strip(),
                'Validation successor lacks its reviewed reason')
        old = python_member(before, entry['name'])
        require(ast.get_source_segment(before_text, old) == entry['before'] and entry['before'] != entry['after'],
                'Validation successor lost its exact accepted predecessor: ' + entry['name'])
        parsed = ast.parse(textwrap.dedent(entry['after']))
        require(len(parsed.body) == 1 and isinstance(parsed.body[0], ast.FunctionDef)
                and parsed.body[0].name == old.name, 'Validation successor member identity changed')
        replacement = parsed.body[0]
        if entry['name'] == 'reviewed_fixture_rows':
            unwrapped = copy.deepcopy(replacement)
            branches = [node for node in unwrapped.body if isinstance(node, ast.If)
                        and ast.dump(node.test) == ast.dump(ast.parse('relative not in known_files', mode='eval').body)]
            require(len(branches) == 1 and len(branches[0].body) == 1 and isinstance(branches[0].body[0], ast.Return),
                    'Validation overlay must wrap only its existing non-Para27 return')
            value = branches[0].body[0].value
            require(isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                    and value.func.id == 'para8_fresh_reviewed_fixture_rows' and len(value.args) == 3
                    and not value.keywords and ast.dump(value.args[0]) == ast.dump(ast.Name(id='path', ctx=ast.Load()))
                    and ast.dump(value.args[1]) == ast.dump(ast.Name(id='raw', ctx=ast.Load())),
                    'Validation overlay routing changed beyond the exact Para8 wrapper')
            branches[0].body[0].value = value.args[2]
            require(ast.dump(unwrapped) == ast.dump(old), 'Accepted validation overlay order or assertions changed')
        else:
            def assertions(node):
                return Counter(ast.dump(call) for call in ast.walk(node) if isinstance(call, ast.Call)
                               and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name)
                               and call.func.value.id == 'self' and (call.func.attr.startswith('assert') or call.func.attr == 'fail'))
            require(not (assertions(old) - assertions(replacement)), 'An accepted Para8-10 assertion was removed or weakened')
        parent = before if '.' not in entry['name'] else python_member(before, entry['name'].rsplit('.', 1)[0])
        index = parent.body.index(old)
        parent.body[index] = replacement
    added = record['addedHelper']
    require(set(added) == {'name', 'source', 'reason'} and added['name'] == 'para8_fresh_reviewed_fixture_rows'
            and added['reason'].strip(), 'Validation helper addition identity changed')
    parsed = ast.parse(added['source'])
    require(len(parsed.body) == 1 and isinstance(parsed.body[0], ast.FunctionDef) and parsed.body[0].name == added['name'],
            'Validation helper addition escaped one reviewed function')
    require(not any(isinstance(n, ast.FunctionDef) and n.name == added['name'] for n in before.body),
            'Validation helper addition replaces accepted history')
    index = before.body.index(python_member(before, 'para23_fresh_reviewed_fixture_rows'))
    before.body.insert(index, parsed.body[0])
    require(ast.dump(before) == ast.dump(after), 'Live validation code changed beyond exact reviewed successors')
    return {'definedMethods': 90, 'inheritedSuiteInstances': 117}



def verify_retained_live_semantics(root=ROOT):
    """Run accepted Para9/11/14 semantic checks on the actual merged data.

    Their complete original preservation gates still replay unchanged in 5d.
    Current preservation is supplied by verify_files/verify_scope, which pin
    every Para9/11/14 source/runtime row to that accepted publication.
    """
    root = Path(root)
    nine = module('para8_retained_para9_semantics', root / PARA_NINE / 'verify.py')
    fixtures = nine.load_fixtures(root / PARA_NINE)
    layers = nine.load_layers(lambda relative: safe_bytes(root, relative))
    counts, views = nine.data_checks(root, layers)
    require((counts['ayahs'], counts['arabicWords'], counts['cardsPassed']) == (159, 2487, 2487),
            'Retained Para9 complete semantic coverage differs')
    independent = nine.fixture_checks(views, fixtures)
    require(not independent['failures'], 'Retained Para9 independent semantic cases failed')
    old = nine.Baseline(root, nine.BASELINE)
    negative = nine.fixture_checks(nine.all_views(nine.load_layers(old.read)), fixtures)
    require({failure['kind'] for failure in negative['failures']} == {'literal', 'reverse', 'note'},
            'Retained Para9 historical defects no longer fail the independent cases')
    accepted = module('para8_retained_para9_integration', root / PREVIOUS / 'integration.py')
    eleven = accepted.verify_live_para11(root)
    fourteen = accepted.verify_live_para14(root)
    require(eleven.get('status') == fourteen.get('status') == 'PASS',
            'Accepted live Para11/14 semantic checks failed')
    return {'para9': {'status': 'PASS', 'counts': counts, 'independentCases': independent,
                     'negativeControl': {'failedCases': len(negative['failures']),
                                         'failuresByKind': dict(Counter(f['kind'] for f in negative['failures']))}},
            'para11': eleven, 'para14': fourteen}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, root)
    verify_reader_scope(root)
    validation = verify_validation_scope(root)
    verify_workflow(root)
    audit = module('para8_current_semantics', root / DIRECTORY / 'verify_taps.py').verify(root=root, baseline=BASELINE)
    require(audit.get('status') == 'passed' and not audit.get('errors'),
            'Current Para 8 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    retained = verify_retained_live_semantics(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethods': old_count, 'currentNativeMethods': new_count,
            'scope': scope, 'preservedValidationTests': validation, 'semanticAudit': audit,
            'retainedLiveSemantics': retained}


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
    helper = module('para8_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    # All wrapper-owned flags are Para8-prefixed: no prior option is consumed.
    parser.add_argument('--para8-verify-current-only', action='store_true')
    parser.add_argument('--para8-accepted-baseline', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para8-baseline')
    parser.add_argument('--para8-accepted-script', choices=sorted(ACCEPTED_SCRIPTS))
    args, forwarded = parser.parse_known_args()
    require(not args.para8_verify_current_only or not (forwarded or args.para8_accepted_script),
            'Current-only cannot skip a requested replay')
    require(not args.para8_accepted_script or forwarded == ACCEPTED_SCRIPT_ARGUMENTS[args.para8_accepted_script],
            'Accepted script cannot replace a historical replay or alter its exact arguments')
    result = verify()
    if not args.para8_verify_current_only:
        snapshot = args.para8_accepted_baseline.resolve()
        authenticate_snapshot(snapshot)
        target = args.para8_accepted_script or PREVIOUS + '/integration.py'
        command = [sys.executable, '-B', str(snapshot / target), *forwarded]
        environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            environment.pop(name, None)
        try:
            subprocess.run(command, cwd=snapshot, env=environment, check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
