#!/usr/bin/env python3
"""Verify the recovered Para 1–2 findings against the shipped reading layer.

This establishes data coverage, regression expectations and source provenance.
It is separate from the actual semantic rereads recorded in the review ledgers.
"""
import hashlib
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import check_runtime_pack


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    check_runtime_pack(ROOT)
    # The later complete Para 2 reread is an exact, closed delta from this
    # receipt. Authenticate all three live layers, then recover the original
    # bytes in memory; the historical receipts themselves remain unchanged.
    overlay_path = ROOT / 'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/retained_identity.py'
    overlay_spec = importlib.util.spec_from_file_location('para_two_retained_identity', overlay_path)
    overlay = importlib.util.module_from_spec(overlay_spec)
    overlay_spec.loader.exec_module(overlay)
    retained = overlay.verify_overlay(ROOT)
    report = json.loads((HERE / 'prior-findings.json').read_text())
    fatiha = json.loads((ROOT / 'data/easy-hindi/001.json').read_text())
    baqarah = json.loads((ROOT / 'data/easy-hindi/002.json').read_text())[:252]
    rows = {row['ref']: row for row in fatiha + baqarah}
    historical_baqarah = json.loads(retained['data/easy-hindi/002.json'])[:252]
    historical_rows = {row['ref']: row for row in fatiha + historical_baqarah}
    para_one = json.loads((HERE / 'para-01-reading-receipt.json').read_text())
    para_two = json.loads((HERE / 'para-02-reading-receipt.json').read_text())
    one_bytes = json.dumps(fatiha + historical_baqarah[:141], ensure_ascii=False,
                          sort_keys=True, separators=(',', ':')).encode('utf-8')
    two_bytes = (json.dumps(historical_baqarah[141:], ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    require(hashlib.sha256(one_bytes).hexdigest() == para_one['finalScopeSha256'],
            'Para 1 content differs from the completed reading receipt')
    require(hashlib.sha256(two_bytes).hexdigest() == para_two['finalSemanticScopeSha256'],
            'Para 2 content differs from the completed reading receipt')
    words = {(ref, int(token['id'][1:])): token for ref, row in rows.items()
             for clause in row['clauses'] for token in clause['arTokens']}
    require(len(rows) == 259 and len(words) == 5101, 'Para coverage changed')
    require(sum(len(row['clauses']) for row in historical_rows.values()) == 819,
            'Historical clause coverage changed')
    for (ref, position), token in words.items():
        for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
            require(token[field].strip() and '[[MISSING]]' not in token[field],
                    f'{ref} w{position}: unavailable {field}')
        require(token.get('baseMeaningScope') != 'aligned_phrase',
                f'{ref} w{position}: phrase used as an individual base meaning')
        require(token.get('meaningScope') != 'aligned_phrase',
                f'{ref} w{position}: phrase used as an individual context meaning')

    for finding in report['entries']:
        token = words[finding['verse'], finding['word']]
        if finding['kind'] == 'word':
            require(token['contextMeaning'] != finding['old'],
                    f"Known incorrect word card returned: {finding['verse']} w{finding['word']}")
        elif finding['kind'] == 'prohibition_note':
            require('मत' in token['teacherNote'],
                    f"Reviewed prohibition is unexplained: {finding['verse']} w{finding['word']}")

    # Independent expected primary owners from the previous reports and the two
    # additional semantic reviews. These are not derived from production links.
    targets = [('2:9', 'ही', 7, 5), ('2:20', 'कर सकता है', 25, 22),
               ('2:106', 'कर सकता है', 19, 16), ('2:109', 'कर सकता है', 33, 30),
               ('2:128', 'दोनों', 3, 2), ('2:143', 'बस', 19, 13),
               ('2:148', 'कर सकता है', 19, 16), ('2:177', 'माल', 20, 22),
               ('2:213', 'ही', 23, 20), ('2:235', 'बात', 4, 6),
               ('2:196', 'रहते', 64, 62), ('2:229', 'देकर', 33, 34)]
    for ref, text, primary, shared in targets:
        # 2:235 later repeats बात in "भली बात" with its own valid Arabic noun.
        # The reported target is the proposal clause at the start of the ayah.
        clauses = rows[ref]['clauses'][:1] if ref == '2:235' else rows[ref]['clauses']
        matches = [token for clause in clauses for token in clause['hiTokens']
                   if token['text'].strip().rstrip('।?!') == text]
        require(matches and all(token['linkId'] == f'w{primary}' for token in matches),
                f'{ref} {text}: wrong Hindi primary owner')
        require(any(f'w{shared}' in token.get('sharedLinkIds', []) for token in matches),
                f'{ref} {text}: reviewed shared coverage was lost')

    missing = report['missing_hi_positions']
    require(sum(map(len, missing.values())) == 410, 'Historical missing-position list changed')
    for ref, positions in missing.items():
        for position in positions:
            require(words[ref, position]['contextMeaning'].strip(), f'{ref} w{position}: missing authored fallback')

    with sqlite3.connect(f"file:{ROOT / 'app/src/main/assets/quran.sqlite'}?mode=ro", uri=True) as db:
        require(db.execute('PRAGMA user_version').fetchone()[0] == 2, 'Source phrase schema missing')
        require(db.execute("SELECT count(*) FROM word WHERE gloss_hi='[[MISSING]]'").fetchone()[0] == 0,
                'Publisher absence marker returned to runtime')
        require(db.execute("SELECT count(*) FROM source_gloss_span WHERE language='hi'").fetchone()[0] == 28,
                'Reviewed Hindi source phrases missing')
        require(db.execute("SELECT count(*) FROM word WHERE ayah_id='Q:2:181' AND mapping_state='UNMAPPED'").fetchone()[0] == 0,
                '2:181 source alignment regressed')

    groups = {(ref, token['groupId']) for (ref, _), token in words.items() if 'groupId' in token}
    historical_groups = {(ref, token['groupId']) for ref, row in historical_rows.items()
                         for clause in row['clauses'] for token in clause['arTokens'] if 'groupId' in token}
    require(len(historical_groups) == 144, 'Historical reviewed multiword group coverage changed')
    result = {'ayahs': len(rows), 'clauses': sum(len(row['clauses']) for row in rows.values()),
              'arabicBodyWords': len(words),
              'reportedFindings': len(report['entries']), 'wordCards': 143,
              'reportedPrimaryTargets': 10, 'additionalPrimaryTargets': 2,
              'reportedProhibitionNotes': 6, 'formerMissingHindiPositions': 410,
              'multiwordGroups': len(groups), 'hindiSourcePhraseSpans': 28,
              'retainedHistoricalClauses': 819, 'retainedHistoricalMultiwordGroups': 144,
              'retainedBaselineCommit': overlay.BASELINE,
              'scopeSha256': hashlib.sha256(json.dumps(list(rows.values()), ensure_ascii=False,
                                                      separators=(',', ':')).encode()).hexdigest()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
