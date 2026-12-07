#!/usr/bin/env python3
"""Retain Para 2's original whole-file pins after the separate Para 11 review.

The earlier audit froze every Quran Hindi file, including files outside its
reading scope. Authenticate the exact new Para 11 publication first, verify all
other rows are unchanged, then return its original baseline bytes in memory to
that historical file-identity check. The original scope, reading receipts and
all Para 2 semantic assertions remain intact. No production file is rewritten.
"""
import gzip
import hashlib
import json
from pathlib import Path

DIRECTORY = Path('docs/easy-hindi-reviews/juz-11-word-review-2026-12-07')
BASELINE = 'a1c497da5979e0c28ba0c5f14a5b93ff4fc54a58'
ARCHIVE_SHA256 = '08fa9b1d78319f5fb99b423d3d50f26e8da1704f86e7e8edd25813260347c93f'
TRANSITION_SHA256 = 'f3737737bf4396b642dc6fe05b46c53717da2cf3d24d7bd422564bcb14696657'
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (9, 10, 11))
METADATA_FILES = ('tools/build_easy_hindi.py', 'data/easy-hindi/manifest.json',
                  'app/src/main/assets/easy-hindi/manifest.json')
FILES = CONTENT_FILES + METADATA_FILES


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 9 and 93 <= ayah <= 129) or surah == 10 or (surah == 11 and 1 <= ayah <= 5)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in (9, 10, 11), 'Known runtime envelope')
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Source/export row list')
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Unique source/export references')
    return rows


def validate_current_file(path, before, current, receipt):
    require(path in FILES, 'Known Para 11 transition path')
    require(sha(before) == receipt['beforeSha256'], 'Original prior-audit input identity: ' + path)
    require(sha(current) == receipt['afterSha256'], 'Exact Para 11 publication identity: ' + path)
    if path in CONTENT_FILES:
        original, published = rows_by_ref(before, path), rows_by_ref(current, path)
        require(list(original) == list(published), 'Unchanged canonical row order: ' + path)
        changed = [ref for ref in original if original[ref] != published[ref]]
        require(all(in_scope(ref) for ref in changed), 'Outside-Para-11 row changed: ' + path)
        require(changed == receipt['changedRefs'], 'Exact reviewed Para 11 row delta: ' + path)
    else:
        require(receipt['kind'] == 'audit_metadata', 'Only the three audited metadata inputs may advance')
    return before


def verified_baseline_inputs(repo):
    raw = (repo / DIRECTORY / 'baseline-content.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned Para 11 baseline archive')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE and set(archive['files']) == set(FILES),
            'Exactly twelve original content/metadata inputs')
    raw_transition = (repo / DIRECTORY / 'retained-prior-audit-transition.json').read_bytes()
    require(sha(raw_transition) == TRANSITION_SHA256, 'Pinned Para 11 publication transition')
    transition = json.loads(raw_transition)
    require(transition['baseCommit'] == BASELINE
            and transition['baselineArchiveSha256'] == ARCHIVE_SHA256
            and set(transition['files']) == set(FILES), 'Exact prior-audit transition ancestry and paths')
    return {path: validate_current_file(path, archive['files'][path].encode(),
                                        (repo / path).read_bytes(), transition['files'][path])
            for path in FILES}
