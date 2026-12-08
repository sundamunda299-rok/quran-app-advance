#!/usr/bin/env python3
"""Verify the reviewed Para 2 bytes and independently authored expectations.

This checks structure, exact semantic regression fixtures and reading identities;
it does not manufacture a semantic reading or scholarly certification.
"""
import hashlib
import importlib.util
import itertools
import json
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import check_runtime_pack


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for yes, _ in itertools.groupby(text, lexical) if yes)


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1, f'Missing/ambiguous independent anchor: {anchor}')
    require(anchor.count(fragment) == 1, f'Missing/ambiguous independent fragment: {fragment} in {anchor}')
    start = text.index(anchor) + anchor.index(fragment)
    return start, start + len(fragment)


def check_reading_identity(entry, row, kind):
    provenance = entry[kind]
    receipt = json.loads((HERE / provenance['receipt']).read_text())
    reviewer = receipt['reviewer']
    if reviewer == 'independent reader_build agent':
        reviewer = 'reader_build'
    label = 'firstReader' if kind == 'firstReading' else 'independentReader'
    require(reviewer == entry[label], f'Reader label differs from original receipt: {row["ref"]}')
    read_row = next(r for r in receipt[provenance['ledgerKey']] if r['ref'] == row['ref'])
    require(read_row[provenance['digestKey']] == provenance['originalDigest'],
            f'Original reading receipt changed: {row["ref"]} {kind}')
    options = {'ensure_ascii': False, 'sort_keys': provenance['sortKeys']}
    if provenance['compact']:
        options['separators'] = (',', ':')
    require(sha(json.dumps(row, **options).encode()) == provenance['originalDigest'],
            f'Final row differs from actually read identity: {row["ref"]} {kind}')
    return reviewer


def owned_ranges(row):
    offset = 0
    for clause in row['clauses']:
        groups = {link[0]: tuple(range(link[0], link[1] + 1))
                  for link in clause['links']}
        for part in clause['hindi']:
            primary, fragment = part[:2]
            owners = [primary] + (part[2] if len(part) == 3 else [])
            words = set(itertools.chain.from_iterable(groups.get(o, ()) for o in owners))
            yield offset, offset + len(fragment), groups.get(primary, ()), words, fragment
            offset += len(fragment)
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), f"Bad layout offsets: {row['ref']}")


