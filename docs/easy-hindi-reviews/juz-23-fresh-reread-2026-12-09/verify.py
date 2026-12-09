#!/usr/bin/env python3
"""Authenticate the Para 23 reread and preserve both accepted publications.

The reading began at c3d3bae. Concurrent Para 24 work reached main at 31aaaed;
that complete union is the integration predecessor. Only the 357 reviewed
Para 23 rows may change. Earlier full publication gates run unchanged on their
exact Git snapshots; their scoped semantic oracles also run on the live data.
This is a reproducibility/regression gate, not an automated linguistic reading.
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
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '31aaaede180cda2b1ee81ca315a44479f3475b68'
BASELINE_TREE = '696ded60a636a3c706854d36737226517adc71b8'
READING_BASELINE = 'c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e'
READING_BASELINE_TREE = 'd921d26b4db2054fe70476e4f8f290fd31e11c5b'
EDITION = '1.3.79'
STATUS_ADDITION = 'JUZ_23_TWO_INDEPENDENT_ARABIC_HINDI_READINGS_WITH_PRECISE_SHARED_WORDS_AND_EXHAUSTIVE_NATIVE_TARGETS_COMPLETED'
PREVIOUS = 'docs/easy-hindi-reviews/juz-24-main22-integration-2026-12-09'
PARA22 = 'docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (36, 37, 38, 39)
REFS = ([f'36:{n}' for n in range(28, 84)] + [f'37:{n}' for n in range(1, 183)]
        + [f'38:{n}' for n in range(1, 89)] + [f'39:{n}' for n in range(1, 32)])
SCOPE = {'firstRef': '36:28', 'lastRef': '39:31', 'ayahs': 357,
         'arabicBodyWords': 2628, 'openingWords': 12}
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
NEW_NATIVE_METHODS = {
    'juzTwentyThreeFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyThreeFreshRereadReverseTargetsAtBothWidthsAndLayouts',
    'juzTwentyThreeFreshRereadWordCardsAtBothWidths',
    'juzTwentyThreeSuppliedEllipsesNeverSelectNeighbors',
}
# Set only after independently reviewed source, semantic fixtures and actual
# native execution receipts are final. Verification never creates a new seal.
REVIEWED_INPUTS_SHA256 = '40a7544119adcf5cbb4104e32df8b83961f5397d6284fe0b22bd28ba3b193c93'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        require(('100755' if current.stat().st_mode & 0o111 else '100644') == mode,
                'Review input mode differs: ' + relative)
    return current.read_bytes()


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path, commit=BASELINE):
    return git('show', commit + ':' + path)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries(commit=BASELINE, tree=BASELINE_TREE):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted publication tree differs: ' + commit)
    result = {}
    for record in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if record:
            metadata, name = record.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported Git entry')
            result[name.decode()] = (mode, digest)
    return result


def reviewed_inputs(root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json', '100644')
    require(re.fullmatch('[0-9a-f]{64}', REVIEWED_INPUTS_SHA256)
            and sha(raw) == REVIEWED_INPUTS_SHA256, 'Final independently reviewed input seal differs')
    result = read_json(raw)
    require(result['schemaVersion'] == 1
            and (result['baselineCommit'], result['baselineTree']) == (BASELINE, BASELINE_TREE)
            and (result['readingBaselineCommit'], result['readingBaselineTree'])
            == (READING_BASELINE, READING_BASELINE_TREE) and result['scope'] == SCOPE,
            'Reviewed integration/reading identity or scope differs')
    require(set(result['sourceFiles']) == SOURCE_PATHS, 'Four exact reviewed source files required')
    require(result['sourceTransitions'] and set(result['sourceTransitions']) <= set(REFS),
            'Reviewed source transition scope differs')
    require({'test_review.py', 'test_mapping.py', 'literal-cases.json', 'reverse-cases.json',
             'note-cases.json', 'neutral-cases.json', 'inherited-fixture-transitions.json',
             'review-ledger.json', 'changes.json', 'verification.json', 'native-receipt.json',
             'README.md'} <= set(result['reviewFiles']), 'Required review evidence is unsealed')
    for name, digest in result['reviewFiles'].items():
        require(name not in ('verify.py', 'reviewed-inputs.json'), 'Circular review seal')
        require(sha(safe_bytes(root, DIRECTORY + '/' + name, '100644')) == digest,
                'Reviewed evidence differs: ' + name)
    return result


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after)
            and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash differs from its generated pack')


def preserve_files(entries, receipt, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    expected = set(receipt['reviewFiles']) | {'verify.py', 'reviewed-inputs.json'}
    actual = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(Path(root) / DIRECTORY).as_posix()
            safe_bytes(root, DIRECTORY + '/' + relative, '100644')
            actual.add(relative)
    require(actual == expected, 'New review evidence inventory differs')
    helper = module('para23_preserved_publication_utilities', Path(root) / HELPER)
    helper.verify_extra_paths(Path(root), set(entries) | {DIRECTORY + '/' + name for name in expected})
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, transitions):
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        if old == new:
            continue
        ref = old['ref']
        require(ref in REFS and ref in transitions, 'Unreviewed source ayah change: ' + ref)
        require(transitions[ref] == {'beforeSha256': row_hash(old), 'afterSha256': row_hash(new)},
                'Reviewed source successor differs: ' + ref)
        changed.add(ref)
    return changed


def layer_rows(raw, path):
    value = read_json(raw)
    if path.startswith('app/'):
        return value, {f'{value["surah"]}:{n}': row for n, row in value['verses'].items()}
    rows = {row['ref']: row for row in value}
    require(len(rows) == len(value), 'Duplicate layer row: ' + path)
    return value, rows


def check_preserved_rows(before, after, permitted, label):
    require(list(before) == list(after), 'Layer row inventory changed: ' + label)
    for ref, value in before.items():
        if ref not in permitted:
            require(after[ref] == value, 'Unreviewed layer row changed: ' + label + ' ' + ref)


def verify_changes(receipt, root=ROOT):
    baseline_entries(READING_BASELINE, READING_BASELINE_TREE)
    changed, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before_raw, after_raw = original(path), safe_bytes(root, path)
        before, after = read_json(before_raw), read_json(after_raw)
        # Concurrent Para24 work may change 39:32 onward. The actual Para23
        # predecessor must still be identical to the snapshot that was read.
        _, accepted = layer_rows(before_raw, path)
        _, reading = layer_rows(original(path, READING_BASELINE), path)
        require({r: accepted[r] for r in accepted if r in REFS}
                == {r: reading[r] for r in reading if r in REFS},
                'Reviewed Para23 predecessor changed during concurrent integration')
        local = check_source_transition(before, after, receipt['sourceTransitions'])
        changed |= local
        require(sha(after_raw) == receipt['sourceFiles'][path], 'Reviewed source bytes differ: ' + path)
        old_lines, new_lines = before_raw.splitlines(keepends=True), after_raw.splitlines(keepends=True)
        require(len(old_lines) == len(new_lines), 'Source line inventory differs')
        for old, new in zip(old_lines, new_lines):
            if old != new:
                require(read_json(old.strip().rstrip(b','))['ref'] in local,
                        'Unreviewed source line changed: ' + path)
        paragraphs.update(a['ref'] for a, b in zip(before, after) if a['fullAyahEasy'] != b['fullAyahEasy'])
    require(changed == set(receipt['sourceTransitions'])
            and paragraphs == set(receipt['mainHindiRefs']), 'Changed source or paragraph inventory differs')
    for path in sorted(GENERATED_PATHS):
        before_value, before = layer_rows(original(path), path)
        after_value, after = layer_rows(safe_bytes(root, path), path)
        if path.startswith('app/'):
            require({k: v for k, v in before_value.items() if k != 'verses'}
                    == {k: v for k, v in after_value.items() if k != 'verses'}, 'Runtime pack shape changed')
        check_preserved_rows(before, after, changed, path)
    return changed, paragraphs


def check_compiled_bytes(path, actual, expected):
    require(actual == expected, 'Stale generated content: ' + path)


def compile_scope(root=ROOT, *, compare_files=True):
    sys.path.insert(0, str(Path(root) / 'tools'))
    builder = module('para23_current_builder', Path(root) / BUILDER)
    canonical = builder.canonical_words(Path(root))
    layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        source = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exports = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in source:
            ref = authored['ref']; arabic = canonical[ref]
            builder.check_row(authored, canonical)
            enriched = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(enriched, canonical)
            compact = {'fullAyahEasy': enriched['fullAyahEasy'], 'teacherSummary': enriched['teacherSummary'],
                       'wordCount': len(arabic), 'clauses': [builder.runtime_clause(c, enriched.get('wordMeanings', {}), arabic)
                                                         for c in enriched['clauses']]}
            exported = builder.expanded(enriched, arabic)
            runtime['verses'][ref.split(':')[1]] = compact; exports.append(exported)
            if ref in REFS:
                for kind, value in (('source', authored), ('runtime', compact), ('expanded', exported)):
                    require(ref not in layers[kind], 'Duplicate Para23 ayah')
                    layers[kind][ref] = value
        if compare_files:
            for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                                (f'data/easy-hindi/{surah:03}.json', exports)):
                check_compiled_bytes(path, safe_bytes(root, path), builder.encode(value))
    verify_identities(layers, canonical)
    return layers


def verify_identities(layers, canonical):
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete357-ayah order required')
    require(sum(len(canonical[ref]) for ref in REFS) == 2628, 'Canonical Arabic word inventory differs')
    for ref, row in layers['expanded'].items():
        require([(w['id'], w['text']) for c in row['clauses'] for w in c['arTokens']]
                == [(f'w{i}', text) for i, text in enumerate(canonical[ref], 1)],
                'Canonical Arabic identity differs: ' + ref)



def measured_changes(layers, changed, paragraphs):
    previous = {}
    for surah in SURAHS:
        for row in read_json(original(f'data/easy-hindi/{surah:03}.json')):
            if row['ref'] in REFS:
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        previous[row['ref'], word['id']] = tuple(word[key] for key in (
                            'baseMeaning', 'contextMeaning', 'teacherNote'))
    changed_cards = sum(previous[ref, word['id']] != tuple(word[key] for key in (
        'baseMeaning', 'contextMeaning', 'teacherNote'))
        for ref, row in layers['expanded'].items() for clause in row['clauses'] for word in clause['arTokens'])
    neutral = sum(part[0] == 0 and any(char.isalnum() for char in part[1])
                  for row in layers['runtime'].values() for clause in row['clauses'] for part in clause['hindi'])
    return {'changedSourceRows': len(changed), 'changedFullHindiParagraphs': len(paragraphs),
            'changedEffectiveWordCards': changed_cards, 'contextualNeutralSpans': neutral}


def verify_metadata(helper, receipt, measurements, root=ROOT):
    before = read_json(original(MANIFEST)); current = read_json(safe_bytes(root, MANIFEST))
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED', 'Accepted provenance marker differs')
    metadata = current.get('paraTwentyThreeFreshReview')
    require(isinstance(metadata, dict) and row_hash(metadata) == receipt['metadataSha256'],
            'Reviewed Para23 metadata differs')
    require(metadata['edition'] == EDITION and metadata['readingBaselineCommit'] == READING_BASELINE
            and metadata['integrationBaselineCommit'] == BASELINE
            and all(metadata[key] == value for key, value in {**SCOPE, **measurements}.items())
            and metadata['humanScholarReviewPerformed'] is False
            and metadata['physicalDeviceTestPerformed'] is False,
            'Para23 metadata misstates scope or review provenance')
    updates = {'version': EDITION,
               'reviewStatus': '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]),
               'paraTwentyThreeFreshReview': metadata}
    expected = copy.deepcopy(before); expected.update(updates)
    for item in expected['surahs']:
        if item['surah'] in SURAHS:
            item['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{item["surah"]:03}.json'))
            item['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{item["surah"]:03}.json'))
    require(current == expected and safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST),
            'Manifest history or unrelated surah metadata changed')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(new_logic == old_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in new_values.items()}
            == {key: ast.dump(value) for key, value in expected_values.items()}, 'Builder metadata differs')


def verify_native(helper, receipt, root=ROOT):
    raw = safe_bytes(root, NATIVE)
    require(sha(raw) == receipt['nativeSourceSha256'], 'Reviewed native test source differs')
    before, _ = helper.native_methods(original(NATIVE)); after, _ = helper.native_methods(raw)
    require(set(after) == set(before) | NEW_NATIVE_METHODS, 'Native method inventory differs')
    require(all(after[name] == body for name, body in before.items()), 'An accepted native test was weakened or changed')
    python = safe_bytes(root, PYTHON_TESTS)
    require(sha(python) == receipt['pythonTestsSha256'], 'Reviewed Python fixture/neutral adapter differs')
    before_cases = helper.python_test_cases(original(PYTHON_TESTS))
    after_cases = helper.python_test_cases(python)
    before_methods, _ = helper.python_tests(original(PYTHON_TESTS))
    after_methods, _ = helper.python_tests(python)
    require(len(before_cases) == 111 and before_cases == after_cases and before_methods == after_methods,
            'An accepted Python test was removed or changed')
    return {'preservedAcceptedNativeMethods': len(before), 'freshNativeMethods': len(NEW_NATIVE_METHODS),
            'preservedAcceptedPythonTests': len(before_cases)}



def verify_reading_coverage(receipt, layers, changed, root=ROOT):
    ledger = read_json(safe_bytes(root, DIRECTORY + '/review-ledger.json'))
    require((ledger['readingBaselineCommit'], ledger['integrationBaselineCommit'])
            == (READING_BASELINE, BASELINE), 'Reading ledger predecessors differ')
    coverage = ledger['coverage']
    require([row['ref'] for row in coverage] == REFS, 'Reading ledger omits or duplicates an ayah')
    for row in coverage:
        ref = row['ref']; source = layers['source'][ref]; exported = layers['expanded'][ref]
        require(row['sourceRowSha256'] == row_hash(source)
                and row['compiledExpandedRowSha256'] == row_hash(exported),
                'Final rereading row fingerprint differs: ' + ref)
        require(row['changed'] == (ref in changed)
                and row['firstReading'] != row['independentSecondReading']
                and {row['firstReading'], row['independentSecondReading']} <= set(receipt['reviewFiles']),
                'Independent reading evidence differs: ' + ref)
    return {'readingCoverageAyahs': len(coverage)}


def verify_native_receipt(root=ROOT):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/native-receipt.json'))
    main = NEW_NATIVE_METHODS | {
        'productionTapsForEveryJuzTwentyThreeWord',
        'juzTwentyThreeShortHindiTapAndHoldKeepExactTarget',
        'juzTwentyThreeAndFourReviewedLiteralTargetsStayExactAtBothWidths',
        'juzTwentyThreeAndFourIndependentHindiReverseTargetsAtBothWidths',
        'juzTwentyThreeAndFourReviewedWordMeaningsAreVisibleAtBothWidths',
    }
    auxiliary = {'paraTwentySixSuppliedEllipsesNeverSelectNeighbors',
                 'juzTwentySevenSecondReviewSuppliedEllipsesNeverSelectNeighbors',
                 'juzTwentyFourFollowupWordCardsKeepPossessivesAndSkinSpeakerAtBothWidths'}
    require(receipt['schema'] == 1 and receipt['status'] == 'passed'
            and receipt['androidApi'] == 35 and receipt['graphicsMode'] == 'NATIVE'
            and receipt['widthsPx'] == [360, 510] and receipt['physicalDeviceTested'] is False,
            'Native execution environment/provenance differs')
    require(len(receipt['methods']) == 12 and set(receipt['methods']) == main | auxiliary
            and {key: receipt['result'][key] for key in ('tests', 'failures', 'errors', 'skipped')}
            == {'tests': 12, 'failures': 0, 'errors': 0, 'skipped': 0}
            and receipt['result']['timeSeconds'] > 0,
            'Every scoped and shared-helper native regression must pass')
    required_inputs = SOURCE_PATHS | GENERATED_PATHS | {NATIVE, 'source-vault/tanzil/quran-uthmani.txt'}
    required_inputs |= {DIRECTORY + '/' + name for name in (
        'test_mapping.py', 'literal-cases.json', 'reverse-cases.json', 'note-cases.json',
        'neutral-cases.json', 'inherited-fixture-transitions.json')}
    require(required_inputs <= set(receipt['inputHashes']), 'Native receipt omits a final reviewed input')
    for path, digest in receipt['inputHashes'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Native run input is stale: ' + path)
    cases = []
    for path, digest in receipt['evidenceHashes'].items():
        raw = safe_bytes(root, path)
        require(path.startswith(DIRECTORY + '/tests/native/') and sha(raw) == digest,
                'Native evidence fingerprint or scope differs: ' + path)
        if path.endswith('.xml'):
            document = ET.fromstring(raw)
            for case in document.iter('testcase'):
                require(not any(case.find(tag) is not None for tag in ('failure', 'error', 'skipped')),
                        'Native XML records an unsuccessful test')
                cases.append(case.attrib['name'])
    require(len(cases) == 12 and set(cases) == main | auxiliary, 'Final native XML method inventory differs')
    counts = receipt['counts']
    require(all(counts.get(key) == value for key, value in {
        'ayahs': 357, 'bodyArabicWords': 2628, 'openingArabicWords': 12,
        'neutralLexicalTargets': 23, 'neutralGestureChecks': 460}.items()),
        'Native traversal/neutral coverage differs')
    return {'nativeExecutedTests': 12, 'nativeFailures': 0, 'nativeWidthsPx': [360, 510]}


def verify_retained_semantics(root=ROOT):
    """Reuse accepted checkers without their obsolete whole-file publication seals.

