#!/usr/bin/env python3
"""Check Para 15's independent review fixtures against all live delivery layers.

This is a mechanical regression gate, not an automated semantic reading. Expected
Hindi strings and word identities come only from the reviewer's separate fixtures.
Reading receipts distinguish the complete baseline reads from final corrected rows.
"""
from __future__ import annotations
from collections import Counter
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
from validate_easy_hindi import canonical_words, check_row, check_runtime_pack
from para15_rereview_publication import BASELINE, baseline_inputs

REFS = [f'17:{number}' for number in range(1, 112)] + [f'18:{number}' for number in range(1, 75)]
NEUTRAL_TEXT = {
    '17:7': 'हमने उन्हें भेजा',
    '17:60': 'याद करो,',
    '17:87': 'इस पैगाम का बना रहना',
    '18:48': 'उनसे कहा जाएगा, “',
    '18:60': 'याद करो,',
}
FIELDS = ('baseMeaning', 'contextMeaning', 'teacherNote')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    return json.loads((HERE / name).read_text())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(1 for active, _ in itertools.groupby(text, lexical) if active)


def locate(text, anchor, fragment):
    require(isinstance(anchor, str) and anchor and text.count(anchor) == 1,
            'Missing or ambiguous independent anchor: ' + str(anchor))
    require(isinstance(fragment, str) and fragment and anchor.count(fragment) == 1,
            'Missing or ambiguous independent fragment: ' + str(fragment))
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def indexed(rows):
    result = {row['ref']: row for row in rows}
    require(len(result) == len(rows), 'Unique ayah coordinates')
    return result


def load_layers():
    layers = {'source': {}, 'runtime': {}, 'expanded': {}}
    for surah in (17, 18):
        layers['source'].update(indexed(json.loads((ROOT / f'source-vault/easy-hindi/surah-{surah:03}.json').read_text())))
        layers['expanded'].update(indexed(json.loads((ROOT / f'data/easy-hindi/{surah:03}.json').read_text())))
        compact = json.loads((ROOT / f'app/src/main/assets/easy-hindi/{surah:03}.json').read_text())
        require(compact['format'] == 2 and compact['surah'] == surah, 'Known runtime envelope')
        layers['runtime'].update({f'{surah}:{number}': {'ref': f'{surah}:{number}', **row}
                                  for number, row in compact['verses'].items()})
    return layers


def clause_parts(clause, layer):
    if layer != 'expanded':
        groups = {link[0]: tuple(range(link[0], link[1] + 1)) for link in clause['links']}
        for part in clause['hindi']:
            primary, text = part[:2]
            extra = part[2] if len(part) == 3 else None
            owners = set(groups.get(primary, ()))
            if isinstance(extra, list):
                owners.update(itertools.chain.from_iterable(groups[owner] for owner in extra))
            yield text, groups.get(primary, ()), frozenset(owners), extra if isinstance(extra, str) else None
    else:
        groups = {}
        for word in clause['arTokens']:
            groups.setdefault(word.get('groupId', word['id']), []).append(int(word['id'][1:]))
        for part in clause['hiTokens']:
            primary = tuple(groups.get(part['linkId'], ()))
            owners = set(primary)
            for alias in part.get('sharedLinkIds', []):
                owners.update(groups[alias])
            yield part['text'], primary, frozenset(owners), part.get('continuedFrom')


def spans(row, layer):
    offset = 0
    for index, clause in enumerate(row['clauses']):
        if index:
            offset += 1
        for text, primary, owners, continued in clause_parts(clause, layer):
            require(row['fullAyahEasy'][offset:offset + len(text)] == text,
                    f'Exact paragraph reconstruction: {layer} {row["ref"]}')
            yield {'left': offset, 'right': offset + len(text), 'text': text,
                   'primary': primary, 'owners': owners, 'continuedFrom': continued, 'clause': clause}
            offset += len(text)
    require(offset == len(row['fullAyahEasy']), f'Full Hindi coverage: {layer} {row["ref"]}')


def positions(row, layer):
    return {index: (part['primary'], part['owners'], part['continuedFrom'])
            for part in spans(row, layer) for index in range(part['left'], part['right'])
            if lexical(row['fullAyahEasy'][index])}


def clause_ranges(row, layer):
    return [[clause['links'][0][0], clause['links'][-1][1]] if layer == 'runtime'
            else [clause['startWord'], clause['endWord']] for clause in row['clauses']]


