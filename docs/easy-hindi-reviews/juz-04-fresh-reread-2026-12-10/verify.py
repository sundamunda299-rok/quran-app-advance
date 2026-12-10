#!/usr/bin/env python3
"""Verify the fresh Para 4 data and independently authored touch expectations.

This checks the reviewed result. It does not replace an Arabic/Hindi reading or
the production Android touch tests, which have separate evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '98e6cf06ce63ec8a159b5c8fe101aa52b9c3d915'
FIXTURE_BASELINE = 'c83ce2e6da8cac3f3982211cea2a14fb8cf67980'
DIRECTORY = HERE.relative_to(ROOT).as_posix()
REFS = [f'3:{a}' for a in range(93, 201)] + [f'4:{a}' for a in range(1, 24)]
FIXTURES = {'literal': 'native-literal-cases.json',
            'reverse': 'native-reverse-cases.json',
            'note': 'native-card-cases.json'}
TRANSITIONS_SHA256 = 'c1677768c9a745c865ceb413ccbb6087e76f30359804cbfab0c0a146cf28bcc0'
TRANSITION_INDICES = {
    'docs/easy-hindi-reviews/juz-04-focused-audit-2026-12-05/literal-cases.json': {22, 43, 44},
    'docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/literal-cases.json': {109, 143, 144, 168, 169, 184},
    'docs/easy-hindi-reviews/juz-04-word-review-2026-12-07/reverse-cases.json': {160, 161, 192, 193, 212},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def read(path):
    return json.loads(path.read_text())


def original(path, root=ROOT, baseline=BASELINE):
    return subprocess.check_output(['git', '-C', str(root), 'show', baseline + ':' + path])


def paths(surah):
    return (f'source-vault/easy-hindi/surah-{surah:03}.json',
            f'data/easy-hindi/{surah:03}.json',
            f'app/src/main/assets/easy-hindi/{surah:03}.json')


def scope_checks(layers, root=ROOT):
    changed, preserved = {'source': [], 'export': [], 'runtime': []}, 0
    for surah in (3, 4):
        for index, (path, kind) in enumerate(zip(paths(surah), changed)):
            before, after = json.loads(original(path, root)), layers[surah][index]
            if kind == 'runtime':
                require({k: v for k, v in before.items() if k != 'verses'} ==
                        {k: v for k, v in after.items() if k != 'verses'}, 'Runtime envelope changed')
                require(list(before['verses']) == list(after['verses']), 'Runtime verse inventory changed')
                pairs = [(f'{surah}:{n}', old, after['verses'][n]) for n, old in before['verses'].items()]
            else:
                require([r['ref'] for r in before] == [r['ref'] for r in after], 'Ayah inventory changed')
                pairs = [(old['ref'], old, new) for old, new in zip(before, after)]
            for ref, before_row, after_row in pairs:
                if ref in REFS:
                    if before_row != after_row:
                        changed[kind].append(ref)
                else:
                    require(before_row == after_row, f'Out-of-scope ayah changed: {kind} {ref}')
                    preserved += 1
    require(preserved == 735, 'Adjacent para preservation count changed')
    return {'changed': changed, 'preservedAdjacentLayerRows': preserved}


def content_checks(layers, root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    builder = module('para4_current_builder', Path(root) / 'tools/build_easy_hindi.py')
    helper = module('para4_compact_helpers', Path(root) /
                    'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py')
    canonical = builder.canonical_words(root)
    views, counters, neutral = {}, Counter(), []
    for ref in REFS:
        surah, number = map(int, ref.split(':'))
        source, export, runtime = layers[surah]
        authored, expanded, compact = source[number - 1], export[number - 1], runtime['verses'][str(number)]
        require(authored['ref'] == expanded['ref'] == ref, 'Coordinate mismatch: ' + ref)
        row = builder.enrich(builder.refine(copy.deepcopy(authored)), canonical[ref])
        builder.check_row(row, canonical)
        expected_export = builder.expanded(row, canonical[ref])
        expected_runtime = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                            'wordCount': len(canonical[ref]),
                            'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), canonical[ref])
                                        for c in row['clauses']]}
        require(expanded == expected_export, 'Export was not regenerated from the reviewed source: ' + ref)
        require(compact == expected_runtime, 'Runtime was not regenerated from the reviewed source: ' + ref)
        view = helper.verse_view(compact)
        views[ref] = view
        words = [w for c in expanded['clauses'] for w in c['arTokens']]
        require([w['id'] for w in words] == [f'w{i}' for i in range(1, len(canonical[ref]) + 1)],
                'Arabic positions omitted or duplicated: ' + ref)
        require([w['text'] for w in words] == canonical[ref], 'Canonical Arabic differs: ' + ref)
        for word in words:
            position = int(word['id'][1:])
            expected = {'base': word['baseMeaning'], 'context': word['contextMeaning'], 'note': word['teacherNote']}
            require(view['cards'][position] == expected, f'Runtime/export word card differs: {ref} w{position}')
            require(all(expected.values()), f'Incomplete word card: {ref} w{position}')
            require(helper.selected_offsets(view, position), f'Arabic word has no lexical Hindi selection: {ref} w{position}')
            counters['cardTripletsCompared'] += 1
        for span in view['spans']:
            if any(helper.lexical(c) for c in span['text']):
                counters['lexicalHindiSegments'] += 1
                if not span['owners']:
                    neutral.append({'ref': ref, 'text': span['text'], 'continuedFrom': span['continuedFrom']})
                else:
                    require(span['primary'], 'Hindi owners have no primary target: ' + ref)
            counters['sharedHindiSegments'] += len(span['owners']) > len(span['primary'])
        counters['ayahs'] += 1
        counters['bodyWords'] += len(words)
        counters['clauses'] += len(compact['clauses'])
    require((counters['ayahs'], counters['bodyWords'], counters['cardTripletsCompared']) == (131, 2506, 2506),
            'Complete Para 4 coverage differs')
    return views, counters, neutral, helper


def fixture_checks(views, layers, helper, root=ROOT):
    here = Path(root) / DIRECTORY
    fixtures = {kind: read(here / name) for kind, name in FIXTURES.items()}
    require(all(fixtures.values()), 'Missing independently authored literal, reverse, or card cases')
    for kind, cases in fixtures.items():
        require(all(c['ref'] in REFS for c in cases), 'Fixture escaped Para 4: ' + kind)
    result = helper.fixture_checks(views, fixtures)
    require(not result['failures'], 'Independent expectations failed: ' + json.dumps(result['failures'], ensure_ascii=False))
    shared_checked = 0
    for case in fixtures['reverse']:
        if 'owners' not in case:
            continue
        view = views[case['ref']]
        for offset in helper.expected_offsets(view, case):
            span = next(s for s in view['spans'] if s['start'] <= offset < s['end'])
            require(span['owners'] == set(case['owners']), 'Exact shared Hindi owners differ: ' + case['ref'])
        shared_checked += 1
    clauses = read(here / 'native-clause-cases.json')
    require(clauses, 'Missing independent complete-clause expectations')
    for case in clauses:
        require(case['ref'] in REFS, 'Clause fixture escaped Para 4')
        surah, number = map(int, case['ref'].split(':'))
        actual = layers[surah][1][number - 1]['clauses']
        require(sum((c['startWord'], c['endWord'], c['clauseHindi']) ==
                    (case['startWord'], case['endWord'], case['hindi']) for c in actual) == 1,
                'Complete reading clause changed: ' + case['ref'])
    neutrals = read(here / 'neutral-cases.json')
    actual_neutral = {(ref, s['text'].strip()) for ref, view in views.items() for s in view['spans']
                      if not s['owners'] and any(helper.lexical(c) for c in s['text'])}
    require(actual_neutral == {(c['ref'], c['sourceFragment']) for c in neutrals},
            'Unreviewed, missing, or additional neutral lexical fragment')
    for case in neutrals:
        view = views[case['ref']]
        offsets = helper.expected_offsets(view, case)
        matches = [s for s in view['spans'] if s['text'].strip() == case['sourceFragment']
                   and offsets <= set(range(s['start'], s['end']))]
        require(len(matches) == 1 and not matches[0]['owners'] and matches[0]['continuedFrom'] is None,
                'A supplied phrase acquired an unrelated Arabic owner')
        actual = {p for p in range(matches[0]['start'], matches[0]['end']) if helper.lexical(view['full'][p])}
        require(actual == offsets, 'Neutral fragment target differs from its exact reviewed words')
        surah, number = map(int, case['ref'].split(':'))
        runtime_clauses = layers[surah][2]['verses'][str(number)]['clauses']
        require(any(c['links'][0][0] == case['startWord'] and c['links'][-1][1] == case['endWord']
                    and case['noteContains'] in c['note'] for c in runtime_clauses), 'Neutral fragment explanation or range changed')
    return result['counts'] | {'completeClauseCasesPassed': len(clauses), 'exactSharedOwnerCasesPassed': shared_checked,
                              'reviewedNeutralFragments': len(neutrals)}


def inherited_transition_checks(views, helper, root=ROOT):
    """Keep every historical case and prove each explicit before/after meaning."""
    raw = (Path(root) / DIRECTORY / 'native-fixture-transitions.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == TRANSITIONS_SHA256, 'Inherited fixture receipt changed')
    contract = json.loads(raw)
    require(contract['schema'] == 1 and contract['baseline'] == FIXTURE_BASELINE
            and set(contract['files']) == set(TRANSITION_INDICES), 'Inherited fixture scope changed')
    accepted_runtime = {s: json.loads(original(paths(s)[2], root, FIXTURE_BASELINE)) for s in (3, 4)}
    before_views = {ref: helper.verse_view(accepted_runtime[int(ref.split(':')[0])]['verses'][ref.split(':')[1]])
                    for ref in REFS}
    counts = Counter()
    for path, entry in contract['files'].items():
        original_raw = original(path, root, FIXTURE_BASELINE)
        require((Path(root) / path).read_bytes() == original_raw
                and hashlib.sha256(original_raw).hexdigest() == entry['sha256'],
                'An immutable inherited fixture file changed: ' + path)
        original_cases = json.loads(original_raw)
        require(len(original_cases) == entry['caseCount'], 'Inherited fixture cardinality changed')
        replacements = entry['replacements']
        require({r['index'] for r in replacements} == TRANSITION_INDICES[path]
                and len(replacements) == len(TRANSITION_INDICES[path]), 'Inherited fixture index set changed')
        kind = 'reverse' if path.endswith('/reverse-cases.json') else 'literal'
        for replacement in replacements:
            before, after = replacement['before'], replacement['after']
            require(original_cases[replacement['index']] == before and before.keys() == after.keys()
                    and before != after and replacement['reason'].strip(), 'Inherited fixture preimage changed')
            old, new = copy.deepcopy(before), copy.deepcopy(after)
            for case in (old, new):
                if 'ref' not in case:
                    case['ref'] = f"{case['surah']}:{case['ayah']}"
            require((old['ref'], old['word']) == (new['ref'], new['word']) and old['ref'] in REFS,
                    'Inherited Arabic word identity changed')
            for label, current_views, case in (('before', before_views, old), ('after', views, new)):
                result = helper.fixture_checks(current_views, {kind: [case]})
                require(not result['failures'], f'Inherited {label} expectation failed: '
                        + json.dumps(result['failures'], ensure_ascii=False))
            counts[kind] += 1
    require(dict(counts) == {'literal': 9, 'reverse': 5}, 'Inherited fixture transition total changed')
    return {'immutableFiles': 3, 'exactBeforeAfterCases': sum(counts.values()), **counts}


def verify(root=ROOT, require_fixtures=True):
    root = Path(root)
    layers = {s: [read(root / p) for p in paths(s)] for s in (3, 4)}
    scope = scope_checks(layers, root)
    views, counters, neutral, helper = content_checks(layers, root)
    for path in ('source-vault/tanzil/quran-uthmani.txt', 'source-vault/tanzil/quran-data.js',
                 'app/src/main/assets/fatiha-hindi.json'):
        require((root / path).read_bytes() == original(path, root), 'Immutable Arabic/opening input changed: ' + path)
    result = {'status': 'PASS', 'scope': scope, 'content': dict(counters), 'neutralFragments': neutral}
    if require_fixtures:
        result['fixtures'] = fixture_checks(views, layers, helper, root)
        result['inheritedFixtureTransitions'] = inherited_transition_checks(views, helper, root)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(verify(args.repo), ensure_ascii=False, indent=2))
