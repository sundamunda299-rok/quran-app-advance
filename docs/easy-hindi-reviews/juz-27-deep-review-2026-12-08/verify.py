#!/usr/bin/env python3
"""Authenticate Para 27 scope, authored readings and independent expectations.

No function in this gate creates linguistic answers or reading conclusions.
The compiler is used only to prove that the shipped files match authored inputs;
expected meanings and selected word identities come from reviewer fixtures.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from build_easy_hindi import expanded
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich

BASELINE_COMMIT = '34142914ab2f95f38af8b7becf1dd761d3ae3e87'
FIRST, AFTER = (51, 31), (58, 1)
KINDS = ('literal', 'reverse', 'note', 'clause', 'clause-note')


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def read(path):
    return json.loads(path.read_text())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def row_hash(row):
    return sha256(json.dumps(row, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':')).encode())


def coordinate(ref):
    parts = tuple(map(int, ref.split(':')))
    require(len(parts) == 2, f'Invalid ayah reference: {ref}')
    return parts


def visible(character):
    return unicodedata.category(character)[0] in 'LMN'


def raw_rows(text):
    """Return source rows and their actual object bytes, without reformatting."""
    decoder = json.JSONDecoder()
    offset = text.index('[') + 1
    result = {}
    while True:
        while text[offset].isspace() or text[offset] == ',':
            offset += 1
        if text[offset] == ']':
            break
        row, end = decoder.raw_decode(text, offset)
        require(row['ref'] not in result, f'Duplicate source row {row["ref"]}')
        result[row['ref']] = (row, text[offset:end].encode())
        offset = end
    return result


def canonical_words(repo=ROOT):
    text = (repo / 'source-vault/tanzil/quran-data.js').read_text()
    table = text.split('QuranData.Juz = [', 1)[1].split('];', 1)[0]
    starts = [tuple(map(int, pair)) for pair in re.findall(r'\[(\d+),\s*(\d+)\]', table)]
    require(starts[26:28] == [FIRST, AFTER], 'Para 27 canonical boundaries changed')
    result, openings = {}, 0
    for line in (repo / 'source-vault/tanzil/quran-uthmani.txt').read_text().splitlines():
        if not re.match(r'^\d+\|\d+\|', line):
            continue
        surah, ayah, arabic = line.split('|', 2)
        ref = f'{surah}:{ayah}'
        pair = coordinate(ref)
        if not FIRST <= pair < AFTER:
            continue
        words = [word for word in arabic.split()
                 if any('\u0621' <= char <= '\u064a' or char == '\u0671' for char in word)]
        if pair[1] == 1:
            words = words[4:]
            openings += 4
        require(ref not in result, f'Duplicate canonical ayah {ref}')
        result[ref] = words
    require(len(result) == 399, 'Para 27 must contain all 399 canonical ayahs')
    require(sum(map(len, result.values())) == 2528, 'Para 27 must contain 2,528 Arabic body words')
    require(openings == 24, 'Para 27 must contain 24 separately identified opening words')
    return result


def verify_scope(repo=ROOT):
    baseline = read(AUDIT / 'scope-baseline.json')
    require(baseline['baselineCommit'] == BASELINE_COMMIT, 'Unrecognized scope baseline commit')
    require(baseline['scope'] == ['51:31', '57:29'], 'Scope baseline must cover Para 27 exactly')
    require(len(baseline['outOfScopeSourceFiles']) == 106, 'Every other authored source file must be protected')
    for group in ('outOfScopeSourceFiles', 'protectedInputs'):
        for relative, expected in baseline[group].items():
            require(sha256((repo / relative).read_bytes()) == expected,
                    f'Changed protected {group} input: {relative}')
    earlier = raw_rows((repo / 'source-vault/easy-hindi/surah-051.json').read_text())
    require(set(baseline['retainedEarlierSurah51Rows']) == {f'51:{ayah}' for ayah in range(1, 31)},
            'All 30 previously reviewed Surah 51 rows must be protected')
    for ref, expected in baseline['retainedEarlierSurah51Rows'].items():
        row, raw = earlier[ref]
        require(row_hash(row) == expected['rowSha256'], f'Changed preceding Para 26 row: {ref}')
        require(sha256(raw) == expected['rawSha256'], f'Reformatted preceding Para 26 row: {ref}')
    return baseline


def load_scope(repo=ROOT):
    sources, runtime, exported = {}, {}, {}
    for surah in range(51, 58):
        for row in read(repo / f'source-vault/easy-hindi/surah-{surah:03}.json'):
            if FIRST <= coordinate(row['ref']) < AFTER:
                require(row['ref'] not in sources, f'Duplicate authored row {row["ref"]}')
                sources[row['ref']] = row
        pack = read(repo / f'app/src/main/assets/easy-hindi/{surah:03}.json')['verses']
        for ayah, row in pack.items():
            ref = f'{surah}:{ayah}'
            if FIRST <= coordinate(ref) < AFTER:
                runtime[ref] = row
        for row in read(repo / f'data/easy-hindi/{surah:03}.json'):
            if FIRST <= coordinate(row['ref']) < AFTER:
                require(row['ref'] not in exported, f'Duplicate exported row {row["ref"]}')
                exported[row['ref']] = row
    return sources, runtime, exported


def verify_publication(canonical, sources, runtime, exported):
    require(set(sources) == set(runtime) == set(exported) == set(canonical),
            'Every canonical Para 27 ayah must exist exactly once in all three representations')
    clauses, words, body_hindi_runs, shared = 0, 0, 0, 0
    for ref, arabic in canonical.items():
        authored = sources[ref]
        compiled = enrich(refine(copy.deepcopy(authored)), arabic)
        export = expanded(compiled, arabic)
        require(export == exported[ref], f'Export is stale against reviewed source: {ref}')
        packed = runtime[ref]
        for key in ('fullAyahEasy', 'teacherSummary'):
            require(packed[key] == compiled[key], f'Stale runtime {key}: {ref}')
        require(packed['wordCount'] == len(arabic), f'Incorrect runtime word count: {ref}')
        require(len(packed['clauses']) == len(compiled['clauses']), f'Stale runtime clause count: {ref}')
        tokens = {int(token['id'][1:]): token for clause in export['clauses'] for token in clause['arTokens']}
        positions = []
        reconstructed = []
        for actual, source in zip(packed['clauses'], compiled['clauses']):
            clauses += 1
            for key in ('hindi', 'connector', 'note'):
                require(actual[key] == source[key], f'Stale runtime clause {key}: {ref}')
            require(actual['note'].strip(), f'Missing sentence explanation: {ref}')
            require([link[:4] for link in actual['links']] == source['links'], f'Stale runtime links: {ref}')
            owners = set()
            for segment in actual['hindi']:
                primary, text = segment[:2]
                meaningful = any(map(visible, text))
                if meaningful:
                    require(primary > 0, f'Meaningful unlinked Hindi: {ref} {text!r}')
                    owners.add(primary)
                    if len(segment) == 3:
                        require(isinstance(segment[2], list), f'Unexpected nonlocal fragment: {ref} {segment!r}')
                        owners.update(segment[2])
                        shared += 1
                    previous = False
                    for character in text:
                        current = visible(character)
                        body_hindi_runs += int(current and not previous)
                        previous = current
            require(owners <= {link[0] for link in actual['links']}, f'Unknown Hindi owner: {ref}')
            for first, last, context, note, base in actual['links']:
                require(first == last, f'Grouped Arabic link remains in Para 27: {ref}:{first}-{last}')
                require(first in owners, f'Arabic word lacks visible Hindi ownership: {ref}:{first}')
                require(base.strip() and context.strip() and note.strip(), f'Incomplete word card: {ref}:{first}')
                require(tokens[first]['text'] == arabic[first - 1], f'Arabic identity changed: {ref}:{first}')
                for key, value in [('baseMeaning', base), ('contextMeaning', context), ('teacherNote', note)]:
                    require(tokens[first][key] == value, f'Runtime/export word {key} differs: {ref}:{first}')
                positions.append(first)
                words += 1
            reconstructed.append(''.join(part[1] for part in actual['hindi']))
        require(' '.join(reconstructed) == packed['fullAyahEasy'], f'Clause text differs from full paragraph: {ref}')
        require(positions == list(range(1, len(arabic) + 1)), f'Arabic positions shifted, duplicated or omitted: {ref}')
    require(words == 2528, 'Every Para 27 word must be compared across all three representations')
    return {'ayahs': 399, 'bodyWords': words, 'openingWords': 24, 'clauses': clauses,
            'bodyHindiTargets': body_hindi_runs, 'sharedHindiSegments': shared}


def offsets(row):
    text, reverse, selected = '', {}, {}
    for index, clause in enumerate(row['clauses']):
        if index:
            text += ' '
        for segment in clause['hindi']:
            primary, fragment = segment[:2]
            owners = {primary} | (set(segment[2]) if len(segment) == 3 and isinstance(segment[2], list) else set())
            for character in fragment:
                if visible(character):
                    reverse[len(text)] = primary
                    for owner in owners:
                        if owner:
                            selected.setdefault(owner, set()).add(len(text))
                text += character
    require(text == row['fullAyahEasy'], 'Offset reconstruction must equal the rendered paragraph')
    return text, reverse, selected


def expected_offsets(text, anchor, fragment, description):
    require(text.count(anchor) == 1, f'Expected one unique anchor: {description} {anchor!r}')
    require(anchor.count(fragment) == 1, f'Expected one unique fragment: {description} {fragment!r}')
    start = text.index(anchor) + anchor.index(fragment)
    result = {index for index in range(start, start + len(fragment)) if visible(text[index])}
    require(result, f'Fixture must name meaningful Hindi: {description}')
    return result


def card_for(row, position, ref):
    candidates = [(clause, link) for clause in row['clauses'] for link in clause['links']
                  if link[0] == position and link[1] == position]
    require(len(candidates) == 1, f'Expected one precise word card: {ref}:{position}')
    return candidates[0]


def verify_fixtures(canonical, runtime, repo=ROOT):
    counts = {kind: 0 for kind in KINDS}
    opening = read(repo / 'app/src/main/assets/fatiha-hindi.json')['verses']['1']
    opening_text = ''.join(segment[1] for clause in opening for segment in clause['hindi'])
    for reviewer in ('a', 'b'):
        for kind in KINDS:
            file = AUDIT / f'reviewer-{reviewer}-{kind}-cases.json'
            cases = read(file)
            require(isinstance(cases, list), f'Fixture list is required: {file.name}')
            if kind in ('literal', 'reverse', 'note'):
                require(cases, f'Both reviewers must contribute independent {kind} expectations')
            counts[kind] += len(cases)
            for case in cases:
                ref = case['ref']
                require(ref in canonical, f'Fixture is outside Para 27: {file.name}:{ref}')
                row = runtime[ref]
                description = f'{file.name}:{ref}:{case.get("word", "clauses")}'
                if kind == 'clause':
                    actual = [[clause['links'][0][0], clause['links'][-1][1]] for clause in row['clauses']]
                    require(case['ranges'] == actual, f'Independent clause boundary differs: {description}')
                    continue
                position = case['word']
                require(1 <= position <= len(canonical[ref]), f'Fixture Arabic position is out of range: {description}')
                clause, card = card_for(row, position, ref)
                if kind in ('literal', 'reverse', 'clause-note'):
                    text, reverse, selected = offsets(row)
                if kind == 'literal':
                    require(case['pieces'], f'Literal expectation needs exact pieces: {description}')
                    wanted = set().union(*(expected_offsets(text, piece['anchor'], piece['text'], description)
                                           for piece in case['pieces']))
                    require(selected.get(position, set()) == wanted,
                            f'Independent Arabic-to-Hindi selection differs: {description}')
                elif kind in ('reverse', 'clause-note'):
                    wanted = expected_offsets(text, case['anchor'], case['text'], description)
                    rendered = opening_text + '\n\n' + text if coordinate(ref)[1] == 1 else text
                    require(rendered.count(case['anchor']) == 1, f'Reverse anchor collides with Bismillah: {description}')
                    require(sum(''.join(part[1] for part in item['hindi']).count(case['anchor'])
                                for item in row['clauses']) == 1, f'Anchor breaks across expanded clauses: {description}')
                    require({reverse[index] for index in wanted} == {position},
                            f'Independent Hindi-to-Arabic primary selection differs: {description}')
                if kind == 'note':
                    require(card[4] == case['base'], f'Independent base meaning differs: {description}')
                    require(card[2] == case['context'], f'Independent contextual meaning differs: {description}')
                    require(case['noteContains'] and case['noteContains'] in card[3], f'Independent teacher note differs: {description}')
                elif kind == 'clause-note':
                    require(case['wordNoteContains'] and case['wordNoteContains'] in card[3], f'Independent word lesson differs: {description}')
                    require(case['noteContains'] and case['noteContains'] in clause['note'], f'Independent clause lesson differs: {description}')
    require(counts['clause'] > 0 and counts['clause-note'] > 0, 'Independent clause boundary and visible-note cases are required')
    return counts


def ledger_digest(row, keys, description):
    values = {row[key] for key in keys if key in row}
    require(len(values) == 1, f'One unambiguous reading digest is required: {description}')
    return values.pop()


def ledger_field(row, keys, description):
    values = [row[key] for key in keys if key in row]
    require(values and all(value == values[0] for value in values),
            f'One unambiguous reading field is required: {description}')
    return values[0]


def verify_readings(canonical, sources, baseline):
    covered = set()
    counts = {}
    for reviewer, first, after, expected_count in [('a', (51, 31), (55, 1), 196),
                                                  ('b', (55, 1), (58, 1), 203)]:
        file = AUDIT / f'reviewer-{reviewer}-reading-record.json'
        ledger = read(file)
        require(ledger_field(ledger, ('baselineCommit', 'baseCommit'), file.name) == BASELINE_COMMIT,
                f'Unexpected reading baseline: {file.name}')
        rows = ledger_field(ledger, ('rows', 'readings'), file.name)
        wanted = {ref for ref in canonical if first <= coordinate(ref) < after}
        require(len(rows) == expected_count, f'Incomplete individual reading ledger: {file.name}')
        seen = set()
        for row in rows:
            ref = row['ref']
            require(ref in wanted and ref not in seen, f'Unexpected or duplicate individual reading: {file.name}:{ref}')
            seen.add(ref)
            require(isinstance(row['conclusion'], str) and row['conclusion'].strip(), f'An authored conclusion is required: {ref}')
            require(ledger_field(row, ('wordCount', 'words'), ref) == len(canonical[ref]), f'Reading word count differs: {ref}')
            before = ledger_digest(row, ('beforeSourceRowSha256', 'beforeSha256'), ref)
            final = ledger_digest(row, ('finalSourceRowSha256', 'afterSha256'), ref)
            require(before == baseline['reviewedRowsBefore'][ref], f'Reading baseline row differs: {ref}')
            require(final == row_hash(sources[ref]), f'Final source row changed after its recorded reading: {ref}')
            if 'changed' in row:
                require(row['changed'] == (before != final), f'Reading change status differs: {ref}')
        require(seen == wanted, f'Reading scope differs: {file.name}')
        require(not covered & seen, 'Reviewer scopes must not accidentally duplicate or omit ayahs')
        covered.update(seen)
        counts[reviewer] = len(seen)
    require(covered == set(canonical), 'Every final Para 27 ayah needs its individual authored reading')
    root_ledger = read(AUDIT / 'root-reading-ledger.json')
    require(root_ledger['baselineCommit'] == BASELINE_COMMIT, 'Unexpected independent root-reading baseline')
    require(len(root_ledger['rows']) == 399, 'Independent root reading must cover all 399 ayahs')
    root_seen = set()
    for row in root_ledger['rows']:
        ref = row['ref']
        require(ref in canonical and ref not in root_seen, f'Unexpected or duplicated root reading: {ref}')
        root_seen.add(ref)
        require(isinstance(row['conclusion'], str) and row['conclusion'].strip(), f'Independent root conclusion is required: {ref}')
        require(ledger_digest(row, ('beforeSha256', 'beforeSourceRowSha256'), ref)
                == baseline['reviewedRowsBefore'][ref], f'Root reading baseline differs: {ref}')
        require(ledger_digest(row, ('afterSha256', 'finalSourceRowSha256'), ref)
                == row_hash(sources[ref]), f'Source changed after its independent root reading: {ref}')
    require(root_seen == set(canonical), 'Every final ayah needs both its reviewer and independent root reading')
    counts['root'] = len(root_seen)
    return counts


def verify(*, current=False):
    baseline = read(AUDIT / 'scope-baseline.json') if current else verify_scope()
    require(baseline['baselineCommit'] == BASELINE_COMMIT, 'Unrecognized scope baseline commit')
    canonical = canonical_words()
    require(set(baseline['reviewedRowsBefore']) == set(canonical), 'Baseline must authenticate every reviewed ayah')
    sources, runtime, exported = load_scope()
    result = verify_publication(canonical, sources, runtime, exported)
    result['fixtures'] = verify_fixtures(canonical, runtime)
    result['individualReadings'] = verify_readings(canonical, sources, baseline)
    result['changedSourceRows'] = sum(row_hash(row) != baseline['reviewedRowsBefore'][ref]
                                      for ref, row in sources.items())
    if not current:
        result['protectedSourceFiles'] = len(baseline['outOfScopeSourceFiles'])
        result['protectedEarlierSurah51Rows'] = len(baseline['retainedEarlierSurah51Rows'])
        result['protectedArabicAndReferenceInputs'] = len(baseline['protectedInputs'])
    result['status'] = 'passed'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current', action='store_true',
                        help='Check Para 27 data and fixtures in the current checkout')
    print(json.dumps(verify(current=parser.parse_args().current), ensure_ascii=False, indent=2))
