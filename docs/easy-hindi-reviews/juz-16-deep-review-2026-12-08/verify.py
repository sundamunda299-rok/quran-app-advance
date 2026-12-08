#!/usr/bin/env python3
"""Check Para 16 publication, independent expectations and actual reading records.

These checks authenticate the reviewed content and exercise recorded semantic
expectations. They do not create a linguistic reading or scholarly approval.
"""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack

BASELINE = '0fbb5720d13e34e6971e7b9830facc9f908377b1'
ARCHIVE_SHA256 = '70fbbf671141c243a7a347755566983687ccf78ea36473a3f26b669e5d2e5bab'
IDENTITY_SHA256 = '9641924dca1bc987d24e7fa2daad101cb16bcf02056e62ff2f86252efa0260d7'
REFS = ([f'18:{n}' for n in range(75, 111)]
        + [f'19:{n}' for n in range(1, 99)]
        + [f'20:{n}' for n in range(1, 136)])
CONTENT_FILES = {
    f'{directory}/{prefix}{surah:03}.json'
    for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                              ('data/easy-hindi', ''),
                              ('app/src/main/assets/easy-hindi', ''))
    for surah in (18, 19, 20)
}
ADDED_METHODS = {
    'juzSixteenReviewedLiteralTargetsAtBothWidths',
    'juzSixteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzSixteenReviewedWordMeaningsAtBothWidths',
    'juzSixteenOpeningWordsKeepTheirOwnIdentities',
}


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
    return sum(1 for yes, _ in itertools.groupby(text, lexical) if yes)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in (18, 19, 20),
                'Unexpected runtime envelope: ' + path)
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Expected source/export list: ' + path)
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Duplicate ayah: ' + path)
    return rows


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1, 'Missing/ambiguous anchor: ' + anchor)
    require(anchor.count(fragment) == 1, 'Missing/ambiguous fragment: ' + fragment)
    start = text.index(anchor) + anchor.index(fragment)
    return start, start + len(fragment)


def owned_ranges(row):
    offset = 0
    for clause in row['clauses']:
        groups = {link[0]: tuple(range(link[0], link[1] + 1)) for link in clause['links']}
        for part in clause['hindi']:
            primary, fragment = part[:2]
            extra = part[2] if len(part) == 3 and isinstance(part[2], list) else []
            owners = set(itertools.chain.from_iterable(groups.get(i, ()) for i in [primary] + extra))
            yield offset, offset + len(fragment), groups.get(primary, ()), owners
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Incorrect Hindi offsets')


def verify_scope(before, after, path):
    original, current = rows_by_ref(before, path), rows_by_ref(after, path)
    require(list(original) == list(current), 'Changed ayah order: ' + path)
    changed = [ref for ref in original if original[ref] != current[ref]]
    require(all(ref in REFS for ref in changed), 'Outside-Para-16 row changed: ' + path)
    if path.startswith('app/src/main/assets/'):
        old_envelope, new_envelope = json.loads(before), json.loads(after)
        old_envelope.pop('verses')
        new_envelope.pop('verses')
        require(old_envelope == new_envelope, 'Runtime envelope changed: ' + path)
    return changed


