#!/usr/bin/env python3
"""Authenticate the Para 9 successor and replay each accepted command unchanged.

The published Para 14 tree is immutable evidence. Live Para 9 data, tests and
metadata are checked here; historical commands execute in its exact separate
checkout with their original arguments and checks intact.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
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
REVIEW = 'docs/easy-hindi-reviews/juz-09-deep-review-2026-12-09'
BASELINE = '590a42962349cf02859fca1803766ddddeaaa18c'
BASELINE_TREE = 'dfa200d25633506a1eb2786333e12d5b701848a0'
BASELINE_FILE_COUNT = 3614
EDITION = '1.3.90'
PREVIOUS = 'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09'
PARA_ELEVEN = 'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09'
PARA_TEN = 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09'
PARA_THIRTEEN = 'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
NATIVE_RUNNER = 'docs/easy-hindi-reviews/native-reader/run_all.py'
PARALLEL_TESTS = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
# Set only after the complete explicit receipt has been reviewed.
CONTRACT_SHA256 = 'c8a933df5b3710b2a328efd9846665cb0dfe8821aa61fff0d4f24671cbfd7854'
SURAHS = (7, 8)
SOURCES = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED = {f'{d}/{s:03}.json' for d in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')
             for s in SURAHS}
SUCCESSORS = SOURCES | GENERATED | {BUILDER, NATIVE, NATIVE_RUNNER, PARALLEL_TESTS, WORKFLOW, MANIFEST, ASSET_MANIFEST}
NATIVE_INPUT_ADDITIONS = ('data/easy-hindi/007.json', 'source-vault/easy-hindi/surah-007.json')
NATIVE_ADDITIONS = {
    'juzNineFreshReviewedSelectionsAtBothWidths',
    'juzNineFreshReviewedHindiOwnersAtBothWidths',
    'juzNineFreshReviewedWordCardsAtBothWidths',
    'juzNinePublishedCardsMatchActualAndroidRuntime',
}
ACCEPTED_SCRIPTS = {PREVIOUS + '/' + name for name in ('verify.py', 'test_review.py', 'test_integration.py')}
METADATA_KEY = 'paraNineFreshReview'
STATUS = 'JUZ_09_TWO_INDEPENDENT_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_WORDS_AND_COMPLETE_CARD_PARITY_COMPLETED'
OLD_HINDI_COUNT = b'assertEquals("Linked Hindi words in the ninth juz", 5505, hindiTouches);'
NEW_HINDI_COUNT = b'assertEquals("Linked Hindi words in the ninth juz", 5514, hindiTouches);'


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


def clean_environment():
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    return environment


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args], env=clean_environment())


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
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
    require(all(path.startswith((DIRECTORY + '/', REVIEW + '/'))
                and re.fullmatch('[0-9a-f]{64}', digest)
                for path, digest in receipt['addedFiles'].items()),
            'Review evidence escaped its directories')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root, SELF))),
            'Review control changed')
    return receipt


def verify_content_manifest(raw, root):
    # Keep the accepted SQLite host-serialization exception unchanged.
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
    helper = module('para9_accepted_helpers', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(baseline) | set(receipt['addedFiles']) | {CONTRACT})
    return helper, len(baseline)


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return surah == 7 and 88 <= ayah <= 206 or surah == 8 and 1 <= ayah <= 40


def verify_scope(root=ROOT):
    preserved = reviewed = 0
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
        for ref, old, new in pairs:
            if in_scope(ref):
                reviewed += 1
            else:
                require(new == old, 'Out-of-scope ayah changed: ' + path + ':' + ref)
                preserved += 1
    require(reviewed == 159 * 3 and preserved == 122 * 3, 'Para 9 three-layer coverage changed')
    return {'reviewedLayerRows': reviewed, 'preservedNeighbourLayerRows': preserved}


def verify_metadata(helper, root=ROOT):
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, ASSET_MANIFEST), 'Manifest mirrors differ')
    changed_keys = {'version', 'reviewStatus', METADATA_KEY}
    require(set(after) == set(before) | {METADATA_KEY}, 'Unrelated manifest fields added or removed')
    require(after['version'] == EDITION and after[METADATA_KEY]['edition'] == EDITION,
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
    require(set(new_values) == set(old_values) | {METADATA_KEY}, 'Builder metadata inventory changed')
    for key in old_values:
        if key not in changed_keys:
            require(ast.dump(old_values[key]) == ast.dump(new_values[key]), 'Unrelated builder metadata changed: ' + key)


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{REVIEW}/**'\n      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the Para 9 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para9-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    old_gate = f'python3 {PREVIOUS}/integration.py'
    require(text.count(old_gate) == 25, 'Accepted Para 14 gate routes differ')
    text = text.replace(old_gate, f'python3 {DIRECTORY}/integration.py')
    # The accepted Para14 verifier has a whole-repository preservation check.
    # Replay it and its controls in the exact accepted tree; live semantics
    # are additionally checked below after authenticating the Para9 successor.
    for name in ('verify.py', 'test_review.py', 'test_integration.py'):
        before = f'          python3 {PREVIOUS}/{name}\n'
        require(text.count(before) == 1, 'Accepted direct Para 14 route differs: ' + name)
        after = f'          python3 {DIRECTORY}/integration.py --para9-accepted-script {PREVIOUS}/{name}\n'
        if name == 'test_integration.py':
            after += f'          python3 {REVIEW}/verify.py --json\n'
            after += f'          python3 {REVIEW}/test_review.py\n'
            after += f'          python3 {DIRECTORY}/test_integration.py\n'
        text = text.replace(before, after, 1)
    # The Para10/13 semantic gates accept these disjoint scoped successors live.
    for command in (f'          python3 {PARA_THIRTEEN}/verify.py\n',
                    '          python3 tools/test_easy_hindi_validation.py JuzTenDeepReviewGate\n'):
        require(text.count(command) == 1, 'Accepted live semantic route differs: ' + command.strip())
    return text.encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root, WORKFLOW) == expected_workflow(),
            'Workflow differs beyond exact Para 14 preservation and Para 9 replay routing')


def verify_native(helper, root=ROOT):
    before = original(NATIVE)
    old, _ = helper.native_methods(before)
    new, helper_hash = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(old) == 299 and set(new) == set(old) | NATIVE_ADDITIONS,
            'Native test inventory changed outside the four Para 9 additions')
    require(all(new[name] == body for name, body in old.items()), 'An accepted native test body changed')
    require(before.count(OLD_HINDI_COUNT) == 1 and NEW_HINDI_COUNT not in before,
            'Accepted Para 9 linked-word count predecessor changed')
    expected_helper_hash = helper.native_methods(before.replace(OLD_HINDI_COUNT, NEW_HINDI_COUNT, 1))[1]
    require(helper_hash == expected_helper_hash,
            'Native helpers changed beyond the reviewed Para 9 Hindi count 5505 to 5514')
    return len(old), len(new)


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
    require(ast.dump(new_tree) == ast.dump(old_tree), 'Native runner changed beyond the two reviewed inputs')




def expected_parallel_reader_tests():
    before = original(PARALLEL_TESTS)
    anchor = b"                         'data/easy-hindi/008.json', 'source-vault/easy-hindi/surah-008.json',\n"
    addition = b"                         'data/easy-hindi/007.json', 'source-vault/easy-hindi/surah-007.json',\n"
    require(before.count(anchor) == 1 and addition not in before,
            'Accepted parallel-reader setup differs')
    return before.replace(anchor, addition + anchor, 1)


def verify_parallel_reader_scope(root=ROOT):
    require(safe_bytes(root, PARALLEL_TESTS) == expected_parallel_reader_tests(),
            'Parallel reader test changed beyond the exact two-input setup addition')


def verify_live_para11(root=ROOT):
    """Recheck current Para11 semantics after the live successor is authenticated.

    Its original scope_checks function pins every unrelated surah to a previous
    publication, so the unmodified full verifier runs in the accepted replay.
    Here repository preservation is supplied by verify_files/verify_scope and
    the exact receipt; these checks cover only current content semantics and
    keep the accepted fixtures, continuations and negative controls intact.
    """
    root = Path(root)
    accepted = module('para9_retained_para11_semantics', root / PARA_ELEVEN / 'verify.py')
    compiler = module('para9_current_compiler_checks', root / REVIEW / 'verify.py')
    modules = compiler.compiler_modules(root)
    validator = modules[0]
    canonical = validator.canonical_words(root)
    layers = accepted.load_layers(lambda path: safe_bytes(root, path))
    counts = Counter()
    for surah, (first, last) in accepted.RANGES.items():
        source, exported, runtime = layers[surah]
        require(len(source) == len(exported) == validator.COUNTS[surah],
                'Retained Para11 ayah inventory differs')
        require(runtime['format'] == 2 and runtime['surah'] == surah
                and set(runtime['verses']) == {str(a) for a in range(1, len(source) + 1)},
                'Retained Para11 compact identity differs')
        for ayah in range(first, last + 1):
            ref = f'{surah}:{ayah}'
            authored, export, packed = source[ayah - 1], exported[ayah - 1], runtime['verses'][str(ayah)]
            require(authored['ref'] == export['ref'] == ref, 'Retained Para11 coordinate differs: ' + ref)
            expected_export, expected_runtime = compiler.compiled_row(authored, canonical, modules)
            require(export == expected_export and packed == expected_runtime,
                    'Retained Para11 source/export/runtime differs: ' + ref)
            view = accepted.verse_view(packed)
            tokens = [token for clause in export['clauses'] for token in clause['arTokens']]
            require([token['id'] for token in tokens] == [f'w{w}' for w in range(1, len(canonical[ref]) + 1)]
                    and [token['text'] for token in tokens] == canonical[ref],
                    'Retained Para11 Arabic words differ: ' + ref)
            require(set(view['cards']) == set(range(1, len(tokens) + 1)),
                    'Retained Para11 card inventory differs: ' + ref)
            for word, token in enumerate(tokens, 1):
                require(view['cards'][word] == {'base': token['baseMeaning'],
                        'context': token['contextMeaning'], 'note': token['teacherNote']}
                        and bool(accepted.selected_offsets(view, word)),
                        f'Retained Para11 individual card or target differs: {ref}w{word}')
            counts.update(ayahs=1, arabicWords=len(tokens), cardsPassed=len(tokens))
    require(counts == {'ayahs': 151, 'arabicWords': 2657, 'cardsPassed': 2657},
            'Retained Para11 complete semantic coverage differs')
    openings = accepted.opening_checks(root, canonical, validator)
    views = accepted.all_views(layers)
    fixtures = {kind: read_json(safe_bytes(root, f'{PARA_ELEVEN}/{kind}-cases.json'))
                for kind in accepted.FIXTURE_COUNTS}
    accepted.fixture_inventory(fixtures)
    require(not any(not span['primary'] and not span['continuedFrom'] and any(map(accepted.lexical, span['text']))
                    for view in views.values() for span in view['spans']),
            'Retained Para11 has unexplained neutral lexical text')
    continuations = [(ref, span) for ref, view in views.items() for span in view['spans'] if span['continuedFrom']]
    require(Counter((ref, span['continuedFrom']) for ref, span in continuations) == accepted.CONTINUATION_INVENTORY,
            'Retained Para11 continuation inventory differs')
    for ref, span in continuations:
        offsets = {i for i in range(span['start'], span['end']) if accepted.lexical(views[ref]['full'][i])}
        matching = [case for case in fixtures['continuation'] if case['ref'] == ref
                    and case['continuedFrom'] == span['continuedFrom']
                    and accepted.expected_offsets(views[ref], case) == offsets]
        require(len(matching) == 1, 'Retained Para11 continuation lacks its exact fixture: ' + ref)
    independent = accepted.fixture_checks(views, fixtures)
    require(not independent['failures'], 'Retained Para11 independent semantic cases failed')
    connected = read_json(safe_bytes(root, PARA_ELEVEN + '/connected-continuation-cases.json'))
    require(len(connected) == 2, 'Retained Para11 connected fixture inventory differs')
    connections = accepted.connected_checks(views, connected)
    require(not connections['failures'], 'Retained Para11 connected continuation cases failed')
    old = accepted.Baseline(root, accepted.NEGATIVE_BASELINE)
    before_views = accepted.all_views(accepted.load_layers(old.read))
    negative = accepted.fixture_checks(before_views, fixtures)
    require({'literal', 'reverse', 'note', 'continuation', 'clause-note'} <=
            {failure['kind'] for failure in negative['failures']},
            'Retained Para11 historical defects no longer fail the independent cases')
    negative_connected = accepted.connected_checks(before_views, connected)
    require(bool(negative_connected['failures']), 'Retained Para11 original continuation defects were accepted')
    return {'status': 'PASS', 'counts': dict(counts), 'openings': openings,
            'independentCases': independent, 'connectedCases': connections,
            'continuationFragments': len(continuations),
            'negativeControl': {'failedCases': len(negative['failures']),
                                'connectedFailures': len(negative_connected['failures'])},
            'preservationAuthority': 'Exact sealed Para9 successor plus unchanged accepted replay'}



def verify_live_para14(root=ROOT):
    """Retain live Para14 compilation, cases, clauses and continuation semantics.

    Its full original verifier and tests replay against published590a4296.
    The exact current-file preservation authority is this sealed Para9 gate.
    """
    root = Path(root)
    accepted = module('para9_retained_para14_semantics', root / PREVIOUS / 'verify.py')
    compiler = module('para9_current_compiler_checks', root / REVIEW / 'verify.py')
    modules = compiler.compiler_modules(root)
    validator = modules[0]
    canonical = validator.canonical_words(root)
    layers = accepted.load_layers(lambda path: safe_bytes(root, path))
    counts = Counter()
    for surah, last in accepted.LIMITS.items():
        source, exported, runtime = layers[surah]
        require(len(source) == len(exported) == validator.COUNTS[surah],
                'Retained Para14 ayah inventory differs')
        require(runtime['format'] == 2 and runtime['surah'] == surah
                and set(runtime['verses']) == {str(a) for a in range(1, len(source) + 1)},
                'Retained Para14 compact identity differs')
        for ayah in range(1, last + 1):
            ref = f'{surah}:{ayah}'
            authored, export, packed = source[ayah - 1], exported[ayah - 1], runtime['verses'][str(ayah)]
            require(authored['ref'] == export['ref'] == ref, 'Retained Para14 coordinate differs: ' + ref)
            expected_export, expected_runtime = compiler.compiled_row(authored, canonical, modules)
            require(export == expected_export and packed == expected_runtime,
                    'Retained Para14 source/export/runtime differs: ' + ref)
            view = accepted.verse_view(packed)
            tokens = [token for clause in export['clauses'] for token in clause['arTokens']]
            require([token['id'] for token in tokens] == [f'w{w}' for w in range(1, len(canonical[ref]) + 1)]
                    and [token['text'] for token in tokens] == canonical[ref],
                    'Retained Para14 Arabic words differ: ' + ref)
            require(set(view['cards']) == set(range(1, len(tokens) + 1)),
                    'Retained Para14 card inventory differs: ' + ref)
            for word, token in enumerate(tokens, 1):
                require(view['cards'][word] == {'base': token['baseMeaning'],
                        'context': token['contextMeaning'], 'note': token['teacherNote']}
                        and bool(accepted.selected_offsets(view, word)),
                        f'Retained Para14 individual card or target differs: {ref}w{word}')
            counts.update(ayahs=1, arabicWords=len(tokens), cardsPassed=len(tokens))
    require(counts == {'ayahs': 227, 'arabicWords': 2499, 'cardsPassed': 2499},
            'Retained Para14 complete semantic coverage differs')
    readings = accepted.reading_coverage(root / PREVIOUS, canonical)
    views = accepted.all_views(layers)
    fixtures = {kind: read_json(safe_bytes(root, f'{PREVIOUS}/{kind}-cases.json'))
                for kind in accepted.FIXTURE_COUNTS}
    require({kind: len(cases) for kind, cases in fixtures.items()} == accepted.FIXTURE_COUNTS,
            'Retained Para14 independent fixture inventory differs')
    neutral = [(ref, span['text'].strip()) for ref, view in views.items() for span in view['spans']
               if not span['primary'] and not span['continuedFrom'] and any(map(accepted.lexical, span['text']))]
    require(sorted(neutral) == sorted((case['ref'], case['sourceFragment']) for case in fixtures['neutral']),
            'Retained Para14 neutral fragment inventory differs')
    continuations = [(ref, span) for ref, view in views.items() for span in view['spans'] if span['continuedFrom']]
    require(len(continuations) == 7, 'Retained Para14 continuation inventory differs')
    for ref, span in continuations:
        offsets = {i for i in range(span['start'], span['end']) if accepted.lexical(views[ref]['full'][i])}
        matching = [case for case in fixtures['continuation'] if case['ref'] == ref
                    and case['continuedFrom'] == span['continuedFrom']
                    and accepted.expected_offsets(views[ref], case) == offsets]
        require(len(matching) == 1, 'Retained Para14 continuation lacks its exact fixture: ' + ref)
    independent = accepted.fixture_checks(views, fixtures)
    require(not independent['failures'], 'Retained Para14 independent semantic cases failed')
    connected = read_json(safe_bytes(root, PREVIOUS + '/connected-continuation-cases.json'))
    require(len(connected) == 7, 'Retained Para14 connected fixture inventory differs')
    connections = accepted.connected_checks(views, connected)
    require(not connections['failures'], 'Retained Para14 connected continuation cases failed')
    clauses = accepted.clause_checks(layers, read_json(safe_bytes(root, PREVIOUS + '/clause-cases.json')))
    require(not clauses['failures'], 'Retained Para14 independently reviewed clauses differ')
    old = accepted.Baseline(root, accepted.BASELINE)
    before_views = accepted.all_views(accepted.load_layers(old.read))
    negative = accepted.fixture_checks(before_views, fixtures)
    require({'literal', 'reverse', 'note', 'continuation'} <=
            {failure['kind'] for failure in negative['failures']},
            'Retained Para14 historical defects no longer fail the independent cases')
    require(any(failure['ref'] == '16:92' and failure['word'] == 21 and failure['kind'] == 'literal'
                for failure in negative['failures']), 'Retained Para14 restriction-owner control did not fail')
    negative_connected = accepted.connected_checks(before_views, connected)
    require(bool(negative_connected['failures']), 'Retained Para14 original continuation defects were accepted')
    return {'status': 'PASS', 'counts': dict(counts), 'readingCoverage': readings,
            'independentCases': independent, 'connectedCases': connections, 'clauseCases': clauses,
            'continuationFragments': len(continuations),
            'negativeControl': {'failedCases': len(negative['failures']), 'restrictionOwnerCaught': True,
                                'connectedFailures': len(negative_connected['failures'])},
            'preservationAuthority': 'Exact sealed Para9 successor plus unchanged accepted replay'}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, count = verify_files(receipt, root)
    scope = verify_scope(root)
    verify_metadata(helper, root)
    old_count, new_count = verify_native(helper, root)
    verify_runner_scope(root)
    verify_parallel_reader_scope(root)
    verify_workflow(root)
    audit = module('para9_current_semantics', root / REVIEW / 'verify.py').verify(root=root)
    require(audit.get('status') == 'PASS',
            'Current Para 9 semantic verification failed: ' + json.dumps(audit, ensure_ascii=False))
    retained = verify_live_para11(root)
    retained_fourteen = verify_live_para14(root)
    return {'status': 'PASS', 'baseline': BASELINE, 'preservedAcceptedFiles': count,
            'reviewedSuccessors': len(receipt['successors']), 'sealedReviewFiles': len(receipt['addedFiles']),
            'preservedNativeMethods': old_count, 'currentNativeMethods': new_count,
            'scope': scope, 'semanticAudit': audit, 'retainedLivePara11': retained,
            'retainedLivePara14': retained_fourteen}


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
    helper = module('para9_snapshot_helpers', snapshot / HELPER)
    helper.verify_extra_paths(snapshot, set(baseline))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    # Only Para9-prefixed options are consumed. All accepted Para11 and older
    # option names, values and ordering pass through without reinterpretation.
    parser.add_argument('--para9-current-only', action='store_true')
    parser.add_argument('--para9-baseline', type=Path,
                        default=Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para9-baseline')
    parser.add_argument('--para9-accepted-script', choices=sorted(ACCEPTED_SCRIPTS))
    args, forwarded = parser.parse_known_args()
    require(not args.para9_current_only or not (forwarded or args.para9_accepted_script),
            'Current-only cannot skip a requested replay')
    require(not args.para9_accepted_script or not forwarded, 'Accepted script cannot replace a historical replay')
    result = verify()
    if not args.para9_current_only:
        snapshot = args.para9_baseline.resolve()
        authenticate_snapshot(snapshot)
        target = args.para9_accepted_script or PREVIOUS + '/integration.py'
        command = [sys.executable, '-B', str(snapshot / target), *forwarded]
        try:
            subprocess.run(command, cwd=snapshot, env=clean_environment(), check=True)
        finally:
            try:
                authenticate_snapshot(snapshot)
            finally:
                verify()
        result['acceptedPublicationReplay'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
