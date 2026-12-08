#!/usr/bin/env python3
"""Verify the fresh Para 27 rereading against independently authored answers.

The compiler proves publication parity, not linguistic truth. Exact meanings,
tap selections, remote identities and permitted neutral text come from the
three reviewers' manually authored fixtures. The previous review is immutable.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[2]
PREVIOUS = ROOT / 'docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/verify.py'
spec = importlib.util.spec_from_file_location('immutable_para27_review_helpers', PREVIOUS)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)

require = previous.require
read = previous.read
row_hash = previous.row_hash
coordinate = previous.coordinate
visible = previous.visible
canonical_words = previous.canonical_words
load_scope = previous.load_scope
offsets = previous.offsets
expected_offsets = previous.expected_offsets
card_for = previous.card_for

sys.path.insert(0, str(ROOT / 'tools'))
from build_easy_hindi import expanded, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich
from validate_easy_hindi import check_row, check_continuation, canonical_words as all_canonical_words

BASELINE = '0e39094e8b8f3c1006e3576400538d4b74d915b2'
FIRST, AFTER = (51, 31), (58, 1)
KINDS = {'literal', 'reverse', 'card', 'continued', 'neutral', 'note', 'clause-note', 'text', 'clause'}


def git_text(repo, revision, path):
    return subprocess.check_output(['git', '-C', str(repo), 'show', f'{revision}:{path}'], text=True)


def load_baseline(repo=ROOT):
    result = {}
    for surah in range(51, 58):
        rows = json.loads(git_text(repo, BASELINE, f'source-vault/easy-hindi/surah-{surah:03d}.json'))
        result.update({row['ref']: row for row in rows if FIRST <= coordinate(row['ref']) < AFTER})
    return result


def compile_sources(canonical, sources):
    require(set(sources) == set(canonical), 'All 399 canonical source rows are required')
    runtime, exports = {}, {}
    for ref, arabic in canonical.items():
        authored = sources[ref]
        check_row(authored, canonical)
        compiled = enrich(refine(copy.deepcopy(authored)), arabic)
        check_row(compiled, canonical)
        require(compiled['fullAyahEasy'] == authored['fullAyahEasy'], f'Compiler changed full Hindi: {ref}')
        runtime[ref] = {
            'fullAyahEasy': compiled['fullAyahEasy'],
            'teacherSummary': compiled['teacherSummary'],
            'wordCount': len(arabic),
            'clauses': [runtime_clause(c, compiled.get('wordMeanings', {}), arabic) for c in compiled['clauses']],
        }
        exports[ref] = expanded(compiled, arabic)
        check_row(exports[ref], canonical)
    return runtime, exports


def spans(row):
    offset = 0
    for ci, clause in enumerate(row['clauses']):
        if ci:
            offset += 1
        for part in clause['hindi']:
            positions = {offset + i for i, ch in enumerate(part[1]) if visible(ch)}
            yield part, positions, clause
            offset += len(part[1])
    require(offset == len(row['fullAyahEasy']), 'Rendered Hindi offsets differ from full text')


def lexical_runs(text):
    count, prior = 0, False
    for ch in text:
        current = visible(ch)
        count += bool(current and not prior)
        prior = current
    return count


def verify_publication(canonical, sources, runtime, exported):
    require(set(sources) == set(runtime) == set(exported) == set(canonical),
            'Every Para 27 ayah must occur once in source/runtime/export')
    expected_runtime, expected_export = compile_sources(canonical, sources)
    counts = {'ayahs': 399, 'bodyWords': 0, 'clauses': 0, 'local': 0,
              'continued': 0, 'continuedFragments': 0, 'neutral': 0, 'neutralFragments': 0}
    for ref, arabic in canonical.items():
        row = runtime[ref]
        require(row == expected_runtime[ref], f'Runtime is stale or incomplete: {ref}')
        require(exported[ref] == expected_export[ref], f'Export is stale or incomplete: {ref}')
        tokens = [t for c in exported[ref]['clauses'] for t in c['arTokens']]
        require([t['text'] for t in tokens] == arabic, f'Canonical Arabic identity changed: {ref}')
        require([t['id'] for t in tokens] == [f'w{i}' for i in range(1, len(arabic) + 1)],
                f'Arabic token identity shifted: {ref}')
        positions = []
        for clause in row['clauses']:
            counts['clauses'] += 1
            require(clause['note'].strip(), f'Missing clause explanation: {ref}')
            owners = set()
            for part in clause['hindi']:
                if not any(map(visible, part[1])):
                    continue
                if part[0]:
                    owners.add(part[0])
                    if len(part) == 3:
                        require(isinstance(part[2], list), f'Invalid local sharing: {ref}')
                        owners.update(part[2])
                    counts['local'] += lexical_runs(part[1])
                elif len(part) == 3:
                    check_continuation(part[2], ref, canonical, part[1], ref)
                    prior_ref = ':'.join(part[2].split(':')[1:3])
                    require(prior_ref in clause['note'], f'Continuation explanation omits {prior_ref}: {ref}')
                    counts['continued'] += lexical_runs(part[1])
                    counts['continuedFragments'] += 1
                else:
                    counts['neutral'] += lexical_runs(part[1])
                    counts['neutralFragments'] += 1
            for link in clause['links']:
                require(len(link) == 5, f'Incomplete effective card: {ref}:{link[:2]}')
                first, last, context, note, base = link
                require(first == last, f'Grouped Arabic words are forbidden: {ref}:{first}-{last}')
                require(first in owners, f'Arabic word lacks local Hindi meaning: {ref}:{first}')
                require(all(isinstance(v, str) and v.strip() for v in (context, note, base)),
                        f'Incomplete effective card: {ref}:{first}')
                token = tokens[first - 1]
                require((base, context, note) == (token['baseMeaning'], token['contextMeaning'], token['teacherNote']),
                        f'Runtime/export card disagreement: {ref}:{first}')
                positions.append(first)
                counts['bodyWords'] += 1
        require(positions == list(range(1, len(arabic) + 1)), f'Arabic word omitted/duplicated: {ref}')
        offsets(row)
    require(counts['bodyWords'] == 2528, 'All 2,528 effective body cards must be verified')
    return counts


def verify_openings(repo=ROOT):
    clauses = read(repo / 'app/src/main/assets/fatiha-hindi.json')['verses']['1']
    export = next(row for row in read(repo / 'data/easy-hindi/001.json') if row['ref'] == '1:1')
    arabic = all_canonical_words(repo)['1:1']
    tokens = [t for c in export['clauses'] for t in c['arTokens']]
    require(len(arabic) == 4 and [t['text'] for t in tokens] == arabic, 'Opening Arabic changed')
    text = ''.join(p[1] for c in clauses for p in c['hindi'])
    require(text == export['fullAyahEasy'], 'Opening runtime/export text differs')
    positions, targets = [], 0
    for clause in clauses:
        owners = set()
        for part in clause['hindi']:
            if not any(map(visible, part[1])):
                continue
            require(part[0] > 0, 'Opening meaningful Hindi must have a local owner')
            owners.add(part[0])
            if len(part) == 3:
                require(isinstance(part[2], list), 'Opening must not have nonlocal targets')
                owners.update(part[2])
            targets += lexical_runs(part[1])
        for link in clause['links']:
            first, last, context, note = link[:4]
            base = link[4] if len(link) > 4 else context
            require(first == last and first in owners, 'Opening word must have a singleton target')
            token = tokens[first - 1]
            require((base, context, note) == (token['baseMeaning'], token['contextMeaning'], token['teacherNote']),
                    f'Opening card differs: {first}')
            require(all(v.strip() for v in (base, context, note)), 'Incomplete opening card')
            positions.append(first)
    require(positions == [1, 2, 3, 4] and targets == 12, 'Opening identities/targets changed')
    return text, {'openingOccurrences': 6, 'openingWords': 24, 'openingHindiTargets': 6 * targets}


def load_fixtures(audit=AUDIT):
    fixtures = []
    for path in sorted(audit.glob('reviewer-*-cases.json')):
        match = re.fullmatch(r'reviewer-([abc])-(.+)-cases\.json', path.name)
        require(match is not None and match[2] in KINDS, f'Unrecognized fixture file: {path.name}')
        cases = read(path)
        require(isinstance(cases, list), f'Fixture array required: {path.name}')
        fixtures.append((path.name, match[1], match[2], cases))
    for reviewer in 'abc':
        for kind in ('literal', 'reverse', 'card'):
            matches = [cases for _, r, k, cases in fixtures if (r, k) == (reviewer, kind)]
            require(len(matches) == 1 and matches[0], f'Missing independent reviewer {reviewer} {kind} cases')
    return fixtures


def contains(actual, expected, message):
    parts = [expected] if isinstance(expected, str) else expected
    require(isinstance(parts, list) and parts and all(isinstance(s, str) and s and s in actual for s in parts), message)


def verify_fixtures(canonical, runtime, fixtures, opening_text):
    counts, covered, card_ids = {}, set(), set()
    allowed_remote, allowed_neutral = {}, set()
    for filename, reviewer, kind, cases in fixtures:
        counts[kind] = counts.get(kind, 0) + len(cases)
        for case in cases:
            ref = case['ref']
            require(ref in canonical, f'Fixture outside Para 27: {filename}:{ref}')
            covered.add(ref)
            row = runtime[ref]
            description = f'{filename}:{ref}:{case.get("word", kind)}'
            text, primary, selected = offsets(row)
            if kind == 'text':
                keys = [k for k in ('fullAyahEasy', 'teacherSummary') if k in case]
                require(keys, f'Text expectation has no asserted field: {description}')
                for key in keys:
                    require(row[key] == case[key], f'Independent {key} differs: {description}')
                continue
            if kind == 'clause':
                require(case['ranges'] == [[c['links'][0][0], c['links'][-1][1]] for c in row['clauses']],
                        f'Independent clause ranges differ: {description}')
                continue
            if kind in ('literal', 'reverse', 'card', 'note', 'clause-note'):
                position = case['word']
                require(type(position) is int and 1 <= position <= len(canonical[ref]), f'Invalid fixture word: {description}')
                clause, card = card_for(row, position, ref)
            if kind == 'literal':
                require(case['pieces'], f'Missing literal pieces: {description}')
                wanted = set().union(*(expected_offsets(text, p['anchor'], p['text'], description) for p in case['pieces']))
                require(selected.get(position, set()) == wanted, f'Independent forward selection differs: {description}')
                continue
            if kind == 'card':
                require((card[4], card[2]) == (case['base'], case['context']), f'Independent card meaning differs: {description}')
                contains(card[3], case['noteContains'], f'Independent card note differs: {description}')
                card_ids.add((ref, f'w{position}'))
                continue
            wanted = expected_offsets(text, case['anchor'], case['text'], description)
            rendered = opening_text + '\n\n' + text if coordinate(ref)[1] == 1 else text
            require(rendered.count(case['anchor']) == 1, f'Anchor collides with opening: {description}')
            require(sum(''.join(p[1] for p in c['hindi']).count(case['anchor']) for c in row['clauses']) == 1,
                    f'Anchor crosses expanded clauses: {description}')
            if kind in ('reverse', 'note', 'clause-note'):
                require({primary[i] for i in wanted} == {position}, f'Independent reverse owner differs: {description}')
                if kind != 'reverse':
                    contains(card[3], case['wordNoteContains'], f'Independent word explanation differs: {description}')
                    contains(clause['note'], case.get('clauseNoteContains', case.get('noteContains')),
                             f'Independent clause explanation differs: {description}')
                continue
            target = case.get('continuedFrom', case.get('target')) if kind == 'continued' else None
            if kind == 'continued':
                require(target and case.get('target', target) == target, f'Conflicting continuation fixture: {description}')
                check_continuation(target, ref, canonical, case['text'], description)
            matched = set()
            for part, positions, clause in spans(row):
                overlap = wanted & positions
                if not overlap:
                    continue
                matched.update(overlap)
                require(part[0] == 0, f'Nonlocal/neutral Hindi stole a local owner: {description}')
                if kind == 'continued':
                    require(len(part) == 3 and part[2] == target, f'Independent earlier-word target differs: {description}')
                    for i in overlap:
                        key = (ref, i)
                        require(key not in allowed_remote or allowed_remote[key] == target, f'Conflicting remote answers: {description}')
                        allowed_remote[key] = target
                else:
                    require(kind == 'neutral' and len(part) == 2, f'Neutral Hindi acquired a target: {description}')
                    allowed_neutral.update((ref, i) for i in overlap)
                if case.get('noteContains'):
                    contains(clause['note'], case['noteContains'], f'Nonlocal explanation differs: {description}')
            require(matched == wanted, f'Nonlocal/neutral fixture was not fully checked: {description}')
            if 'lexicalPieces' in case:
                lexical = set().union(*(expected_offsets(text, case['anchor'], p, description) for p in case['lexicalPieces']))
                require(lexical == wanted, f'Neutral lexical target list is incomplete: {description}')
            for word in case.get('preservePriorSelectionWords', []):
                require(1 <= word <= len(canonical[ref]) and selected.get(word), f'Invalid prior selection identity: {description}')
    actual_remote, actual_neutral = {}, set()
    for ref, row in runtime.items():
        for part, positions, _ in spans(row):
            if part[0] != 0:
                continue
            if len(part) == 3:
                actual_remote.update({(ref, i): part[2] for i in positions})
            else:
                actual_neutral.update((ref, i) for i in positions)
    require(actual_remote == allowed_remote, 'Every meaningful continuation character needs an exact independent target')
    require(actual_neutral == allowed_neutral, 'Every meaningful neutral character needs an exact independent exception')
    return {'counts': counts, 'coveredRefs': covered, 'cardIdentities': card_ids}


def effective_cards(exported):
    return {(ref, t['id']): {k: t[k] for k in ('baseMeaning', 'contextMeaning', 'teacherNote')}
            for ref, row in exported.items() for clause in row['clauses'] for t in clause['arTokens']}


def verify_changes(canonical, sources, baseline, changes, fixture_result, current_export, audit=AUDIT):
    require(changes['baselineCommit'] == BASELINE, 'Unrecognized change baseline')
    require(changes['scope'] == {'firstRef': '51:31', 'lastRef': '57:29'}, 'Change scope moved')
    require(set(baseline) == set(sources) == set(canonical), 'Change baseline is incomplete')
    actual = {ref for ref in canonical if baseline[ref] != sources[ref]}
    declared = {item['ref'] for item in changes['changes']}
    require(len(declared) == len(changes['changes']) and declared == actual, 'Changed-row ledger is stale/incomplete')
    semantic = lambda row: {k: v for k, v in row.items() if k != 'editorialNotes'}
    substantive = {ref for ref in actual if semantic(baseline[ref]) != semantic(sources[ref])}
    editorial = actual - substantive
    require(substantive == set(changes['substantiveRefs']) and len(substantive) == 50, 'Substantive change coverage differs')
    require(editorial == set(changes['editorialOnlyRefs']) and len(editorial) == 6, 'Editorial-only change coverage differs')
    require(substantive <= fixture_result['coveredRefs'],
            f'Changed semantic rows lack independent cases: {sorted(substantive - fixture_result["coveredRefs"])}')
    for item in changes['changes']:
        ref = item['ref']
        require(item['before'] == baseline[ref] and item['after'] == sources[ref], f'Change evidence differs: {ref}')
        require(item['sourceBeforeSha256'] == row_hash(baseline[ref]) and item['sourceAfterSha256'] == row_hash(sources[ref]),
                f'Change evidence hash differs: {ref}')
        fields = {k for k in baseline[ref].keys() | sources[ref].keys() if baseline[ref].get(k) != sources[ref].get(k)}
        require(fields == set(item['changedFields']), f'Changed fields differ: {ref}')
        require(item['classification'] == ('substantive' if ref in substantive else 'editorial-only') and item['reason'].strip(),
                f'Change classification/reason missing: {ref}')
    main_changed = {ref for ref in actual if baseline[ref]['fullAyahEasy'] != sources[ref]['fullAyahEasy']}
    require(main_changed == set(changes['mainHindiChangedRefs']), 'Full-Hindi change list differs')
    _, baseline_export = compile_sources(canonical, baseline)
    before, after = effective_cards(baseline_export), effective_cards(current_export)
    changed_cards = {key for key in before if before[key] != after[key]}
    require(changed_cards == fixture_result['cardIdentities'] and len(changed_cards) == 53,
            'Every one of the 53 changed effective cards needs an independent card answer')
    card_changes = read(audit / 'effective-card-changes.json')
    require(len(card_changes) == len(changed_cards), 'Effective-card evidence count differs')
    require({(c['ref'], c['word']) for c in card_changes} == changed_cards, 'Effective-card evidence identities differ')
    for item in card_changes:
        key = item['ref'], item['word']
        require(item['before'] == before[key] and item['after'] == after[key], f'Effective-card evidence differs: {key}')
    return {'changedSourceRows': len(actual), 'substantiveRows': len(substantive),
            'editorialOnlyRows': len(editorial), 'changedEffectiveCards': len(changed_cards),
            'mainHindiChangedRows': len(main_changed)}


def verify(repo=ROOT, audit=AUDIT):
    canonical = canonical_words(repo)
    sources, runtime, exported = load_scope(repo)
    counts = verify_publication(canonical, sources, runtime, exported)
    opening_text, openings = verify_openings(repo)
    fixtures = load_fixtures(audit)
    fixture_result = verify_fixtures(canonical, runtime, fixtures, opening_text)
    changes = read(audit / 'changes.json')
    actual_tree = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', BASELINE + '^{tree}'], text=True).strip()
    require(changes['baselineTree'] == actual_tree, 'Baseline tree does not authenticate the change ledger')
    delta = verify_changes(canonical, sources, load_baseline(repo), changes, fixture_result, exported, audit)
    evidence = read(audit / 'coverage-counts.json')
    require(evidence['baselineCommit'] == BASELINE, 'Coverage baseline changed')
    require(evidence['currentCounts'] == {key: counts[key] for key in evidence['currentCounts']}, 'Coverage count evidence differs')
    require(evidence['openingHindiTargets'] == openings['openingHindiTargets'], 'Opening target count differs')
    require(evidence['currentLocalHindiTargetsWithOpenings'] == counts['local'] + openings['openingHindiTargets'],
            'Combined local target count differs')
    require(evidence['effectiveCardCount'] == delta['changedEffectiveCards'], 'Changed-card count differs')
    return {'result': 'PASS', 'scope': ['51:31', '57:29'], **counts, **openings, **delta,
            'independentFixtures': fixture_result['counts'],
            'physicalDeviceTestPerformed': False, 'humanScholarReviewPerformed': False}


def baseline_regression_evidence(repo=ROOT, audit=AUDIT):
    """Reproduce actual pre-fix defects, rather than relying only on mutations."""
    canonical, baseline = canonical_words(repo), load_baseline(repo)
    runtime, exported = {}, {}
    for surah in range(51, 58):
        pack = json.loads(git_text(repo, BASELINE, f'app/src/main/assets/easy-hindi/{surah:03d}.json'))
        for ayah, row in pack['verses'].items():
            ref = f'{surah}:{ayah}'
            if ref in canonical:
                runtime[ref] = row
        rows = json.loads(git_text(repo, BASELINE, f'data/easy-hindi/{surah:03d}.json'))
        exported.update({row['ref']: row for row in rows if row['ref'] in canonical})
    counts = verify_publication(canonical, baseline, runtime, exported)
    expected_counts = read(audit / 'coverage-counts.json')['baselineCounts']
    require({k: counts[k] for k in expected_counts} == expected_counts, 'Authentic baseline counts differ')
    fixture_map = {(kind, c['ref'], c.get('word')): (filename, c)
                   for filename, _, kind, cases in load_fixtures(audit) for c in cases}
    observations = []
    for ref, word in [('51:38', 1), ('51:46', 1), ('53:10', 5), ('54:48', 7),
                      ('56:29', 1), ('56:30', 1), ('56:43', 1)]:
        filename, case = fixture_map['literal', ref, word]
        text, _, selected = offsets(runtime[ref])
        wanted = set().union(*(expected_offsets(text, p['anchor'], p['text'], filename) for p in case['pieces']))
        require(selected.get(word, set()) != wanted, f'The real baseline did not reproduce the reviewed tap defect: {ref}:{word}')
        fragments = [part[1] for part, _, _ in spans(runtime[ref])
                     if word == part[0] or (len(part) == 3 and isinstance(part[2], list) and word in part[2])]
        observations.append({'ref': ref, 'word': word, 'kind': 'forward-selection', 'fixture': filename,
                             'baselineSelectedFragments': fragments, 'independentExpectedPieces': case['pieces'],
                             'result': 'baseline rejected'})
    for ref, word in [('51:56', 1), ('53:8', 3), ('57:8', 11), ('57:10', 37),
                      ('57:13', 7), ('57:24', 3), ('57:26', 8), ('57:29', 10)]:
        filename, case = fixture_map['card', ref, word]
        _, card = card_for(runtime[ref], word, ref)
        require((card[4], card[2]) != (case['base'], case['context']) or case['noteContains'] not in card[3],
                f'The real baseline did not reproduce the reviewed card defect: {ref}:{word}')
        observations.append({'ref': ref, 'word': word, 'kind': 'word-card', 'fixture': filename,
                             'baselineCard': {'base': card[4], 'context': card[2], 'note': card[3]},
                             'independentExpectedCard': case, 'result': 'baseline rejected'})
    for ref, field in [('57:7', 'fullAyahEasy'), ('56:67', 'teacherSummary')]:
        filename, case = fixture_map['text', ref, None]
        require(runtime[ref][field] != case[field], f'The real baseline did not reproduce the reviewed grammar defect: {ref}')
        observations.append({'ref': ref, 'kind': 'Hindi-grammar', 'fixture': filename, 'field': field,
                             'baseline': runtime[ref][field], 'independentExpected': case[field], 'result': 'baseline rejected'})
    return {'schema': 1, 'baselineCommit': BASELINE,
            'baselineFilesRead': 'Actual source, runtime and expanded files read from the immutable git object; compiler parity verified.',
            'baselineCounts': expected_counts, 'confirmedRegressionCases': len(observations), 'cases': observations,
            'nativeBaselineRunPerformed': False, 'result': 'All selected real baseline defects are rejected by the new independent answers'}


if __name__ == '__main__':
    if sys.argv[1:] == ['--baseline-regression']:
        result = baseline_regression_evidence()
    else:
        require(not sys.argv[1:], 'Usage: verify_semantics.py [--baseline-regression]')
        result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
