#!/usr/bin/env python3
"""Verify the current Para 19 correction and preserve the accepted surrounding data.

This is a structural and independently specified fixture check, not a substitute
for the two Arabic/Hindi readings. Older publication receipts run unchanged in
their authenticated historical worktrees in CI.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
RANGES = ((25, 21, 77), (26, 1, 227), (27, 1, 55))
REFS = tuple(f'{s}:{a}' for s, first, last in RANGES for a in range(first, last + 1))
SOURCE = {f'source-vault/easy-hindi/surah-{s:03}.json' for s, _, _ in RANGES}
GENERATED = {f'{directory}/{s:03}.json' for s, _, _ in RANGES
             for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
LEGACY_CASES = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
MUTABLE = SOURCE | GENERATED | MANIFESTS | {NATIVE, LEGACY_CASES, WORKFLOW, CONTENT_MANIFEST}
NATIVE_ANCHOR = '    @Test public void productionTapsForEveryJuzNineteenWord() throws Exception {\n'
NATIVE_ADDITION = '''    @Test public void juzNineteenFreshLiteralTargetsAtBothWidths() throws Exception {
        verifyReviewedLiteralTargets("para19-fresh-2026-12-09", 19, 19, "native-literal-cases.json");
    }

    @Test public void juzNineteenFreshReverseTargetsAtBothWidthsAndLayouts() throws Exception {
        verifyReviewedReverseTargets("para19-fresh-2026-12-09", 19, 19, "native-reverse-cases.json");
    }

    @Test public void juzNineteenFreshWordCardsAtBothWidths() throws Exception {
        verifyReviewedWordMeanings("para19-fresh-2026-12-09", 19, 19, "native-card-cases.json");
    }

'''
CONTINUATIONS = {
    '26:30': ('मुझे क़ैद करोगे ', 'Q:26:29:W:6'),
    '26:58': ('से ', 'Q:26:57:W:2'),
    '26:134': ('से ', 'Q:26:133:W:2'),
    '26:148': ('में, ', 'Q:26:147:W:1'),
    '26:219': ('देखता है।', 'Q:26:218:W:2'),
}


def require(value, message):
    if not value:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def original(path):
    return git('show', BASELINE + ':' + path)


def read(path):
    return json.loads((ROOT / path).read_text())


def lexical(char):
    return unicodedata.category(char)[0] in 'LMN'


def runs(text):
    return sum(lexical(c) and (i == 0 or not lexical(text[i - 1])) for i, c in enumerate(text))


def row_map(rows):
    result = {r['ref']: r for r in rows}
    require(len(result) == len(rows), 'Duplicate ayah rows')
    return result


def changed_rows(before, after):
    require(list(before) == list(after), 'Ayah inventory or order changed')
    changed = {ref for ref in before if before[ref] != after[ref]}
    require(changed <= set(REFS), 'Changed ayah outside Para 19: ' + str(sorted(changed - set(REFS))))
    return changed


def preserve_scope():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted-main tree identity changed')
    changed = set(git('diff', '--name-only', BASELINE, '--').decode().splitlines())
    untracked = set(git('ls-files', '--others', '--exclude-standard').decode().splitlines())
    unexpected = {path for path in changed | untracked
                  if path not in MUTABLE and not path.startswith(DIRECTORY + '/')}
    require(not unexpected, 'Changed files outside the reviewed correction: ' + str(sorted(unexpected)))
    native = original(NATIVE).decode()
    require(native.count(NATIVE_ANCHOR) == 1, 'Accepted Para 19 native test anchor changed')
    require((ROOT / NATIVE).read_text() == native.replace(NATIVE_ANCHOR, NATIVE_ADDITION + NATIVE_ANCHOR),
            'Existing native tests changed beyond the three reviewed Para 19 additions')
    old_content, new_content = json.loads(original(CONTENT_MANIFEST)), read(CONTENT_MANIFEST)
    require({k: v for k, v in old_content.items() if k != 'sqlite_sha256'} ==
            {k: v for k, v in new_content.items() if k != 'sqlite_sha256'},
            'Canonical content metadata changed beyond host SQLite serialization')
    database = ROOT / 'app/src/main/assets/quran.sqlite'
    if old_content != new_content or database.exists():
        require(database.is_file() and hashlib.sha256(database.read_bytes()).hexdigest() == new_content['sqlite_sha256'],
                'Canonical content manifest does not authenticate the rebuilt SQLite pack')
    source_changes, paragraph_changes = set(), set()
    for path in sorted(SOURCE | GENERATED):
        before, after = json.loads(original(path)), read(path)
        if path.startswith('app/'):
            require({k: v for k, v in before.items() if k != 'verses'} ==
                    {k: v for k, v in after.items() if k != 'verses'}, 'Runtime identity changed: ' + path)
            s = after['surah']
            before = {f'{s}:{a}': row for a, row in before['verses'].items()}
            after = {f'{s}:{a}': row for a, row in after['verses'].items()}
        else:
            before, after = row_map(before), row_map(after)
        delta = changed_rows(before, after)
        if path in SOURCE:
            source_changes |= delta
            paragraph_changes |= {ref for ref in delta
                                  if before[ref]['fullAyahEasy'] != after[ref]['fullAyahEasy']}
    baseline_manifest = json.loads(original('data/easy-hindi/manifest.json'))
    current_manifest = read('data/easy-hindi/manifest.json')
    for field in set(baseline_manifest) | set(current_manifest):
        if field == 'surahs':
            continue
        require(current_manifest.get(field) == baseline_manifest.get(field),
                'Manifest field outside content hashes changed: ' + field)
    require(len(current_manifest['surahs']) == len(baseline_manifest['surahs']), 'Manifest inventory changed')
    for old, new in zip(baseline_manifest['surahs'], current_manifest['surahs']):
        if old['surah'] not in (25, 26, 27):
            require(old == new, 'Manifest entry outside Para 19 changed')
        else:
            require({k: v for k, v in old.items() if k not in {'sha256', 'sourceSha256'}} ==
                    {k: v for k, v in new.items() if k not in {'sha256', 'sourceSha256'}},
                    'Unexpected target-surah manifest metadata change')
    return source_changes, paragraph_changes


def verify_changes(changed):
    ledger = read(DIRECTORY + '/changes.json')
    require(isinstance(ledger, list), 'The change ledger must contain exact before/after source rows')
    require(len({item['ref'] for item in ledger}) == len(ledger), 'Duplicate source change receipt')
    require({item['ref'] for item in ledger} == changed, 'Source changes differ from the reviewed change inventory')
    before, after = {}, {}
    for path in SOURCE:
        before.update(row_map(json.loads(original(path))))
        after.update(row_map(read(path)))
    for item in ledger:
        ref = item['ref']
        require(item['before'] == before[ref] and item['after'] == after[ref],
                'Source change receipt does not describe the exact reviewed bytes: ' + ref)
        require(isinstance(item.get('reason'), str) and item['reason'].strip(),
                'Missing semantic reason for the source change: ' + ref)


def compile_and_count():
    sys.path.insert(0, str(ROOT / 'tools'))
    import build_easy_hindi as builder
    from validate_easy_hindi import canonical_words, check_row, check_runtime_pack
    canonical = canonical_words(ROOT)
    check_runtime_pack(ROOT)
    counts = {'ayahs': 0, 'arabicBodyWords': 0, 'authoredClauses': 0, 'runtimeClauses': 0,
              'hindiSpans': 0, 'localHindiLexicalTargets': 0, 'continuedHindiLexicalTargets': 0}
    layers, seen_continuations = {}, {}
    for s, _, _ in RANGES:
        authored = read(f'source-vault/easy-hindi/surah-{s:03}.json')
        runtime = read(f'app/src/main/assets/easy-hindi/{s:03}.json')['verses']
        exported = row_map(read(f'data/easy-hindi/{s:03}.json'))
        for source in authored:
            ref = source['ref']
            if ref not in REFS:
                continue
            check_row(source, canonical)
            cooked = builder.enrich(builder.refine(copy.deepcopy(source)), canonical[ref])
            check_row(cooked, canonical)
            number = ref.split(':')[1]
            expected = {'fullAyahEasy': cooked['fullAyahEasy'], 'teacherSummary': cooked['teacherSummary'],
                        'wordCount': len(canonical[ref]),
                        'clauses': [builder.runtime_clause(c, cooked.get('wordMeanings', {}), canonical[ref])
                                    for c in cooked['clauses']]}
            require(runtime[number] == expected, 'Source/runtime compilation differs: ' + ref)
            require(exported[ref] == builder.expanded(cooked, canonical[ref]), 'Source/export compilation differs: ' + ref)
            counts['ayahs'] += 1
            counts['arabicBodyWords'] += len(canonical[ref])
            counts['authoredClauses'] += len(source['clauses'])
            counts['runtimeClauses'] += len(cooked['clauses'])
            layers[ref] = {'source': source, 'runtime': runtime[number], 'export': exported[ref]}
            for clause in cooked['clauses']:
                require(all(first == last for first, last, *_ in clause['links']), 'Nonindividual Arabic link: ' + ref)
                for segment in clause['hindi']:
                    owner, text = segment[:2]
                    counts['hindiSpans'] += 1
                    count = runs(text)
                    if not count:
                        continue
                    if owner:
                        counts['localHindiLexicalTargets'] += count
                    else:
                        require(len(segment) == 3 and isinstance(segment[2], str), 'Unlinked Hindi meaning: ' + ref + ' ' + text)
                        require(ref not in seen_continuations, 'Unexpected repeated continuation: ' + ref)
                        seen_continuations[ref] = (text, segment[2])
                        counts['continuedHindiLexicalTargets'] += count
    require(tuple(layers) == REFS, 'Para 19 must contain every ayah in canonical order')
    require(counts['ayahs'] == 339 and counts['arabicBodyWords'] == 2611, 'Canonical Para 19 coverage differs')
    require(seen_continuations == CONTINUATIONS, 'Reviewed continuation identities or text changed')
    counts.update(openingWords=8, openingHindiLexicalTargets=24,
                  hindiTargetsPerWidthAndLayout=counts['localHindiLexicalTargets'] + 24,
                  neutralHindiLexicalTargets=0, continuedFragments=len(seen_continuations))
    return layers, counts


def character_owners(row):
    """Return exact lexical character ownership in the continuous Hindi text."""
    text, forward, reverse = '', {}, {}
    for clause in row['clauses']:
        if text:
            text += ' '
        for segment in clause['hiTokens']:
            start = len(text)
            text += segment['text']
            primary = segment.get('linkId')
            owners = ([primary] if primary else []) + segment.get('sharedLinkIds', [])
            for offset in range(start, len(text)):
                if not lexical(text[offset]):
                    continue
                reverse[offset] = primary
                for owner in owners:
                    forward.setdefault(owner, set()).add(offset)
    require(text == row['fullAyahEasy'], 'Expanded text reconstruction differs')
    return text, forward, reverse


def exact_piece(text, anchor, fragment):
    require(bool(anchor) and bool(fragment) and text.count(anchor) == 1,
            'Missing or ambiguous independent Hindi anchor: ' + anchor)
    require(anchor.count(fragment) == 1, 'Missing or ambiguous independent Hindi fragment: ' + fragment)
    first = text.index(anchor) + anchor.index(fragment)
    positions = {i for i in range(first, first + len(fragment)) if lexical(text[i])}
    require(positions, 'Independent fixture has no meaning characters')
    return positions


def verify_literal(row, case):
    text, forward, _ = character_owners(row)
    require(case.get('pieces'), 'Missing independently authored literal pieces')
    expected = set()
    for piece in case['pieces']:
        expected |= exact_piece(text, piece['anchor'], piece['text'])
    require(forward.get('w' + str(case['word']), set()) == expected,
            'Independent complete Arabic-to-Hindi selection differs: ' + case['ref'] + ':' + str(case['word']))


def verify_reverse(row, case):
    text, _, reverse = character_owners(row)
    expected = 'w' + str(case['word'])
    require(all(reverse.get(i) == expected for i in exact_piece(text, case['anchor'], case['text'])),
            'Independent Hindi-to-Arabic primary target differs: ' + case['ref'] + ' ' + case['text'])


def verify_card(layer, case):
    key = 'w' + str(case['word'])
    tokens = {t['id']: t for c in layer['export']['clauses'] for t in c['arTokens']}
    require(key in tokens, 'Unknown independent word-card position')
    card = tokens[key]
    require(card['baseMeaning'] == case['base'] and card['contextMeaning'] == case['context'],
            'Independent base/context meaning differs: ' + case['ref'] + ':' + str(case['word']))
    clause = next(c for c in layer['runtime']['clauses']
                  if any(first <= case['word'] <= last for first, last, *_ in c['links']))
    visible_note = card['teacherNote'] + '\n' + clause['note'] + '\nआम अर्थ: ' + card['baseMeaning']
    require(case['noteContains'] and case['noteContains'] in visible_note,
            'Independent visible note excerpt differs: ' + case['ref'] + ':' + str(case['word']))


def verify_fixtures(layers, changed):
    covered, counts = set(), {}
    for kind, check in (('literal', verify_literal), ('reverse', verify_reverse), ('card', verify_card)):
        cases = read(DIRECTORY + '/native-' + kind + '-cases.json')
        require(isinstance(cases, list) and cases, 'Missing independent ' + kind + ' fixtures')
        for case in cases:
            require(case['ref'] in REFS, 'Independent fixture outside Para 19')
            layer = layers[case['ref']]
            check(layer if kind == 'card' else layer['export'], case)
            covered.add(case['ref'])
        counts[kind + 'Cases'] = len(cases)
    require(changed <= covered, 'Changed ayah lacks an independent semantic fixture: ' + str(sorted(changed - covered)))
    return counts


def verify_text(layers, cases, paragraph_changes):
    require(isinstance(cases, list) and len({c['ref'] for c in cases}) == len(cases),
            'Duplicate or missing exact paragraph fixtures')
    require({c['ref'] for c in cases} == paragraph_changes,
            'Every changed main paragraph needs its independent exact text, including punctuation')
    for case in cases:
        require(case['ref'] in REFS and isinstance(case['text'], str) and case['text'].strip(),
                'Invalid independent paragraph fixture')
        for kind in ('source', 'runtime', 'export'):
            require(layers[case['ref']][kind]['fullAyahEasy'] == case['text'],
                    'Exact whole Hindi paragraph differs: ' + case['ref'] + ' ' + kind)
    return {'exactParagraphCases': len(cases)}


def verify_legacy_fixtures(layers):
    before, after = json.loads(original(LEGACY_CASES)), read(LEGACY_CASES)
    require(len(before) == len(after), 'Inherited independent fixtures were added or removed')
    expected = []
    for index, (old, new) in enumerate(zip(before, after)):
        if old != new:
            require(old['ref'] in REFS and new['ref'] == old['ref'] and new['word'] == old['word'],
                    'Changed inherited oracle outside the same Para 19 word')
            expected.append({'index': index, 'before': old, 'after': new})
    path = HERE / 'legacy-fixture-transitions.json'
    transitions = json.loads(path.read_text()) if path.exists() else []
    require(all(isinstance(t.get('reason'), str) and t['reason'].strip() for t in transitions),
            'Every inherited fixture migration needs its semantic reason')
    require([{k: t[k] for k in ('index', 'before', 'after')} for t in transitions] == expected,
            'Inherited fixture changes differ from the reviewed transitions')
    checked = 0
    for case in after:
        if case['ref'] not in REFS:
            continue
        layer = layers[case['ref']]
        text, forward, _ = character_owners(layer['export'])
        actual = ''.join(text[i] for i in sorted(forward['w' + str(case['word'])]))
        require(actual == ''.join(c for c in case['hindi'] if lexical(c)),
                'Inherited complete Hindi selection differs: ' + case['ref'] + ':' + str(case['word']))
        card = next(t for c in layer['export']['clauses'] for t in c['arTokens']
                    if t['id'] == 'w' + str(case['word']))
        if 'base' in case:
            require(card['baseMeaning'] == case['base'], 'Inherited base meaning differs: ' + case['ref'])
        clause = next(c for c in layer['runtime']['clauses']
                      if any(first <= case['word'] <= last for first, last, *_ in c['links']))
        visible = card['teacherNote'] + '\n' + clause['note'] + '\n' + card['baseMeaning']
        require(all(note in visible for note in case.get('noteContains', [])),
                'Inherited note excerpt differs: ' + case['ref'])
        for reverse in case.get('reverse', []):
            verify_reverse(layer['export'], {'ref': case['ref'], **reverse})
        checked += 1
    return {'retainedPara19LegacyCases': checked, 'reviewedLegacyTransitions': len(expected)}


def main():
    changes, paragraphs = preserve_scope()
    verify_changes(changes)
    layers, counts = compile_and_count()
    fixtures = verify_fixtures(layers, changes)
    paragraphs_verified = verify_text(layers, read(DIRECTORY + '/text-cases.json'), paragraphs)
    legacy = verify_legacy_fixtures(layers)
    result = {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
              **counts, **fixtures, **paragraphs_verified, **legacy,
              'changedSourceAyahs': len(changes), 'changedMainParagraphs': len(paragraphs),
              'changedRefs': sorted(changes, key=lambda ref: tuple(map(int, ref.split(':')))),
              'nativeExecution': 'reported separately; this command checks content and structural ownership'}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == '__main__':
    main()
