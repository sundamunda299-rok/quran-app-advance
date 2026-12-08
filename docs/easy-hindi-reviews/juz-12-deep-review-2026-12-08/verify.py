#!/usr/bin/env python3
"""Verify the reviewed Para 12 publication, independent oracles and reading IDs.

This gate validates recorded evidence and shipped data; it does not perform a
semantic reading. The verse-specific first and independent readings are kept
separately, with their actual authors and the source rows they accepted.
"""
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
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'tools'))
from retained_identity import (ARCHIVE_SHA256, BASELINE, CONTENT_FILES,
                               baseline_inputs, published_digest, require, rows_by_ref, sha,
                               verified_baseline_inputs)
from validate_easy_hindi import canonical_words, check_runtime_pack

REFS = [f'11:{n}' for n in range(6, 124)] + [f'12:{n}' for n in range(1, 53)]


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for is_lexical, _ in itertools.groupby(text, lexical) if is_lexical)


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
            additional = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            words = set(itertools.chain.from_iterable(groups.get(owner, ()) for owner in [primary] + additional))
            yield offset, offset + len(fragment), groups.get(primary, ()), words
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Incorrect Hindi layout offsets')


def verify_oracles(source, shipped, expanded):
    literals = json.loads((HERE / 'literal-cases.json').read_text())
    reverse = json.loads((HERE / 'reverse-cases.json').read_text())
    notes = json.loads((HERE / 'note-cases.json').read_text())
    clause_cases = json.loads((HERE / 'clause-cases.json').read_text())
    require(literals and reverse and notes and clause_cases, 'Independent expectations must be nonempty')
    for layer, rows in [('source', source), ('runtime', shipped)]:
        for case in literals:
            require(case['ref'] in REFS, 'Literal outside Para 12')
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
            require(case['ref'] in REFS, 'Reverse case outside Para 12')
            row = rows[case['ref']]
            require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi'])
                        for clause in row['clauses']),
                    f"Reverse anchor crosses a rendered clause boundary: {case['ref']}")
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            covered = 0
            for left, right, primary, _ in owned_ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        covered += 1
                        require(primary and primary[0] == case['word'],
                                f"Wrong {layer} reverse owner: {case['ref']} {case['text']}")
            require(covered, 'Reverse expectation must include a Hindi letter')
    words = {(ref, int(word['id'][1:])): word for ref, row in expanded.items()
             for clause in row['clauses'] for word in clause['arTokens']}
    require(len(words) == 2693, 'Canonical Arabic word count changed')
    runtime_cards = {}
    for ref, row in shipped.items():
        for clause in row['clauses']:
            for first, last, context, note, base in clause['links']:
                for position in range(first, last + 1):
                    runtime_cards[ref, position] = clause.get('wordMeanings', {}).get(
                        str(position), {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note})
    require(set(runtime_cards) == set(words), 'Runtime word-card coverage differs from reviewed export')
    for key, expected in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(expected[field].strip(), f'Missing {field}: {key}')
            require(runtime_cards[key][field] == expected[field], f'Runtime lost reviewed {field}: {key}')
        require(expected.get('baseMeaningScope') != 'aligned_phrase', f'Phrase base on individual member: {key}')
        require(expected.get('meaningScope') != 'aligned_phrase', f'Phrase context on individual member: {key}')
    for case in notes:
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f"Wrong base: {case['ref']} w{case['word']}")
        require(word['contextMeaning'] == case['context'], f"Wrong context: {case['ref']} w{case['word']}")
        require(case['noteContains'] and case['noteContains'] in word['teacherNote'],
                f"Missing note: {case['ref']} w{case['word']}")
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


