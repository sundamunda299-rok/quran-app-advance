#!/usr/bin/env python3
"""Executable, independently authored meaning/ownership cases for Para 26.

Fresh compilation checks prove that the shipped artifacts contain the authored
data. The literal, reverse, card and ellipsis cases separately check what those
data must mean; they are not generated from the candidate's owner assignments.
The publication gate freezes these reviewed cases and protects all other paras.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import build_easy_hindi as B

COUNTS = {46: 35, 47: 38, 48: 29, 49: 18, 50: 45, 51: 30}
REFS = [f'{s}:{a}' for s, count in COUNTS.items() for a in range(1, count + 1)]
CONTINUATIONS = {
    ('46:25', 'वह आँधी', 'Q:46:24:W:15'),
    ('48:19', 'भी इनाम में दिया,', 'Q:48:18:W:17'),
    ('51:21', 'निशानियाँ हैं।', 'Q:51:20:W:3'),
}
CASE_FILES = ('literal', 'reverse', 'note', 'neutral', 'text', 'clause')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def visible(char):
    return unicodedata.category(char)[0] in 'LMN'


def load_cases(directory=HERE):
    return {name: json.loads((directory / f'{name}-cases.json').read_text()) for name in CASE_FILES}


def load_data(root=ROOT):
    canonical = B.canonical_words(root)
    result = {'canonical': canonical, 'authored': {}, 'rows': {}, 'runtime': {}, 'exports': {}}
    for surah in COUNTS:
        sources = json.loads((root / f'source-vault/easy-hindi/surah-{surah:03}.json').read_text())
        runtime = json.loads((root / f'app/src/main/assets/easy-hindi/{surah:03}.json').read_text())['verses']
        exports = {r['ref']: r for r in json.loads((root / f'data/easy-hindi/{surah:03}.json').read_text())}
        for authored in sources:
            ref = authored['ref']
            if ref not in REFS:
                continue
            require(ref not in result['rows'], 'Duplicate ayah: ' + ref)
            result['authored'][ref] = authored
            result['rows'][ref] = B.enrich(B.refine(copy.deepcopy(authored)), canonical[ref])
            result['runtime'][ref] = runtime[ref.split(':')[1]]
            result['exports'][ref] = exports[ref]
    return result


def character_owners(row):
    """Use exact visible character positions, including split/shared meanings."""
    text = row['fullAyahEasy']
    owners, primary, offset, rebuilt = {}, {}, 0, []
    for clause in row['clauses']:
        if rebuilt:
            offset += 1
        for part in clause['hindi']:
            sharing = set(part[2]) if len(part) == 3 and isinstance(part[2], list) else set()
            targets = ({part[0]} | sharing) if part[0] else set()
            for i, char in enumerate(part[1]):
                if visible(char):
                    owners[offset + i] = targets
                    primary[offset + i] = part[0]
            offset += len(part[1])
        rebuilt.append(''.join(part[1] for part in clause['hindi']))
    require(' '.join(rebuilt) == text, row['ref'] + ': paragraph/span reconstruction differs')
    require(set(owners) == {i for i, char in enumerate(text) if visible(char)},
            row['ref'] + ': visible Hindi characters were lost')
    return owners, primary


def literal_characters(row, pieces):
    found = set()
    for piece in pieces:
        anchor, fragment = piece['anchor'], piece['text']
        require(row['fullAyahEasy'].count(anchor) == 1, row['ref'] + ': literal anchor is not unique: ' + anchor)
        require(anchor.count(fragment) == 1 and any(map(visible, fragment)),
                row['ref'] + ': literal fragment is not unique/nonempty: ' + fragment)
        require(sum(c['clauseHindi'].count(anchor) for c in row['clauses']) == 1,
                row['ref'] + ': anchor breaks across expanded clauses: ' + anchor)
        start = row['fullAyahEasy'].index(anchor) + anchor.index(fragment)
        found.update(i for i in range(start, start + len(fragment)) if visible(row['fullAyahEasy'][i]))
    return found


def verify_structure(data):
    require(list(data['rows']) == REFS, 'Complete ordered 195-ayah Para 26 inventory required')
    require(sum(len(data['canonical'][ref]) for ref in REFS) == 2612, 'Canonical Para 26 word total changed')
    for ref, row in data['rows'].items():
        arabic = data['canonical'][ref]
        B.check_row(row, data['canonical'])
        links = [link for c in row['clauses'] for link in c['links']]
        require([(link[0], link[1]) for link in links] == [(i, i) for i in range(1, len(arabic) + 1)],
                ref + ': every Arabic word must have its own ordered, gap-free link')
        owners, _ = character_owners(row)
        require(set().union(*owners.values()) == set(range(1, len(arabic) + 1)),
                ref + ': an Arabic word has no visible Hindi realization')
        expected_export = B.expanded(row, arabic)
        expected_runtime = {
            'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
            'wordCount': len(arabic),
            'clauses': [B.runtime_clause(c, row.get('wordMeanings', {}), arabic) for c in row['clauses']],
        }
        require(data['exports'][ref] == expected_export, ref + ': expanded export is stale or changed')
        require(data['runtime'][ref] == expected_runtime, ref + ': shipped Android data are stale or changed')
        tokens = [t for c in data['exports'][ref]['clauses'] for t in c['arTokens']]
        require([t['text'] for t in tokens] == arabic, ref + ': canonical Arabic spelling changed')
        for token in tokens:
            require(all(token[key].strip() for key in ('baseMeaning', 'contextMeaning', 'teacherNote')),
                    ref + ': incomplete word card ' + token['id'])


def verify_cases(data, cases):
    rows = data['rows']
    for name, items in cases.items():
        require(items, name + ': empty independent case list')
        require(all(case['ref'] in REFS for case in items), name + ': case outside Para 26')
    maps = {ref: character_owners(row) for ref, row in rows.items()}
    for case in cases['literal']:
        row = rows[case['ref']]
        expected = literal_characters(row, case['pieces'])
        actual = {i for i, owners in maps[case['ref']][0].items() if case['word'] in owners}
        require(actual == expected, f"{case['ref']} w{case['word']}: independently read Arabic→Hindi characters differ")
    for case in cases['reverse']:
        positions = literal_characters(rows[case['ref']], [case])
        require({maps[case['ref']][1][i] for i in positions} == {case['word']},
                f"{case['ref']} {case['text']}: Hindi→Arabic primary owner differs")
    for case in cases['note']:
        tokens = [t for c in data['exports'][case['ref']]['clauses'] for t in c['arTokens']]
        token = next(t for t in tokens if t['id'] == f"w{case['word']}")
        require(token['baseMeaning'] == case['base'] and token['contextMeaning'] == case['context']
                and case['noteContains'] in token['teacherNote'],
                f"{case['ref']} w{case['word']}: independently read card meaning/note differs")
    for case in cases['text']:
        if 'teacherSummary' in case:
            require(rows[case['ref']]['teacherSummary'] == case['teacherSummary'],
                    case['ref'] + ': reviewed Hindi summary differs')
        else:
            require(rows[case['ref']]['fullAyahEasy'] == case.get('text', case.get('fullAyahEasy')),
                    case['ref'] + ': reviewed complete Hindi paragraph differs')
    for case in cases['clause']:
        matches = [c for c in rows[case['ref']]['clauses']
                   if (c['startWord'], c['endWord']) == (case['start'], case['end'])]
        require(len(matches) == 1 and case['noteContains'] in matches[0]['note'],
                case['ref'] + ': reviewed meaningful clause was split or lost its explanation')
    verify_nonlocal(rows, cases['neutral'])


def verify_nonlocal(rows, neutral_cases):
    expected = {(c['ref'], c['sourceFragment'].strip()): c for c in neutral_cases}
    require(len(expected) == len(neutral_cases), 'Duplicate neutral case')
    found, continued = set(), set()
    for ref, row in rows.items():
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] or not any(map(visible, part[1])):
                    continue
                if len(part) == 3:
                    identity = (ref, part[1].strip(), part[2])
                    require(identity in CONTINUATIONS, ref + ': wrong or unreviewed previous-ayah owner')
                    previous = ':'.join(part[2].split(':')[1:3])
                    require(previous in clause['note'], ref + ': continuation needs visible source explanation')
                    continued.add(identity)
                    continue
                key = (ref, part[1].strip())
                require(key in expected and key not in found, ref + ': unreviewed or duplicated unlinked Hindi')
                case = expected[key]
                require((clause['startWord'], clause['endWord']) == (case['start'], case['end'])
                        and case['noteContains'] in clause['note'],
                        ref + ': supplied predicate needs its exact clause and grammatical explanation')
                positions = literal_characters(row, [case])
                owners, primary = character_owners(row)
                require(all(not owners[i] and primary[i] == 0 for i in positions),
                        ref + ': supplied predicate falsely selects an Arabic neighbor')
                require(len(set(case['seedWords'])) == 2 and all(1 <= w <= sum(len(c['links']) for c in row['clauses'])
                                                               for w in case['seedWords']),
                        ref + ': two actual independent selection seeds required')
                found.add(key)
    require(found == set(expected), 'A reviewed neutral fragment disappeared or acquired a false owner')
    require(continued == CONTINUATIONS, 'The three exact cross-ayah continuations must remain intact')


def verify(data=None, cases=None):
    data = load_data() if data is None else data
    cases = load_cases() if cases is None else cases
    verify_structure(data)
    verify_cases(data, cases)
    return {'status': 'PASS', 'scope': '46:1–51:30', 'ayahs': len(REFS), 'arabicWords': 2612,
            'caseCounts': {key: len(value) for key, value in cases.items()},
            'independentCases': sum(map(len, cases.values())), 'exactContinuations': len(CONTINUATIONS)}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False))