def verify_continuations(source, shipped, cases):
    """Authenticate every repeated verb against its actual previous-ayah word."""
    require(cases, 'Missing explicit cross-ayah expectations')
    totals = []
    for label, rows in (('source', source), ('runtime', shipped)):
        actual, expected = {}, {}
        target_count = 0
        for ref, row in rows.items():
            offset = 0
            for clause in row['clauses']:
                for part in clause['hindi']:
                    fragment = part[1]
                    if not part[0] and any(map(lexical, fragment)):
                        require(len(part) == 3 and isinstance(part[2], str),
                                'Unlinked lexical Hindi: ' + ref)
                        match = re.fullmatch(r'Q:(\d+):(\d+):W:([1-9]\d*)', part[2])
                        require(match is not None, 'Invalid continued Arabic word: ' + ref)
                        surah, ayah, _ = map(int, match.groups())
                        require(ref == f'{surah}:{ayah + 1}', 'Continuation outside previous ayah: ' + ref)
                        actual.update({(ref, i): part[2] for i in range(offset, offset + len(fragment))
                                       if lexical(row['fullAyahEasy'][i])})
                        target_count += runs(fragment)
                    offset += len(fragment)
                offset += 1
        for case in cases:
            require(case['ref'] in REFS and case['reason'] and case['noteContains'],
                    'Each continuation needs a reviewed linguistic explanation')
            row = rows[case['ref']]
            start, end = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            require(any(case['noteContains'] in c['note'] for c in row['clauses']),
                    'Missing visible continuation note: ' + case['ref'])
            for i in range(start, end):
                if lexical(row['fullAyahEasy'][i]):
                    key = (case['ref'], i)
                    require(key not in expected, 'Overlapping continuation expectations')
                    expected[key] = case['continuedFrom']
        require(actual == expected, 'Wrong or unrecorded ' + label + ' continued-verb owner')
        totals.append(target_count)
    require(totals[0] == totals[1], 'Source/runtime continuation target count differs')
    return totals[0]