def main():
    check_runtime_pack(ROOT)
    # A later, independently recorded Para 11 audit changes only its own rows.
    # Keep this audit's original whole-file pins and reading receipts intact.
    overlay_path = ROOT / 'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/retained_identity.py'
    overlay_spec = importlib.util.spec_from_file_location('para_eleven_retained_identity', overlay_path)
    overlay = importlib.util.module_from_spec(overlay_spec)
    overlay_spec.loader.exec_module(overlay)
    retained_inputs = overlay.verified_baseline_inputs(ROOT)
    successor_path = HERE.parent / 'juz-12-deep-review-2026-12-08/retained_identity.py'
    successor_spec = importlib.util.spec_from_file_location('para12_retained_identity', successor_path)
    successor = importlib.util.module_from_spec(successor_spec)
    successor_spec.loader.exec_module(successor)
    para12_inputs = successor.verified_baseline_inputs(ROOT)
    para13_path = HERE.parent / 'juz-13-deep-review-2026-12-08/retained_identity.py'
    para13_spec = importlib.util.spec_from_file_location('para13_retained_identity', para13_path)
    para13 = importlib.util.module_from_spec(para13_spec)
    para13_spec.loader.exec_module(para13)
    para13_inputs = para13.verified_baseline_inputs(ROOT)

    def historical_input(path):
        return retained_inputs.get(path, para12_inputs.get(path, para13_inputs.get(path, (ROOT / path).read_bytes())))

    scope = json.loads((HERE / 'scope.json').read_text())
    upstream_receipt = scope['upstreamPreservationReceipt']
    require(sha((HERE / upstream_receipt['path']).read_bytes()) == upstream_receipt['sha256'],
            'Concurrent upstream preservation receipt changed')
    # Para 13 advanced three surahs and the two shared manifests after this
    # audit. Keep the original receipt and pin each replacement byte-for-byte.
    followup = json.loads((HERE / 'para13-followup.json').read_text())
    allowed = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
    for surah in ('012', '013', '014'):
        allowed.update({f'source-vault/easy-hindi/surah-{surah}.json',
                        f'data/easy-hindi/{surah}.json', f'app/src/main/assets/easy-hindi/{surah}.json'})
    require(set(followup) == allowed, 'Unexpected Para 13 follow-up scope')

    para14 = json.loads((HERE / 'para14-followup.json').read_text())
    shared = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
    para14_paths = shared | {'tools/build_easy_hindi.py'}
    for surah in ('015', '016'):
        para14_paths.update({f'source-vault/easy-hindi/surah-{surah}.json',
                             f'data/easy-hindi/{surah}.json',
                             f'app/src/main/assets/easy-hindi/{surah}.json'})
    require(set(para14) == para14_paths, 'Unexpected Para 14 follow-up scope')

    para5 = json.loads((HERE / 'para5-context-followup.json').read_text())
    para5_paths = {'source-vault/easy-hindi/surah-004.json', 'data/easy-hindi/004.json',
                   'app/src/main/assets/easy-hindi/004.json', 'tools/validate_easy_hindi.py'}
    require(set(para5) == para5_paths, 'Unexpected Para 5 follow-up scope')

    def expected_file(path, original):
        expected = original
        for delta in (followup, para14, para5):
            if path in delta:
                require(delta[path]['before'] == expected, f'Follow-up baseline mismatch: {path}')
                expected = delta[path]['after']
        # The exact Para 11 transition authenticates combined metadata before
        # returning original bytes for this historical whole-file check. Both
        # upstream follow-up chains are still checked against their predecessors.
        if path in retained_inputs:
            return original
        if path in para12_inputs or path in para13_inputs:
            return expected
        return successor.published_digest(path, expected)

    for path, digest in scope['finalFileSha256'].items():
        require(sha(historical_input(path)) == expected_file(path, digest), f'Changed reviewed input: {path}')
    for path, digest in scope['preservedSourceSha256'].items():
        require(sha((ROOT / path).read_bytes()) == digest, f'Canonical/reference source changed: {path}')
    for path, digest in scope['unchangedFileSha256'].items():
        require(sha(historical_input(path)) == expected_file(path, digest), f'Out-of-scope file changed: {path}')
    for path, digest in scope['reviewReceiptSha256'].items():
        require(sha((HERE / path).read_bytes()) == digest, f'Original review receipt changed: {path}')
    source = json.loads((ROOT / 'source-vault/easy-hindi/surah-002.json').read_text())
    expanded = json.loads((ROOT / 'data/easy-hindi/002.json').read_text())
    selected = {r['ref']: r for r in source if 142 <= int(r['ref'].split(':')[1]) <= 252}
    require(list(selected) == [f'2:{n}' for n in range(142, 253)], 'Para 2 coverage/order changed')
    outside = [r for r in source if r['ref'] not in selected]
    require(row_sha(outside) == scope['sourceOutsideParaSha256'], 'Out-of-scope Baqarah source changed')
    outside_expanded = [r for r in expanded if r['ref'] not in selected]
    require(row_sha(outside_expanded) == scope['expandedOutsideParaSha256'],
            'Out-of-scope Baqarah export changed')
    words = {(r['ref'], int(w['id'][1:])): w for r in expanded if r['ref'] in selected
             for c in r['clauses'] for w in c['arTokens']}
    require(len(words) == 2579, 'Canonical Arabic word count changed')
    for key, word in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(word[field].strip(), f'Missing {field}: {key}')
        require(word.get('baseMeaningScope') != 'aligned_phrase', f'Phrase base on member: {key}')
        require(word.get('meaningScope') != 'aligned_phrase', f'Phrase context on member: {key}')
    runtime = json.loads((ROOT / 'app/src/main/assets/easy-hindi/002.json').read_text())
    outside_runtime = {n: r for n, r in runtime['verses'].items()
                       if not 142 <= int(n) <= 252}
    require(row_sha(outside_runtime) == scope['runtimeOutsideParaSha256'],
            'Out-of-scope Baqarah runtime changed')
    shipped = {f'2:{n}': dict(runtime['verses'][str(n)], ref=f'2:{n}')
               for n in range(142, 253)}
    clauses = [c for n in range(142, 253) for c in runtime['verses'][str(n)]['clauses']]
    targets = sum(runs(p[1]) for c in clauses for p in c['hindi'] if p[0])
    require(targets == scope['hindiLexicalTargetsPerLayout'], 'Hindi traversal target count changed')
    require(len(clauses) == scope['runtimeClauses'], 'Runtime clause count changed')
    for c in clauses:
        for p in c['hindi']:
            require(p[0] or not any(map(lexical, p[1])), f'Unlinked Hindi lexical fragment: {p[1]}')

    # The reviewed vocatives and dependent exception must stay with their clauses.
    for ref, first, last in [('2:200', 11, 18), ('2:201', 1, 14),
                             ('2:235', 14, 26), ('2:250', 1, 15)]:
        row = selected[ref]
        require(any(c['startWord'] == first and c['endWord'] == last
                    and c.get('keepTogether') is True for c in row['clauses']),
                f'Authored continuous clause missing: {ref} {first}–{last}')
        effective = next(r for r in expanded if r['ref'] == ref)
        require(any(c['startWord'] == first and c['endWord'] == last for c in effective['clauses']),
                f'Continuous clause split in output: {ref} {first}–{last}')

    literals = json.loads((HERE / 'literal-cases.json').read_text())
    reverse = json.loads((HERE / 'reverse-cases.json').read_text())
    notes = json.loads((HERE / 'note-cases.json').read_text())
    for layer, rows in [('authored', selected), ('shipped', shipped)]:
        for case in literals:
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                start, end = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(start, end) if lexical(text[i]))
            actual = {i for start, end, _, owners, _ in owned_ranges(row)
                      if case['word'] in owners for i in range(start, end) if lexical(text[i])}
            require(expected == actual,
                    f"Wrong {layer} full literal selection: {case['ref']} w{case['word']}")
        for case in reverse:
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            start, end = locate(text, case['anchor'], case['text'])
            covered = 0
            for left, right, primary, _, _ in owned_ranges(row):
                for i in range(max(start, left), min(end, right)):
                    if lexical(text[i]):
                        covered += 1
                        require(primary and primary[0] == case['word'],
                                f"Wrong {layer} reverse owner: {case['ref']} {case['text']}")
            require(covered > 0, 'Empty reverse fixture')
    for case in notes:
        word = words[case['ref'], case['word']]
        require(word['baseMeaning'] == case['base'], f"Wrong base: {case['ref']} w{case['word']}")
        require(word['contextMeaning'] == case['context'], f"Wrong context: {case['ref']} w{case['word']}")
        require(case['noteContains'] in word['teacherNote'], f"Missing note: {case['ref']} w{case['word']}")

    ledger = json.loads((HERE / 'reading-ledger.json').read_text())
    require([r['ref'] for r in ledger] == list(selected), 'Reading coverage not complete')
    for entry in ledger:
        require(entry['firstReader'] != entry['independentReader'], 'Self-review labeled independent')
        require(row_sha(selected[entry['ref']]) == entry['finalSourceRowSha256'],
                f"Changed row after reading: {entry['ref']}")
        require(entry['independentFinalRowSha256'] == entry['finalSourceRowSha256'],
                f"Independent final reading is stale: {entry['ref']}")
        first = check_reading_identity(entry, selected[entry['ref']], 'firstReading')
        second = check_reading_identity(entry, selected[entry['ref']], 'independentReading')
        require(first != second, f'Both readings came from one reviewer: {entry["ref"]}')
    print(json.dumps({'ayahs': 111, 'arabicWords': 2579, 'runtimeClauses': len(clauses),
                      'hindiTargetsPerWidthAndLayout': targets, 'unlinkedHindiLexicalFragments': 0,
                      'literalCases': len(literals), 'reverseCases': len(reverse),
                      'wordCardCases': len(notes), 'distinctReadersPerAyah': 2,
                      'automatedSemanticReadingUsed': False}, indent=2))


if __name__ == '__main__':
    main()
