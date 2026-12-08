#!/usr/bin/env python3
"""Check the current Para 29 publication and independently authored expectations.

Semantic reading is recorded separately. This gate verifies the identity of the
read rows, every published word card and link, and the concrete review cases.
It does not infer that a hash, matching export or successful test proves meaning.
Android glyph geometry and gestures are covered by the retained native suite.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from build_easy_hindi import expanded, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich
from validate_easy_hindi import canonical_words, check_row

BASELINE = 'a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e'
BASELINE_SCOPE_SHA256 = 'c37e1bc492a2a46177e544a2ca53b131f6af671194c6a9190b6dbba0bca1fd40'
COUNTS = {67: 30, 68: 52, 69: 52, 70: 44, 71: 28, 72: 28,
          73: 20, 74: 56, 75: 40, 76: 31, 77: 50}
REFS = [f'{surah}:{number}' for surah, count in COUNTS.items()
        for number in range(1, count + 1)]
CONTINUATIONS = {('69:34', 'था।'): 'Q:69:33:W:2',
                 ('77:42', 'में, '): 'Q:77:41:W:3'}
NEUTRAL = {('72:23', 'मेरे ज़िम्मे है।')}
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ADDED_NATIVE_METHOD = '''
    @Test public void paraTwentyNineRereviewClarificationsSelectExactWordsAndNotes() throws Exception {
        String directory = "juz-29-rereview-2026-12-08";
        verifyReviewedLiteralTargets(directory, 29, 29);
        verifyReviewedReverseTargets(directory, 29, 29);
        verifyReviewedWordMeanings(directory, 29, 29);
    }
'''


def require(value, message):
    if not value:
        raise ValueError(message)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def row_hash(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':')).encode('utf-8'))


def read(path):
    return json.loads(Path(path).read_text())


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def token_count(text):
    return sum(1 for is_word, _ in itertools.groupby(text, lexical) if is_word)


def load_baseline(directory=HERE):
    path = Path(directory) / 'baseline-scope.json'
    require(sha256(path.read_bytes()) == BASELINE_SCOPE_SHA256,
            'The independently frozen accepted baseline changed')
    baseline = read(path)
    require(baseline['baselineCommit'] == BASELINE,
            'The rereview must use the accepted Para 28 main commit')
    require(list(baseline['reviewedRowsBefore']) == REFS,
            'The baseline must identify exactly all 431 Para 29 ayahs')
    return baseline


def verify_retained_fixtures(root, baseline, adjustments):
    """Reconstruct every original oracle file, including unchanged cases/order."""
    require(isinstance(adjustments, list), 'Fixture adjustments must be an explicit list')
    by_path = {}
    for change in adjustments:
        path, index = change['path'], change['index']
        require(path in baseline['retainedFixtureJson'] and type(index) is int and index >= 0,
                'Unrecognized inherited fixture adjustment')
        before, after = change['before'], change['after']
        require(isinstance(before, dict) and isinstance(after, dict) and before != after,
                'Each adjustment must contain its actual before and after case')
        require(before.get('ref') == after.get('ref') and before.get('ref') in REFS,
                'An inherited fixture outside Para 29 changed')
        require(before.get('word') == after.get('word'),
                'An inherited fixture Arabic identity changed')
        require(isinstance(change.get('reason'), str) and change['reason'].strip(),
                'Each expectation migration needs an independently reviewed reason')
        require(index not in by_path.setdefault(path, {}), 'Duplicate fixture adjustment index')
        by_path[path][index] = change
    for path, original in baseline['retainedFixtureJson'].items():
        current = read(Path(root) / path)
        require(isinstance(current, list) and len(current) == original['caseCount'],
                'Inherited fixture count changed: ' + path)
        restored = copy.deepcopy(current)
        for index, change in by_path.get(path, {}).items():
            require(index < len(current) and current[index] == change['after'],
                    'Current fixture differs from its exact recorded migration: ' + path)
            restored[index] = change['before']
        require(row_hash(restored) == original['sha256'],
                'Inherited cases, ordering or unrecorded expectations changed: ' + path)
    return len(adjustments)


def verify_native_addition(raw, baseline):
    addition = ADDED_NATIVE_METHOD.encode()
    require(raw.count(addition) == 1, 'The one reviewed Para 29 native method must be present exactly once')
    require(sha256(raw.replace(addition, b'', 1)) == baseline['nativeOriginalSha256'],
            'Existing native methods or helper logic changed')


def verify_scope(root, directory, baseline):
    for path, expected in baseline['outOfScopeJson'].items():
        require(row_hash(read(Path(root) / path)) == expected,
                'Content outside Para 29 changed: ' + path)
    for path, expected in baseline['protectedBytes'].items():
        require(sha256((Path(root) / path).read_bytes()) == expected,
                'Canonical/reference input or historical reading receipt changed: ' + path)
    verify_native_addition((Path(root) / NATIVE).read_bytes(), baseline)
    adjustments = read(Path(directory) / 'fixture-adjustments.json')
    return {'protectedOutOfScopeJsonFiles': len(baseline['outOfScopeJson']),
            'protectedCanonicalReferenceAndReadingFiles': len(baseline['protectedBytes']),
            'retainedFixtureFiles': len(baseline['retainedFixtureJson']),
            'recordedFixtureAdjustments': verify_retained_fixtures(root, baseline, adjustments),
            'unchangedExistingNativeSource': True, 'addedNativeMethods': 1}


def read_layers(root=ROOT):
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    for surah, count in COUNTS.items():
        source = read(Path(root) / f'source-vault/easy-hindi/surah-{surah:03}.json')
        export = read(Path(root) / f'data/easy-hindi/{surah:03}.json')
        pack = read(Path(root) / f'app/src/main/assets/easy-hindi/{surah:03}.json')
        require(pack['format'] == 2 and pack['surah'] == surah,
                f'Runtime identity changed: {surah}')
        for kind, rows in (('source', source), ('expanded', export)):
            require(len(rows) == count and [row['ref'] for row in rows]
                    == [f'{surah}:{number}' for number in range(1, count + 1)],
                    f'Incorrect ordered ayah coverage: {kind} {surah}')
            layers[kind].update((row['ref'], row) for row in rows)
        require(list(pack['verses']) == [str(number) for number in range(1, count + 1)],
                f'Incorrect runtime ayah coverage: {surah}')
        layers['runtime'].update((f'{surah}:{number}', row)
                                 for number, row in pack['verses'].items())
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'Exactly 431 ordered Para 29 rows required: {kind}')
    return layers


def spans(row):
    offset = 0
    for clause in row['clauses']:
        for part in clause['hindi']:
            shared = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            yield offset, offset + len(part[1]), part[0], {part[0], *shared} - {0}, part
            offset += len(part[1])
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Hindi spans do not reconstruct full text')


def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and anchor and text.count(anchor) == 1,
            'Missing or ambiguous anchor: ' + str(anchor))
    require(isinstance(fragment, str) and fragment and anchor.count(fragment) == 1,
            'Missing or ambiguous fragment: ' + str(fragment))
    start = text.index(anchor) + anchor.index(fragment)
    result = {i for i in range(start, start + len(fragment)) if lexical(text[i])}
    require(result, 'Independent expectation must select lexical characters')
    return result


def verify_layers(layers, canonical):
    counts = {'ayahs': 431, 'arabicBodyWords': 0, 'openingWords': 44,
              'runtimeExportWordCardComparisons': 0, 'hindiLexicalTargets': 0,
              'localHindiTargets': 0, 'continuedHindiTargets': 0,
              'neutralHindiTargets': 0, 'sharedHindiSpans': 0}
    cards = {}
    for ref in REFS:
        source, runtime, export = (layers[kind][ref] for kind in ('source', 'runtime', 'expanded'))
        reviewed = enrich(refine(copy.deepcopy(source)), canonical[ref])
        check_row(source, canonical)
        check_row(reviewed, canonical)
        check_row(export, canonical)
        require(export == expanded(reviewed, canonical[ref]), f'Stale expanded publication: {ref}')
        expected = {'fullAyahEasy': source['fullAyahEasy'], 'teacherSummary': source['teacherSummary'],
                    'wordCount': len(canonical[ref]),
                    'clauses': [runtime_clause(clause, reviewed.get('wordMeanings', {}), canonical[ref])
                                for clause in reviewed['clauses']]}
        require(runtime == expected, f'Stale compact runtime publication: {ref}')
        words = [token for clause in export['clauses'] for token in clause['arTokens']]
        require([word['id'] for word in words] == [f'w{n}' for n in range(1, len(words) + 1)]
                and [word['text'] for word in words] == canonical[ref],
                f'Canonical Arabic identity changed: {ref}')
        for clause in runtime['clauses']:
            for first, last, context, note, base in clause['links']:
                require(first == last, f'Neighboring Arabic words grouped: {ref} w{first}')
                word = words[first - 1]
                for field, value in (('baseMeaning', base), ('contextMeaning', context), ('teacherNote', note)):
                    require(isinstance(value, str) and value.strip() and word[field] == value,
                            f'Runtime/export word-card drift: {ref} w{first} {field}')
                    custom = source.get('wordMeanings', {}).get(str(first), {})
                    if field in custom:
                        require(custom[field] == value, f'Explicit source override lost: {ref} w{first} {field}')
                cards[ref, first] = {'base': base, 'context': context,
                                     'wordNote': note, 'clauseNote': clause['note']}
                counts['runtimeExportWordCardComparisons'] += 1
        for kind in ('source', 'runtime'):
            covered, continued, neutral = [], {}, set()
            row = layers[kind][ref]
            for clause in row['clauses']:
                positions, owned = set(), set()
                for link in clause['links']:
                    require(link[0] == link[1], f'Arabic word grouping remains: {ref} {kind}')
                    positions.add(link[0]); covered.append(link[0])
                for part in clause['hindi']:
                    visible = any(map(lexical, part[1]))
                    if part[0]:
                        owners = {part[0], *(part[2] if len(part) == 3 else [])}
                        require(owners <= positions, f'Owner points outside current clause: {ref}')
                        if visible:
                            owned.update(owners)
                    elif visible:
                        key = ref, part[1]
                        if len(part) == 3:
                            require(CONTINUATIONS.get(key) == part[2], f'Wrong earlier-ayah word: {key}')
                            require(key not in continued, f'Duplicate continuation: {key}')
                            continued[key] = part[2]
                            previous_ref = ':'.join(part[2].split(':')[1:3])
                            require(previous_ref in clause['note'], f'Previous-ayah explanation missing: {key}')
                        else:
                            require(key in NEUTRAL and key not in neutral,
                                    f'Unexplained or duplicated unlinked Hindi: {key}')
                            require('अलग अरबी शब्द' in clause['note'], f'Supplied predicate explanation missing: {key}')
                            neutral.add(key)
                require(owned == positions, f'Arabic word lacks visible Hindi contribution: {ref} {kind}')
            require(covered == list(range(1, len(words) + 1)), f'Arabic coverage incomplete: {ref} {kind}')
            require(continued == {key: value for key, value in CONTINUATIONS.items() if key[0] == ref},
                    f'Exact continuation disappeared: {ref} {kind}')
            require(neutral == {key for key in NEUTRAL if key[0] == ref},
                    f'Exact supplied predicate disappeared: {ref} {kind}')
        counts['arabicBodyWords'] += len(words)
        for _, _, primary, owners, part in spans(runtime):
            count = token_count(part[1]); counts['hindiLexicalTargets'] += count
            if primary:
                counts['localHindiTargets'] += count
                counts['sharedHindiSpans'] += len(owners) > 1
            elif len(part) == 3:
                counts['continuedHindiTargets'] += count
            else:
                counts['neutralHindiTargets'] += count
    require(counts['arabicBodyWords'] == counts['runtimeExportWordCardComparisons'] == 2661,
            'All 2,661 canonical Arabic words and actual word cards must be checked')
    return counts, cards


def verify_cases(layers, cards, cases):
    counts = {}
    for kind in ('literal', 'reverse', 'note'):
        require(isinstance(cases.get(kind), list) and cases[kind],
                'Independent cases must not be empty: ' + kind)
        identities = []
        for case in cases[kind]:
            ref, word = case['ref'], case['word']
            require(ref in REFS and type(word) is int and (ref, word) in cards,
                    'Independent case is outside the reviewed word scope')
            identities.append(row_hash(case))
            for representation in ('source', 'runtime'):
                row = layers[representation][ref]
                if kind == 'literal':
                    wanted = set().union(*(locate(row['fullAyahEasy'], p['anchor'], p['text'])
                                           for p in case['pieces']))
                    actual = {i for start, end, _, owners, _ in spans(row) if word in owners
                              for i in range(start, end) if lexical(row['fullAyahEasy'][i])}
                    require(actual == wanted, f'Wrong complete Hindi highlight: {ref} w{word} {representation}')
                elif kind == 'reverse':
                    wanted = locate(row['fullAyahEasy'], case['anchor'], case['text'])
                    actual = {primary for start, end, primary, _, _ in spans(row)
                              if any(start <= i < end for i in wanted)}
                    require(actual == {word}, f'Wrong primary Arabic reverse owner: {ref} w{word} {representation}')
                    require(sum(''.join(part[1] for part in clause['hindi']).count(case['anchor'])
                                for clause in row['clauses']) == 1,
                            f'Reverse anchor does not survive expanded clause layout: {ref}')
                else:
                    card = cards[ref, word]
                    require(card['base'] == case['base'] and card['context'] == case['context'],
                            f'Independent word-card meaning differs: {ref} w{word}')
                    field = case.get('noteFrom', 'word')
                    require(field in ('word', 'clause'), 'Unknown source for an expected note')
                    require(isinstance(case['noteContains'], str) and case['noteContains']
                            and case['noteContains'] in card[field + 'Note'],
                            f'Independent {field} explanation differs: {ref} w{word}')
        require(len(set(identities)) == len(identities), 'Duplicate independent cases: ' + kind)
        counts[kind] = len(cases[kind])
    for case in cases.get('full-text', []):
        require(case.get('ref') in REFS, 'Full-text case outside Para 29')
        fields = set(case) & {'fullAyahEasy', 'teacherSummary'}
        require(fields, 'Full-text case needs at least one independently authored field')
        for kind in ('source', 'runtime', 'expanded'):
            for field in fields:
                require(layers[kind][case['ref']][field] == case[field],
                        f'Independent {field} differs: {case["ref"]} {kind}')
    counts['full-text'] = len(cases.get('full-text', []))
    return counts


def verify_readings(source, baseline, directory=HERE):
    scopes = {'reviewer-a-reading-record.json': [ref for ref in REFS if int(ref.split(':')[0]) <= 71],
              'reviewer-b-reading-record.json': [ref for ref in REFS if int(ref.split(':')[0]) >= 72],
              'lead-reading-record.json': REFS}
    result = {}
    for filename, expected in scopes.items():
        receipt = read(Path(directory) / filename)
        require(receipt.get('baselineCommit') == BASELINE, 'Reading receipt has a different baseline: ' + filename)
        rows = receipt['rows']
        require([row['ref'] for row in rows] == expected, 'Reading coverage missing, repeated or reordered: ' + filename)
        for row in rows:
            ref = row['ref']
            accepted = row.get('acceptedAuthoredRowSha256', row.get('authoredRowSha256'))
            require(accepted == row_hash(source[ref]), f'Source changed after its recorded reading: {filename} {ref}')
            finding = row.get('finding', row.get('conclusion'))
            require(isinstance(finding, str) and finding.strip(), f'A per-ayah reading conclusion is required: {filename} {ref}')
            changed = accepted != baseline['reviewedRowsBefore'][ref]
            if 'decision' in row:
                require(row['decision'] == ('change' if changed else 'retain'), f'Reading decision disagrees with final row: {ref}')
            if 'changedRowCrossReviewed' in row and changed:
                require(row['changedRowCrossReviewed'] is True, f'Changed row lacks independent cross-review: {ref}')
        result[filename] = len(rows)
    return result


def verify_openings(root=ROOT):
    lines = (Path(root) / 'source-vault/tanzil/quran-uthmani.txt').read_text().splitlines()
    body = canonical_words(root)['1:1']
    for surah in COUNTS:
        rows = [line.split('|', 2)[2] for line in lines if line.startswith(f'{surah}|1|')]
        require(len(rows) == 1, f'Canonical opening missing: {surah}')
        words = [word for word in rows[0].split()
                 if any('\u0621' <= ch <= '\u064a' or ch == 'ٱ' for ch in word)][:4]
        require(words == body, f'Four-word canonical opening differs: {surah}')
    return {'surahs': list(COUNTS), 'openingWords': 44}


def verify_manifest(root, baseline):
    manifest = read(Path(root) / 'app/src/main/assets/easy-hindi/manifest.json')
    require(manifest == read(Path(root) / 'data/easy-hindi/manifest.json'), 'Runtime/export manifests differ')
    for key, digest in baseline['manifestFixedMetadata'].items():
        require(key in manifest and row_hash(manifest[key]) == digest, 'Prior audit metadata changed: ' + key)
    require(any(key != 'latestAudit' and value == baseline['previousLatestAudit']
                for key, value in manifest.items()), 'Prior latestAudit receipt was not retained')
    review = manifest['paraTwentyNineRereview']
    require(manifest['version'] == review['edition'] == '1.3.67', 'Unexpected rereview publication edition')
    require((review['firstRef'], review['lastRef'], review['ayahCount'], review['wordCount'],
             review['openingWordCount']) == ('67:1', '77:50', 431, 2661, 44),
            'Rereview publication scope differs')


def verify(root=ROOT, directory=HERE):
    baseline = load_baseline(directory)
    result = {'check': 'STRUCTURAL_PUBLICATION_AND_AUTHORED_EXPECTATIONS',
              'baselineCommit': BASELINE, 'scopePreservation': verify_scope(root, directory, baseline)}
    layers = read_layers(root)
    result['coverage'], cards = verify_layers(layers, canonical_words(root))
    cases = {kind: read(Path(directory) / f'{kind}-cases.json') for kind in ('literal', 'reverse', 'note')}
    full = Path(directory) / 'full-text-cases.json'
    if full.exists():
        cases['full-text'] = read(full)
    result['independentCases'] = verify_cases(layers, cards, cases)
    result['readingRecords'] = verify_readings(layers['source'], baseline, directory)
    result['changedSourceRefs'] = [ref for ref in REFS if row_hash(layers['source'][ref])
                                 != baseline['reviewedRowsBefore'][ref]]
    result['openings'] = verify_openings(root)
    verify_manifest(root, baseline)
    result['status'] = 'passed'
    return result


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
