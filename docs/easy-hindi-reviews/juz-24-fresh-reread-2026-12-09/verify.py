#!/usr/bin/env python3
"""Authenticate the fresh Para 24 corrections without replacing prior review gates.

The old publication contracts are replayed, unchanged, on their accepted Git
trees. Live checks separately bind each approved source successor, reproduce the
runtime/export, keep every old semantic case through exact reviewed transitions,
and retain the current Para 25 and Para 27 semantic tests. Structural checks do
not constitute a scholarly certification or a physical-device test.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
PREVIOUS = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
PARA25 = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
PARA27_SECOND = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08'
PARA27_FRESH = 'docs/easy-hindi-reviews/juz-27-fresh-reread-2026-12-09'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (39, 40, 41)
REFS = ([f'39:{v}' for v in range(32, 76)] + [f'40:{v}' for v in range(1, 86)]
        + [f'41:{v}' for v in range(1, 47)])
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
SEALS_SHA256 = 'a3644745b6099fab0eecb4f03583601a38cf48b071ebe5ceeb4a128d27d14852'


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
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current /= part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Review input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def load_seals(root=ROOT):
    require(len(SEALS_SHA256) == 64, 'Final independent review seals are missing')
    raw = safe_bytes(root, DIRECTORY + '/review-seals.json')
    require(sha(raw) == SEALS_SHA256, 'Independent review seals changed')
    result = read_json(raw)
    require((result['baselineCommit'], result['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Independent seals have the wrong accepted predecessor')
    return result


def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted-main tree differs')
    result = {}
    for entry in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if entry:
            metadata, path = entry.split(b'\t', 1)
            mode, kind, digest = metadata.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted-main entry')
            result[path.decode()] = (mode, digest)
    return result


def check_content_manifest(raw, root):
    before, current = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(current) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match its generated pack')


def preserved_helper(root, entries):
    path = PARA27_SECOND + '/publication.py'
    require(blob(safe_bytes(root, path, entries[path][0])) == entries[path][1],
            'Preserved publication utilities changed')
    return module('para24_preserved_publication_utilities', Path(root) / path)


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            check_content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    new_files = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            new_files.add(relative)
    helper = preserved_helper(root, entries)
    helper.verify_extra_paths(root, set(entries) | new_files)
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, ledger, reviewed_rows):
    """Reject a forged successor even when the live row and ledger are edited together."""
    require([r['ref'] for r in before] == [r['ref'] for r in after], 'Canonical source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        ref = old['ref']
        if old == new:
            continue
        require(ref in REFS and ref in reviewed_rows, 'Unreviewed source ayah change: ' + ref)
        require(row_hash(new) == reviewed_rows[ref], 'Independently reviewed successor differs: ' + ref)
        require(ref in ledger, 'Reviewed source transition is missing: ' + ref)
        item = ledger[ref]
        require(item['before'] == old and item['after'] == new and isinstance(item['reason'], str)
                and item['reason'].strip(), 'Exact explained source transition differs: ' + ref)
        changed.add(ref)
    return changed


def verify_changes(seals, root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/changes.json')
    require(sha(raw) == seals['changeLedgerSha256'], 'Reviewed source change ledger changed')
    ledger = read_json(raw)
    require((ledger['baselineCommit'], ledger['baselineTree']) == (BASELINE, BASELINE_TREE)
            and ledger['scope'] == {'firstRef': '39:32', 'lastRef': '41:46'},
            'Para 24 change receipt has the wrong baseline/scope')
    changes = {item['ref']: item for item in ledger['changes']}
    reviewed = seals['sourceRows']
    require(len(changes) == len(ledger['changes']) and set(changes) == set(reviewed) and changes,
            'Exact independently reviewed source changes are required')
    actual, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        actual |= check_source_transition(before, after, changes, reviewed)
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(actual == set(reviewed) and paragraphs == set(seals['mainHindiRefs']),
            'Changed source rows or main Hindi paragraphs differ')
    for path in sorted(GENERATED_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(after) == set(before) and after['format'] == before['format']
                    and after['surah'] == before['surah'], 'Runtime pack shape changed')
            old_rows, new_rows = before['verses'], after['verses']
            prefix = str(before['surah']) + ':'
        else:
            old_rows, new_rows = ({row['ref']: row for row in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate expanded ayah')
            prefix = ''
        require(list(old_rows) == list(new_rows), 'Generated ayah inventory changed: ' + path)
        for ref in old_rows:
            if prefix + ref not in actual:
                require(old_rows[ref] == new_rows[ref], 'Unreviewed generated ayah changed: ' + prefix + ref)
    return actual, paragraphs


def verify_metadata(helper, seals, root=ROOT):
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    updates = seals['metadataUpdates']
    require(set(updates) == {'version', 'reviewStatus', 'latestAudit', 'priorJuzTwentyFiveFreshRereadAudit'},
            'Unexpected metadata update fields')
    require(updates['priorJuzTwentyFiveFreshRereadAudit'] == before['latestAudit'],
            'Previous latest-audit receipt changed')
    status = before['reviewStatus'].split('; ')
    new_status = updates['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED'
            and new_status[:-2] == status[:-1] and new_status[-1] == status[-1]
            and new_status[-2].startswith('JUZ_24_FRESH_'), 'Accepted provenance history changed')
    require(read_json(safe_bytes(root, DIRECTORY + '/latest-audit.json')) == updates['latestAudit'],
            'Published latest-audit receipt is stale')
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest history or unaffected surah metadata changed')
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Published manifests differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(new_logic == old_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{k: ast.parse(repr(v), mode='eval').body for k, v in updates.items()}}
    require({k: ast.dump(v) for k, v in new_values.items()} ==
            {k: ast.dump(v) for k, v in expected_values.items()}, 'Builder metadata differs from its receipt')


def verify_compilation(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    for surah in SURAHS:
        rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            arabic = canonical[authored['ref']]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            runtime['verses'][row['ref'].split(':')[1]] = {
                'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                'wordCount': len(arabic),
                'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), arabic)
                            for c in row['clauses']]}
            exported.append(builder.expanded(row, arabic))
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                            (f'data/easy-hindi/{surah:03}.json', exported)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale generated content: ' + path)
    previous = module('para24_preserved_live_semantics', Path(root) / PREVIOUS / 'verify_review.py')
    layers = previous.read_layers(Path(root))
    counts = previous.verify_cards_and_targets(layers, canonical)
    previous.verify_regressions(layers)
    previous.verify_opening_scope(Path(root))
    return previous, layers, counts


def apply_transitions(contract, rows, allowed_refs):
    require(contract['baselineCommit'] == BASELINE, 'Fixture transition baseline differs')
    require(contract['appliesAfter'] == 'juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json',
            'Fixture transitions must follow every accepted historical overlay')
    require(set(contract['files']) == set(rows), 'Fixture file transition inventory differs')
    result, seen = copy.deepcopy(rows), set()
    for item in contract['transitions']:
        path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
        index, old, new = item['index'], item['before'], item['after']
        require(path in result and type(index) is int and 0 <= index < len(result[path])
                and (path, index) not in seen, 'Invalid or duplicate fixture transition')
        seen.add((path, index))
        require(result[path][index] == old and old != new, 'Exact stale fixture predecessor differs')
        require(item['identity'] == {'ref': old['ref'], 'word': old.get('word')}
                and old['ref'] in allowed_refs and new['ref'] == old['ref']
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Fixture identity, scope, or explanation differs')
        if new.get('word') != old.get('word'):
            require(path == PREVIOUS + '/reverse-cases.json' and old['ref'] == '39:61'
                    and old['word'] == 1 and new['word'] == 3,
                    'Only the reviewed 39:61 reverse owner may migrate')
        result[path][index] = new
    require({path for path, _ in seen} == set(rows), 'Unused fixture file transition')
    return result


def transitioned_fixtures(seals, root=ROOT):
    contract = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    rows = {}
    for path, digest in contract['files'].items():
        raw = safe_bytes(root, path)
        require(raw == original(path) and sha(raw) == digest, 'Historical fixture bytes changed: ' + path)
        rows[path] = read_json(raw)
    for path in (PARA27_SECOND + '/native-fixture-transition-cases.json',
                 PARA27_FRESH + '/native-fixture-transition-cases.json',
                 PARA25 + '/native-fixture-transitions.json'):
        for item in read_json(safe_bytes(root, path))['transitions']:
            target = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if target in rows:
                require(rows[target][item['index']] == item['before'],
                        'Inherited fixture transition order differs')
                rows[target][item['index']] = item['after']
    return apply_transitions(contract, rows, set(seals['sourceRows'])), len(contract['transitions'])


def verify_fresh_anchors(layers, cases):
    """Expanded rendering separates clauses, so oracle context must remain local."""
    for kind in ('literal', 'reverse'):
        for case in cases[kind]:
            row = layers['runtime'][case['ref']]
            clauses = [''.join(part[1] for part in clause['hindi']) for clause in row['clauses']]
            anchors = [piece['anchor'] for piece in case['pieces']] if kind == 'literal' else [case['anchor']]
            require(all(any(anchor in clause for clause in clauses) for anchor in anchors),
                    f'Fresh {kind} anchor crosses rendered clauses: {case["ref"]} w{case["word"]}')


def verify_fixtures(previous, layers, overlays, seals, root=ROOT):
    def cases(path):
        return overlays[path] if path in overlays else read_json(safe_bytes(root, path))
    retained = {kind: cases(PREVIOUS + '/' + kind + '-cases.json')
                for kind in previous.KINDS + previous.EXTRA_KINDS}
    previous.verify_oracles(layers, retained)
    previous.verify_clauses_and_continuity(layers, retained)
    combined = [case for case in cases('docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json')
                if case['ref'] in REFS]
    require(len(combined) == 284, 'Every inherited combined-review Para 24 literal must remain')
    previous.verify_oracles(layers, {'literal': combined, 'reverse': retained['reverse'], 'note': retained['note']})
    cards = {(ref, link[0]): link for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for link in clause['links']}
    fresh = {kind: cases(DIRECTORY + '/native-' + kind + '-cases.json')
             for kind in ('literal', 'reverse', 'card')}
    require(all(fresh.values()), 'Missing new independent semantic cases')
    for kind, entries in fresh.items():
        identities = [(item['ref'], item['word'], item['anchor'], item['text']) if kind == 'reverse'
                      else (item['ref'], item['word']) for item in entries]
        require(len(identities) == len(set(identities)), 'Duplicate new independent semantic case: ' + kind)
    verify_fresh_anchors(layers, fresh)
    previous.verify_oracles(layers, {'literal': fresh['literal'], 'reverse': fresh['reverse'],
                                   'note': fresh['card']})
    for kind in ('literal', 'reverse'):
        require({case['ref'] for case in fresh[kind]} == set(seals['sourceRows']),
                'Every corrected ayah needs independent forward and reverse cases')
    fresh_cards = {(item['ref'], item['word']) for item in fresh['card']}
    old_cards = {(row['ref'], int(word['id'][1:])):
                 tuple(word[field] for field in ('baseMeaning', 'contextMeaning', 'teacherNote'))
                 for surah in SURAHS for row in read_json(original(f'data/easy-hindi/{surah:03}.json'))
                 if row['ref'] in REFS for clause in row['clauses'] for word in clause['arTokens']}
    changed_cards = {key for key, old in old_cards.items()
                     if old != (cards[key][4], cards[key][2], cards[key][3])}
    require(changed_cards <= fresh_cards, 'A changed word card lacks an independent expected meaning/note')
    require(all(case['ref'] in seals['sourceRows'] for case in fresh['card']),
            'New word-card fixture left changed scope')
    return {'retainedPara24Cases': sum(map(len, retained.values())),
            'retainedCombinedPara23And24LiteralCases': len(combined),
            'newSemanticCases': sum(map(len, fresh.values())),
            'newLiteralCases': len(fresh['literal']), 'newReverseCases': len(fresh['reverse']),
            'newCardCases': len(fresh['card']),
            'changedWordCards': len(changed_cards),
            'changedStandaloneBaseMeanings': sum(old_cards[key][0] != cards[key][4] for key in changed_cards)}


def verify_retained_semantics(root=ROOT):
    previous = module('para24_retained_para25_and27', Path(root) / PARA25 / 'verify_integration.py')
    layers, counts = previous.verify_compilation(Path(root))
    overlays, transition_count = previous.transitioned_fixtures(Path(root))
    para25 = previous.verify_para25_fixtures(layers, overlays, Path(root))
    para27 = previous.verify_retained_para27(Path(root))
    require(counts['ayahs'] == 246 and counts['bodyWords'] == 2668,
            'Unaffected Para 25 body inventory changed')
    return {'retainedPara25': para25, 'retainedPara25Transitions': transition_count,
            'retainedPara27': para27}


def verify_test_inputs(helper, seals, root=ROOT, *, native_raw=None, python_raw=None):
    before_native, _ = helper.native_methods(original(NATIVE))
    native_raw = safe_bytes(root, NATIVE) if native_raw is None else native_raw
    current_native, _ = helper.native_methods(native_raw)
    require(len(before_native) == 223 and
            set(current_native) == set(before_native) | set(seals['newNativeMethods']),
            'All inherited native methods and exactly the new methods must remain')
    require(len(seals['newNativeMethods']) == 3 and
            all(current_native[name] == body for name, body in before_native.items()),
            'An inherited native test body changed')
    require(set(seals['newNativeMethods']) == {
        'juzTwentyFourFreshRereadLiteralTargetsAtBothWidths',
        'juzTwentyFourFreshRereadReverseTargetsAtBothWidths',
        'juzTwentyFourFreshRereadWordCardsAtBothWidths'}, 'Unexpected fresh native method identity')
    require(sha(native_raw) == seals['nativeSha256'],
            'Native helper/new assertion bytes differ from independently reviewed changes')
    before_python, _ = helper.python_tests(original(PYTHON_TESTS))
    python_raw = safe_bytes(root, PYTHON_TESTS) if python_raw is None else python_raw
    current_python, _ = helper.python_tests(python_raw)
    require(current_python == before_python and sha(python_raw) == seals['pythonTestsSha256'],
            'Inherited Python tests or the reviewed fixture helper changed')
    require(helper.python_test_cases(python_raw) == helper.python_test_cases(original(PYTHON_TESTS)),
            'Inherited concrete Python test inventory changed')
    return {'nativeMethods': len(current_native), 'pythonTests': len(helper.python_test_cases(python_raw))}


def verify_reading_receipts(layers, changed, paragraphs, fixtures, root=ROOT):
    def evidence(name):
        return read_json(safe_bytes(root, DIRECTORY + '/' + name))
    lead = evidence('root-reading.json')
    require(lead['scope'] == {'firstRef': '39:32', 'lastRef': '41:46', 'ayahCount': 175,
                              'arabicWordCount': 2520}, 'Lead reading scope changed')
    observations = lead['observations']
    require([row['ref'] for row in observations] == REFS
            and all(isinstance(row['rootReadingObservation'], str)
                    and row['rootReadingObservation'].strip() for row in observations),
            'The fresh lead reading must cover every Para 24 ayah in order')
    cards = {(ref, word['id']): word for ref, row in layers['expanded'].items()
             for clause in row['clauses'] for word in clause['arTokens']}
    before_rows = {row['ref']: row for surah in SURAHS
                   for row in read_json(original(f'data/easy-hindi/{surah:03}.json')) if row['ref'] in REFS}
    for observation in observations:
        ref = observation['ref']
        expected_ids = [f'w{i}' for i in range(1, layers['runtime'][ref]['wordCount'] + 1)]
        require(observation['arabicWordIds'] == expected_ids
                and observation['arabicWordCount'] == len(expected_ids)
                and observation['beforeClauseCount'] == len(before_rows[ref]['clauses'])
                and observation['clauseCount'] == len(layers['runtime'][ref]['clauses'])
                and observation['hindiFragmentCount'] == sum(len(c['hindi'])
                                                             for c in layers['runtime'][ref]['clauses']),
                'Lead reading token/clause coverage is stale: ' + ref)
    primary = [
        ('primary-reading-zumar.json', 'ayat', 'arabicWordCount', 'assessment', REFS[:44]),
        ('primary-reading-ghafir.json', 'readings', 'arabic_words', 'reading_note', REFS[44:129]),
        ('primary-reading-fussilat.json', 'observations', 'arabic_word_count', 'reading_note_hi', REFS[129:]),
    ]
    for name, key, count_key, note_key, refs in primary:
        reading = evidence(name)
        entries = reading[key]
        require([entry['ref'] for entry in entries] == refs
                and all(entry[count_key] == layers['runtime'][entry['ref']]['wordCount']
                        and isinstance(entry[note_key], str) and entry[note_key].strip() for entry in entries),
                'Primary reading omits an ayah, body word count, or observation: ' + name)
    zumar, ghafir, fussilat = (evidence(item[0]) for item in primary)
    require(zumar['baseCommit'] == ghafir['baseCommit'] == fussilat['scope']['base_commit'] == BASELINE,
            'Primary readings have the wrong accepted predecessor')
    require(zumar['sourceSha256'] == sha(original('source-vault/easy-hindi/surah-039.json'))
            and zumar['dataSha256'] == sha(original('data/easy-hindi/039.json')),
            'Zumar primary reading did not start from accepted current files')
    require(ghafir['baseline_sha256'] == {path: sha(original(path)) for path in
                                         ('source-vault/easy-hindi/surah-040.json', 'data/easy-hindi/040.json')},
            'Ghafir primary reading did not start from accepted current files')
    old_fussilat = {row['ref']: row for row in read_json(original('source-vault/easy-hindi/surah-041.json'))}
    require(all(item['observed_source_sha256'] == row_hash(old_fussilat[item['ref']])
                for item in fussilat['observations']), 'Fussilat primary reading source rows differ')
    coverage = evidence('coverage.json')
    require(coverage['changedAyahCount'] == len(changed)
            and coverage['changedMainParagraphCount'] == len(paragraphs)
            and coverage['changedMainParagraphRefs'] == [ref for ref in REFS if ref in paragraphs]
            and coverage['changedEffectiveWordCardCount'] == fixtures['changedWordCards']
            and coverage['retainedAyahCount'] == len(REFS) - len(changed)
            and coverage['arabicWordCount'] == 2520
            and coverage['clauseCount'] == sum(len(row['clauses']) for row in layers['runtime'].values())
            and coverage['beforeClauseCount'] == sum(len(row['clauses']) for row in before_rows.values())
            and coverage['hindiFragmentCount'] == sum(len(c['hindi']) for row in layers['runtime'].values()
                                                    for c in row['clauses'])
            and coverage['sourceSha256'] == {path: sha(safe_bytes(root, path)) for path in SOURCE_PATHS}
            and coverage['generatedSha256'] == {path: sha(safe_bytes(root, path)) for path in GENERATED_PATHS},
            'Reading coverage receipt differs from the authored/runtime/exported rows')
    fields = ('text', 'baseMeaning', 'baseMeaningScope', 'baseMeaningSource', 'contextMeaning', 'teacherNote')
    delta = []
    for ref in REFS:
        for clause in before_rows[ref]['clauses']:
            for old_word in clause['arTokens']:
                new_word = cards[ref, old_word['id']]
                before = {field: old_word[field] for field in fields}
                after = {field: new_word[field] for field in fields}
                if before != after:
                    delta.append({'ref': ref, 'word': old_word['id'], 'before': before, 'after': after})
    require(evidence('word-card-changes.json') == {'baselineCommit': BASELINE, 'count': len(delta), 'changes': delta}
            and len(delta) == fixtures['changedWordCards'], 'Effective changed-card reading receipt differs')
    cross = evidence('independent-final-cross-review.json')
    require(cross['baselineCommit'] == BASELINE and cross['reviewedActualSourceChanges'] == len(changed)
            and cross['reviewedActualEffectiveCardChanges'] == len(delta)
            and cross['changedRefs'] == [ref for ref in REFS if ref in changed]
            and cross['reviewedCardKeys'] == [item['ref'] + '#' + item['word'] for item in delta]
            and cross['sha256'] == {path: sha(safe_bytes(root, path)) for path in
                                    SOURCE_PATHS | {f'data/easy-hindi/{s:03}.json' for s in SURAHS}},
            'Independent final source/card cross-review receipt is stale')
    native_reading = evidence('final-cross-review.json')
    expected_inputs = {path: sha(safe_bytes(root, path)) for path in
                       {NATIVE, PYTHON_TESTS} | {DIRECTORY + '/' + name for name in
                       ('native-literal-cases.json', 'native-reverse-cases.json', 'native-card-cases.json',
                        'native-fixture-transitions.json')}}
    require(native_reading['baselineCommit'] == BASELINE
            and native_reading['inputSha256'] == expected_inputs
            and [item['ref'] for item in native_reading['perChangedAyah']] == [ref for ref in REFS if ref in changed]
            and all(isinstance(item['semanticReview'], str) and item['semanticReview'].strip()
                    and item['mainHindiChanged'] == (item['ref'] in paragraphs)
                    for item in native_reading['perChangedAyah']),
            'Independent final native-oracle cross-review receipt is stale')
    native_coverage = native_reading['coverage']
    require(native_coverage['changedAyahs'] == len(changed)
            and native_coverage['changedMainParagraphs'] == len(paragraphs)
            and native_coverage['changedEffectiveCards'] == len(delta)
            and native_coverage['newLiteralCases'] == fixtures['newLiteralCases']
            and native_coverage['newReverseCases'] == fixtures['newReverseCases']
            and native_coverage['newCardCases'] == fixtures['newCardCases']
            and native_coverage['newCasesTotal'] == fixtures['newSemanticCases'],
            'Independent native fixture inventory differs')
    return {'primaryAyahsRead': len(REFS), 'leadAyahsRead': len(observations),
            'changedEffectiveCardsCrossRead': len(delta)}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline verification step changed')
    preparation = f'''      - name: Prepare accepted main for the fresh Para 24 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para24-fresh-baseline"
          git clone --shared --no-checkout "$PWD" "$snapshot"
          git -C "$snapshot" checkout --detach "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    old = (f'          python3 {PREVIOUS}/verify_review.py\n'
           f'          python3 {PREVIOUS}/test_review_gate.py\n'
           f'          python3 {PARA25}/verify_integration.py\n'
           f'          python3 {PARA25}/test_integration.py\n'
           f'          python3 {PARA25}/verify_integration.py '
           '--accepted-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline" '
           '--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    new = (f'          python3 {DIRECTORY}/verify.py\n'
           f'          python3 {DIRECTORY}/test_review_gate.py\n'
           f'          python3 {DIRECTORY}/verify.py '
           '--accepted-snapshot "$RUNNER_TEMP/accepted-para24-fresh-baseline" '
           '--para25-snapshot "$RUNNER_TEMP/accepted-para25-fresh-baseline" '
           '--para27-fresh-snapshot "$RUNNER_TEMP/accepted-para27-fresh-baseline" '
           '--para27-second-snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n')
    require(text.count(old) == 1, 'Accepted latest review command routing changed')
    text = text.replace(old, new, 1)
    old = f'          python3 {PARA25}/verify_integration.py\n'
    require(text.count(old) == 1, 'Accepted post-build publication command changed')
    return text.replace(old, f'          python3 {DIRECTORY}/verify.py\n', 1).encode()


def verify(root=ROOT):
    seals = load_seals(root)
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    changed, paragraphs = verify_changes(seals, root)
    verify_metadata(helper, seals, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact historical routing')
    required_fixtures = {'native-literal-cases.json', 'native-reverse-cases.json',
                         'native-card-cases.json', 'native-fixture-transitions.json'}
    require(set(seals['fixtureSha256']) == required_fixtures, 'Final semantic fixture seals are missing')
    for name, digest in {**seals['fixtureSha256'], **seals['readingSha256']}.items():
        require(sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Independent reading/fixture/transition changed: ' + name)
    previous, layers, counts = verify_compilation(root)
    overlays, transition_count = transitioned_fixtures(seals, root)
    fixtures = verify_fixtures(previous, layers, overlays, seals, root)
    require(counts == seals['coverageCounts'], 'Sealed live Para 24 structural coverage differs')
    readings = verify_reading_receipts(layers, changed, paragraphs, fixtures, root)
    retained = verify_retained_semantics(root)
    tests = verify_test_inputs(helper, seals, root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'edition': seals['metadataUpdates']['version'], **counts, **fixtures, **readings, **retained, **tests,
            'changedAyahs': len(changed), 'changedMainHindi': len(paragraphs),
            'preservedAcceptedFiles': preserved, 'exactInheritedFixtureTransitions': transition_count,
            'physicalDeviceTestPerformed': False}


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot)
            and git('rev-parse', 'HEAD', root=snapshot).decode().strip() == BASELINE,
            'Historical replay requires the exact accepted-main checkout')
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            check_content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted-main replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para25, para27_fresh, para27_second):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries()
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PREVIOUS + '/verify_review.py'],
        [PREVIOUS + '/test_review_gate.py'],
        [PARA25 + '/verify_integration.py'],
        [PARA25 + '/test_integration.py'],
        [PARA25 + '/verify_integration.py', '--accepted-snapshot', str(Path(para25).resolve()),
         '--para27-fresh-snapshot', str(Path(para27_fresh).resolve()),
         '--para27-second-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [PARA25 + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-snapshot', type=Path)
    parser.add_argument('--para25-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    paths = (args.accepted_snapshot, args.para25_snapshot, args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(paths) or not any(paths), 'Historical replay needs all four accepted checkouts')
    print(json.dumps(replay(*paths) if all(paths) else verify(), ensure_ascii=False, indent=2))
