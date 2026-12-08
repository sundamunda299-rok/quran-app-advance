#!/usr/bin/env python3
"""Verify Para 18 authored readings, exact word ownership and publication boundaries.

The linguistic reading is recorded by the reviewers. These checks validate its
identities and concrete expectations; they do not manufacture semantic approval.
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
from para18_publication import ADDED_METHODS, TRANSITIONS
from para18_29_publication import (historical_inputs as integration_predecessors,
    published_digest as integration_digest, published_identity as integration_identity,
    validate_publication as validate_integration)
from para29_publication import CURRENT_ADDED_METHODS as PARA29_ADDED_METHODS

BASELINE = 'f13af502fe8d548843f4d1f4b8dbe600d68237b4'
BASELINE_TREE = '954d49e145d122ee9b1c875ec2ad08bf2934e79e'
ARCHIVE_SHA256 = '042acd63a57b6344b6587455e34420843970e4a3ec2f84487de7f633c6ba4790'
IDENTITY_SHA256 = 'd40dc51e5edb7d9e872ef3555007d185601d09d4619c5109c16101d721a4eb9b'
REFS = ([f'23:{n}' for n in range(1, 119)]
        + [f'24:{n}' for n in range(1, 65)]
        + [f'25:{n}' for n in range(1, 21)])
CONTENT_FILES = {
    f'{directory}/{prefix}{surah:03}.json'
    for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                              ('data/easy-hindi', ''),
                              ('app/src/main/assets/easy-hindi', ''))
    for surah in (23, 24, 25)
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def tree_sha(files):
    """Reconstruct the accepted Git tree without requiring Git at verification."""
    tree = {}
    for path, entry in files.items():
        parts = Path(path).parts
        require(parts and not Path(path).is_absolute() and '..' not in parts,
                'Unsafe baseline path')
        require(entry['mode'] in ('100644', '100755'), 'Unexpected baseline mode')
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        require(parts[-1] not in node, 'Duplicate baseline path')
        node[parts[-1]] = (entry['mode'], entry['gitBlob'])

    def digest(node):
        entries = []
        for name, child in node.items():
            if isinstance(child, dict):
                entries.append((name + '/', b'40000 ' + name.encode() + b'\0'
                                + bytes.fromhex(digest(child))))
            else:
                mode, blob = child
                entries.append((name, mode.encode() + b' ' + name.encode() + b'\0'
                                + bytes.fromhex(blob)))
        raw = b''.join(value for _, value in sorted(entries))
        return hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    return digest(tree)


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
        require(data['format'] == 2 and data['surah'] in (23, 24, 25),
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
    require(all(ref in REFS for ref in changed), 'Outside-Para-18 row changed: ' + path)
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
            require(case['ref'] in REFS, 'Literal outside Para 18')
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
            require(case['ref'] in REFS, 'Reverse case outside Para 18')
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
    require(len(words) == 2641, 'Incomplete Para 18 Arabic card set')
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
    require([r['ref'] for r in ledger] == REFS, 'Every Para 18 ayah needs an actual reading record')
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
    require(cases, 'Expected independently reviewed speech boundaries')
    for label, rows in layers.items():
        for case in cases:
            first, last = REFS.index(case['firstRef']), REFS.index(case['lastRef'])
            require(first <= last and case['reason'], 'A speech needs an ordered range and explanation')
            refs = REFS[first:last + 1]
            texts = [rows[ref]['fullAyahEasy'] for ref in refs]
            require(texts[0].count(case['openingAnchor']) == 1
                    and texts[-1].count(case['closingTail']) == 1,
                    'Missing ' + label + ' quotation boundary: ' + case['firstRef'])
            opening = texts[0].index(case['openingAnchor'])
            closing = texts[-1].index(case['closingTail']) + len(case['closingTail'])
            if case.get('closingAtAyahEnd', True):
                require(closing == len(texts[-1]), 'Quotation must close at ayah end: ' + case['lastRef'])
            else:
                require(case.get('followingAnchor')
                        and texts[-1][closing:].lstrip().startswith(case['followingAnchor']),
                        'Wrong text after embedded quotation: ' + case['lastRef'])
            speech = (texts[0][opening:closing] if first == last else
                      ' '.join([texts[0][opening:]] + texts[1:-1] + [texts[-1][:closing]]))
            require(speech.count('“') == speech.count('”') == 1
                    and all('”' not in text for text in texts[:-1]),
                    'Interrupted ' + label + ' continuing quotation: ' + case['firstRef'])
    return len(cases)


def verify_word_links(rows, canonical):
    """Reject multiword Arabic selection and unexplained/unowned Hindi text."""
    shared = []
    for ref, row in rows.items():
        links = [link for clause in row['clauses'] for link in clause['links']]
        require([(link[0], link[1]) for link in links]
                == [(n, n) for n in range(1, len(canonical[ref]) + 1)],
                'Every Arabic word needs its own link: ' + ref)
        offset = 0
        for clause in row['clauses']:
            for part in clause['hindi']:
                owner, fragment = part[:2]
                if any(map(lexical, fragment)):
                    require(owner or (len(part) == 3 and isinstance(part[2], str)),
                            'Unlinked Hindi lexical fragment: ' + ref)
                    if owner and len(part) == 3:
                        shared.append({'ref': ref, 'start': offset, 'text': fragment,
                                       'primaryWord': owner, 'sharedWords': part[2]})
                offset += len(fragment)
            offset += 1
        require(offset - 1 == len(row['fullAyahEasy']), 'Hindi reconstruction differs: ' + ref)
    return shared


def verify_legacy_case_scope(before, after):
    original, current = json.loads(before), json.loads(after)
    require(len(original) == len(current), 'A historical literal case was removed or added')
    for old, new in zip(original, current):
        require((old['ref'], old['word']) == (new['ref'], new['word']),
                'Historical literal case identity/order changed')
        require(old == new or old['ref'] in REFS,
                'Historical case outside Para 18 changed: ' + old['ref'])


def authenticate_publication(repo=ROOT):
    """Check the live successor before any retained review can be replayed.

    All accepted-main files, including Para16, Para22 and Para30 content, fixtures,
    reading receipts and verifiers, are authenticated against its fixed Git
    tree. The original18 transitions and the exact recorded Para29 integration
    successors are authenticated separately; both predecessor archives remain
    immutable and the original accepted-main replay is reconstructed exactly.
    """
    repo = Path(repo)
    directory = repo / HERE.relative_to(ROOT)
    for name, expected in (
            ('baseline-7c424a.json.gz',
             '6640bd305c75174c68181d1fe9011893c89663fe84abba2ad4fb84ca5aa0e40b'),
            ('baseline-7c424a-identity.json',
             '2b2563128283f5e315f0464709521c8ba0c603ca1bfd8055790dff28f7f7e57f'),
            ('baseline-3dd322.json.gz',
             '9194ff82884d9939818868ac21c622965308419a5d8a69db90ec11a4a25b40b2'),
            ('baseline-3dd322-identity.json',
             'a32f0569751e61fbf7726e2571c5487f13e26bdee8b8252f787591f5bda304a2'),
            ('baseline-452e5d3.json.gz',
             '23ab11eb7bd9033438cb1b8f832d6d7ea3ba4662d83352b2347cc2c81521b2e0'),
            ('baseline-452e5d3-identity.json',
             '3b7033e28855de2cade0747f073e06d7936fb567ec307732a30c20d7655dc007'),
            ('baseline-da72868.json.gz',
             '6c9a6bd53e8cfa96e4dcefd708cb69599539f28347facf9c21c58e3635032895'),
            ('baseline-da72868-identity.json',
             'ca24c122d094a75a19bb61485b2e4f856218d45a4373147f5e29dc0a0788afc3'),
            ('baseline-f977b4f.json.gz',
             'd8253e98db1eda778b652e3fe8414ebfe47168acc320ff98adc0372968138729'),
            ('baseline-f977b4f-identity.json',
             'e85d922a0b0ecee2941bafeee30c27591cab85befb05c57855a804b9d599b512')):
        require(sha((directory / name).read_bytes()) == expected,
                'Retained earlier publication evidence changed: ' + name)
    raw = (directory / 'baseline.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned baseline archive changed')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE and archive['baseTree'] == BASELINE_TREE,
            'Wrong baseline commit or tree')
    raw_identity = (directory / 'baseline-identity.json').read_bytes()
    require(sha(raw_identity) == IDENTITY_SHA256, 'Pinned baseline identity changed')
    identity = json.loads(raw_identity)
    require(identity['baseCommit'] == BASELINE
            and identity['baseTree'] == BASELINE_TREE
            and identity['baselineArchiveSha256'] == ARCHIVE_SHA256, 'Wrong baseline identity')
    require(tree_sha(identity['files']) == BASELINE_TREE,
            'Baseline identity differs from the fixed accepted Git tree')
    require(identity['fileSha256'] == {path: entry['sha256']
                                      for path, entry in identity['files'].items()},
            'Baseline hash inventories disagree')
    require(set(TRANSITIONS) == set(archive['files']), 'Unexpected publication transition scope')
    restored = {}
    for path, (before_digest, after_digest) in TRANSITIONS.items():
        before, after = archive['files'][path].encode(), (repo / path).read_bytes()
        entry = identity['files'][path]
        require(sha(before) == before_digest == entry['sha256']
                and git_blob(before) == entry['gitBlob']
                and sha(after) == integration_digest(path, after_digest),
                'Wrong exact publication transition: ' + path)
        restored[path] = before
        if path in CONTENT_FILES:
            verify_scope(before, after, path)
        if path.endswith('juz-17-20-literal-cases.json'):
            verify_legacy_case_scope(before, after)
    for path, entry in identity['files'].items():
        actual = repo / path
        require(actual.is_file() and not actual.is_symlink(),
                'Missing or redirected accepted-main input: ' + path)
        mode = '100755' if actual.stat().st_mode & 0o111 else '100644'
        require(mode == entry['mode'], 'Accepted-main file mode changed: ' + path)
        if path not in TRANSITIONS:
            raw = actual.read_bytes()
            require((sha(raw), git_blob(raw)) == integration_identity(path, entry['sha256'], entry['gitBlob']),
                    'Preserved input changed: ' + path)
    additional = integration_predecessors(repo)
    require(not restored.keys() & additional.keys(),
            'Integration cannot replace an original Para18 archive entry')
    for path, raw in additional.items():
        require(path in identity['files']
                and (sha(raw), git_blob(raw)) == (identity['files'][path]['sha256'], identity['files'][path]['gitBlob']),
                'Additional replay predecessor differs from accepted Git object: ' + path)
    restored |= additional
    native_path = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
    baseline_source = re.sub(r'/\*.*?\*/|//[^\n]*', '', restored[native_path].decode(), flags=re.S)
    baseline_methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', baseline_source)
    require(len(baseline_methods) == len(re.findall(r'@Test\b', baseline_source))
            == len(set(baseline_methods)) == 174
            and identity['baselineNativeMethods'] == baseline_methods,
            'Accepted native inventory differs from its authenticated Git object')
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', (repo / native_path).read_text(), flags=re.S)
    methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', source)
    require(len(methods) == len(re.findall(r'@Test\b', source)) == len(set(methods)) == 185
            and set(methods) == set(identity['baselineNativeMethods']) | ADDED_METHODS | PARA29_ADDED_METHODS,
            'All174 previous native methods, six Para18 additions and five Para29 additions must remain')
    validate_integration(repo)
    return identity, archive, restored


def main():
    check_runtime_pack(ROOT)
    identity, archive, restored = authenticate_publication()
    changed = {path: verify_scope(restored[path], (ROOT / path).read_bytes(), path)
               for path in CONTENT_FILES}
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    for surah in (23, 24, 25):
        for kind, path in (
                ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
                ('expanded', f'data/easy-hindi/{surah:03}.json'),
                ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json')):
            selected[kind].update((ref, row) for ref, row in
                                 rows_by_ref((ROOT / path).read_bytes(), path).items() if ref in REFS)
    require(all(list(rows) == REFS for rows in selected.values()), 'Complete ordered Para 18 rows required')
    canonical = canonical_words(ROOT)
    require(sum(len(canonical[ref]) for ref in REFS) == 2641, 'Canonical Para 18 word count')
    shared_source = verify_word_links(selected['source'], canonical)
    shared_runtime = verify_word_links(selected['runtime'], canonical)
    require(shared_source == shared_runtime, 'Shared Hindi grammar differs in the shipped reader')
    expected_shared = json.loads((HERE / 'shared-cases.json').read_text())
    require(all(entry.get('reason') for entry in expected_shared), 'Shared Hindi needs a reviewed explanation')
    require(shared_source == [{key: entry[key] for key in ('ref', 'start', 'text', 'primaryWord', 'sharedWords')}
                              for entry in expected_shared], 'Unrecorded shared Hindi ownership')
    scope = json.loads((HERE / 'scope.json').read_text())
    clauses = [clause for row in selected['runtime'].values() for clause in row['clauses']]
    targets = sum(runs(part[1]) for clause in clauses for part in clause['hindi'] if part[0])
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
    changed_refs = set().union(*(set(refs) for path, refs in changed.items() if path.startswith('source-vault/')))
    require(sorted(changed_refs, key=REFS.index) == scope['changedSourceRefs'], 'Changed source inventory differs')
    verify_readings(selected['source'], changed_refs, scope)
    print(json.dumps({'ayahs': 202, 'arabicBodyWords': 2641, 'openingWords': 12,
                      'hindiBodyTargetsPerWidthAndLayout': targets,
                      'hindiOpeningTargetsPerWidthAndLayout': 36,
                      'continuedHindiTargetsPerWidthAndLayout': continued,
                      'runtimeClauses': len(clauses), 'changedAyahs': len(changed_refs),
                      'sharedHindiFragments': len(shared_source),
                      'unlinkedHindiLexicalFragments': 0,
                      'nativeMethods': len(identity['baselineNativeMethods']) + len(ADDED_METHODS | PARA29_ADDED_METHODS),
                      'authenticatedAcceptedMainFiles': len(identity['files']),
                      'automatedSemanticReadingUsed': False, **counts}, indent=2))


if __name__ == '__main__':
    main()
