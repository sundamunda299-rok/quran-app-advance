#!/usr/bin/env python3
"""Check Para 11 reading identities, authored oracles and exact publication scope.

This is mechanical verification. The separate first and independent readers'
verse-specific records document the Arabic/Hindi reading; this script cannot
perform that reading or certify an interpretation.
"""
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import check_runtime_pack

BASELINE = 'a1c497da5979e0c28ba0c5f14a5b93ff4fc54a58'
BASELINE_ARCHIVE_SHA256 = '08fa9b1d78319f5fb99b423d3d50f26e8da1704f86e7e8edd25813260347c93f'
UPSTREAM_RECEIPT_SHA256 = '5b81778c29320dee2bed1482ccf874e6ba3fef917e6ffbd1dc4b0a488b4f24bd'
PARA14_RECEIPT_SHA256 = '5da3abbfaf523678b0dffbd4b5d9fe0237503c98a7d335e8df019e416360a87d'
REFS = ([f'9:{n}' for n in range(93, 130)]
        + [f'10:{n}' for n in range(1, 110)]
        + [f'11:{n}' for n in range(1, 6)])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for is_lexical, _ in itertools.groupby(text, lexical) if is_lexical)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    return {row['ref']: row for row in data}


def baseline_files():
    raw = (HERE / 'baseline-content.json.gz').read_bytes()
    require(sha(raw) == BASELINE_ARCHIVE_SHA256, 'Original baseline archive changed')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE, 'Original baseline commit changed')
    return {path: text.encode() for path, text in archive['files'].items()}


def upstream_files(identity):
    raw = (HERE / 'upstream-preservation.json').read_bytes()
    require(sha(raw) == UPSTREAM_RECEIPT_SHA256, 'Pinned concurrent Para 13 receipt changed')
    receipt = json.loads(raw)
    require(receipt['baseCommit'] == BASELINE
            and receipt['upstreamCommit'] == 'c7a9bd65550ad5dbe976ae17002a9606b2d08a41',
            'Concurrent upstream ancestry changed')
    allowed = {f'{directory}/{prefix}{surah:03}.json'
               for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                         ('data/easy-hindi', ''),
                                         ('app/src/main/assets/easy-hindi', ''))
               for surah in (12, 13, 14)}
    require(set(receipt['files']) == allowed, 'Exactly nine concurrent Para 13 content files')
    for path, entry in receipt['files'].items():
        require(entry['beforeSha256'] == identity['unchangedFileSha256'][path],
                f'Original out-of-scope identity changed: {path}')
    followup = receipt['followupReceipt']
    require(sha((ROOT / followup['path']).read_bytes()) == followup['sha256'],
            'Original Para 13 follow-up receipt changed')
    methods = re.findall(r'@Test\s+public void (\w+)\(',
                         (ROOT / 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text())
    from para16_publication import ADDED_METHODS, PARA13_ADDED_METHODS
    from para29_publication import CURRENT_ADDED_METHODS as PARA29_ADDED_METHODS
    require(len(methods) == len(set(methods)) == 161 + len(PARA13_ADDED_METHODS) + len(ADDED_METHODS) + len(PARA29_ADDED_METHODS)
            and (PARA13_ADDED_METHODS | ADDED_METHODS | PARA29_ADDED_METHODS).issubset(methods),
            'Expected all prior methods and exactly the named Para 13, 16, 22 and 29 additions')
    require(len(receipt['nativeMethods']) == 156
            and set(receipt['nativeMethods']).issubset(methods), 'An upstream native method was dropped')
    preserved = {path: entry['afterSha256'] for path, entry in receipt['files'].items()}
    raw14 = (HERE / 'upstream-para14-preservation.json').read_bytes()
    require(sha(raw14) == PARA14_RECEIPT_SHA256, 'Pinned published Para 14 receipt changed')
    para14 = json.loads(raw14)
    require(para14['baseCommit'] == BASELINE
            and para14['previousUpstreamCommit'] == receipt['upstreamCommit']
            and para14['upstreamCommit'] == '3a6923237bbfd22cbec637f74c3dc5932a48591b'
            and para14['newSemanticReadingCredit'] == 0, 'Published Para 14 ancestry/credit changed')
    allowed14 = {f'{directory}/{prefix}{surah:03}.json'
                 for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                           ('data/easy-hindi', ''),
                                           ('app/src/main/assets/easy-hindi', ''))
                 for surah in (15, 16)}
    require(set(para14['files']) == allowed14, 'Exactly six published Para 14 content files')
    for path, entry in para14['files'].items():
        require(entry['beforeSha256'] == identity['unchangedFileSha256'][path],
                f'Original Para 14 baseline identity changed: {path}')
        preserved[path] = entry['afterSha256']
    followup14 = para14['followupReceipt']
    require(sha((ROOT / followup14['path']).read_bytes()) == followup14['sha256'],
            'Published Para 14 follow-up receipt changed')
    require(len(para14['nativeMethods']) == len(set(para14['nativeMethods'])) == 157
            and set(para14['nativeMethods']).issubset(methods), 'A published Para 14 native method was dropped')
    for path in ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'):
        manifest = json.loads((ROOT / path).read_text())
        require(manifest['paraFourteenWordReview'] == para14['paraFourteenWordReview'],
                'Published Para 14 review metadata changed: ' + path)
    return preserved


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1, f'Missing/ambiguous anchor: {anchor}')
    require(anchor.count(fragment) == 1, f'Missing/ambiguous fragment: {fragment}')
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def owned_ranges(row):
    offset = 0
    for clause in row['clauses']:
        groups = {link[0]: tuple(range(link[0], link[1] + 1)) for link in clause['links']}
        for part in clause['hindi']:
            primary, fragment = part[:2]
            owners = [primary] + (part[2] if len(part) == 3 else [])
            words = set(itertools.chain.from_iterable(groups.get(owner, ()) for owner in owners))
            yield offset, offset + len(fragment), groups.get(primary, ()), words
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Incorrect Hindi layout offsets')