def verify_structure(layers, canonical, scope):
    require(scope['allowedGroups'] == [], 'The reviewed Para 15 edition requires individual Arabic links')
    require(len(REFS) == 185 and sum(len(canonical[ref]) for ref in REFS) == 2684,
            'Exact canonical Para 15 extent and body word count')
    counts = {}
    for layer, rows in layers.items():
        require(all(ref in rows for ref in REFS), 'Complete live Para 15 layer: ' + layer)
        local_runs = shared_fragments = clauses = 0
        for ref in REFS:
            row = rows[ref]
            if layer != 'runtime':
                check_row(row, canonical)
            require(row['fullAyahEasy'] == layers['source'][ref]['fullAyahEasy'],
                    f'Source paragraph preserved: {layer} {ref}')
            require(row['teacherSummary'] == layers['source'][ref]['teacherSummary'],
                    f'Source summary preserved: {layer} {ref}')
            expected_first = 1
            for first, last in clause_ranges(row, layer):
                require(first == expected_first and first <= last <= len(canonical[ref]),
                        f'Canonical clause partition: {layer} {ref}')
                expected_first = last + 1
            require(expected_first == len(canonical[ref]) + 1, f'No omitted final Arabic word: {layer} {ref}')
            clauses += len(row['clauses'])
            for clause in row['clauses']:
                if layer == 'expanded':
                    require(all('groupId' not in word and word.get('meaningScope') != 'aligned_phrase'
                                and word.get('baseMeaningScope') == 'word' for word in clause['arTokens']),
                            f'No neighbouring Arabic group in exported word cards: {ref}')
                else:
                    require(all(link[0] == link[1] for link in clause['links']),
                            f'Exactly one Arabic owner per link: {layer} {ref}')
            owners = set()
            for part in spans(row, layer):
                if not any(map(lexical, part['text'])):
                    continue
                if part['primary']:
                    require(len(part['primary']) == 1, f'Precise reverse owner: {layer} {ref}')
                    owners.update(part['owners'])
                    local_runs += runs(part['text'])
                    shared_fragments += len(part['owners']) > 1
                else:
                    require(not part['owners'], f'Unlinked text cannot acquire shared owners: {layer} {ref}')
            require(owners == set(range(1, len(canonical[ref]) + 1)),
                    f'Every Arabic word owns visible Hindi: {layer} {ref}')
            require(positions(row, layer) == positions(layers['source'][ref], 'source'),
                    f'Exact source/packaged character ownership: {layer} {ref}')
        counts[layer] = {'ayahs': 185, 'bodyWords': 2684, 'clauses': clauses,
                         'linkedHindiBodyTargets': local_runs, 'sharedHindiFragments': shared_fragments}
    return counts


def verify_completion_cases(layers, canonical, neutral, continued):
    require(len(neutral) == 5 and {case['ref']: case['text'].strip() for case in neutral} == NEUTRAL_TEXT,
            'Exactly the five reviewed neutral lexical regions')
    require(continued, 'Independent continuation expectations are present')
    for layer, rows in layers.items():
        expected, actual = Counter(), Counter()
        for continuation, cases in ((False, neutral), (True, continued)):
            for case in cases:
                ref = case['ref']
                require(ref in REFS, 'Completion fixture belongs to Para 15')
                row = rows[ref]
                fragment = case['text'].strip()
                first, last = locate(row['fullAyahEasy'], case['anchor'], fragment)
                require(any(map(lexical, fragment)), 'A completion contains Hindi meaning characters')
                require(any(case['anchor'] in ''.join(part[0] for part in clause_parts(clause, layer))
                            for clause in row['clauses']), 'Completion anchor stays within a rendered clause: ' + ref)
                target = case.get('continuedFrom') if continuation else None
                if continuation:
                    match = re.fullmatch(r'Q:([1-9]\d*):([1-9]\d*):W:([1-9]\d*)', target or '')
                    require(match is not None, 'Exact continuation word ID')
                    surah, ayah, word = map(int, match.groups())
                    current_surah, current_ayah = map(int, ref.split(':'))
                    require(surah == current_surah and ayah < current_ayah
                            and f'{surah}:{ayah}' in canonical and word <= len(canonical[f'{surah}:{ayah}']),
                            'Continuation identifies a canonical earlier same-surah word: ' + ref)
                else:
                    require(case['kind'] == 'lexical' and case['noteContains'], 'Explicit neutral reason: ' + ref)
                matches = [part for part in spans(row, layer)
                           if part['text'].strip() == fragment
                           and part['left'] + len(part['text']) - len(part['text'].lstrip()) == first
                           and part['right'] - len(part['text']) + len(part['text'].rstrip()) == last]
                require(len(matches) == 1, f'Exactly one complete reviewed completion segment: {layer} {ref}')
                part = matches[0]
                require(not part['primary'] and not part['owners'] and part['continuedFrom'] == target,
                        f'Exact completion action without a wrong local owner: {layer} {ref}')
                if not continuation and layer != 'expanded':
                    require(case['noteContains'] in part['clause']['note'], f'Neutral grammatical explanation: {layer} {ref}')
                expected[ref, first, last, target] += 1
        for ref in REFS:
            for part in spans(rows[ref], layer):
                if part['primary'] or not any(map(lexical, part['text'])):
                    continue
                first = part['left'] + len(part['text']) - len(part['text'].lstrip())
                last = part['right'] - len(part['text']) + len(part['text'].rstrip())
                actual[ref, first, last, part['continuedFrom']] += 1
        require(actual == expected, f'No unreviewed or missing lexical source completion: {layer}')
    return {'neutralRegions': len(neutral), 'neutralLexicalRuns': sum(runs(case['text']) for case in neutral),
            'continuationRegions': len(continued), 'continuedLexicalRuns': sum(runs(case['text']) for case in continued)}


