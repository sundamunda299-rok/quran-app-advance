#!/usr/bin/env python3
"""Authenticate reviewed Para 23 successors and replay every accepted prior gate.

The baseline Git tree supplies predecessors. A separately sealed review receipt
supplies successor rows, semantic fixtures and release metadata. Current values
are never promoted to expected values while this verifier runs. Structural and
regression checks do not constitute a scholarly or physical-device review.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
EDITION = '1.3.72'
STATUS_ADDITION = 'JUZ_23_FRESH_REREAD_WITH_PRECISE_WORD_CARDS_AND_BIDIRECTIONAL_LINKS_COMPLETED'
# Filled only after the lead and independent readers accept the final inputs.
REVIEW_SEALS_SHA256 = 'd1477f7d9b78f17c27bc33c24e4c1cff642a48231af094f255cf452cb7eba0a3'
SEALS_PATH = DIRECTORY + '/review-seals.json'
PREVIOUS = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
DEEP = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
MIXED = 'docs/easy-hindi-reviews/juz-23-24-review'
UTILITY = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (36, 37, 38, 39)
REFS = ([f'36:{n}' for n in range(28, 84)] + [f'37:{n}' for n in range(1, 183)]
        + [f'38:{n}' for n in range(1, 89)] + [f'39:{n}' for n in range(1, 32)])
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
NEW_NATIVE_METHODS = {
    'juzTwentyThreeFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyThreeFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyThreeFreshRereadWordCardsAtBothWidths',
}
INHERITED_FIXTURES = {
    **{MIXED + f'/{kind}-cases.json': kind for kind in ('literal', 'reverse', 'note')},
    **{DEEP + f'/{kind}-cases.json': kind for kind in
       ('literal', 'reverse', 'note', 'clause', 'clause-note')},
}
PRIOR_TRANSITIONS = (
    'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/native-fixture-transition-cases.json',
    'docs/easy-hindi-reviews/juz-27-fresh-reread-2026-12-09/native-fixture-transition-cases.json',
    PREVIOUS + '/native-fixture-transitions.json',
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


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
def original(path):
    return git('show', BASELINE + ':' + path)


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
                'Review input mode changed: ' + relative)
    return current.read_bytes()


@lru_cache(maxsize=None)
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted-main tree differs')
    entries = {}
    for entry in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted-main entry')
            entries[path.decode()] = (mode, digest)
    require(len(entries) == 2740, 'Accepted-main file inventory changed')
    return entries


def load_seals(root=ROOT, *, raw=None):
    raw = safe_bytes(root, SEALS_PATH) if raw is None else raw
    require(re.fullmatch('[0-9a-f]{64}', REVIEW_SEALS_SHA256) and sha(raw) == REVIEW_SEALS_SHA256,
            'Independent review receipt is unsealed or changed')
    seals = read_json(raw)
    require(set(seals) == {'schemaVersion', 'baselineCommit', 'baselineTree', 'edition',
                          'reviewedRows', 'paragraphChangedRefs', 'metadataUpdates', 'files',
                          'nativeSha256', 'pythonTestsSha256', 'pythonNewTests', 'counts'}, 'Review seal schema differs')
    require((seals['schemaVersion'], seals['baselineCommit'], seals['baselineTree'], seals['edition']) ==
            (1, BASELINE, BASELINE_TREE, EDITION), 'Review seal identity differs')
    require(seals['reviewedRows'] and set(seals['reviewedRows']) <= set(REFS), 'Sealed row scope differs')
    for ref, digests in seals['reviewedRows'].items():
        require(set(digests) == {'source', 'runtime', 'expanded'} and
                all(re.fullmatch('[0-9a-f]{64}', value) for value in digests.values()),
                'Each reviewed successor needs three independent seals: ' + ref)
    require(set(seals['paragraphChangedRefs']) <= set(seals['reviewedRows']) and
            len(set(seals['paragraphChangedRefs'])) == len(seals['paragraphChangedRefs']),
            'Sealed main-paragraph scope differs')
    required = {DIRECTORY + '/' + name for name in ('changes.json', 'native-literal-cases.json',
                'native-reverse-cases.json', 'native-card-cases.json', 'native-fixture-transitions.json',
                'paragraph-cases.json')}
    require(required <= set(seals['files']), 'Independent semantic evidence seals are incomplete')
    for path, digest in seals['files'].items():
        require(path.startswith(DIRECTORY + '/') and path != SEALS_PATH and
                re.fullmatch('[0-9a-f]{64}', digest), 'Invalid reviewed evidence seal')
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed evidence changed: ' + path)
    return seals


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Canonical content manifest changed beyond SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran database checksum differs')


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    helper = module('q23_preserved_publication_utilities', Path(root) / UTILITY)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper.verify_extra_paths(root, set(entries) | added)
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, ledger, reviewed_rows):
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        if old == new:
            continue
        ref = old['ref']
        require(ref in REFS and ref in reviewed_rows, 'Unreviewed source ayah change: ' + ref)
        require(row_hash(new) == reviewed_rows[ref]['source'], 'Independently reviewed successor differs: ' + ref)
        item = ledger[ref]
        require(item['before'] == old and item['after'] == new and
                isinstance(item['reason'], str) and item['reason'].strip(),
                'Exact explained source transition differs: ' + ref)
        changed.add(ref)
    return changed


def verify_changes(seals, root=ROOT):
    record = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require((record['baselineCommit'], record['baselineTree']) == (BASELINE, BASELINE_TREE) and
            record['scope'] == {'firstRef': '36:28', 'lastRef': '39:31'}, 'Change receipt identity differs')
    ledger = {item['ref']: item for item in record['changes']}
    require(len(ledger) == len(record['changes']) and set(ledger) == set(seals['reviewedRows']),
            'Exact reviewed source transition inventory differs')
    changed, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        changed |= check_source_transition(before, after, ledger, seals['reviewedRows'])
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(changed == set(seals['reviewedRows']) and paragraphs == set(seals['paragraphChangedRefs']),
            'Exact reviewed rows or paragraphs differ')
    for path in sorted(GENERATED_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(before) == set(after) and before['format'] == after['format']
                    and before['surah'] == after['surah'], 'Generated runtime identity changed')
            prefix = str(before['surah']) + ':'
            old_rows, new_rows = before['verses'], after['verses']
        else:
            prefix = ''
            old_rows, new_rows = ({r['ref']: r for r in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate generated row')
        require(list(old_rows) == list(new_rows), 'Generated row order changed')
        for ref, row in old_rows.items():
            if prefix + ref not in changed:
                require(row == new_rows[ref], 'Unreviewed generated ayah changed: ' + prefix + ref)
    return changed, paragraphs


def verify_metadata(helper, seals, root=ROOT):
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    updates = seals['metadataUpdates']
    require(set(updates) == {'version', 'reviewStatus', 'priorJuzTwentyFiveFreshRereadAudit', 'latestAudit'},
            'Release metadata scope differs')
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED' and updates['version'] == EDITION and
            updates['reviewStatus'] == '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]) and
            updates['priorJuzTwentyFiveFreshRereadAudit'] == before['latestAudit'],
            'Accepted audit history or new edition differs')
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest changed outside the reviewed release')
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Manifest copies differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(old_logic == new_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{k: ast.parse(repr(v), mode='eval').body for k, v in updates.items()}}
    require({k: ast.dump(v) for k, v in new_values.items()} ==
            {k: ast.dump(v) for k, v in expected_values.items()}, 'Builder metadata differs from reviewed release')


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def verify_compilation(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        authored_rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, expanded = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in authored_rows:
            ref = authored['ref']
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), canonical[ref])
            builder.check_row(row, canonical)
            compiled = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                        'wordCount': len(canonical[ref]),
                        'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), canonical[ref])
                                    for c in row['clauses']]}
            export = builder.expanded(row, canonical[ref])
            runtime['verses'][ref.split(':')[1]] = compiled
            expanded.append(export)
            if ref in REFS:
                for kind, value in (('source', authored), ('runtime', compiled), ('expanded', export)):
                    require(ref not in layers[kind], 'Duplicate Para 23 ayah')
                    layers[kind][ref] = value
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                            (f'data/easy-hindi/{surah:03}.json', expanded)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale generated content: ' + path)
    require(all(list(rows) == REFS for rows in layers.values()), 'All 357 ayahs must remain in canonical order')
    words = clauses = spans = shared = runs = 0
    for ref, row in layers['runtime'].items():
        visible, ordered = set(), []
        for clause in row['clauses']:
            clauses += 1
            local = set()
            for first, last, context, note, base in clause['links']:
                require(first == last and all(value.strip() for value in (context, note, base)),
                        'Every body word needs a complete singleton word card: ' + ref)
                ordered.append(first)
                local.add(first)
            for part in clause['hindi']:
                require(part[0] in local and len(part) in (2, 3) and
                        (len(part) == 2 or isinstance(part[2], list)), 'Unlinked or cross-ayah Hindi: ' + ref)
                owners = [part[0]] + (part[2] if len(part) == 3 else [])
                require(len(owners) == len(set(owners)) and set(owners) <= local, 'Invalid Hindi owner set')
                require(any(map(lexical, part[1])), 'Unexpected nonlexical Hindi span')
                visible.update(owners)
                spans += 1
                shared += len(owners) > 1
                runs += sum(yes for yes, _ in itertools.groupby(part[1], lexical))
        require(ordered == list(range(1, len(canonical[ref]) + 1)) and visible == set(ordered),
                'Missing, duplicated or invisible Arabic body word: ' + ref)
        require(' '.join(''.join(p[1] for p in c['hindi']) for c in row['clauses']) == row['fullAyahEasy'],
                'Hindi paragraph reconstruction changed: ' + ref)
        words += len(ordered)
    require(words == 2628, 'Canonical Para 23 body word count differs')
    return layers, {'ayahs': 357, 'bodyWords': words, 'openingWords': 12,
                    'authoredClauses': sum(len(r['clauses']) for r in layers['source'].values()),
                    'clauses': clauses, 'hindiFragments': spans, 'sharedHindiFragments': shared,
                    'localHindiLexicalTargets': runs, 'continuedHindiLexicalTargets': 0,
                    'neutralHindiLexicalTargets': 0}


def inherited_rows(root=ROOT):
    rows = {path: read_json(safe_bytes(root, path)) for path in INHERITED_FIXTURES}
    for path in INHERITED_FIXTURES:
        require(safe_bytes(root, path) == original(path), 'Historical fixture bytes changed: ' + path)
    for path in PRIOR_TRANSITIONS:
        contract = read_json(safe_bytes(root, path))
        for item in contract['transitions']:
            target = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if target in rows:
                require(rows[target][item['index']] == item['before'], 'Historical overlay order differs')
                rows[target][item['index']] = item['after']
    return rows


def apply_transitions(contract, rows, allowed_refs):
    require(contract['baselineCommit'] == BASELINE and
            contract['appliesAfter'] == 'juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json',
            'Fixture transition baseline or ordering differs')
    require(set(contract['files']) == set(rows), 'Fixture transition file inventory differs')
    result, used = copy.deepcopy(rows), set()
    for item in contract['transitions']:
        path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
        index, old, new = item['index'], item['before'], item['after']
        require(path in rows and type(index) is int and 0 <= index < len(rows[path]) and
                (path, index) not in used, 'Invalid or duplicate fixture transition')
        used.add((path, index))
        require(result[path][index] == old and old != new, 'Exact stale fixture predecessor differs')
        identity = {key: old[key] for key in ('ref', 'word') if key in old}
        require(item['identity'] == identity and old['ref'] in allowed_refs and new['ref'] == old['ref'] and
                isinstance(item['reason'], str) and item['reason'].strip(),
                'Fixture identity, scope, or explanation differs')
        require(item['file'] == 'reverse-cases.json' or new.get('word') == old.get('word'),
                'A non-reverse fixture changed its Arabic identity')
        result[path][index] = new
    require({path for path, _ in used} == set(rows), 'Unused fixture transition file')
    return result


def verify_case(kind, case, layers):
    # Reuse the immutable previous Para 23 character-range implementation, not
    # any expected values inferred from the candidate's current link owners.
    old = module('q23_inherited_semantic_ranges', ROOT / DEEP / 'verify.py')
    ref = case['ref']
    require(ref in REFS, 'Semantic case left Para 23')
    if kind == 'paragraph':
        require(set(case) == {'ref', 'text'} and isinstance(case['text'], str) and case['text'].strip(),
                'Independent paragraph case is incomplete')
        for layer in ('source', 'runtime', 'expanded'):
            require(layers[layer][ref]['fullAyahEasy'] == case['text'],
                    f'Exact {layer} paragraph differs: {ref}')
        return
    if kind in ('literal', 'reverse'):
        for layer in ('source', 'runtime'):
            row = layers[layer][ref]
            spans = list(old.ranges(row))
            text = row['fullAyahEasy']
            if kind == 'literal':
                expected = set()
                for piece in case['pieces']:
                    first, last = old.locate(text, piece['anchor'], piece['text'])
                    expected.update(i for i in range(first, last) if lexical(text[i]))
                actual = {i for first, last, _, owners in spans if case['word'] in owners
                          for i in range(first, last) if lexical(text[i])}
                require(expected and actual == expected, f'Exact {layer} literal differs: {ref} w{case["word"]}')
            else:
                first, last = old.locate(text, case['anchor'], case['text'])
                hit = 0
                for left, right, primary, _ in spans:
                    for i in range(max(left, first), min(right, last)):
                        if lexical(text[i]):
                            require(primary == (case['word'],), f'Exact {layer} reverse differs: {ref}')
                            hit += 1
                require(hit, 'Reverse case contains no lexical text')
        return
    row = layers['runtime'][ref]
    if kind == 'clause':
        require([[c['links'][0][0], c['links'][-1][1]] for c in row['clauses']] == case['ranges'],
                'Retained clause boundary differs: ' + ref)
        return
    clause = next(c for c in row['clauses'] if c['links'][0][0] <= case['word'] <= c['links'][-1][1])
    card = next(l for l in clause['links'] if l[0] == case['word'])
    if kind == 'clause-note':
        require(case['noteContains'] in clause['note'] and case['wordNoteContains'] in card[3],
                'Retained visible clause/word note differs: ' + ref)
        return
    require(kind in ('note', 'card'), 'Unknown semantic fixture kind: ' + kind)
    needles = case['noteContains']
    needles = [needles] if isinstance(needles, str) else needles
    require((case['base'], case['context']) == (card[4], card[2]) and needles and
            all(needle and needle in card[3] for needle in needles),
            f'Exact word-card expectation differs: {ref} w{case["word"]}')


def verify_fixtures(seals, layers, root=ROOT):
    rows = inherited_rows(root)
    contract = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    require(set(contract['files']) <= set(rows), 'Unknown inherited fixture transition file')
    for path, digest in contract['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Historical fixture digest differs')
    rows.update(apply_transitions(contract, {path: rows[path] for path in contract['files']},
                                  set(seals['reviewedRows'])))
    retained = 0
    for path, entries in rows.items():
        for case in entries:
            if case['ref'] in REFS:
                verify_case(INHERITED_FIXTURES[path], case, layers)
                retained += 1
    require(retained == 411, 'Inherited Para 23 semantic case inventory changed')
    fresh, covered, card_targets = 0, {}, set()
    for kind in ('literal', 'reverse', 'card'):
        entries = read_json(safe_bytes(root, DIRECTORY + f'/native-{kind}-cases.json'))
        require(entries, 'Missing independent fresh semantic cases')
        covered[kind] = {case['ref'] for case in entries}
        require(covered[kind] <= set(seals['reviewedRows']), 'Fresh fixture left changed scope')
        for case in entries:
            verify_case(kind, case, layers)
            if kind == 'card':
                card_targets.add((case['ref'], case['word']))
            fresh += 1
    require(covered['literal'] == covered['reverse'] == set(seals['reviewedRows']),
            'Every changed ayah needs independent forward and reverse cases')
    old_cards = {}
    for surah in SURAHS:
        for row in read_json(original(f'data/easy-hindi/{surah:03}.json')):
            if row['ref'] in REFS:
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        old_cards[row['ref'], int(word['id'][1:])] = tuple(
                            word[field] for field in ('baseMeaning', 'contextMeaning', 'teacherNote'))
    cards = {(ref, l[0]): (l[4], l[2], l[3]) for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for l in clause['links']}
    changed_cards = {key for key, old in old_cards.items() if old != cards[key]}
    require(changed_cards <= card_targets, 'A changed card has no independent expected meaning/note')
    paragraphs = read_json(safe_bytes(root, DIRECTORY + '/paragraph-cases.json'))
    require(len(paragraphs) == len(seals['paragraphChangedRefs']) and
            {case['ref'] for case in paragraphs} == set(seals['paragraphChangedRefs']),
            'Every changed paragraph needs one independent exact Hindi expectation')
    for case in paragraphs:
        verify_case('paragraph', case, layers)
    return {'inheritedSemanticCases': retained, 'newSemanticCases': fresh,
            'newParagraphCases': len(paragraphs),
            'exactInheritedFixtureTransitions': len(contract['transitions']),
            'changedWordCards': len(changed_cards),
            'changedStandaloneBaseMeanings': sum(old_cards[key][0] != cards[key][0] for key in changed_cards)}


def verify_test_inputs(helper, seals, root=ROOT):
    old_native, _ = helper.native_methods(original(NATIVE))
    native_raw = safe_bytes(root, NATIVE)
    new_native, _ = helper.native_methods(native_raw)
    require(len(old_native) == 223 and set(new_native) == set(old_native) | NEW_NATIVE_METHODS,
            'All inherited native methods and exactly three new methods are required')
    require(all(new_native[name] == value for name, value in old_native.items()),
            'An inherited native test body changed')
    require(sha(native_raw) == seals['nativeSha256'], 'Reviewed native helper/input bytes changed')
    python_raw = safe_bytes(root, PYTHON_TESTS)
    old_python, _ = helper.python_tests(original(PYTHON_TESTS))
    new_python, _ = helper.python_tests(python_raw)
    added = set(seals['pythonNewTests'])
    require(len(added) == len(seals['pythonNewTests']) and not added & set(old_python) and
            set(new_python) == set(old_python) | added and
            all(new_python[name] == value for name, value in old_python.items()),
            'Inherited Python test bodies or exact new test inventory changed')
    old_cases = helper.python_test_cases(original(PYTHON_TESTS))
    new_cases = helper.python_test_cases(python_raw)
    require(len(old_cases) == 110 and new_cases == old_cases | added and
            sha(python_raw) == seals['pythonTestsSha256'],
            'Inherited concrete Python cases or reviewed helper bytes changed')
    return {'nativeMethods': len(new_native), 'pythonTests': len(new_cases), 'newPythonTests': len(added)}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline verification step changed')
    preparation = f'''      - name: Prepare accepted main for the fresh Para 23 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para23-fresh-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    old = (f'          python3 {PREVIOUS}/verify_integration.py\n'
           f'          python3 {PREVIOUS}/test_integration.py\n'
           f'          python3 {PREVIOUS}/verify_integration.py --accepted-snapshot '
           '"$RUNNER_TEMP/accepted-para25-fresh-baseline" --para27-fresh-snapshot '
           '"$RUNNER_TEMP/accepted-para27-fresh-baseline" --para27-second-snapshot '
           '"$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    new = (f'          python3 {DIRECTORY}/verify_integration.py\n'
           f'          python3 {DIRECTORY}/test_integration.py\n'
           f'          python3 {DIRECTORY}/verify_integration.py --accepted-snapshot '
           '"$RUNNER_TEMP/accepted-para23-fresh-baseline" --para25-fresh-snapshot '
           '"$RUNNER_TEMP/accepted-para25-fresh-baseline" --para27-fresh-snapshot '
           '"$RUNNER_TEMP/accepted-para27-fresh-baseline" --para27-second-snapshot '
           '"$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    require(text.count(old) == 1, 'Accepted review command routing changed')
    text = text.replace(old, new, 1)
    old = f'          python3 {PREVIOUS}/verify_integration.py\n'
    require(text.count(old) == 1, 'Accepted post-build review command changed')
    return text.replace(old, f'          python3 {DIRECTORY}/verify_integration.py\n', 1).encode()


def verify(root=ROOT):
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    seals = load_seals(root)
    changed, paragraphs = verify_changes(seals, root)
    verify_metadata(helper, seals, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow changed beyond exact historical routing')
    layers, counts = verify_compilation(root)
    require(counts == seals['counts'], 'Reviewed scope counts differ from current publication')
    for ref, digests in seals['reviewedRows'].items():
        for layer, digest in digests.items():
            require(row_hash(layers[layer][ref]) == digest, 'Reviewed generated/source successor differs: ' + ref)
    semantics = verify_fixtures(seals, layers, root)
    tests = verify_test_inputs(helper, seals, root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE, 'edition': EDITION,
            **counts, **semantics, **tests, 'changedAyahs': len(changed), 'changedMainHindi': len(paragraphs),
            'preservedAcceptedFiles': preserved, 'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay needs the exact accepted-main worktree')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted-main replay input changed: ' + path)
    helper = module('q23_snapshot_publication_utilities', snapshot / UTILITY)
    helper.verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para25_fresh, para27_fresh, para27_second):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries()
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PREVIOUS + '/verify_integration.py'],
        [PREVIOUS + '/test_integration.py'],
        [PREVIOUS + '/verify_integration.py', '--accepted-snapshot', str(Path(para25_fresh).resolve()),
         '--para27-fresh-snapshot', str(Path(para27_fresh).resolve()),
         '--para27-second-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [PREVIOUS + '/verify_integration.py'],
    ]
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    env.pop('PYTHONPATH', None)
    logs = Path(tempfile.mkdtemp(prefix='q23-accepted-replay-'))
    try:
        for index, command in enumerate(commands, 1):
            log = logs / f'{index:02}.log'
            with log.open('w') as output:
                result = subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                                        cwd=snapshot, env=env, stdout=output, stderr=subprocess.STDOUT)
            if result.returncode:
                print(log.read_text()[-12000:], file=sys.stderr)
                raise ValueError('Accepted historical gate failed: ' + command[0] + '; log ' + str(log))
            print(f'Accepted {BASELINE[:8]} gate {index}/{len(commands)} passed: {command[0]}', flush=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'logs': str(logs),
            'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para25-fresh-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.accepted_snapshot, args.para25_fresh_snapshot,
             args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(paths) or not any(paths), 'Historical replay needs all four accepted snapshots')
    print(json.dumps(replay(*paths) if all(paths) else verify(), ensure_ascii=False, indent=2))