def verify_oracles(source, shipped, expanded):
    literals = json.loads((HERE / 'literal-cases.json').read_text())
    reverse = json.loads((HERE / 'reverse-cases.json').read_text())
    notes = json.loads((HERE / 'note-cases.json').read_text())
    clause_cases = json.loads((HERE / 'clause-cases.json').read_text())
    require(literals and reverse and notes, 'Independent expectations must be nonempty')
    for layer, rows in [('source', source), ('runtime', shipped)]:
        for case in literals:
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners in owned_ranges(row)
                      if case['word'] in owners for i in range(first, last) if lexical(text[i])}
            require(actual == expected and expected,
                    f"Wrong {layer} literal selection: {case['ref']} w{case['word']}")
        for case in reverse:
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi'])
                        for clause in row['clauses']),
                    f"Reverse anchor crosses a rendered clause boundary: {case['ref']}")
            first, last = locate(text, case['anchor'], case['text'])
            covered = 0
            for left, right, primary, _ in owned_ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(text[i]):
                        covered += 1
                        require(primary and primary[0] == case['word'],
                                f"Wrong {layer} reverse owner: {case['ref']} {case['text']}")
            require(covered, 'A reverse expectation must include a Hindi letter')
    words = {(ref, int(word['id'][1:])): word for ref, row in expanded.items()
             for clause in row['clauses'] for word in clause['arTokens']}
    require(len(words) == 2657, 'Canonical Arabic word count changed')
    for (ref, position), word in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(word[field].strip(), f'Missing {field}: {ref} w{position}')
        require(word.get('baseMeaningScope') != 'aligned_phrase', f'Phrase base on member: {ref} w{position}')
        require(word.get('meaningScope') != 'aligned_phrase', f'Phrase context on member: {ref} w{position}')
    # A source/export override is not enough: the compact runtime must carry
    # the same reviewed card that the Android reader will actually display.
    runtime_cards = {}
    for ref, row in shipped.items():
        for clause in row['clauses']:
            for first, last, context, note, base in clause['links']:
                for position in range(first, last + 1):
                    runtime_cards[ref, position] = clause.get('wordMeanings', {}).get(
                        str(position), {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note})
    require(set(runtime_cards) == set(words), 'Runtime word-card coverage differs from the reviewed export')
    for key, expected in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(runtime_cards[key][field] == expected[field],
                    f'Runtime lost the reviewed {field}: {key}')
    for case in notes:
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f"Wrong base: {case['ref']} w{case['word']}")
        require(word['contextMeaning'] == case['context'], f"Wrong context: {case['ref']} w{case['word']}")
        require(case['noteContains'] in word['teacherNote'], f"Missing note: {case['ref']} w{case['word']}")
    for case in clause_cases:
        for layer, rows in [('runtime', shipped), ('expanded', expanded)]:
            actual = [[clause['links'][0][0], clause['links'][-1][1]] if layer == 'runtime'
                      else [clause['startWord'], clause['endWord']]
                      for clause in rows[case['ref']]['clauses']]
            require(actual == case['ranges'], f"Wrong {layer} clause ranges: {case['ref']}")
        for note in case['noteCases']:
            clauses = [clause for clause in source[case['ref']]['clauses']
                       if (clause['startWord'], clause['endWord']) == (note['start'], note['end'])]
            require(len(clauses) == 1 and note['contains'] in clauses[0]['note'],
                    f"Missing authored clause explanation: {case['ref']}")
    return {'literalCases': len(literals), 'reverseCases': len(reverse),
            'wordCardCases': len(notes), 'clauseCases': len(clause_cases)}


