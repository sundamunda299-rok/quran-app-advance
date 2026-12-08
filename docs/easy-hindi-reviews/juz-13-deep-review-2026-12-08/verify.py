#!/usr/bin/env python3
"""Check Para 13's recorded readings, independent expectations and shipped data.

These are mechanical checks of an actual editorial reading; a successful run
does not read, translate or certify the Arabic. Both readers' verse-specific
observations and independently authored expected selections remain separate.
"""
import hashlib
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
from retained_identity import (ARCHIVE_SHA256, BASELINE, CONTENT_FILES, METADATA_FILES,
                               baseline_inputs, require, rows_by_ref, sha,
                               verified_baseline_inputs)
from validate_easy_hindi import canonical_words, check_runtime_pack
from concurrent_upstream import verified_publication
from para15_rereview_publication import (published_digest as rereview_digest,
                                        verified_publication as verified_rereview)

REFS = [f'12:{n}' for n in range(53, 112)] + [f'13:{n}' for n in range(1, 44)] + [f'14:{n}' for n in range(1, 53)]


def read_json(name):
    return json.loads((HERE / name).read_text())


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
            owners = set(itertools.chain.from_iterable(groups.get(owner, ()) for owner in [primary] + additional))
            yield offset, offset + len(fragment), groups.get(primary, ()), owners
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Incorrect Hindi layout offsets')


def verify_shared_and_complete(source, runtime):
    cases = read_json('shared-cases.json')
    require(len({(case['ref'], case['anchor'], case['text']) for case in cases}) == len(cases),
            'Unique independently reviewed shared fragments')
    for layer, rows in [('source', source), ('runtime', runtime)]:
        expected = {}
        for case in cases:
            require(case['ref'] in REFS and case['reason'].strip(), 'Shared fragment scope and explanation')
            require(len(case['owners']) > 1 and len(case['owners']) == len(set(case['owners']))
                    and case['primary'] in case['owners'], 'Exact shared owner set')
            row = rows[case['ref']]
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            for position in range(first, last):
                if lexical(row['fullAyahEasy'][position]):
                    key = case['ref'], position
                    require(key not in expected, 'No overlapping shared fixtures')
                    expected[key] = case['primary'], set(case['owners'])
        actual = {}
        for ref, row in rows.items():
            for clause in row['clauses']:
                require(all(link[0] == link[1] for link in clause['links']),
                        f'Individual Arabic selection required: {layer} {ref}')
            for first, last, primary, owners in owned_ranges(row):
                for position in range(first, last):
                    if not lexical(row['fullAyahEasy'][position]):
                        continue
                    require(primary and owners, f'Unlinked Hindi lexical character: {layer} {ref}')
                    if len(owners) > 1:
                        actual[ref, position] = primary[0], owners
        require(actual == expected, f'Unreviewed/missing shared Hindi ownership: {layer}')
    return len(cases)


def verify_oracles(source, runtime, expanded):
    literals, reverse, notes, clause_cases = (read_json(name + '-cases.json')
                                             for name in ('literal', 'reverse', 'note', 'clause'))
    require(literals and reverse and notes and clause_cases, 'Nonempty independent expectations')
    for layer, rows in [('source', source), ('runtime', runtime)]:
        for case in literals:
            require(case['ref'] in REFS, 'Literal inside Para 13')
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners in owned_ranges(row) if case['word'] in owners
                      for i in range(first, last) if lexical(text[i])}
            require(actual == expected and expected,
                    f"Wrong {layer} literal selection: {case['ref']} w{case['word']}")
        for case in reverse:
            require(case['ref'] in REFS, 'Reverse case inside Para 13')
            row = rows[case['ref']]
            require(any(case['anchor'] in ''.join(part[1] for part in clause['hindi'])
                        for clause in row['clauses']),
                    f"Reverse anchor crosses rendered clause: {case['ref']} {case['anchor']}")
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            covered = 0
            for left, right, primary, _ in owned_ranges(row):
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        covered += 1
                        require(primary and primary[0] == case['word'],
                                f"Wrong {layer} reverse owner: {case['ref']} {case['text']}")
            require(covered, 'Reverse expectation includes Hindi letters')
    words = {(ref, int(word['id'][1:])): word for ref, row in expanded.items()
             for clause in row['clauses'] for word in clause['arTokens']}
    require(len(words) == 2614, 'Canonical Para 13 word count')
    cards = {}
    for ref, row in runtime.items():
        for clause in row['clauses']:
            for first, last, context, note, base in clause['links']:
                for position in range(first, last + 1):
                    cards[ref, position] = clause.get('wordMeanings', {}).get(
                        str(position), {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note})
    require(set(cards) == set(words), 'Complete runtime/export card coverage')
    for key, word in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(word[field].strip(), f'Missing word {field}: {key}')
            require(cards[key][field] == word[field], f'Runtime lost reviewed {field}: {key}')
        require(word.get('baseMeaningScope') != 'aligned_phrase'
                and word.get('meaningScope') != 'aligned_phrase', f'Phrase substituted for word: {key}')
    for case in notes:
        require(case['ref'] in REFS, 'Word-card expectation inside Para 13')
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f"Wrong base: {case['ref']} w{case['word']}")
        require(word['contextMeaning'] == case['context'], f"Wrong context: {case['ref']} w{case['word']}")
        require(case['noteContains'] and case['noteContains'] in word['teacherNote'],
                f"Missing note: {case['ref']} w{case['word']}")
    for case in clause_cases:
        require(case['ref'] in REFS, 'Clause expectation inside Para 13')
        for layer, rows in [('runtime', runtime), ('expanded', expanded)]:
            actual = [[c['links'][0][0], c['links'][-1][1]] if layer == 'runtime'
                      else [c['startWord'], c['endWord']] for c in rows[case['ref']]['clauses']]
            require(actual == case['ranges'], f"Wrong {layer} clause ranges: {case['ref']}")
        for case_note in case['noteCases']:
            clauses = [c for c in source[case['ref']]['clauses']
                       if (c['startWord'], c['endWord']) == (case_note['start'], case_note['end'])]
            require(len(clauses) == 1 and case_note['contains'] in clauses[0]['note'],
                    f"Missing source clause explanation: {case['ref']}")
    return {'literalCases': len(literals), 'reverseCases': len(reverse),
            'wordCardCases': len(notes), 'clauseCases': len(clause_cases)}


