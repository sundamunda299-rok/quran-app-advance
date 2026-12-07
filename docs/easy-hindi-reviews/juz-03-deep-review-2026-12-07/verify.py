#!/usr/bin/env python3
"""Check the reviewed Para 3 coverage and word-card invariants offline.

This is a structural/fixture regression gate, not a semantic-reading claim.
The independent native reader tests additionally check actual glyph taps.
"""
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack


def require(value, message):
    if not value:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    complete = check_runtime_pack(ROOT)
    canonical = canonical_words(ROOT)
    wanted = ([f'2:{ayah}' for ayah in range(253, 287)]
              + [f'3:{ayah}' for ayah in range(1, 93)])
    rows = {}
    sources = {}
    runtime_rows = {}
    for surah in (2, 3):
        for row in load(ROOT / f'data/easy-hindi/{surah:03}.json'):
            if row['ref'] in wanted:
                rows[row['ref']] = row
        for row in load(ROOT / f'source-vault/easy-hindi/surah-{surah:03}.json'):
            if row['ref'] in wanted:
                sources[row['ref']] = row
        for number, row in load(ROOT / f'app/src/main/assets/easy-hindi/{surah:03}.json')['verses'].items():
            if f'{surah}:{number}' in wanted:
                runtime_rows[f'{surah}:{number}'] = row
    require(list(rows) == wanted and list(sources) == wanted,
            'Para 3 must cover exactly 2:253–286 and 3:1–92, in order')
    words = {}
    groups = set()
    clauses = 0
    for ref, row in rows.items():
        actual_arabic = []
        for clause in row['clauses']:
            clauses += 1
            for target in clause['hiTokens']:
                require(target.get('linkId') or not any(c.isalnum() for c in target['text']),
                        f'{ref}: unlinked meaningful Hindi: {target["text"]!r}')
            for token in clause['arTokens']:
                word = int(token['id'][1:])
                require((ref, word) not in words, f'{ref}: duplicate word {word}')
                words[ref, word] = token
                actual_arabic.append(token['text'])
                for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
                    require(token.get(field, '').strip() and '[[MISSING]]' not in token[field],
                            f'{ref} w{word}: missing {field}')
                require(token.get('baseMeaningScope') != 'aligned_phrase'
                        and token.get('meaningScope') != 'aligned_phrase',
                        f'{ref} w{word}: whole phrase substituted for individual meaning')
                if 'groupId' in token:
                    groups.add((ref, token['groupId']))
                    custom = sources[ref].get('wordMeanings', {}).get(str(word), {})
                    require(all(custom.get(field, '').strip() for field in
                                ('baseMeaning', 'contextMeaning', 'teacherNote')),
                            f'{ref} w{word}: retained phrase needs individual authored card')
        require(actual_arabic == canonical[ref], f'{ref}: Arabic identity/order changed')
        for clause in runtime_rows[ref]['clauses']:
            for first, last, context, note, base in clause['links']:
                if first == last:
                    require(words[ref, first]['contextMeaning'] == context,
                            f'{ref} w{first}: exported context differs from visible runtime card')
    require(len(rows) == 126 and len(words) == 2622, 'Para 3 coverage changed')
    checked = 0
    for filename in ('base-cases.json', 'note-cases.json'):
        cases = load(HERE / filename)
        require(bool(cases), f'{filename}: empty independent expectations')
        for case in cases:
            token = words[case['ref'], case['word']]
            require(token['baseMeaning'] == case['base'],
                    f'{case["ref"]} w{case["word"]}: independent base meaning differs')
            if 'context' in case:
                require(token['contextMeaning'] == case['context'],
                        f'{case["ref"]} w{case["word"]}: independent context differs')
            if 'noteContains' in case:
                require(case['noteContains'] in token['teacherNote'],
                        f'{case["ref"]} w{case["word"]}: grammar/context note missing')
            checked += 1
    print(json.dumps({'allHindiAyahsValidated': complete['ayahs'], 'para': 3,
                      'ayahs': len(rows), 'arabicBodyWords': len(words),
                      'clauses': clauses, 'retainedPhraseGroups': len(groups),
                      'unlinkedMeaningfulHindiSpans': 0,
                      'wholePhraseIndividualCards': 0,
                      'independentMeaningAndNoteCases': checked}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