def verify_oracles(source, shipped, expanded, cases):
    for kind in ('literal', 'reverse', 'note', 'clause'):
        require(cases[kind], 'Missing independent ' + kind + ' cases')
    for label, rows in (('source', source), ('runtime', shipped)):
        for case in cases['literal']:
            require(case['ref'] in REFS, 'Literal outside Para 16')
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                start, end = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(start, end) if lexical(text[i]))
            actual = {i for start, end, _, owners in owned_ranges(row)
                      if case['word'] in owners for i in range(start, end) if lexical(text[i])}
            require(expected and actual == expected,
                    f"Wrong {label} complete highlight: {case['ref']} w{case['word']}")
        for case in cases['reverse']:
            require(case['ref'] in REFS, 'Reverse case outside Para 16')
            row = rows[case['ref']]
            require(any(case['anchor'] in ''.join(p[1] for p in c['hindi']) for c in row['clauses']),
                    'Reverse anchor crosses rendered clause boundary: ' + case['ref'])
            start, end = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            covered = 0
            for left, right, primary, _ in owned_ranges(row):
                for i in range(max(start, left), min(end, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        covered += 1
                        require(primary and primary[0] == case['word'],
                                f"Wrong {label} Hindi primary owner: {case['ref']} {case['text']}")
            require(covered, 'Reverse fixture has no letters')
    words = {(ref, int(word['id'][1:])): word for ref, row in expanded.items()
             for clause in row['clauses'] for word in clause['arTokens']}
    require(len(words) == 2747, 'Incomplete Para 16 Arabic card set')
    runtime_cards = {}
    for ref, row in shipped.items():
        for clause in row['clauses']:
            for first, last, context, note, base in clause['links']:
                for number in range(first, last + 1):
                    runtime_cards[ref, number] = clause.get('wordMeanings', {}).get(
                        str(number), {'baseMeaning': base, 'contextMeaning': context, 'teacherNote': note})
    require(set(words) == set(runtime_cards), 'Source/export/runtime card scope differs')
    for key, word in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(word[field].strip() and runtime_cards[key][field] == word[field],
                    f'Missing or mismatched {field}: {key}')
        require(word.get('baseMeaningScope') != 'aligned_phrase'
                and word.get('meaningScope') != 'aligned_phrase', 'Phrase meaning on a member: ' + str(key))
    for case in cases['note']:
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f"Wrong base: {case['ref']} w{case['word']}")
        require(word['contextMeaning'] == case['context'], f"Wrong context: {case['ref']} w{case['word']}")
        require(case['noteContains'] and case['noteContains'] in word['teacherNote'],
                f"Missing explanation: {case['ref']} w{case['word']}")
    for case in cases['clause']:
        for label, rows in (('runtime', shipped), ('expanded', expanded)):
            ranges = [[c['links'][0][0], c['links'][-1][1]] if label == 'runtime'
                      else [c['startWord'], c['endWord']] for c in rows[case['ref']]['clauses']]
            require(ranges == case['ranges'], 'Wrong ' + label + ' clause boundaries: ' + case['ref'])
        for label, rows in (('source', source), ('runtime', shipped)):
            for expected in case['noteCases']:
                # The compiler may refine a larger authored clause into several
                # displayed clauses. Its note must survive in the exact rendered
                # range and must originate in the containing authored clause.
                match = [c for c in rows[case['ref']]['clauses']
                         if ((c['links'][0][0] <= expected['start']
                              and c['links'][-1][1] >= expected['end']) if label == 'source'
                             else (c['links'][0][0], c['links'][-1][1])
                             == (expected['start'], expected['end']))]
                require(len(match) == 1 and expected['contains'] in match[0]['note'],
                        'Missing visible clause explanation: ' + case['ref'])
    return {kind + 'Cases': len(value) for kind, value in cases.items()}


def verify_readings(source, changed, scope, directory=HERE):
    ledger = json.loads((directory / 'reading-ledger.json').read_text())
    require([r['ref'] for r in ledger] == REFS, 'Every Para 16 ayah needs an actual reading record')
    receipts = {}
    for path, digest in scope['readingReceiptSha256'].items():
        raw = (directory / path).read_bytes()
        require(sha(raw) == digest, 'Reading receipt identity changed: ' + path)
        receipts[path] = json.loads(raw)
    for entry in ledger:
        ref = entry['ref']
        digest = row_sha(source[ref])
        require(entry['finalSourceRowSha256'] == digest, 'Row changed after reading: ' + ref)
        actual_readers = []
        for kind in ('firstReading', 'independentCorrectionReview'):
            if kind not in entry:
                require(kind != 'firstReading' and ref not in changed,
                        'Changed row lacks independent correction review: ' + ref)
                continue
            record = entry[kind]
            receipt = receipts[record['receipt']]
            require(receipt['reviewer'] == record['reader'], 'Reader identity differs: ' + ref)
            matches = [r for r in receipt['rows'] if r['ref'] == ref]
            require(len(matches) == 1 and matches[0]['notes'], 'Missing verse-specific reading: ' + ref)
            require(matches[0]['finalSourceRowSha256'] == digest, 'Stale reading receipt: ' + ref)
            actual_readers.append(receipt['reviewer'])
        require(len(actual_readers) == len(set(actual_readers)), 'Self-review labeled independent: ' + ref)


def verify_quotation_continuity(layers, cases):
    require(len(cases) == 6, 'Expected six independently read continuing speeches')
    for label, rows in layers.items():
        for case in cases:
            first, last = REFS.index(case['firstRef']), REFS.index(case['lastRef'])
            require(first < last and case['reason'], 'A continuing speech needs a range and explanation')
            refs = REFS[first:last + 1]
            texts = [rows[ref]['fullAyahEasy'] for ref in refs]
            require(case['openingAnchor'] in texts[0] and texts[-1].endswith(case['closingTail']),
                    'Missing ' + label + ' quotation boundary: ' + case['firstRef'])
            speech = ' '.join(texts)
            require(speech.count('“') == speech.count('”') == 1
                    and all('”' not in text for text in texts[:-1]),
                    'Interrupted ' + label + ' continuing quotation: ' + case['firstRef'])
    return len(cases)


def verify_original_identity(original_inputs=None):
    """Authenticate the unchanged Para 16 publication against its committed bytes.

The combined gate authenticates every live file before supplying these original
identity inputs. Semantic and reading checks below continue to use live content.
"""
    original_inputs = original_inputs or {}

    def original_input(path):
        return original_inputs[path] if path in original_inputs else (ROOT / path).read_bytes()

    raw = (HERE / 'baseline.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned baseline archive changed')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE, 'Wrong baseline commit')
    identity_raw = (HERE / 'baseline-identity.json').read_bytes()
    require(sha(identity_raw) == IDENTITY_SHA256, 'Pinned baseline identity changed')
    identity = json.loads(identity_raw)
    require(identity['baseCommit'] == BASELINE and identity['baselineArchiveSha256'] == ARCHIVE_SHA256,
            'Wrong baseline identity')
    from para16_publication import TRANSITIONS
    require(set(TRANSITIONS) == set(archive['files']), 'Unexpected publication transition scope')
    changed = {}
    for path, (before_digest, after_digest) in TRANSITIONS.items():
        before, after = archive['files'][path].encode(), original_input(path)
        require(sha(before) == before_digest and sha(after) == after_digest,
                'Wrong exact publication transition: ' + path)
        if path in CONTENT_FILES:
            changed[path] = verify_scope(before, after, path)
    for path, expected in identity['fileSha256'].items():
        if path not in TRANSITIONS:
            require(sha(original_input(path)) == expected, 'Preserved input changed: ' + path)
    methods = re.findall(r'@Test\s+public void (\w+)\(',
                         original_input('docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').decode())
    require(len(methods) == len(set(methods)) == 169
            and set(methods) == set(identity['baselineNativeMethods']) | ADDED_METHODS,
            'Every previous native method plus exactly four new methods must remain')
    return changed