def verify_quotations(all_layers):
    cases = read_json('quotation-cases.json')
    require(cases, 'Explicit speech continuation expectations')
    for layer, rows in all_layers.items():
        for case in cases:
            if 'ref' in case:
                require(case['ref'] in REFS or case['ref'] == '12:52', 'Known quotation scope/boundary')
                text = rows[case['ref']]['fullAyahEasy']
                require(text.count('“') == case['openCount'] and text.count('”') == case['closeCount'],
                        f"Wrong {layer} quotation count: {case['ref']}")
                for field, mark in [('singleOpenCount', '‘'), ('singleCloseCount', '’')]:
                    if field in case:
                        require(text.count(mark) == case[field],
                                f"Wrong {layer} nested quotation count: {case['ref']}")
                if 'startsWith' in case:
                    require(text.startswith(case['startsWith']), f"Wrong {layer} quotation opening: {case['ref']}")
                if 'endsWith' in case:
                    require(text.endswith(case['endsWith']), f"Wrong {layer} quotation closing: {case['ref']}")
            else:
                refs = case['refs']
                require(all(ref in REFS or ref == '12:52' for ref in refs), 'Known continuation references')
                passage = ' '.join(rows[ref]['fullAyahEasy'] for ref in refs)
                first, last = locate(passage, case['anchor'], case['text'])
                marks = ('‘', '’') if case.get('quoteStyle') == 'single' else ('“', '”')
                require(all(mark not in passage[first:last] for mark in marks),
                        f'Interrupted {layer} continuous quotation: {refs[0]}')
    return len(cases)


def verify_ellipses(layers):
    cases = read_json('ellipsis-cases.json')
    require({case['ref'] for case in cases} == {'13:31', '13:33'} and len(cases) == 2,
            'Exactly the two independently reviewed Arabic ellipses')
    for layer, rows in layers.items():
        for case in cases:
            row = rows[case['ref']]
            require(case['requiredText'] in row['fullAyahEasy'], f'Missing {layer} ellipsis: {case["ref"]}')
            require(all(text not in row['fullAyahEasy'] for text in case['forbiddenMainText']),
                    f'Added {layer} ellipsis conclusion masquerades as Arabic: {case["ref"]}')
            if layer == 'source':
                note = row['wordMeanings'][str(case['word'])]['teacherNote']
            elif layer == 'runtime':
                note = next(link[3] for clause in row['clauses'] for link in clause['links']
                            if link[0] == case['word'])
            else:
                note = next(word['teacherNote'] for clause in row['clauses'] for word in clause['arTokens']
                            if word['id'] == 'w' + str(case['word']))
            require(all(text in note for text in case['noteContains']),
                    f'Missing {layer} visible ellipsis explanation: {case["ref"]}')
    return len(cases)


def verify_boundary(all_layers):
    cases = read_json('boundary-cases.json')
    require(len(cases) == 1 and cases[0]['previousRef'] == '12:52' and cases[0]['ref'] == '12:53',
            'Exact Para 12/13 speech boundary')
    case = cases[0]
    previous = all_layers['source'][case['previousRef']]
    require(row_sha(previous) == case['previousSourceRowSha256'], 'Previous Para 12 boundary row changed')
    for layer, rows in all_layers.items():
        require(rows[case['previousRef']]['fullAyahEasy'].endswith(case['previousParagraphEndsWith'])
                and rows[case['ref']]['fullAyahEasy'].startswith(case['currentParagraphStartsWith']),
                f'Broken {layer} Para 12/13 continuation')
        row = rows[case['ref']]
        if layer == 'source':
            clause = next(c for c in row['clauses']
                          if [c['startWord'], c['endWord']] == case['sourceClause'])
            require(case['noteContains'] in clause['note'], 'Missing boundary clause explanation')
            note = row['wordMeanings'][str(case['word'])]['teacherNote']
        elif layer == 'runtime':
            note = next(link[3] for c in row['clauses'] for link in c['links'] if link[0] == case['word'])
        else:
            note = next(word['teacherNote'] for c in row['clauses'] for word in c['arTokens']
                        if word['id'] == 'w' + str(case['word']))
        require(case['visibleNoteContains'] in note, f'Missing {layer} visible boundary explanation')
    return len(cases)


