#!/usr/bin/env python3
"""Check the seven reviewed Para 12 field edits and the live retained semantics.

This verifies source scope, deterministic compilation and independent assertions.
It does not perform or certify an Arabic/Hindi reading.
"""
from __future__ import annotations

import copy
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
BASELINE_TREE = '70483e2ab008bffa55d3a263612f9bbc5e501463'
PREVIOUS = 'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08'
REFS = [f'11:{n}' for n in range(6, 124)] + [f'12:{n}' for n in range(1, 53)]
EDITS = {
    ('11:6', ('clauses', 0, 'note')): (
        'हर जीव का रोज़ी देने वाला अल्लाह है और उसके हर ठिकाने को जानता है।',
        'हर जीव को रोज़ी देने वाला अल्लाह है और वह उसके हर ठिकाने को जानता है।'),
    ('11:6', ('clauses', 2, 'note')): (
        'हर जीव का रोज़ी देने वाला अल्लाह है और उसके हर ठिकाने को जानता है।',
        'हर जीव को रोज़ी देने वाला अल्लाह है और वह उसके हर ठिकाने को जानता है।'),
    ('11:62', ('teacherSummary',)): (
        'उन्होंने बाप-दादा की पूजा छोड़ने से इनकार किया और सालेह के पैगाम पर शक जताया।',
        'वे बाप-दादा से चली आ रही पूजा पर अड़े रहे और सालेह के पैगाम पर शक जताया।'),
    ('11:62', ('clauses', 1, 'note')): (
        'सालेह की क़ौम ने पुरखों की पूजा के कारण सच्चाई पर शक किया।',
        'सालेह की क़ौम ने बाप-दादा से चली आ रही पूजा छोड़ने की बात पर शक जताया।'),
    ('12:5', ('wordMeanings', '8', 'contextMeaning')): (
        'वरना वे चलेंगे', 'वरना वे चाल चलेंगे'),
    ('12:5', ('clauses', 0, 'links', 7, 2)): (
        'वरना वे चलेंगे', 'वरना वे चाल चलेंगे'),
    ('12:34', ('clauses', 0, 'note')): (
        'रब ने यूसुफ़ की दुआ सुनी और उनकी चाल उनसे दूर कर दी।',
        'रब ने यूसुफ़ की दुआ सुनी और उन औरतों की चाल उनसे दूर कर दी।'),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=None)
def original(relative):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', BASELINE + ':' + relative])


def read_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate JSON key: ' + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def checked_source(before, after):
    """Compare complete rows, allowing only the seven independently read leaves."""
    expected = copy.deepcopy(before)
    found = set()
    for row in expected:
        for (ref, path), (old, new) in EDITS.items():
            if row['ref'] != ref:
                continue
            target = row
            for key in path[:-1]:
                target = target[key]
            require(target[path[-1]] == old, 'Reviewed predecessor changed: ' + ref)
            target[path[-1]] = new
            found.add((ref, path))
    require(after == expected, 'Source changed outside the exact seven reviewed fields')
    return found


