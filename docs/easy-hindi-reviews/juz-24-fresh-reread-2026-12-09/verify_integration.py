#!/usr/bin/env python3
"""Authenticate the finite combination of published Para 24 and accepted Para 29.

Neither published contract is edited to accept the integration. The exact
Para 24 publication is replayed separately. The live combination preserves
accepted Para 29, the published 82 corrections, and nine separately sealed
successor rows. Its test merge gains one explicit addendum method. Production
reader changes are taken verbatim from main.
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
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
MAIN = 'd11874a4b6bab6253733fcbd065a08bb7f6c1a7a'
MAIN_TREE = 'b56a42dca93a3f3ac60b7ba1e9b666061503c608'
PUBLICATION = '8578ddd508b53b78df2295a4a92f5f7c2d316787'
PUBLICATION_TREE = '2fabbab134d11c11b663b5eae4f02b75cbb00acc'
VERSION = '1.3.73'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
PARA29 = 'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08'
PUBLICATION_HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
PARA24_CONTENT = {f'{directory}/{surah:03}.json' for surah in (39, 40, 41)
                  for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
PARA24_CONTENT |= {f'source-vault/easy-hindi/surah-{surah:03}.json' for surah in (39, 40, 41)}
ADDENDUM_REFS = ['40:25', '40:39', '40:48', '40:60', '40:61', '40:70', '41:23', '41:29', '41:37']
ADDITIONAL_CONTENT = {path for path in PARA24_CONTENT if '/039.json' not in path and 'surah-039.json' not in path}
MUTABLE = {BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST} | ADDITIONAL_CONTENT
NEW_FILES = {DIRECTORY + '/' + name for name in (
    'verify_integration.py', 'test_integration.py', 'integration-seals.json',
    'main-integration-metadata.json', 'main-integration-test-review.json',
    'main-integration-content-review.json', 'INTEGRATION.md', 'additional-changes.json',
    'additional-card-changes.json', 'additional-latest-audit.json', 'additional-literal-cases.json',
    'additional-reverse-cases.json', 'additional-card-cases.json',
    'additional-independent-review.json', 'additional-comparison-review.json',
    'integration-structural-validation.json', 'integration-python-validation.txt',
    'integration-runner-validation.txt')}
OPTIONAL_NEW_FILES = {DIRECTORY + '/' + name for name in (
    'validation-integration.json', 'integration-native-focused.json', 'integration-native-full.json')}
SEALED_EVIDENCE = {
    'main-integration-metadata.json', 'main-integration-test-review.json', 'main-integration-content-review.json',
    'test_integration.py', 'additional-changes.json', 'additional-card-changes.json', 'additional-latest-audit.json',
    'additional-literal-cases.json', 'additional-reverse-cases.json', 'additional-card-cases.json',
    'additional-independent-review.json', 'additional-comparison-review.json',
    'integration-structural-validation.json', 'integration-python-validation.txt', 'integration-runner-validation.txt'}
NEW_NATIVE_METHODS = {
    'juzTwentyFourFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyFourFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyFourFreshRereadWordCardsAtBothWidths'}
ADDITIONAL_NATIVE_METHOD = 'juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths'
TWO_PARENT_NATIVE_SHA256 = 'be26ac756f6f5521eddf2b428cb7b179a227cdf41d425c2827b7b57e5c14be89'
NATIVE_SHA256 = 'ab779772b6279e6f97e48357c9dae02ab98bd048aef7250f91e1b8b8b0c2eefa'
PYTHON_SHA256 = 'efa943118bda6b5abb013beadcc020b28c14ba7db85f19b59e9d97252471f64f'
SEALS_SHA256 = 'd59bcbca437f35cecb296c936a9f99245ac78bdcaf80a783f280c2f80e7896fc'


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique_keys(pairs):
    value = {}
    for key, item in pairs:
        require(key not in value, 'Duplicate integration JSON key: ' + key)
        value[key] = item
    return value


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def bytes_at(commit, path):
    return git('show', commit + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe integration input path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected integration input: ' + relative)
    require(current.is_file(), 'Missing integration input: ' + relative)
    if mode is not None:
        require(('100755' if current.stat().st_mode & 0o111 else '100644') == mode,
                'Integration input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@lru_cache(maxsize=None)
def authenticated_entries(commit, tree):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted integration tree differs: ' + commit)
    result = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted integration entry')
            result[path.decode()] = (mode, digest)
    return result


def accepted_parents():
    base = authenticated_entries(BASELINE, BASELINE_TREE)
    main = authenticated_entries(MAIN, MAIN_TREE)
    published = authenticated_entries(PUBLICATION, PUBLICATION_TREE)
    for commit in (MAIN, PUBLICATION):
        # Shallow fetches deliberately hide parents from revision traversal.
        # The authenticated commit object still records its actual parent.
        headers = git('cat-file', '-p', commit).decode().split('\n\n', 1)[0].splitlines()
        parents = [line[len('parent '):] for line in headers if line.startswith('parent ')]
        require(parents == [BASELINE],
                'The finite integration requires the two documented sibling publications')
    return base, main, published


def expected_entries():
    base, main, published = accepted_parents()
    review_paths = {path for path in published if path.startswith(DIRECTORY + '/')}
    published_changes = {path for path in set(base) | set(published) if base.get(path) != published.get(path)}
    require(published_changes == PARA24_CONTENT | review_paths | (MUTABLE - {CONTENT_MANIFEST}),
            'Published Para 24 change inventory differs from its finite contract')
    require(not (set(main) - set(base)) and not (set(base) - set(main)),
            'Accepted Para 29 tree unexpectedly added or removed files')
    require(all(main[path] == base[path] for path in PARA24_CONTENT)
            and not (set(main) & review_paths), 'A documented conflict outside the finite merge set appeared')
    expected = dict(main)
    expected.update({path: published[path] for path in PARA24_CONTENT | review_paths})
    return {path: value for path, value in expected.items() if path not in MUTABLE}


def check_expected_file(path, raw, entries):
    require(path in entries, 'No accepted combined file identity: ' + path)
    require(blob(raw) == entries[path][1], 'Accepted parent content changed: ' + path)


def helper_module(root=ROOT):
    raw = safe_bytes(root, PUBLICATION_HELPER)
    require(raw == bytes_at(MAIN, PUBLICATION_HELPER) == bytes_at(PUBLICATION, PUBLICATION_HELPER),
            'Preserved publication utilities changed')
    return module('para24_29_preserved_publication_utilities', Path(root) / PUBLICATION_HELPER)


def check_content_manifest(raw, root):
    before, current = read_json(bytes_at(MAIN, CONTENT_MANIFEST)), read_json(raw)
    require(set(current) == set(before)
            and {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Canonical Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != bytes_at(MAIN, CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated canonical Quran SQLite hash differs')


def preserve_files(root=ROOT):
    entries = expected_entries()
    for path, (mode, _) in entries.items():
        check_expected_file(path, safe_bytes(root, path, mode), entries)
    main = authenticated_entries(MAIN, MAIN_TREE)
    for path in MUTABLE:
        safe_bytes(root, path, main[path][0])
    check_content_manifest(safe_bytes(root, CONTENT_MANIFEST), root)
    for path in NEW_FILES:
        safe_bytes(root, path, '100644')
    optional = {path for path in OPTIONAL_NEW_FILES if (Path(root) / path).exists()}
    for path in optional:
        safe_bytes(root, path, '100644')
    helper = helper_module(root)
    helper.verify_extra_paths(Path(root), set(entries) | MUTABLE | NEW_FILES | optional)
    return helper, entries


def expected_manifest(root=ROOT):
    main = read_json(bytes_at(MAIN, MANIFEST))
    published = read_json(bytes_at(PUBLICATION, MANIFEST))
    expected = copy.deepcopy(main)
    latest = read_json(safe_bytes(root, DIRECTORY + '/additional-latest-audit.json'))
    require(latest['juzRange'] == [24, 24] and latest['firstRef'] == '39:32' and latest['lastRef'] == '41:46'
            and latest['ayahCount'] == 175 and latest['wordCount'] == 2520 and latest['openingWordCount'] == 8
            and latest['changedAyahCount'] == 91 and latest['changedMainParagraphCount'] == 16
            and latest['changedEffectiveWordCardCount'] == 148
            and latest['fullNativeCiRequiredBeforeMerge'] is True
            and latest['physicalDeviceTestPerformed'] is False and latest['humanScholarReviewPerformed'] is False,
            'Final nine-ayah addendum audit has the wrong scope or review limits')
    expected.update(version=VERSION, reviewStatus=published['reviewStatus'], latestAudit=latest,
                    priorJuzTwentyNineSecondReadingAudit=main['latestAudit'],
                    priorJuzTwentyFourFreshRereadAudit=published['latestAudit'])
    require(main['priorJuzTwentyFiveFreshRereadAudit'] == published['priorJuzTwentyFiveFreshRereadAudit'],
            'The parents disagree about accepted Para 25 history')
    replacements = {row['surah']: copy.deepcopy(row) for row in published['surahs'] if row['surah'] in (39, 40, 41)}
    for surah in (40, 41):
        replacements[surah]['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        replacements[surah]['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
    expected['surahs'] = [copy.deepcopy(replacements.get(row['surah'], row)) for row in main['surahs']]
    return expected


def check_manifest(current, root=ROOT):
    require(current == expected_manifest(root), 'Combined manifest differs from the exact two-parent history and addendum')


def verify_metadata(helper, root=ROOT):
    current = read_json(safe_bytes(root, MANIFEST))
    check_manifest(current, root)
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Combined runtime/export manifests differ')
    old_logic, main_values = helper.python_manifest(bytes_at(MAIN, BUILDER))
    published_logic, published_values = helper.python_manifest(bytes_at(PUBLICATION, BUILDER))
    new_logic, values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == published_logic == new_logic, 'Builder executable logic changed during integration')
    expected_values = dict(main_values)
    expected_values.update(version=ast.Constant(VERSION), reviewStatus=published_values['reviewStatus'],
                           latestAudit=ast.parse(repr(current['latestAudit']), mode='eval').body,
                           priorJuzTwentyNineSecondReadingAudit=main_values['latestAudit'],
                           priorJuzTwentyFourFreshRereadAudit=published_values['latestAudit'])
    require({key: ast.dump(value) for key, value in values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()},
            'Combined builder metadata differs from the exact parent values')
    main = read_json(bytes_at(MAIN, MANIFEST))
    receipt = read_json(safe_bytes(root, DIRECTORY + '/main-integration-metadata.json'))
    require(receipt == {
        'acceptedMain': MAIN, 'para24Publication': PUBLICATION, 'version': VERSION,
        'preservedMainFields': {'paraTwentyNineSecondReading': main['paraTwentyNineSecondReading'],
                               'priorJuzTwentyNineSecondReadingAudit': main['latestAudit']},
        'latestAudit': 'Exact additional-latest-audit.json: 91 source rows, 16 main paragraphs and 148 effective cards relative to accepted 23dc462.',
        'preservedPublishedFields': {'priorJuzTwentyFourFreshRereadAudit':
                                    read_json(bytes_at(PUBLICATION, MANIFEST))['latestAudit']}},
        'Integration metadata receipt is stale')


@lru_cache(maxsize=None)
def merged_test_file(path):
    require(path in (NATIVE, PYTHON_TESTS), 'Only the two reviewed test files use three-way integration')
    with tempfile.TemporaryDirectory(prefix='para24-29-reviewed-test-merge-') as temporary:
        paths = [Path(temporary) / name for name in ('published', 'common', 'accepted-main')]
        for target, commit in zip(paths, (PUBLICATION, BASELINE, MAIN)):
            target.write_bytes(bytes_at(commit, path))
        merged = subprocess.run(['git', 'merge-file', '--stdout', *map(str, paths)], capture_output=True)
    require(merged.returncode == 0, 'The reviewed test merge is no longer conflict-free: ' + path)
    return merged.stdout


def expected_native_file():
    merged = merged_test_file(NATIVE)
    require(sha(merged) == TWO_PARENT_NATIVE_SHA256, 'Reviewed two-parent native baseline changed')
    anchor = b'    @Test public void paraTwentyFourOpeningWordsKeepIndependentIdentities() throws Exception {\n'
    require(merged.count(anchor) == 1, 'Published opening-test insertion point differs')
    addition = b'''    @Test public void juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths() throws Exception {
        verifyReviewedLiteralTargets(PARA_24_FRESH_REREAD, 24, 24, "additional-literal-cases.json");
        verifyReviewedReverseTargets(PARA_24_FRESH_REREAD, 24, 24, "additional-reverse-cases.json");
        verifyReviewedWordMeanings(PARA_24_FRESH_REREAD, 24, 24, "additional-card-cases.json");
    }

'''
    return merged.replace(anchor, addition + anchor, 1)


def verify_tests(helper, root=ROOT, *, native_raw=None, python_raw=None):
    native_raw = safe_bytes(root, NATIVE) if native_raw is None else native_raw
    python_raw = safe_bytes(root, PYTHON_TESTS) if python_raw is None else python_raw
    require(native_raw == expected_native_file() and sha(native_raw) == NATIVE_SHA256,
            'Combined native file differs from the exact parent merge and sole addendum method')
    require(python_raw == merged_test_file(PYTHON_TESTS) and sha(python_raw) == PYTHON_SHA256,
            'Combined Python file differs from the exact reviewed parent merge')
    main_native, _ = helper.native_methods(bytes_at(MAIN, NATIVE))
    published_native, published_helpers = helper.native_methods(bytes_at(PUBLICATION, NATIVE))
    current_native, current_helpers = helper.native_methods(native_raw)
    require(len(main_native) == 224 and len(published_native) == 226
            and set(current_native) == set(main_native) | NEW_NATIVE_METHODS | {ADDITIONAL_NATIVE_METHOD}
            and all(current_native[name] == body for name, body in main_native.items())
            and all(current_native[name] == published_native[name] for name in NEW_NATIVE_METHODS),
            'An accepted-main or published Para 24 native test body changed')
    require(current_helpers == published_helpers, 'Published Para 24 native helpers changed during integration')
    main_python, _ = helper.python_tests(bytes_at(MAIN, PYTHON_TESTS))
    current_python, _ = helper.python_tests(python_raw)
    require(current_python == main_python
            and helper.python_test_cases(python_raw) == helper.python_test_cases(bytes_at(MAIN, PYTHON_TESTS)),
            'Accepted-main Python test bodies or concrete inventory changed')
    return {'nativeMethods': len(current_native), 'acceptedMainNativeMethodsPreserved': len(main_native),
            'publishedPara24NativeMethodsPreserved': len(NEW_NATIVE_METHODS),
            'newAddendumNativeMethods': 1,
            'pythonTests': len(helper.python_test_cases(python_raw))}


def check_additional_source(before, after, ledger, reviewed_rows):
    require([row['ref'] for row in before] == [row['ref'] for row in after],
            'Additional source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        if old == new:
            continue
        ref = old['ref']
        require(ref in ADDENDUM_REFS and ref in reviewed_rows,
                'Unreviewed additional source ayah change: ' + ref)
        require(row_hash(new) == reviewed_rows[ref], 'Independently reviewed additional successor differs: ' + ref)
        require(ref in ledger, 'Additional source transition is missing: ' + ref)
        item = ledger[ref]
        require(item['before'] == old and item['after'] == new
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Exact explained additional source transition differs: ' + ref)
        require(old['fullAyahEasy'] == new['fullAyahEasy'], 'The nine-row addendum may not change main Hindi: ' + ref)
        require([clause['clauseHindi'] for clause in old['clauses']] ==
                [clause['clauseHindi'] for clause in new['clauses']],
                'The nine-row addendum may not change rendered clause text: ' + ref)
        changed.add(ref)
    return changed


def verify_additional_changes(seals, root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/additional-changes.json')
    require(sha(raw) == seals['additionalChangesSha256'], 'Additional source ledger changed')
    ledger = read_json(raw)
    require((ledger['baselineCommit'], ledger['baselineTree']) == (PUBLICATION, PUBLICATION_TREE)
            and ledger['scope'] == {'firstRef': '39:32', 'lastRef': '41:46'}
            and ledger['changedAyahCount'] == 9 and ledger['changedMainParagraphCount'] == 0,
            'Additional source ledger has the wrong publication or scope')
    changes = {item['ref']: item for item in ledger['changes']}
    reviewed = seals['additionalSourceRows']
    require(len(changes) == len(ledger['changes']) and set(changes) == set(reviewed) == set(ADDENDUM_REFS),
            'Exactly the nine independently reviewed additional rows are required')
    actual = set()
    for surah in (40, 41):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        actual |= check_additional_source(read_json(bytes_at(PUBLICATION, path)),
                                          read_json(safe_bytes(root, path)), changes, reviewed)
    require(actual == set(ADDENDUM_REFS), 'An independently reviewed additional row is missing')
    for path in sorted(ADDITIONAL_CONTENT - {f'source-vault/easy-hindi/surah-{s:03}.json' for s in (40, 41)}):
        before, after = read_json(bytes_at(PUBLICATION, path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(before) == set(after) and before['format'] == after['format']
                    and before['surah'] == after['surah'], 'Additional runtime pack shape changed')
            old_rows, new_rows = before['verses'], after['verses']
            prefix = str(before['surah']) + ':'
        else:
            old_rows, new_rows = ({row['ref']: row for row in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate additional exported ayah')
            prefix = ''
        require(list(old_rows) == list(new_rows), 'Additional generated ayah inventory changed: ' + path)
        for ref in old_rows:
            if prefix + ref not in actual:
                require(old_rows[ref] == new_rows[ref], 'Unreviewed generated ayah changed after publication: ' + prefix + ref)
    return actual


def read_additional_cases(root=ROOT):
    return {kind: read_json(safe_bytes(root, DIRECTORY + '/additional-' + filename + '-cases.json'))
            for kind, filename in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}


def load_previous(root=ROOT):
    path = DIRECTORY + '/verify.py'
    require(safe_bytes(root, path) == bytes_at(PUBLICATION, path), 'Published Para 24 verifier changed')
    return module('para24_published_contract_for_live_semantics', Path(root) / path)


def verify_para24_cases(previous, old, layers, overlays, root=ROOT):
    def cases(path):
        return overlays[path] if path in overlays else read_json(safe_bytes(root, path))
    retained = {kind: cases(previous.PREVIOUS + '/' + kind + '-cases.json')
                for kind in old.KINDS + old.EXTRA_KINDS}
    old.verify_oracles(layers, retained)
    old.verify_clauses_and_continuity(layers, retained)
    combined = [case for case in cases('docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json')
                if case['ref'] in previous.REFS]
    require(len(combined) == 284, 'An inherited combined-review Para 24 literal was lost')
    old.verify_oracles(layers, {'literal': combined, 'reverse': retained['reverse'], 'note': retained['note']})
    published = {kind: cases(DIRECTORY + '/native-' + filename + '-cases.json')
                 for kind, filename in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}
    additional = read_additional_cases(root)
    for label, authored in (('published', published), ('additional', additional)):
        previous.verify_fresh_anchors(layers, authored)
        old.verify_oracles(layers, authored)
        for kind, entries in authored.items():
            keys = [(item['ref'], item['word'], item['anchor'], item['text']) if kind == 'reverse'
                    else (item['ref'], item['word']) for item in entries]
            require(len(keys) == len(set(keys)), 'Duplicate ' + label + ' semantic case: ' + kind)
    require({case['ref'] for case in additional['literal']} == set(ADDENDUM_REFS)
            and {case['ref'] for case in additional['reverse']} == set(ADDENDUM_REFS)
            and all(case['ref'] in ADDENDUM_REFS for case in additional['note']),
            'Every additional ayah needs independent forward/reverse coverage within its exact scope')
    words = old.word_map(layers)
    fields = ('text', 'baseMeaning', 'baseMeaningScope', 'baseMeaningSource', 'contextMeaning', 'teacherNote')

    def delta_from(commit):
        delta = []
        for surah in (39, 40, 41):
            for row in read_json(bytes_at(commit, f'data/easy-hindi/{surah:03}.json')):
                if row['ref'] not in previous.REFS:
                    continue
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        key = (row['ref'], int(word['id'][1:]))
                        before = {field: word[field] for field in fields}
                        after = {field: words[key][field] for field in fields}
                        if before != after:
                            delta.append({'ref': key[0], 'word': word['id'], 'before': before, 'after': after})
        return delta

    additional_delta, total_delta = delta_from(PUBLICATION), delta_from(BASELINE)
    require(len(additional_delta) == 14 and all(item['ref'] in ADDENDUM_REFS for item in additional_delta)
            and len(total_delta) == 148, 'Exactly fourteen additional and 148 total effective card changes are required')
    receipt = read_json(safe_bytes(root, DIRECTORY + '/additional-card-changes.json'))
    require(receipt == {'baselineCommit': PUBLICATION, 'count': 14, 'changes': additional_delta},
            'Additional effective card receipt differs from the exact published/current delta')
    fresh_cards = {(case['ref'], case['word']) for case in published['note'] + additional['note']}
    new_cards = {(case['ref'], case['word']) for case in additional['note']}
    require(all((item['ref'], int(item['word'][1:])) in fresh_cards for item in total_delta)
            and all((item['ref'], int(item['word'][1:])) in new_cards for item in additional_delta),
            'An effective changed card lacks an independently authored expectation')
    require({kind: len(rows) for kind, rows in additional.items()} == {'literal': 18, 'reverse': 18, 'note': 17},
            'Final additional semantic fixture inventory differs')
    reading = read_json(safe_bytes(root, DIRECTORY + '/additional-independent-review.json'))
    require(reading['priorReviewedHead'] == PUBLICATION and reading['originalBaseline'] == BASELINE
            and reading['supplementalChangedRefs'] == ADDENDUM_REFS
            and reading['supplementalChangedSourceAyahs'] == 9 and reading['supplementalChangedEffectiveCards'] == 14
            and reading['supplementalChangedCardKeys'] == [item['ref'] + '#' + item['word'] for item in additional_delta]
            and (reading['overallChangedAyahs'], reading['overallChangedParagraphs'],
                 reading['overallChangedEffectiveCards']) == (91, 16, 148)
            and reading['sha256'] == {path: sha(safe_bytes(root, path)) for path in PARA24_CONTENT}
            and [item['ref'] for item in reading['semanticObservations']] == ADDENDUM_REFS
            and all(isinstance(item['observation'], str) and item['observation'].strip()
                    for item in reading['semanticObservations'])
            and reading['manualSupplementalNativeOracles'] == {'literal': 18, 'reverse': 18, 'card': 17},
            'Independent final addendum reading receipt differs from its concrete successors')
    comparison = read_json(safe_bytes(root, DIRECTORY + '/additional-comparison-review.json'))
    require(comparison['comparisonBase'] == BASELINE and comparison['ourReviewedHead'] == PUBLICATION
            and comparison['findingCount'] == 9 and [item['ref'] for item in comparison['findings']] == ADDENDUM_REFS,
            'The accepted nine findings differ from their independent comparison receipt')
    return {'retainedPara24Cases': sum(map(len, retained.values())),
            'retainedCombinedPara23And24LiteralCases': len(combined),
            'publishedSemanticCases': sum(map(len, published.values())),
            'additionalSemanticCases': sum(map(len, additional.values())),
            'newSemanticCases': sum(map(len, published.values())) + sum(map(len, additional.values())),
            'newLiteralCases': len(published['literal']) + len(additional['literal']),
            'newReverseCases': len(published['reverse']) + len(additional['reverse']),
            'newCardCases': len(published['note']) + len(additional['note']),
            'changedWordCards': len(total_delta), 'additionalChangedWordCards': len(additional_delta),
            'changedStandaloneBaseMeanings': sum(item['before']['baseMeaning'] != item['after']['baseMeaning']
                                                for item in total_delta)}


def verify_live_semantics(root=ROOT):
    previous = load_previous(root)
    published_seals = previous.load_seals(root)
    integration_seals = load_seals(root)
    additional = verify_additional_changes(integration_seals, root)
    changed = set(published_seals['sourceRows'])
    require(not (changed & additional), 'The nine final corrections must remain separate from the original 82')
    paragraphs = set(published_seals['mainHindiRefs'])
    old, layers, counts = previous.verify_compilation(root)
    overlays, transitions = previous.transitioned_fixtures(published_seals, root)
    fixtures = verify_para24_cases(previous, old, layers, overlays, root)
    require(counts == integration_seals['coverageCounts'], 'Final Para 24 structural coverage differs')
    retained = previous.verify_retained_semantics(root)
    # Original reading/receipt bytes remain authenticated publication evidence.
    # Their nine explicit successors and final card deltas have separate receipts;
    # the original full contract is replayed on its own unchanged snapshot.
    para29 = module('accepted_main_para29_live_contract', Path(root) / PARA29 / 'verify_review.py')
    main_layers = para29.read_layers(Path(root))
    main_counts, cards = para29.verify_layers(main_layers, para29.canonical_words(Path(root)))
    main_cases = para29.verify_oracles(main_layers, cards, Path(root) / PARA29)
    require(main_counts['ayahs'] == 431 and main_counts['arabicBodyWords'] == 2661,
            'Accepted-main Para 29 canonical inventory changed')
    return {'para24': {**counts, **fixtures,
                      'publishedChangedAyahs': len(changed), 'additionalChangedAyahs': len(additional),
                      'changedAyahs': len(changed | additional), 'changedMainHindi': len(paragraphs),
                      'additionalMainHindiChanges': 0, 'exactHistoricalTransitions': transitions},
            'para29': {**main_counts, 'independentCases': main_cases}, **retained}


def expected_workflow():
    text = bytes_at(MAIN, WORKFLOW).decode()
    prior24 = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
    anchor = f"      - '{prior24}/**'\n"
    require(text.count(anchor) == 2, 'Accepted-main workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted-main offline step differs')
    preparation = f'''      - name: Prepare the accepted Para 29 main and Para 24 publication
        run: |
          set -euo pipefail
          accepted_main={MAIN}
          published_para24={PUBLICATION}
          git fetch --no-tags --depth=1 origin "$accepted_main" "$published_para24"
          test "$(git rev-parse "$accepted_main^{{tree}}")" = {MAIN_TREE}
          test "$(git rev-parse "$published_para24^{{tree}}")" = {PUBLICATION_TREE}
          snapshot="$RUNNER_TEMP/accepted-para24-publication"
          git worktree add --detach "$snapshot" "$published_para24"
          git -C "$snapshot" diff --exit-code "$published_para24" --
'''
    text = text.replace(anchor, preparation + anchor)
    old = (f'          python3 {prior24}/verify_review.py\n'
           f'          python3 {prior24}/test_review_gate.py\n')
    new = (f'          python3 {DIRECTORY}/verify_integration.py\n'
           f'          python3 {DIRECTORY}/test_integration.py\n'
           f'          python3 {DIRECTORY}/verify_integration.py '
           '--published-snapshot "$RUNNER_TEMP/accepted-para24-publication" '
           '--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-publication" '
           '--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline" '
           '--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    require(text.count(old) == 1, 'Accepted-main Para 24 routing differs')
    text = text.replace(old, new, 1)
    old = '          python3 tools/build_content.py\n          git diff --exit-code HEAD --'
    require(text.count(old) == 1, 'Accepted-main post-build publication boundary differs')
    text = text.replace(old, '          python3 tools/build_content.py\n'
                        f'          python3 {DIRECTORY}/verify_integration.py\n'
                        '          git diff --exit-code HEAD --', 1)
    return text.encode()


def check_workflow(raw):
    require(raw == expected_workflow(), 'Combined workflow differs from exact accepted historical routing')


def load_seals(root=ROOT):
    require(len(SEALS_SHA256) == 64, 'Integration review seals are missing')
    raw = safe_bytes(root, DIRECTORY + '/integration-seals.json')
    require(sha(raw) == SEALS_SHA256, 'Independent integration seals changed')
    result = read_json(raw)
    require(result['acceptedMain'] == MAIN and result['para24Publication'] == PUBLICATION
            and result['commonBaseline'] == BASELINE, 'Integration seal parents differ')
    require(set(result['fileSha256']) == SEALED_EVIDENCE,
            'Integration evidence seal inventory differs')
    for name, digest in result['fileSha256'].items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Sealed integration evidence changed: ' + name)
    return result


def verify(root=ROOT):
    seals = load_seals(root)
    helper, entries = preserve_files(root)
    verify_additional_changes(seals, root)
    verify_metadata(helper, root)
    check_workflow(safe_bytes(root, WORKFLOW))
    tests = verify_tests(helper, root)
    semantic = verify_live_semantics(root)
    published_paths = {path for path in authenticated_entries(PUBLICATION, PUBLICATION_TREE)
                       if path.startswith(DIRECTORY + '/')}
    return {'status': 'PASS', 'edition': VERSION, 'acceptedMain': MAIN, 'acceptedMainTree': MAIN_TREE,
            'para24Publication': PUBLICATION, 'para24PublicationTree': PUBLICATION_TREE,
            'exactParentFilesPreserved': len(entries), 'publishedPara24ReviewFilesPreserved': len(published_paths),
            'productionReaderPreservedFromAcceptedMain': True, **tests, **semantic,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == PUBLICATION,
            'Published Para 24 replay requires its exact independent checkout')
    entries = authenticated_entries(PUBLICATION, PUBLICATION_TREE)
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            check_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Published Para 24 replay input changed: ' + path)
    helper_module(snapshot).verify_extra_paths(snapshot, set(entries))


def replay(published, accepted, para25, para27_fresh, para27_second):
    published = Path(published).resolve()
    verify()
    authenticate_snapshot(published)
    commands = [
        ['tools/build_easy_hindi.py'],
        [DIRECTORY + '/verify.py'],
        [DIRECTORY + '/test_review_gate.py'],
        [DIRECTORY + '/verify.py', '--accepted-snapshot', str(Path(accepted).resolve()),
         '--para25-snapshot', str(Path(para25).resolve()),
         '--para27-fresh-snapshot', str(Path(para27_fresh).resolve()),
         '--para27-second-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [DIRECTORY + '/verify.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Published ' + PUBLICATION[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(published / command[0]), *command[1:]],
                           cwd=published, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(published)
        finally:
            verify()
    return {'status': 'PASS', 'publishedCommit': PUBLICATION, 'publishedTree': PUBLICATION_TREE,
            'historicalCommands': commands, 'liveAndPublishedInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--published-snapshot', type=Path)
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para25-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.published_snapshot, args.accepted_snapshot, args.para25_snapshot,
             args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(paths) or not any(paths), 'Published replay requires all five authenticated checkouts')
    print(json.dumps(replay(*paths) if all(paths) else verify(), ensure_ascii=False, indent=2))