def verify_literals_and_reverse(layers, literals, reverse, canonical):
    require(literals and reverse, 'Independent forward and reverse expectations are present')
    require(len({(case['ref'], case['word']) for case in literals}) == len(literals), 'Unique complete forward selections')
    require(len({(case['ref'], case['anchor'], case['text']) for case in reverse}) == len(reverse), 'Unique reverse target fixtures')
    for layer, rows in layers.items():
        for case in literals:
            ref, word = case['ref'], case['word']
            require(ref in REFS and type(word) is int and 1 <= word <= len(canonical[ref]), 'Canonical forward fixture identity')
            text = rows[ref]['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(index for index in range(first, last) if lexical(text[index]))
            actual = {index for index, (_, owners, _) in positions(rows[ref], layer).items() if word in owners}
            require(expected and actual == expected, f'Wrong independent {layer} selection: {ref} w{word}')
        for case in reverse:
            ref, word = case['ref'], case['word']
            require(ref in REFS and type(word) is int and 1 <= word <= len(canonical[ref]), 'Canonical reverse fixture identity')
            row = rows[ref]
            require(any(case['anchor'] in ''.join(part[0] for part in clause_parts(clause, layer))
                        for clause in row['clauses']), 'Reverse anchor stays within a rendered clause: ' + ref)
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            covered = [primary for index, (primary, _, _) in positions(row, layer).items() if first <= index < last]
            require(covered and all(primary == (word,) for primary in covered),
                    f'Wrong independent {layer} primary reverse owner: {ref} {case["text"]}')
    return {'literalCases': len(literals), 'reverseCases': len(reverse)}


def verify_cards(layers, canonical, cases):
    require(cases and len({(case['ref'], case['word']) for case in cases}) == len(cases), 'Unique independent word-card expectations')
    runtime, expanded = {}, {}
    for ref in REFS:
        for clause in layers['runtime'][ref]['clauses']:
            for first, last, meaning, note, base in clause['links']:
                require(first == last, 'Word cards do not substitute a neighbouring phrase')
                runtime[ref, first] = dict(zip(FIELDS, (base, meaning, note)))
        for clause in layers['expanded'][ref]['clauses']:
            for word in clause['arTokens']:
                position = int(word['id'][1:])
                require(word['text'] == canonical[ref][position - 1], 'Immutable canonical Arabic word: ' + ref)
                expanded[ref, position] = {field: word[field] for field in FIELDS}
    require(len(runtime) == len(expanded) == 2684 and runtime == expanded, 'All 2,684 packaged/exported word-card triplets agree')
    for (ref, position), card in runtime.items():
        require(all(isinstance(card[field], str) and card[field].strip() for field in FIELDS), 'Every word has a base/context/note')
        custom = layers['source'][ref].get('wordMeanings', {}).get(str(position), {})
        for field in FIELDS:
            if field in custom:
                require(card[field] == custom[field], f'Source-authored {field} preserved: {ref} w{position}')
    for case in cases:
        key = case['ref'], case['word']
        require(key in runtime, 'Word-card fixture belongs to canonical Para 15')
        card = runtime[key]
        require(card['baseMeaning'] == case['base'], f'Independent base mismatch: {key}')
        if 'context' in case:
            require(card['contextMeaning'] == case['context'], f'Independent context mismatch: {key}')
        if 'noteContains' in case:
            require(case['noteContains'] and case['noteContains'] in card['teacherNote'], f'Independent note mismatch: {key}')
    return {'individualWordCards': len(runtime), 'wordCardCases': len(cases)}


def verify_clause_and_quote_facts(layers, scope):
    clauses, quotes = scope['clauseCases'], scope['quotationCases']
    require(clauses and quotes, 'Independent clause and quotation facts are required')
    for case in clauses:
        ref = case['ref']
        require(ref in REFS, 'Clause expectation scope')
        for layer in ('runtime', 'expanded'):
            require(clause_ranges(layers[layer][ref], layer) == case['ranges'], f'Independent {layer} clause boundary: {ref}')
        if 'sourceRanges' in case:
            require(clause_ranges(layers['source'][ref], 'source') == case['sourceRanges'], 'Independent source clause boundary: ' + ref)
        for note in case.get('noteCases', []):
            candidates = [clause for clause in layers['source'][ref]['clauses']
                          if [clause['startWord'], clause['endWord']] == [note['start'], note['end']]]
            require(len(candidates) == 1 and note['contains'] in candidates[0]['note'], 'Independent clause explanation: ' + ref)
    for layer, rows in layers.items():
        for case in quotes:
            if 'refs' in case:
                refs = case['refs']
                require(isinstance(refs, list) and len(refs) >= 2
                        and all(ref in REFS or ref == '18:75' for ref in refs),
                        'Explicit in-scope quotation continuation references')
                passage = ' '.join(rows[ref]['fullAyahEasy'] for ref in refs)
                first, last = locate(passage, case['anchor'], case['text'])
                marks = ('‘', '’') if case.get('quoteStyle') == 'single' else ('“', '”')
                require(all(mark not in passage[first:last] for mark in marks),
                        f'Uninterrupted independently reviewed {layer} quotation: {refs}')
                continue
            ref = case['ref']
            require(ref in REFS or ref == '18:75', 'Quotation expectation is in scope or its immediate continuation')
            text = rows[ref]['fullAyahEasy']
            require(any(key in case for key in ('openCount', 'closeCount', 'startsWith', 'endsWith', 'contains')),
                    'Quotation expectation includes an independent fact')
            for field, mark in (('openCount', '“'), ('closeCount', '”'), ('singleOpenCount', '‘'), ('singleCloseCount', '’')):
                if field in case:
                    require(text.count(mark) == case[field], f'Independent {layer} quotation count: {ref} {field}')
            for field, predicate in (('startsWith', text.startswith), ('endsWith', text.endswith)):
                if field in case:
                    require(predicate(case[field]), f'Independent {layer} quotation boundary: {ref} {field}')
            phrases = case.get('contains', [])
            require(isinstance(phrases, list), 'Quotation contains uses a list of explicit excerpts')
            for phrase in phrases:
                require(isinstance(phrase, str) and phrase and phrase in text,
                        f'Independent {layer} quotation text: {ref}')
        for case in scope.get('translationCases', []):
            require(case['ref'] in REFS and rows[case['ref']]['fullAyahEasy'] == case['text'],
                    'Independent complete translation: ' + case['ref'])
    return {'clauseCases': len(clauses), 'quotationCases': len(quotes),
            'translationCases': len(scope.get('translationCases', []))}


def verify_readings(scope, source, baseline):
    require(scope['baseCommit'] == BASELINE, 'Reading baseline commit identity')
    ledger = read('reading-ledger.json')
    require([entry['ref'] for entry in ledger] == REFS, 'One ordered reading ledger entry for every ayah')
    receipts = {}
    for relative, expected in scope['readingReceiptSha256'].items():
        path = (HERE / relative).resolve()
        require(path.is_relative_to(HERE.resolve()), 'Reading receipt remains inside its audit directory')
        raw = path.read_bytes()
        require(sha(raw) == expected, 'Exact reading receipt hash: ' + relative)
        receipt = json.loads(raw)
        require(receipt['reviewer'] and isinstance(receipt['rows'], list), 'Explicit reading reviewer and rows')
        receipt['indexed'] = indexed(receipt['rows'])
        receipts[relative] = receipt
    require(receipts, 'Recorded complete independent readings')
    changed = 0
    for entry in ledger:
        ref = entry['ref']
        current_hash, initial_hash = row_sha(source[ref]), row_sha(baseline[ref])
        require(entry['finalSourceRowSha256'] == current_hash, 'Live source matches its final reading ledger: ' + ref)
        identities = []
        for kind in ('firstReading', 'independentReading'):
            link = entry[kind]
            receipt = receipts[link['receipt']]
            require(receipt['reviewer'] == link['reader'], 'Exact reviewer identity: ' + ref)
            record = receipt['indexed'][ref]
            require(record['baselineSourceRowSha256'] == initial_hash, 'The complete baseline reading identifies the actual predecessor: ' + ref)
            require(record['finalSourceRowSha256'] == current_hash
                    and record.get('baselineObservation', record.get('notes')),
                    'The complete baseline read has a verse-specific observation: ' + ref)
            row_changed = current_hash != initial_hash
            require(record.get('finalDeltaReread') is row_changed,
                    'Changed-row rereads remain distinct from unchanged baseline identity: ' + ref)
            if row_changed:
                require(record.get('finalDeltaObservation'),
                        'A changed row has an explicit final reread observation: ' + ref)
            identities.append(receipt['reviewer'])
        require(identities[0] != identities[1], 'Two distinct independent reviewers: ' + ref)
        changed += current_hash != initial_hash
    return {'ayahReadingEntries': len(ledger), 'independentReadingsPerAyah': 2,
            'changedAyahsWithFinalReadingReceipts': changed, 'unchangedAyahsWithConfirmedBaselineIdentity': len(ledger) - changed}


def verify_group_split_fixtures(baseline, source, literals, reverse, notes):
    members = {(ref, word) for ref in REFS for clause in baseline[ref]['clauses']
               for first, last, *_ in clause['links'] if first != last for word in range(first, last + 1)}
    for name, cases in (('literal', literals), ('word card', notes)):
        identities = {(case['ref'], case['word']) for case in cases}
        require(members.issubset(identities), 'Every formerly grouped word has an independent ' + name + ' fixture: '
                + repr(sorted(members - identities)))
    # A secondary Arabic member can share a Hindi phrase whose correct primary
    # owner is another word. Require reviewed reverse coverage of the replacement
    # Hindi regions, never fabricate a primary span for that secondary member.
    covered = {}
    for case in reverse:
        ref, word = case['ref'], case['word']
        row = source[ref]
        first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
        covered.setdefault((ref, word), set()).update(index for index in range(first, last)
                                                       if lexical(row['fullAyahEasy'][index]))
    regions = 0
    for ref in REFS:
        previous_members = {word for member_ref, word in members if member_ref == ref}
        for part in spans(source[ref], 'source'):
            if not previous_members.intersection(part['owners']):
                continue
            require(len(part['primary']) == 1, 'A replacement region retains an individual primary owner')
            needed = {index for index in range(part['left'], part['right']) if lexical(source[ref]['fullAyahEasy'][index])}
            require(needed <= covered.get((ref, part['primary'][0]), set()),
                    'Independent reverse coverage for the replacement region: '
                    + ref + ' primary=' + str(part['primary'][0]) + ' ' + part['text'])
            regions += 1
    return {'formerlyGroupedWordsWithIndependentFixtures': len(members),
            'replacementHindiRegionsWithIndependentReverseFixtures': regions}


def main():
    check_runtime_pack(ROOT)
    canonical = canonical_words(ROOT)
    layers = load_layers()
    scope = read('scope.json')
    archive = baseline_inputs(ROOT)
    baseline = {}
    for surah in (17, 18):
        baseline.update(indexed(json.loads(archive['files'][f'source-vault/easy-hindi/surah-{surah:03}.json'])))
    literals, reverse, notes, neutral, continued = (read(name + '-cases.json')
                                                   for name in ('literal', 'reverse', 'note', 'neutral', 'continuation'))
    structure = verify_structure(layers, canonical, scope)
    completion = verify_completion_cases(layers, canonical, neutral, continued)
    result = {'check': 'INDEPENDENT_EXPECTATIONS_AND_RECORDED_AI_READINGS_NOT_SCHOLARLY_CERTIFICATION',
              'firstRef': REFS[0], 'lastRef': REFS[-1], 'structure': structure,
              **completion, **verify_literals_and_reverse(layers, literals, reverse, canonical),
              **verify_cards(layers, canonical, notes), **verify_clause_and_quote_facts(layers, scope),
              **verify_readings(scope, layers['source'], baseline),
              **verify_group_split_fixtures(baseline, layers['source'], literals, reverse, notes)}
    opening = json.loads((ROOT / 'app/src/main/assets/fatiha-hindi.json').read_text())['verses']['1']
    opening_hindi = 2 * sum(runs(part[1]) for clause in opening for part in clause['hindi'] if part[0])
    result['openingWords'] = 8
    result['hindiLocalTargetsPerWidthAndLayout'] = structure['runtime']['linkedHindiBodyTargets'] + opening_hindi
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