def main():
    check_runtime_pack(ROOT)
    from para15_rereview_integration import verified_publication
    integrated = verified_publication(ROOT)
    changed = verify_original_identity(integrated['para16Inputs'])
    methods = re.findall(r'@Test\s+public void (\w+)\(',
                         (ROOT / 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text())
    require(len(methods) == len(set(methods)) == 173 and methods == integrated['nativeMethods'],
            'Exact live union of all prior methods and both sibling additions')
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    for surah in (18, 19, 20):
        for kind, path in (
            ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
            ('expanded', f'data/easy-hindi/{surah:03}.json'),
            ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
        ):
            selected[kind].update({ref: row for ref, row in rows_by_ref((ROOT / path).read_bytes(), path).items()
                                   if ref in REFS})
    require(all(list(rows) == REFS for rows in selected.values()), 'Complete ordered Para 16 rows required')
    canonical = canonical_words(ROOT)
    require(sum(len(canonical[ref]) for ref in REFS) == 2747, 'Canonical Para 16 word count')
    scope = json.loads((HERE / 'scope.json').read_text())
    clauses = [c for row in selected['runtime'].values() for c in row['clauses']]
    targets = sum(runs(p[1]) for c in clauses for p in c['hindi'] if p[0])
    require(targets == scope['hindiBodyTargetsPerWidthAndLayout'], 'Hindi target count differs')
    require(len(clauses) == scope['runtimeClauses'], 'Runtime clause count differs')
    continued = verify_continuations(selected['source'], selected['runtime'],
                                    json.loads((HERE / 'continuation-cases.json').read_text()))
    require(continued == scope['continuedHindiTargetsPerWidthAndLayout'], 'Continuation target count differs')
    cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
             for kind in ('literal', 'reverse', 'note', 'clause')}
    counts = verify_oracles(selected['source'], selected['runtime'], selected['expanded'], cases)
    counts['quotationCases'] = verify_quotation_continuity(
        selected, json.loads((HERE / 'quotation-cases.json').read_text()))
    changed_refs = set().union(*(set(refs) for path, refs in changed.items()
                                if path.startswith('source-vault/')))
    require(sorted(changed_refs, key=REFS.index) == scope['changedSourceRefs'], 'Changed source inventory differs')
    verify_readings(selected['source'], changed_refs, scope)
    print(json.dumps({'ayahs': 269, 'arabicBodyWords': 2747, 'openingWords': 8,
                      'hindiBodyTargetsPerWidthAndLayout': targets,
                      'hindiOpeningTargetsPerWidthAndLayout': 24,
                      'continuedHindiTargetsPerWidthAndLayout': continued,
                      'runtimeClauses': len(clauses), 'changedAyahs': len(changed_refs),
                      'unlinkedHindiLexicalFragments': 0, 'nativeMethods': len(methods),
                      'automatedSemanticReadingUsed': False, **counts}, indent=2))


if __name__ == '__main__':
    main()