def verify_readings(scope, rows):
    ledger = read_json('reading-ledger.json')
    require([entry['ref'] for entry in ledger] == REFS, 'Every Para 13 ayah has its own reading record')
    receipts = {}
    for path, expected in scope['readingReceiptSha256'].items():
        raw = (HERE / path).read_bytes()
        require(sha(raw) == expected, 'Reading receipt changed: ' + path)
        receipts[path] = json.loads(raw)
    for entry in ledger:
        ref = entry['ref']
        require(entry['finalSourceRowSha256'] == row_sha(rows[ref]), 'Row changed after reading: ' + ref)
        reviewers = []
        for kind in ('firstReading', 'independentReading'):
            receipt = receipts[entry[kind]['receipt']]
            require(receipt['reviewer'] == entry[kind]['reader'], 'Reading identity mismatch: ' + ref)
            records = [record for record in receipt['rows'] if record['ref'] == ref]
            require(len(records) == 1 and records[0]['notes'], 'Missing verse-specific observation: ' + ref)
            require(records[0]['finalSourceRowSha256'] == entry['finalSourceRowSha256'],
                    f'Reading does not identify published row: {ref} {receipt["reviewer"]}')
            reviewers.append(receipt['reviewer'])
        require(reviewers[0] != reviewers[1], 'A second reading needs a different reviewer: ' + ref)


def main():
    check_runtime_pack(ROOT)
    verified_baseline_inputs(ROOT)
    rereview = verified_rereview(ROOT)
    identity, scope = read_json('baseline-identity.json'), read_json('scope.json')
    require(identity['baseCommit'] == BASELINE and identity['baselineArchiveSha256'] == ARCHIVE_SHA256,
            'Baseline identity and archive')
    concurrent = verified_publication(ROOT)['content']
    for path, expected in identity['fileSha256'].items():
        if path not in CONTENT_FILES and path not in METADATA_FILES:
            if path in concurrent:
                require(expected == concurrent[path]['beforeSha256'],
                        'Exact concurrent Para 15 predecessor: ' + path)
                expected = concurrent[path]['afterSha256']
            require(sha((ROOT / path).read_bytes()) == rereview_digest(path, expected, ROOT),
                    'Preserved content changed: ' + path)
    for path, expected in scope['finalFileSha256'].items():
        require(sha((ROOT / path).read_bytes()) == rereview_digest(path, expected, ROOT),
                'Final reviewed input changed: ' + path)
    methods = re.findall(r'@Test\s+public void (\w+)\(',
                         (ROOT / 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text())
    require(len(rereview['beforeNativeMethods']) == scope['nativeMethods']
            and methods == rereview['nativeMethods']
            and len(methods) == len(set(methods))
            and set(identity['baselineNativeMethods']).issubset(methods),
            'Every prior native method retained, every new method discovered')
    all_layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in (12, 13, 14):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
            all_layers[kind].update(rows_by_ref((ROOT / path).read_bytes(), path))
    selected = {kind: {ref: row for ref, row in rows.items() if ref in REFS}
                for kind, rows in all_layers.items()}
    for kind, rows in selected.items():
        require(list(rows) == REFS, 'Complete ordered Para 13 coverage: ' + kind)
    canonical = canonical_words(ROOT)
    require(sum(len(canonical[ref]) for ref in REFS) == 2614, 'Para 13 canonical word coverage')
    clauses = [clause for row in selected['runtime'].values() for clause in row['clauses']]
    targets = sum(runs(part[1]) for clause in clauses for part in clause['hindi'] if part[0]) + 24
    require(targets == scope['hindiLexicalTargetsPerWidthAndLayout'], 'Hindi target count changed')
    require(len(clauses) == scope['runtimeClauses'], 'Runtime clause count changed')
    counts = verify_oracles(selected['source'], selected['runtime'], selected['expanded'])
    counts['sharedFragmentCases'] = verify_shared_and_complete(selected['source'], selected['runtime'])
    counts['quotationCases'] = verify_quotations(all_layers)
    counts['ellipsisCases'] = verify_ellipses(selected)
    counts['boundaryCases'] = verify_boundary(all_layers)
    verify_readings(scope, selected['source'])
    print(json.dumps({'ayahs': 154, 'arabicBodyWords': 2614, 'openingWords': 8,
                      'runtimeClauses': len(clauses), 'hindiTargetsPerWidthAndLayout': targets,
                      'distinctReadersPerAyah': 2, 'unlinkedHindiLexicalFragments': 0,
                      'automatedSemanticReadingUsed': False, **counts}, indent=2))


if __name__ == '__main__':
    main()