def verify_sources(root=ROOT):
    receipt = read_json((root / DIRECTORY / 'corrections.json').read_bytes())
    require(set(receipt) == {'baselineCommit', 'baselineTree', 'changes'} and
            (receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Correction receipt baseline/schema changed')
    recorded = {}
    require(len(receipt['changes']) == 4 and
            {item['ref'] for item in receipt['changes']} == {ref for ref, _ in EDITS},
            'Exactly four corrected ayahs are required')
    for row in receipt['changes']:
        require(set(row) == {'ref', 'fields'}, 'Unexpected correction record field')
        for field in row['fields']:
            key = row['ref'], tuple(field['path'])
            require(set(field) == {'path', 'before', 'after', 'reason'} and key not in recorded
                    and field['reason'].strip(), 'Incomplete or duplicate correction explanation')
            recorded[key] = (field['before'], field['after'])
    require(recorded == EDITS, 'Correction receipt differs from the independently reviewed leaves')
    found = set()
    for surah in (11, 12):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        before, after = original(path), (root / path).read_bytes()
        old_rows, new_rows = read_json(before), read_json(after)
        found.update(checked_source(old_rows, new_rows))
        old_lines, new_lines = before.splitlines(), after.splitlines()
        require(len(old_lines) == len(new_lines) == len(old_rows) + 2,
                'Source one-ayah-per-line format changed')
        changed_refs = {ref for ref, _ in EDITS}
        for index, row in enumerate(old_rows, 1):
            if row['ref'] not in changed_refs:
                require(old_lines[index] == new_lines[index], 'Unchanged source row bytes differ: ' + row['ref'])
    require(found == set(EDITS), 'A reviewed correction is absent')


def verify(root=ROOT):
    root = Path(root).resolve()
    verify_sources(root)
    sys.path.insert(0, str(root / 'tools'))
    import build_easy_hindi as builder
    from validate_easy_hindi import check_runtime_pack

    check_runtime_pack(root)
    canonical = builder.canonical_words(root)
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    card_changes = []
    for surah in (11, 12):
        source_path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        runtime_path = f'app/src/main/assets/easy-hindi/{surah:03}.json'
        expanded_path = f'data/easy-hindi/{surah:03}.json'
        source = read_json((root / source_path).read_bytes())
        runtime = {'format': 2, 'surah': surah, 'verses': {}}
        expanded = []
        for authored in source:
            ref = authored['ref']
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), canonical[ref])
            builder.check_row(row, canonical)
            packed = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                      'wordCount': len(canonical[ref]),
                      'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), canonical[ref])
                                  for c in row['clauses']]}
            exported = builder.expanded(row, canonical[ref])
            runtime['verses'][ref.split(':')[1]] = packed
            expanded.append(exported)
            if ref in REFS:
                selected['source'][ref], selected['runtime'][ref], selected['expanded'][ref] = authored, packed, exported
        require((root / runtime_path).read_bytes() == builder.encode(runtime), 'Runtime compilation differs')
        require((root / expanded_path).read_bytes() == builder.encode(expanded), 'Expanded compilation differs')
        for old, new in zip(read_json(original(expanded_path)), expanded):
            for old_word, new_word in zip([w for c in old['clauses'] for w in c['arTokens']],
                                          [w for c in new['clauses'] for w in c['arTokens']]):
                for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
                    if old_word[field] != new_word[field]:
                        card_changes.append((old['ref'], old_word['id'], field, old_word[field], new_word[field]))
    require(card_changes == [('12:5', 'w8', 'contextMeaning', 'वरना वे चलेंगे', 'वरना वे चाल चलेंगे')],
            'Effective word cards changed beyond the one reviewed verb context')
    require(all(list(rows) == REFS for rows in selected.values()), 'Complete ordered Para 12 coverage differs')
    prior = module('juz12_retained_live_oracles', root / PREVIOUS / 'verify.py')
    counts = prior.verify_oracles(selected['source'], selected['runtime'], selected['expanded'])
    counts['quotationCases'] = prior.verify_quotations(selected['source'], selected['runtime'], selected['expanded'])
    implied = prior.verify_implied_clauses(selected['source'], selected['runtime'])
    clauses = [c for row in selected['runtime'].values() for c in row['clauses']]
    targets = sum(prior.runs(part[1]) for c in clauses for part in c['hindi'] if part[0]) + 12
    require(len(clauses) == 425 and targets == 5925, 'Accepted clause or Hindi-target count changed')
    return {'status': 'PASS', 'ayahs': 170, 'arabicBodyWords': 2693, 'openingWords': 4,
            'runtimeClauses': len(clauses), 'hindiTargetsPerWidthAndLayout': targets,
            'documentedNeutralFragments': implied, 'unexplainedUnlinkedFragments': 0,
            'changedSourceAyahs': 4, 'changedSourceFields': 7, 'changedWordCards': 1,
            'mainParagraphChanges': 0, 'ownerChanges': 0, 'retainedCases': counts,
            'automatedSemanticReadingPerformed': False, 'physicalDeviceTestPerformed': False}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