def verify_readings(scope, rows):
    ledger = json.loads((HERE / 'reading-ledger.json').read_text())
    require([row['ref'] for row in ledger] == REFS, 'Every Para 11 ayah needs a reading record')
    receipts = {}
    for path, expected in scope['readingReceiptSha256'].items():
        raw = (HERE / path).read_bytes()
        require(sha(raw) == expected, f'Original reading receipt changed: {path}')
        receipts[path] = json.loads(raw)
    for entry in ledger:
        ref = entry['ref']
        require(entry['finalSourceRowSha256'] == row_sha(rows[ref]), f'Row changed after reading: {ref}')
        readers = []
        for key in ('firstReading', 'independentReading'):
            receipt = receipts[entry[key]['receipt']]
            reader = receipt['reviewer']
            require(reader == entry[key]['reader'], f'Reader identity mismatch: {ref}')
            records = [row for row in receipt['rows'] if row['ref'] == ref]
            require(len(records) == 1, f'Reading receipt must identify one row: {ref}')
            require(records[0]['finalSourceRowSha256'] == entry['finalSourceRowSha256'],
                    f'Reading does not identify the published row: {ref} {reader}')
            require(records[0]['notes'], f'Missing verse-specific reading note: {ref}')
            readers.append(reader)
        require(readers[0] != readers[1], f'Self-review cannot be independent: {ref}')