def verify_quotations(source, shipped, expanded):
    """Keep independently read speech boundaries, including closing punctuation."""
    cases = json.loads((HERE / 'quotation-cases.json').read_text())
    require(cases, 'Explicit cross-ayah quotation expectations must be nonempty')
    for layer, rows in [('source', source), ('runtime', shipped), ('expanded', expanded)]:
        for case in cases:
            if 'ref' in case:
                require(case['ref'] in REFS, 'Quotation case outside Para 12')
                text = rows[case['ref']]['fullAyahEasy']
                require(text.count('“') == case['openCount']
                        and text.count('”') == case['closeCount'],
                        f"Wrong {layer} quotation count: {case['ref']}")
                if 'startsWith' in case:
                    require(text.startswith(case['startsWith']),
                            f"Wrong {layer} quotation opening: {case['ref']}")
                if 'endsWith' in case:
                    require(text.endswith(case['endsWith']),
                            f"Wrong {layer} quotation closing: {case['ref']}")
            else:
                refs = case['continuousRefs']
                require(len(refs) >= 2 and refs[0] == case['openRef']
                        and refs[-1] == case['closeRef'] and all(ref in REFS for ref in refs),
                        'Explicit quotation span references')
                require(refs == REFS[REFS.index(refs[0]):REFS.index(refs[-1]) + 1],
                        'Quotation span must include every intervening ayah')
                for ref in refs[:-1]:
                    require(not rows[ref]['fullAyahEasy'].endswith(case['openingTailMustNotEndWith']),
                            f"Premature {layer} quotation closing: {ref}")
                require(rows[refs[-1]]['fullAyahEasy'].endswith(case['closingTailMustEndWith']),
                        f"Missing {layer} quotation closing: {refs[-1]}")
                joined = ' '.join(rows[ref]['fullAyahEasy'] for ref in refs)
                opening = case.get('openingAnchor', '“')
                closing = case.get('closingAnchor', case['closingTailMustEndWith'])
                require(joined.count(opening) == 1 and joined.count(closing) == 1,
                        f"Ambiguous {layer} continuous quotation anchors: {refs[0]}")
                speech = joined[joined.index(opening):joined.index(closing) + len(closing)]
                require(speech.count('“') == speech.count('”') == 1,
                        f"Interrupted {layer} continuous quotation: {refs[0]}")
    return len(cases)


def verify_readings(scope, rows):
    ledger = json.loads((HERE / 'reading-ledger.json').read_text())
    require([row['ref'] for row in ledger] == REFS, 'Every Para 12 ayah needs a reading record')
    receipts = {}
    for path, expected in scope['readingReceiptSha256'].items():
        raw = (HERE / path).read_bytes()
        require(sha(raw) == expected, f'Reading receipt changed: {path}')
        receipts[path] = json.loads(raw)
    for entry in ledger:
        ref = entry['ref']
        require(entry['finalSourceRowSha256'] == row_sha(rows[ref]), f'Row changed after reading: {ref}')
        readers = []
        for key in ('firstReading', 'independentReading'):
            receipt = receipts[entry[key]['receipt']]
            require(receipt['reviewer'] == entry[key]['reader'], f'Reader identity mismatch: {ref}')
            records = [row for row in receipt['rows'] if row['ref'] == ref]
            require(len(records) == 1 and records[0]['notes'], f'Missing verse-specific reading: {ref}')
            require(records[0]['finalSourceRowSha256'] == entry['finalSourceRowSha256'],
                    f'Reading does not identify published row: {ref} {receipt["reviewer"]}')
            readers.append(receipt['reviewer'])
        require(readers[0] != readers[1], f'Self-review is not independent: {ref}')


def verify_implied_clauses(source, runtime):
    cases = json.loads((HERE / 'implied-cases.json').read_text())
    require(len(cases) == 6 and {case['ref'] for case in cases} == {'11:50', '11:61', '11:84'},
            'Exactly six reviewed elided-verb fragments')
    expected = {(case['ref'], case['segment']) for case in cases}
    require(len(expected) == 6 and all(case['reason'] and case['source'] for case in cases),
            'Each implied fragment has an independent grammatical explanation')
    for layer, rows in [('source', source), ('runtime', runtime)]:
        actual = []
        for ref, row in rows.items():
            for clause in row['clauses']:
                for part in clause['hindi']:
                    if not part[0] and any(map(lexical, part[1])):
                        require(len(part) == 2 and all(text in clause['note'] for text in
                                                      ('हमने', 'भेजा', 'अलग', 'अरबी शब्द')),
                                f'Unexplained supplied grammar or invented remote owner: {layer} {ref}')
                        actual.append((ref, part[1]))
        require(len(actual) == 6 and set(actual) == expected, f'Unexpected unlinked Hindi: {layer}')
        for case in cases:
            row = rows[case['ref']]
            start, end = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            for left, right, primary, owners in owned_ranges(row):
                if max(start, left) < min(end, right):
                    require(not primary and not owners, f'Elided verb has a false Arabic owner: {case["ref"]}')
    return len(cases)