verify_changes and preserve_files already prove every out-of-23 source/runtime/
export row and every older fixture exact to31aaaed. The two shared packs036/039
therefore need scoped semantic entry points, while full gates replay unchanged.
"""
    current = module('para23_accepted_para24_union', Path(root) / PREVIOUS / 'verify_integration.py')
    prior22 = current.accepted_gate(root)
    layers22, counts22 = prior22.compile_scope(root)
    receipt22 = prior22.reviewed_inputs(root)
    semantics22 = prior22.verify_semantics(layers22, receipt22, root)
    readings22 = prior22.verify_readings(receipt22, root)
    prior22.verify_native_counts(layers22, counts22, root)
    accepted26 = current.P.accepted_gate(root)
    note = module('para23_retained_para24_note', Path(root) / current.NOTE / 'verify_integration.py')
    para24 = current.P.verify_para24(note, root)
    semantics26 = module('para23_retained_para26', Path(root) / accepted26.PARA26 / 'verify_semantics.py')
    para26 = semantics26.verify(semantics26.load_data(Path(root)), semantics26.load_cases(Path(root) / accepted26.PARA26))
    publication26 = module('para23_retained_para26_source', Path(root) / accepted26.PARA26 / 'publication.py')
    require(len(publication26.verify_source_scope(root)) == 100 and publication26.verify_prior_fixtures(root) == 85,
            'Accepted Para26 source or fixture migrations differ')
    gate29 = module('para23_retained_para29', Path(root) / accepted26.PARA29 / 'verify_review.py')
    layers29 = gate29.read_layers(Path(root)); para29, cards29 = gate29.verify_layers(layers29, gate29.canonical_words(Path(root)))
    para29['independentCases'] = gate29.verify_oracles(layers29, cards29, Path(root) / accepted26.PARA29)
    return {'para20': accepted26.live_para20(root), 'para21': prior22.verify_retained_para21(root),
            'para22': {**counts22, **semantics22, **readings22}, 'para24': para24,
            'para25And27': current.P.verify_para25_and27(accepted26, root), 'para26': para26, 'para29': para29}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted Para24 and Para22 union publication
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para24-main22-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled', 'Replay the exact historical offline workflow'):
        marker = '      - name: ' + name + '\n'
        require(text.count(marker) == 1, 'Accepted offline job boundary changed')
        text = text.replace(marker, preparation + marker, 1)
    old = f'          python3 {PREVIOUS}/verify_integration.py\n'
    new = f'          python3 {DIRECTORY}/verify.py\n'
    require(text.count(old) == 3, 'Accepted live gate routes changed')
    text = text.replace(old, new)
    build = '          python3 tools/build_easy_hindi.py\n' + new
    require(text.count(build) == 1, 'Accepted initial Hindi rebuild changed')
    text = text.replace(build, build + f'          python3 {DIRECTORY}/test_review.py\n', 1)
    old_prefix = f'          python3 {PREVIOUS}/verify_integration.py '
    require(text.count(old_prefix) == 2, 'Accepted bounded/matrix publication routes changed')
    new_prefix = (f'          python3 {DIRECTORY}/verify.py'
                  ' --accepted-publication-snapshot "$RUNNER_TEMP/accepted-para24-main22-publication" ')
    return text.replace(old_prefix, new_prefix).encode()


def verify(root=ROOT):
    entries = baseline_entries(); receipt = reviewed_inputs(root)
    helper, preserved = preserve_files(entries, receipt, root)
    changed, paragraphs = verify_changes(receipt, root)
    layers = compile_scope(root)
    measurements = measured_changes(layers, changed, paragraphs)
    verify_metadata(helper, receipt, measurements, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact historical routing')
    native = {**verify_native(helper, receipt, root), **verify_native_receipt(root)}
    readings = verify_reading_coverage(receipt, layers, changed, root)
    subprocess.run([sys.executable, '-B', str(Path(root) / DIRECTORY / 'test_mapping.py')], cwd=root, check=True)
    retained = verify_retained_semantics(root)
    return {'status': 'PASS', 'edition': EDITION, 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'readingBaselineCommit': READING_BASELINE, 'readingBaselineTree': READING_BASELINE_TREE,
            **SCOPE, 'changedSourceAyahs': len(changed), 'changedMainParagraphs': len(paragraphs),
            'effectiveClauses': sum(len(row['clauses']) for row in layers['runtime'].values()), **measurements,
            'preservedAcceptedFiles': preserved, **native, **readings, 'retainedLiveSemantics': retained,
            'semanticReadingPerformedByThisScript': False, 'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical replay requires a distinct complete worktree')
    require(git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay requires exact31aaaed publication')
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Historical accepted file changed: ' + path)
    require(safe_bytes(ROOT, HELPER) == original(HELPER), 'Snapshot authentication helper changed')
    helper = module('para23_snapshot_inventory_utilities', ROOT / HELPER)
    helper.verify_extra_paths(snapshot, set(entries))
    return snapshot


def replay_publication(snapshot, forwarded):
    before = verify(); snapshot = authenticate_snapshot(snapshot)
    environment = dict(os.environ)
    for key in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(key, None)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    try:
        subprocess.run([sys.executable, '-B', str(snapshot / PREVIOUS / 'verify_integration.py'), *forwarded],
                       cwd=snapshot, env=environment, check=True)
    finally:
        authenticate_snapshot(snapshot)
        after = verify()
    require(before == after, 'Live review changed during historical replay')
    return {'status': 'PASS', 'acceptedPublication': BASELINE, 'acceptedTree': BASELINE_TREE,
            'unchangedAcceptedGate': PREVIOUS + '/verify_integration.py', 'forwardedArguments': forwarded,
            'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-publication-snapshot', type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--publication-checks', action='store_true')
    modes.add_argument('--replay-parent', choices=('main', 'para26'))
    names = ('accepted-main-snapshot', 'para24-snapshot', 'para26-publication-snapshot',
             'previous-para24-snapshot', 'main-snapshot', 'followup-snapshot', 'accepted-snapshot', 'para26-snapshot')
    for name in names:
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    paths = {name: getattr(args, name.replace('-', '_')) for name in names}
    if args.accepted_publication_snapshot:
        require(args.publication_checks or args.replay_parent, 'Choose the exact bounded or matrix historical route')
        needed = (set(names) - {'para26-snapshot'} if args.publication_checks else
                  {'accepted-main-snapshot', 'para26-publication-snapshot', 'main-snapshot', 'para26-snapshot'})
        require({name for name, path in paths.items() if path} == needed, 'Historical route snapshot inventory differs')
        forwarded = ['--publication-checks'] if args.publication_checks else ['--replay-parent', args.replay_parent]
        for name in names:
            if paths[name]:
                forwarded.extend(['--' + name, str(paths[name].resolve())])
        result = replay_publication(args.accepted_publication_snapshot, forwarded)
    else:
        require(not args.publication_checks and not args.replay_parent and not any(paths.values()),
                'Historical arguments require the authenticated accepted publication')
        result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