def main():
    check_runtime_pack(ROOT)
    successor_path = HERE.parent / 'juz-12-deep-review-2026-12-08/retained_identity.py'
    successor_spec = importlib.util.spec_from_file_location('para12_retained_identity', successor_path)
    successor = importlib.util.module_from_spec(successor_spec)
    successor_spec.loader.exec_module(successor)
    retained_inputs = successor.verified_baseline_inputs(ROOT)
    para13_path = HERE.parent / 'juz-13-deep-review-2026-12-08/retained_identity.py'
    para13_spec = importlib.util.spec_from_file_location('para13_retained_identity', para13_path)
    para13 = importlib.util.module_from_spec(para13_spec)
    para13_spec.loader.exec_module(para13)
    para13_inputs = para13.verified_baseline_inputs(ROOT)

    def historical_input(path):
        return retained_inputs.get(path, para13_inputs.get(path, (ROOT / path).read_bytes()))

    baseline = baseline_files()
    identity = json.loads((HERE / 'baseline-identity.json').read_text())
    require(identity['baseCommit'] == BASELINE
            and identity['archiveSha256'] == BASELINE_ARCHIVE_SHA256, 'Baseline identity mismatch')
    preserved_upstream = upstream_files(identity)
    para5 = json.loads((HERE.parent / 'juz-05-word-review-2026-12-07/para11-context-followup.json').read_text())
    allowed = {'source-vault/easy-hindi/surah-004.json', 'data/easy-hindi/004.json',
               'app/src/main/assets/easy-hindi/004.json', 'tools/build_easy_hindi.py',
               'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json',
               'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
               str((HERE / 'retained_identity.py').relative_to(ROOT)), str((HERE / 'verify.py').relative_to(ROOT))}
    require(set(para5) == allowed, 'Unexpected Para 5 follow-up paths')

    def published(path, expected):
        if path in para5:
            require(para5[path]['before'] == expected, 'Prior Para 11 publication changed: ' + path)
            expected = para5[path]['after']
        return expected if path in retained_inputs or path in para13_inputs else successor.published_digest(path, expected)

    for path, expected in identity['unchangedFileSha256'].items():
        require(sha(historical_input(path)) == published(path, preserved_upstream.get(path, expected)),
                f'Outside-scope input changed: {path}')
    scope = json.loads((HERE / 'scope.json').read_text())
    for path, expected in scope['finalFileSha256'].items():
        require(sha(historical_input(path)) == published(path, expected), f'Final reviewed input changed: {path}')
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    for surah in (9, 10, 11):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
            before = rows_by_ref(baseline[path], path)
            after = rows_by_ref(historical_input(path), path)
            require(list(before) == list(after), f'Canonical row ordering changed: {path}')
            for ref, row in after.items():
                if ref in REFS:
                    selected[kind][ref] = row
                else:
                    require(row == before[ref], f'Outside-Para-11 row changed: {path} {ref}')
    for kind, rows in selected.items():
        require(list(rows) == REFS, f'Incomplete canonical Para 11 coverage: {kind}')
    shipped = selected['runtime']
    clauses = [clause for row in shipped.values() for clause in row['clauses']]
    for clause in clauses:
        for part in clause['hindi']:
            require(part[0] or not any(map(lexical, part[1])), f'Unlinked Hindi word: {part[1]}')
    body_targets = sum(runs(part[1]) for clause in clauses for part in clause['hindi'] if part[0])
    # Each of the two Surah openings has twelve Hindi lexical targets.
    require(body_targets + 24 == scope['hindiLexicalTargetsPerWidthAndLayout'], 'Hindi target count changed')
    require(len(clauses) == scope['runtimeClauses'], 'Effective clause count changed')
    for ref, first, last in scope['keepTogetherClauses']:
        require(any(c['startWord'] == first and c['endWord'] == last and c.get('keepTogether') is True
                    for c in selected['source'][ref]['clauses']), f'Missing continuous authored clause: {ref}')
        require(any(c['startWord'] == first and c['endWord'] == last
                    for c in selected['expanded'][ref]['clauses']), f'Continuous clause split: {ref}')
    counts = verify_oracles(selected['source'], shipped, selected['expanded'])
    verify_readings(scope, selected['source'])
    print(json.dumps({'ayahs': 151, 'arabicBodyWords': 2657, 'openingWords': 8,
                      'runtimeClauses': len(clauses),
                      'hindiTargetsPerWidthAndLayout': body_targets + 24,
                      'unlinkedHindiLexicalFragments': 0, 'distinctReadersPerAyah': 2,
                      'automatedSemanticReadingUsed': False, **counts}, indent=2))


if __name__ == '__main__':
    main()