def main():
    check_runtime_pack(ROOT)
    verified_baseline_inputs(ROOT)
    successor_path = HERE.parent / 'juz-13-deep-review-2026-12-08/retained_identity.py'
    spec = importlib.util.spec_from_file_location('para13_retained_identity', successor_path)
    successor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(successor)
    retained_inputs = successor.verified_baseline_inputs(ROOT)

    def historical_input(path):
        return retained_inputs.get(path, (ROOT / path).read_bytes())

    def expected_file(path, expected):
        # Historical bytes keep their original pins; only live Para 15 inputs advance.
        return expected if path in retained_inputs else published_digest(path, expected)

    identity = json.loads((HERE / 'baseline-identity.json').read_text())
    require(identity['baseCommit'] == BASELINE and identity['baselineArchiveSha256'] == ARCHIVE_SHA256,
            'Baseline identity mismatch')
    for path, expected in identity['fileSha256'].items():
        if path not in CONTENT_FILES and not path.endswith('/easy-hindi/manifest.json'):
            require(sha(historical_input(path)) == expected_file(path, expected), 'Preserved content changed: ' + path)
    scope = json.loads((HERE / 'scope.json').read_text())
    for path, expected in scope['finalFileSha256'].items():
        require(sha(historical_input(path)) == expected_file(path, expected), 'Final reviewed input changed: ' + path)
    methods = re.findall(r'@Test\s+public void (\w+)\(',
                         (ROOT / 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text())
    from para16_publication import ADDED_METHODS, PARA13_ADDED_METHODS
    from para29_publication import ADDED_METHODS as PARA29_ADDED_METHODS
    require(len(methods) == len(set(methods)) == 161 + len(PARA13_ADDED_METHODS) + len(ADDED_METHODS) + len(PARA29_ADDED_METHODS)
            and set(methods) == set(identity['baselineNativeMethods']) | PARA13_ADDED_METHODS | ADDED_METHODS | PARA29_ADDED_METHODS,
            'All 161 prior native methods and exactly four additions from each of Para 13, 16 and 29 must remain')
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    for surah in (11, 12):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
            selected[kind].update({ref: row for ref, row in rows_by_ref((ROOT / path).read_bytes(), path).items()
                                   if ref in REFS})
    for kind, rows in selected.items():
        require(list(rows) == REFS, 'Complete ordered Para 12 coverage: ' + kind)
    canonical = canonical_words(ROOT)
    require(sum(len(canonical[ref]) for ref in REFS) == 2693, 'Para 12 Arabic source coverage')
    clauses = [clause for row in selected['runtime'].values() for clause in row['clauses']]
    implied = verify_implied_clauses(selected['source'], selected['runtime'])
    targets = sum(runs(part[1]) for clause in clauses for part in clause['hindi'] if part[0]) + 12
    require(targets == scope['hindiLexicalTargetsPerWidthAndLayout'], 'Hindi target count changed')
    require(len(clauses) == scope['runtimeClauses'], 'Clause count changed')
    counts = verify_oracles(selected['source'], selected['runtime'], selected['expanded'])
    counts['quotationCases'] = verify_quotations(selected['source'], selected['runtime'], selected['expanded'])
    verify_readings(scope, selected['source'])
    print(json.dumps({'ayahs': 170, 'arabicBodyWords': 2693, 'openingWords': 4,
                      'runtimeClauses': len(clauses), 'hindiTargetsPerWidthAndLayout': targets,
                      'distinctReadersPerAyah': 2, 'documentedImpliedVerbFragments': implied,
                      'unexplainedUnlinkedHindiLexicalFragments': 0,
                      'automatedSemanticReadingUsed': False, **counts}, indent=2))


if __name__ == '__main__':
    main()
