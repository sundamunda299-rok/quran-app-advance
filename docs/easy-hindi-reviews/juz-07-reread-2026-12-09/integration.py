#!/usr/bin/env python3
"""Authenticate the Para 7 reread and replay the unchanged accepted publication.

Only reviewed successors may differ from accepted main. Earlier publication
guards and their tests execute in an authenticated checkout of that exact main;
their expected data and every historical replay argument remain unchanged.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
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
BASELINE = '1f8e215ace453f1726da3cd7a26d82cb77c87a81'
BASELINE_TREE = 'a3e8b11ae27e7fbc0c8c1612bc3573560e73e93d'
BASELINE_FILE_COUNT = 3730
EDITION = '1.3.93'
PREVIOUS = 'docs/easy-hindi-reviews/juz-05-deep-review-2026-12-09'
PARA_EIGHT = 'docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09'
ACCEPTED_REVIEW = PREVIOUS
PARA_FOURTEEN = 'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
LINKED_READER = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
HISTORICAL_VERIFIER = 'docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py'
NATIVE_SUCCESSORS = DIRECTORY + '/native-code-successors.json'
NATIVE_INPUT_ADDITIONS = (DIRECTORY + '/native-fixture-transitions.json',)
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'f7de1f24cefa88a590f280ab6c3e368ee2076eb45bcf8fbfc2b767a351dff226'
SURAHS = (5, 6)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS,
                                    HISTORICAL_VERIFIER, WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_ADDITIONS = {
    'juzSevenFreshRereadLiteralTargetsAtBothWidths',
    'juzSevenFreshRereadReverseTargetsAtBothWidthsAndLayouts',
    'juzSevenFreshRereadWordCardsAtBothWidths',
    'juzSevenFreshRereadClausesKeepCompleteSentences',
}
NATIVE_ACCEPTED_COUNT = 313
NATIVE_HELPER_SUCCESSORS = {
    'verifyLiteralPhrases', 'verifyExplicitReverseTouches', 'verifyHindiTouches',
    'verifyReviewedReverseTargets', 'verifyReviewedWordMeanings', 'reviewedCases', 'verifyTraversal',
}
NATIVE_NEW_HELPERS = {'paraSevenReviewedInlineOracle', 'applyParaSevenFreshFixtureTransitions'}
META_FIELD = 'paraSevenFreshReview'
STATUS = 'JUZ_07_FRESH_COMPLETE_ARABIC_HINDI_REREADING_WITH_PRECISE_SHARED_WORDS_AND_COMPLETE_CARD_PARITY_COMPLETED'
DIRECT_TESTS = ('test_integration.py',)
RETAINED_LIVE_TESTS = ('verify_content.py', 'test_content.py')
CURRENT_TESTS = ('verify.py', 'test_review.py', 'verify_preservation.py', 'test_preservation.py',
                 'test_integration.py')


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
    helper = module('para7_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', META_FIELD}
    require(set(after) == set(before) | {META_FIELD}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after[META_FIELD]['edition'] == after['version'],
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
    for key in set(old_values) | set(new_values):
        if key not in changed_keys:
            require(key in old_values and key in new_values and ast.dump(old_values[key]) == ast.dump(new_values[key]),
                    'Unrelated builder metadata changed: ' + key)


def expected_workflow():
    """Preserve exact accepted Para 5 preparation, live checks and replay arguments."""
    text = original(WORKFLOW).decode()
    budget = '  verify:\n    runs-on: ubuntu-latest\n    timeout-minutes: 60\n'
    require(text.count(budget) == 1, 'Accepted 60-minute verify-job budget differs')
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 7 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para7-main5-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    lines = text.splitlines(keepends=True)
    preparation_lines = [line for line in lines if old_gate in line and ' --para5-prepare-snapshot ' in line]
    gate_lines = [line for line in lines if old_gate in line and ' --para5-prepare-snapshot ' not in line]
    expected_prepare = f'          {old_gate} --para5-prepare-snapshot "$RUNNER_TEMP/accepted-para5-baseline"\n'
    require(preparation_lines == [expected_prepare, expected_prepare] and len(gate_lines) == 34,
            'Accepted Para 5 preparation or gate routes differ')
    # The independent426 archive must be prepared by its unchanged helper before
    # our accepted1f8 snapshot exists. Only verification/replay prefixes change.
    text = ''.join(line.replace(old_gate, f'python3 {DIRECTORY}/integration.py', 1)
                   if line in gate_lines else line for line in lines)
    for name in DIRECT_TESTS:
        old_test = f'          python3 {PREVIOUS}/{name}\n'
        require(text.count(old_test) == 1, 'Accepted Para 5 direct route differs: ' + name)
        text = text.replace(old_test,
                            f'          python3 {DIRECTORY}/integration.py --para5-test {name}\n', 1)
    for name in RETAINED_LIVE_TESTS:
        require(text.count(f'          python3 {PREVIOUS}/{name}\n') == 1,
                'Accepted live Para 5 semantic route differs: ' + name)
    anchor = f'          python3 {DIRECTORY}/integration.py --para5-test test_integration.py\n'
    require(text.count(anchor) == 1, 'Accepted Para 5 control replay route differs')
    text = text.replace(anchor, anchor + ''.join(f'          python3 {DIRECTORY}/{name}\n'
                                               for name in CURRENT_TESTS), 1)
    return text.encode()


def java_helper_body(raw, name):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    matches = list(re.finditer(r'\bprivate\s+(?:static\s+)?(?:void|boolean|int|String|JSONArray)\s+'
                              + re.escape(name) + r'\s*\(', code))
    require(matches, 'Retained native helper identity changed: ' + name)
    bodies = []
    for match in matches:
        start = code.find('{', match.end())
        require(start >= 0, 'Retained native helper body is missing')
        end, depth = start + 1, 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0, 'Retained native helper body is incomplete')
        bodies.append(text[match.start():end])
    # Keep every overload in declaration order. An added or removed overload
    # cannot hide an unreviewed change to the accepted helper surface.
    return '\n'.join(bodies)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 5 and 82 <= ayah <= 120 or surah == 6 and 1 <= ayah <= 110


def indexed_rows(raw, path):
    value = read_json(raw)
    if path.startswith('app/'):
        require(isinstance(value, dict) and isinstance(value.get('verses'), dict),
                'Compact runtime inventory differs: ' + path)
        number = int(Path(path).stem)
        return {f'{number}:{key}': row for key, row in value['verses'].items()}, \
            {key: item for key, item in value.items() if key != 'verses'}
    require(isinstance(value, list), 'Source/export row format differs: ' + path)
    result = {row['ref']: row for row in value}
    require(len(result) == len(value), 'Duplicate ayah: ' + path)
    return result, None


def verify_scope(root=ROOT):
    checked, preserved = 0, 0
    for path in sorted(SOURCES | GENERATED):
        before, old_meta = indexed_rows(original(path), path)
        after, new_meta = indexed_rows(safe_bytes(root, path), path)
        require(list(before) == list(after) and old_meta == new_meta,
                'Surah/ayah inventory changed: ' + path)
        for ref, old in before.items():
            if in_scope(ref):
                checked += 1
            else:
                require(after[ref] == old, 'Out-of-scope ayah changed: ' + ref + ' in ' + path)
                preserved += 1
    require(checked == 149 * 3 and preserved == (120 + 165 - 149) * 3,
            'Para 7 exact scope inventory differs')
    return {'reviewedAyahsPerLayer': 149, 'layers': 3, 'preservedOtherRows': preserved}


def verify_native(helper, root=ROOT):
    before_raw, after_raw = original(NATIVE), safe_bytes(root, NATIVE)
    old, _ = helper.native_methods(before_raw)
    new, _ = helper.native_methods(after_raw)
    require(len(old) == NATIVE_ACCEPTED_COUNT and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the four Para 7 additions')
    record = read_json(safe_bytes(root, NATIVE_SUCCESSORS))
    require(set(record) == {'schema', 'baseline', 'path', 'beforeSha256', 'afterSha256',
                            'replacements', 'addedTests', 'addedHelpers'}
            and record['baseline'] == BASELINE and record['schema'] == 1
            and record['path'] == NATIVE
            and record['addedTests'] == sorted(NATIVE_ADDITIONS)
            and set(record['addedHelpers']) == NATIVE_NEW_HELPERS,
            'Native successor evidence identity changed')
    replacements = record['replacements']
    require(len(replacements) == 8
            and {entry['name'] for entry in replacements if entry['kind'] == 'helper'}
            == NATIVE_HELPER_SUCCESSORS, 'Native helper successor inventory changed')
    seen = set()
    for entry in replacements:
        require(set(entry) == {'kind', 'name', 'before', 'after', 'reason'}
                and entry['kind'] in ('test', 'helper') and entry['name']
                and entry['before'] and entry['after'] and entry['before'] != entry['after']
                and entry['reason'].strip(), 'Invalid exact native successor')
        identity = entry['kind'], entry['name']
        require(identity not in seen, 'Duplicate exact native successor')
        seen.add(identity)
        before = old[entry['name']] if entry['kind'] == 'test' else java_helper_body(before_raw, entry['name'])
        after = new[entry['name']] if entry['kind'] == 'test' else java_helper_body(after_raw, entry['name'])
        require(before == entry['before'] and after == entry['after'],
                'Retained native body changed beyond its exact successor: ' + entry['name'])
    test_changes = {entry['name'] for entry in replacements if entry['kind'] == 'test'}
    require(test_changes == {'productionTapsForEveryJuzSevenWord'},
            'Native successor scope escaped the existing Para 7 traversal')
    for name, body in old.items():
        if name not in test_changes:
            require(new[name] == body, 'An accepted native test body changed: ' + name)
    require(record['beforeSha256'] == sha(before_raw) and record['afterSha256'] == sha(after_raw),
            'Native successor evidence does not name the exact complete files')
    return len(old), len(new), len(replacements)


def verify_runner_scope(root=ROOT):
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
    require(ast.dump(new_tree) == ast.dump(old_tree),
            'Native runner changed beyond the one reviewed transition input')
    old = original(PARALLEL_TESTS)
    anchor = b"                         'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json',\n"
    addition = ''.join(f"                         '{path}',\n" for path in NATIVE_INPUT_ADDITIONS).encode()
    require(old.count(anchor) == 1 and all(path.encode() not in old for path in NATIVE_INPUT_ADDITIONS),
            'Accepted parallel reader fixture setup differs')
    require(safe_bytes(root, PARALLEL_TESTS) == old.replace(anchor, addition + anchor, 1),
            'Parallel reader test changed beyond the one reviewed transition input')


def verify_preservation(root=ROOT):
    previous = module('preserve_previous', Path(root) / DIRECTORY / 'preserve_previous.py')
    before = original(HISTORICAL_VERIFIER).decode()
    require(before.count(previous.OLD_READER) == 1
            and safe_bytes(root, HISTORICAL_VERIFIER).decode()
            == before.replace(previous.OLD_READER, previous.NEW_READER, 1),
            'Historical verifier changed beyond the authenticated read-only hook')
    verifier = module('para7_history_preservation', Path(root) / DIRECTORY / 'verify_preservation.py')
    counts, receipts = verifier.verify(Path(root))
    return {'successorRowsPerFile': counts, 'preservedHistoricalEvidence': receipts,
            'historicalReadingCreditForCurrentRows': 0}


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact accepted-command preservation and Para 7 replay routing')


def verify_live_para8(root=ROOT):
    """Recheck all current Para 8 rows with its unchanged compiler and fixtures.

    The original complete verifier and its negative controls execute on exact
    accepted426 through the unchanged Para5 replay; their original outside-
    Para8 pins exclude the current Para7 and Para5 deltas.
    Current repository preservation is enforced by verify_files/verify_scope;
    this function retains live row/card/selection/continuation semantics.
    """
    root = Path(root).resolve()
    accepted = module('para7_live_para8_semantics', root / PARA_EIGHT / 'verify_taps.py')
    accepted.read = lambda path: read_json(safe_bytes(root, Path(path).relative_to(root).as_posix()))
    canonical = accepted.canonical_words(root)
    rows, cards = {}, {}
    totals = Counter(ayahs=0, bodyWords=0, runtimeClauses=0, linkedSegments=0,
                     sharedSegments=0, localHindiTargets=0, continuedHindiTargets=0,
                     neutralHindiTargets=0, phraseGroups=0)
    for surah, ayah_count in ((6, 165), (7, 206)):
        authored = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        exported = read_json(safe_bytes(root, f'data/easy-hindi/{surah:03}.json'))
        packed = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        refs = [f'{surah}:{ayah}' for ayah in range(1, ayah_count + 1)]
        require([row['ref'] for row in authored] == [row['ref'] for row in exported] == refs,
                'Retained Para8 source/export inventory differs')
        require(packed['format'] == 2 and packed['surah'] == surah
                and list(packed['verses']) == [str(ayah) for ayah in range(1, ayah_count + 1)],
                'Retained Para8 runtime inventory differs')
        exports = {row['ref']: row for row in exported}
        for source in authored:
            ref = source['ref']
            if ref not in accepted.REFS:
                continue
            accepted.check_row(source, canonical)
            row = accepted.enrich(accepted.refine(copy.deepcopy(source)), canonical[ref])
            accepted.check_row(row, canonical)
            expected = accepted.expanded(row, canonical[ref])
            accepted.check_row(expected, canonical)
            require(expected == exports[ref], 'Retained Para8 export differs from authored row: ' + ref)
            shipped = packed['verses'][ref.split(':')[1]]
            built = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                     'wordCount': len(canonical[ref]),
                     'clauses': [accepted.runtime_clause(clause, row.get('wordMeanings', {}), canonical[ref])
                                 for clause in row['clauses']]}
            require(shipped == built, 'Retained Para8 runtime differs from authored row: ' + ref)
            require(' '.join(''.join(piece[1] for piece in clause['hindi'])
                             for clause in shipped['clauses']) == source['fullAyahEasy'],
                    'Retained Para8 runtime paragraph differs: ' + ref)
            tokens = [token for clause in exports[ref]['clauses'] for token in clause['arTokens']]
            require([token['id'] for token in tokens] == [f'w{word}' for word in range(1, len(canonical[ref]) + 1)]
                    and [token['text'] for token in tokens] == canonical[ref],
                    'Retained Para8 Arabic word inventory differs: ' + ref)
            cards[ref] = {int(token['id'][1:]): token for token in tokens}
            rows[ref] = row
            forward, _ = accepted.source_maps(row)
            require(set(forward) == set(range(1, len(canonical[ref]) + 1)),
                    'Retained Para8 Arabic-to-Hindi targets differ: ' + ref)
            totals.update(ayahs=1, bodyWords=len(canonical[ref]), runtimeClauses=len(shipped['clauses']))
            for clause in shipped['clauses']:
                for link in clause['links']:
                    totals['phraseGroups'] += link[0] != link[1]
                    for word in range(link[0], link[1] + 1):
                        custom = clause.get('wordMeanings', {}).get(str(word), {})
                        actual = {'baseMeaning': custom.get('baseMeaning', link[4]),
                                  'contextMeaning': custom.get('contextMeaning', link[2]),
                                  'teacherNote': custom.get('teacherNote', link[3] or clause['note'])}
                        require(all(value and value == cards[ref][word][field] for field, value in actual.items()),
                                f'Retained Para8 runtime/export card differs: {ref}w{word}')
                for piece in clause['hindi']:
                    if piece[0]:
                        totals.update(linkedSegments=1, localHindiTargets=accepted.runs(piece[1]),
                                      sharedSegments=len(piece) == 3)
                    elif len(piece) == 3:
                        totals['continuedHindiTargets'] += accepted.runs(piece[1])
                    else:
                        totals['neutralHindiTargets'] += accepted.runs(piece[1])
    require(list(rows) == accepted.REFS, 'Retained Para8 complete ayah coverage differs')
    require(dict(totals) == {'ayahs': 142, 'bodyWords': 2566, 'runtimeClauses': 387,
                            'linkedSegments': 3099, 'sharedSegments': 82, 'localHindiTargets': 5677,
                            'continuedHindiTargets': 9, 'neutralHindiTargets': 0, 'phraseGroups': 2},
            'Retained Para8 semantic totals differ')
    fixtures = accepted.fixtures(rows, cards, root / PARA_EIGHT)
    require(fixtures == {'literal-cases.json': 43, 'reverse-cases.json': 65,
                         'base-cases.json': 32, 'clause-cases.json': 21, 'continuation-cases.json': 9},
            'Retained Para8 fixture coverage differs')
    return {'status': 'PASS', 'totals': dict(totals), 'fixtureCounts': fixtures,
            'localHindiTargetsIncludingOpening': totals['localHindiTargets'] + 12,
            'preservationAuthority': 'Exact accepted1f8 file/scope guard plus unchanged full verifier replay'}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    old_count, new_count, successor_count = verify_native(helper, root)
    verify_runner_scope(root)
    history = verify_preservation(root)
    verify_workflow(root)
    live_para8 = verify_live_para8(root)
    audit = module('para7_current_semantics', root / DIRECTORY / 'verify.py').verify(root=root)
    require(audit.get('status') in ('passed', 'PASS') and not audit.get('errors'),
            'Current Para 7 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethods': old_count, 'currentNativeMethods': new_count,
            'exactNativeSuccessors': successor_count, 'scope': scope,
            'historicalPreservation': history, 'semanticAudit': audit, 'livePara8': live_para8}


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
    helper = module('para7_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--para7-current-only', action='store_true')
    parser.add_argument('--para7-baseline-snapshot', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para7-main5-baseline')
    parser.add_argument('--para5-test', choices=DIRECT_TESTS)
    args, forwarded = parser.parse_known_args()
    require(not args.para7_current_only or not (forwarded or args.para5_test),
            'Current-only cannot skip a requested replay')
    require(not args.para5_test or not forwarded, 'Accepted test cannot replace a historical replay')
    result = verify()
    if not args.para7_current_only:
        snapshot = args.para7_baseline_snapshot.resolve()
        authenticate_snapshot(snapshot)
        command = [sys.executable, '-B', str(snapshot / PREVIOUS /
                                            (args.para5_test or 'integration.py')), *forwarded]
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
