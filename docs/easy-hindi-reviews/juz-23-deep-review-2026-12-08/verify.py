#!/usr/bin/env python3
"""Verify the recorded Para 23 readings, independent oracles and preserved scope.

This is a structural/regression gate, not an automated semantic reading. Native
Android tests exercise the production gesture/rendering code using these cases.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack
import para23_25_integration as integration

REFS = ([f'36:{n}' for n in range(28, 84)] + [f'37:{n}' for n in range(1, 183)]
        + [f'38:{n}' for n in range(1, 89)] + [f'39:{n}' for n in range(1, 32)])
KINDS = ('literal', 'reverse', 'note', 'clause', 'clause-note')
REQUIRED_INPUTS = {
    'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
    'tools/build_easy_hindi.py', 'tools/para23_publication.py', 'tools/para23-predecessors.json.gz',
    'tools/para19_publication.py', 'tools/para19_previous_inputs.json.gz',
    'tools/para20_publication.py', 'tools/para20-predecessors.json.gz',
    '.github/workflows/verify-offline-content.yml',
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
    'docs/easy-hindi-reviews/native-reader/prepare.py',
    'docs/easy-hindi-reviews/native-reader/pom.xml',
    'docs/easy-hindi-reviews/native-reader/run_all.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py',
    'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json',
} | {str(HERE.relative_to(ROOT) / name) for name in (
    'verify.py', 'test_review_gate.py', 'reading-ledger.json', 'independent-review.md',
    'prior-fixtures.json', 'case-lineage.json', *(k + '-cases.json' for k in KINDS))}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def read_layers(repo=ROOT):
    layers = {kind: {} for kind in ('source', 'runtime', 'expanded')}
    all_source = {}
    for surah in (36, 37, 38, 39):
        for kind, path in (
            ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
            ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
            ('expanded', f'data/easy-hindi/{surah:03}.json'),
        ):
            raw = json.loads((repo / path).read_text())
            rows = ({f'{surah}:{n}': row for n, row in raw['verses'].items()}
                    if kind == 'runtime' else {row['ref']: row for row in raw})
            if kind == 'source':
                all_source.update(rows)
            layers[kind].update({ref: row for ref, row in rows.items() if ref in REFS})
    for kind, rows in layers.items():
        require(list(rows) == REFS, f'All 357 ayahs in canonical order: {kind}')
    return layers, all_source


def ranges(row):
    offset = 0
    for clause in row['clauses']:
        links = clause['links']
        groups = {l[0]: tuple(range(l[0], l[1] + 1)) for l in links}
        require(all(l[0] == l[1] for l in links), 'Every Para 23 Arabic target is a singleton')
        expected = set(range(links[0][0], links[-1][1] + 1))
        require(set(groups) == expected and len(groups) == len(links), 'Consecutive unique word links')
        covered = set()
        for part in clause['hindi']:
            primary, text = part[:2]
            shared = part[2] if len(part) == 3 else []
            require(isinstance(shared, list), 'No unreviewed cross-ayah target')
            require(primary in groups or not any(map(lexical, text)), 'No unlinked Hindi letters')
            require(len(set(shared)) == len(shared) and primary not in shared, 'Unique shared owners')
            require(all(w in groups for w in shared), 'Shared owners remain inside the clause')
            owners = set(itertools.chain.from_iterable(groups.get(w, ()) for w in [primary] + shared))
            if any(map(lexical, text)):
                covered.update(owners)
            yield offset, offset + len(text), groups.get(primary, ()), owners
            offset += len(text)
        require(covered == expected, 'Every Arabic word has a lexical Hindi realization')
        offset += 1
    require(offset - 1 == len(row['fullAyahEasy']), 'Exact paragraph reconstruction')
    require(' '.join(''.join(p[1] for p in c['hindi']) for c in row['clauses']) == row['fullAyahEasy'],
            'Hindi is reconstructed without dropped or added text')


def locate(text, anchor, fragment):
    require(text.count(anchor) == 1, 'Missing/ambiguous independent anchor: ' + anchor)
    require(anchor.count(fragment) == 1, 'Missing/ambiguous independent fragment: ' + fragment)
    first = text.index(anchor) + anchor.index(fragment)
    return first, first + len(fragment)


def verify_oracles(layers, cases):
    require(all(cases[k] for k in KINDS), 'Every independent fixture category is nonempty')
    for kind in ('source', 'runtime'):
        rows = layers[kind]
        positions = {ref: list(ranges(row)) for ref, row in rows.items()}
        for case in cases['literal']:
            row = rows[case['ref']]
            text = row['fullAyahEasy']
            expected = set()
            for piece in case['pieces']:
                first, last = locate(text, piece['anchor'], piece['text'])
                expected.update(i for i in range(first, last) if lexical(text[i]))
            actual = {i for first, last, _, owners in positions[case['ref']] if case['word'] in owners
                      for i in range(first, last) if lexical(text[i])}
            require(expected and actual == expected, f'Exact {kind} literal {case["ref"]} w{case["word"]}')
        for case in cases['reverse']:
            row = rows[case['ref']]
            require(any(case['anchor'] in ''.join(p[1] for p in c['hindi']) for c in row['clauses']),
                    'Reverse anchor must remain inside one rendered clause: ' + case['ref'])
            first, last = locate(row['fullAyahEasy'], case['anchor'], case['text'])
            found = 0
            for left, right, primary, _ in positions[case['ref']]:
                for i in range(max(first, left), min(last, right)):
                    if lexical(row['fullAyahEasy'][i]):
                        found += 1
                        require(primary == (case['word'],), f'Exact {kind} reverse {case["ref"]} {case["text"]}')
            require(found, 'A reverse case must include Hindi letters')
    for case in cases['note']:
        runtime = layers['runtime'][case['ref']]
        link = next(l for c in runtime['clauses'] for l in c['links'] if l[0] == case['word'])
        expanded = next(w for c in layers['expanded'][case['ref']]['clauses'] for w in c['arTokens']
                        if w['id'] == 'w' + str(case['word']))
        require(link[4] == expanded['baseMeaning'] == case['base'], f'Exact base {case["ref"]} w{case["word"]}')
        require(link[2] == expanded['contextMeaning'] == case['context'], f'Exact context {case["ref"]} w{case["word"]}')
        require(case['noteContains'] in link[3] and case['noteContains'] in expanded['teacherNote'],
                f'Exact word note {case["ref"]} w{case["word"]}')
    for case in cases['clause']:
        actual = [[c['links'][0][0], c['links'][-1][1]] for c in layers['runtime'][case['ref']]['clauses']]
        require(actual == case['ranges'], 'Complete clause boundaries: ' + case['ref'])
    for case in cases['clause-note']:
        clause = next(c for c in layers['runtime'][case['ref']]['clauses']
                      if c['links'][0][0] <= case['word'] <= c['links'][-1][1])
        link = next(l for l in clause['links'] if l[0] == case['word'])
        require(case['noteContains'] in clause['note'], 'Continuation note exists: ' + case['ref'])
        require(case['wordNoteContains'] in link[3], 'Distinct word note exists: ' + case['ref'])


def verify_scope(all_source, scope, repo=ROOT):
    require(set(scope['finalInputSha256']) == REQUIRED_INPUTS, 'Exact final review/code input inventory')
    for path, digest in scope['finalInputSha256'].items():
        require(sha((repo / path).read_bytes()) == integration.published_digest(path, digest),
                'Final reviewed input changed: ' + path)
    for path, digest in scope['canonicalFiles'].items():
        require(sha((repo / path).read_bytes()) == digest, 'Canonical Arabic/coordinates changed: ' + path)
    for ref, digest in scope['outsideSourceRows'].items():
        require(row_sha(all_source[ref]) == integration.para23_neighbor_digest(ref, digest),
                'Outside-Para-23 ayah changed: ' + ref)
    concurrent = scope['concurrentMain']
    require(concurrent['commit'] == 'da72868e700a417f613155590fb3a2441bf17ccb'
            and concurrent['reviewedBranchCommit'] == '253a1641bfe49a8bf7a560704f80d4158d445c5b',
            'Exact accepted concurrent main and previously reviewed branch')
    allowed = {f'{directory}/{prefix}{surah:03}.json'
               for directory, prefix in (('source-vault/easy-hindi', 'surah-'), ('data/easy-hindi', ''),
                                         ('app/src/main/assets/easy-hindi', '')) for surah in (25, 26, 27)}
    require(set(concurrent['files']) == allowed, 'Exact accepted Para 19 integration inventory')
    for path, digest in scope['otherHindiFiles'].items():
        if path in concurrent['files']:
            entry = concurrent['files'][path]
            require(entry['beforeSha256'] == digest, 'Concurrent integration preserves original predecessor: ' + path)
            digest = entry['acceptedMainSha256']
        require(sha((repo / path).read_bytes()) == integration.published_digest(path, digest),
                'Another surah changed: ' + path)
    require(list(scope['reviewedSourceRows']) == REFS, 'Two complete reading records cover every ayah')
    for ref, digest in scope['reviewedSourceRows'].items():
        require(row_sha(all_source[ref]) == digest, 'Row changed after both readings: ' + ref)
    require(scope['readers'] == ['/root', '/root/para23_second_review'], 'Two distinct recorded readers')
    require(scope['baselineCommit'] == '452e5d322be2a7f0f904bad8ca4215003c4c2fe7', 'Accepted main identity')


def verify_lineage(repo=ROOT):
    prior = json.loads((HERE / 'prior-fixtures.json').read_text())
    lineage = json.loads((HERE / 'case-lineage.json').read_text())
    scope = json.loads((HERE / 'scope.json').read_text())
    for kind in ('literal', 'reverse', 'note'):
        require(row_sha(prior[kind]) == scope['priorFixtureIdentities'][kind], 'Immutable prior oracles: ' + kind)
        actual = json.loads((repo / f'docs/easy-hindi-reviews/juz-23-24-review/{kind}-cases.json').read_text())
        expected = list(prior[kind])
        seen = set()
        for change in lineage[kind]:
            index = change['index']
            require(index not in seen and expected[index] == change['old'], 'Exact unique predecessor oracle')
            seen.add(index)
            require(change['reason'].strip(), 'Every changed oracle has a review reason')
            before, after = change['old'], change['replacement']
            require(before['ref'] in REFS and (before['ref'], before['word']) == (after['ref'], after['word']),
                    'Retained oracle keeps the same Para 23 word; Para 24 is untouched')
            expected[index] = after
        require(actual == expected, 'No prior oracle was removed or changed without reviewed lineage: ' + kind)
    return sum(len(v) for v in lineage.values())


def main():
    scope = json.loads((HERE / 'scope.json').read_text())
    layers, all_source = read_layers()
    verify_scope(all_source, scope)
    integration.verify_integration(ROOT)
    canonical = canonical_words(ROOT)
    require(len(REFS) == 357 and sum(len(canonical[ref]) for ref in REFS) == 2628, 'Canonical Para 23 inventory')
    for ref in REFS:
        words = [w for c in layers['expanded'][ref]['clauses'] for w in c['arTokens']]
        require([w['text'] for w in words] == canonical[ref], 'Verbatim Arabic tokens: ' + ref)
        require([w['id'] for w in words] == [f'w{i}' for i in range(1, len(words)+1)], 'Consecutive Arabic IDs')
        require(layers['runtime'][ref]['wordCount'] == len(words), 'Runtime word inventory')
        require(all(w['baseMeaning'] and w['contextMeaning'] and w['teacherNote'] for w in words), 'Complete word cards')
        require(layers['source'][ref]['fullAyahEasy'] == layers['runtime'][ref]['fullAyahEasy']
                == layers['expanded'][ref]['fullAyahEasy'], 'Exact Hindi across all layers: ' + ref)
    cases = {k: json.loads((HERE / f'{k}-cases.json').read_text()) for k in KINDS}
    verify_oracles(layers, cases)
    changed = verify_lineage()
    check_runtime_pack(ROOT)
    print('PASS: Para 23, 357 ayahs / 2628 Arabic body positions; singleton IDs, full Hindi ownership, canonical/scope preservation')
    print('PASS: independent cases ' + str({k: len(v) for k, v in cases.items()}) + f'; {changed} explained prior-oracle replacements, none dropped')


if __name__ == '__main__':
    main()
