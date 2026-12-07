#!/usr/bin/env python3
"""Authenticate current Para 2 corrections and reconstruct earlier reviewed bytes.

The archive contains only exact pre-review rows and before/after identities for
this review. Restoration occurs in memory. Historical receipts and the shipped
files are never rewritten, and every untouched byte is authenticated by the
complete original file hash after restoration.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

BASELINE = '97c2e38a67c15c27caac096a4e285f2a966d9a04'
DIRECTORY = Path('docs/easy-hindi-reviews/juz-02-word-review-2026-12-07')
ARCHIVE = DIRECTORY / 'retained-para2-identity.json.gz'
ARCHIVE_SHA256 = '5000e95059634d91df6c37fc9ed4e00bb343d90b3c0f3791834c7dd14e5a8b47'
FILES = (
    'source-vault/easy-hindi/surah-002.json',
    'data/easy-hindi/002.json',
    'app/src/main/assets/easy-hindi/002.json',
)
RECEIPTS = {
    'docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/para-01-reading-receipt.json',
    'docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/para-02-reading-receipt.json',
    'docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/prior-findings.json',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


def rows_by_ref(raw, path):
    value = json.loads(raw)
    expected = [f'2:{number}' for number in range(1, 287)]
    if path == FILES[2]:
        require(isinstance(value, dict) and value.get('format') == 2 and value.get('surah') == 2,
                'Current Para 2 runtime envelope')
        result = {f'2:{number}': row for number, row in value['verses'].items()}
    else:
        require(isinstance(value, list), 'Current Para 2 row list')
        require(len(value) == len({row['ref'] for row in value}), 'Unique current Para 2 rows')
        result = {row['ref']: row for row in value}
    require(list(result) == expected, 'Ordered complete Surah 2 identity')
    return result


def load_overlay(repo):
    raw = (repo / ARCHIVE).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned Para 2 reverse archive')
    overlay = json.loads(gzip.decompress(raw))
    require(overlay.get('schemaVersion') == 1 and overlay.get('baselineCommit') == BASELINE,
            'Para 2 baseline identity')
    require(overlay.get('scope') == {'firstRef': '2:142', 'lastRef': '2:252', 'ayahs': 111},
            'Para 2 exact permitted scope')
    require(set(overlay['files']) == set(FILES), 'Exactly three Para 2 data layers')
    require(set(overlay['historicalReceipts']) == RECEIPTS, 'Exact retained receipt set')
    for path, expected in overlay['historicalReceipts'].items():
        require(sha((repo / path).read_bytes()) == expected, 'Unchanged earlier receipt: ' + path)
    return overlay


def restore_file(raw, path, overlay):
    require(path in FILES, 'Known Para 2 data layer')
    item = overlay['files'][path]
    require(sha(raw) == item['afterFileSha256'], 'Current Para 2 whole-file identity: ' + path)
    current = rows_by_ref(raw, path)
    entries = item['changedRows']
    refs = [entry['ref'] for entry in entries]
    ordered = [f'2:{number}' for number in range(142, 253) if f'2:{number}' in refs]
    require(refs and refs == ordered, 'Ordered unique in-scope Para 2 delta: ' + path)
    restored = raw
    for entry in entries:
        ref = entry['ref']
        before, after = compact(entry['before']), compact(current[ref])
        require(sha(before) == entry['beforeSha256'], 'Historical Para 2 row identity: ' + ref)
        require(sha(after) == entry['afterSha256'], 'Current Para 2 row identity: ' + ref)
        require(before != after, 'Recorded Para 2 change must change a row: ' + ref)
        if path != FILES[2]:
            require(entry['before'].get('ref') == ref, 'Historical Para 2 row coordinate: ' + ref)
        require(restored.count(after) == 1, 'Exactly one serialized current Para 2 row: ' + ref)
        restored = restored.replace(after, before, 1)
    require(sha(restored) == item['beforeFileSha256'], 'Only recorded Para 2 rows changed: ' + path)
    rows_by_ref(restored, path)
    return restored


def reviewed_inputs(repo, overlay=None):
    """Authenticate and undo the later Para 3 merge before this review's proof."""
    if overlay is None:
        overlay = load_overlay(repo)
    helper = repo / DIRECTORY / 'upstream_para3_identity.py'
    spec = importlib.util.spec_from_file_location('retained_upstream_para3_identity', helper)
    upstream = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(upstream)
    return upstream.verify_overlay(repo, overlay)


def verify_overlay(repo):
    overlay = load_overlay(repo)
    reviewed = reviewed_inputs(repo, overlay)
    return {path: restore_file(reviewed[path], path, overlay) for path in FILES}


if __name__ == '__main__':
    repo = Path(__file__).resolve().parents[3]
    restored = verify_overlay(repo)
    print(json.dumps({'baselineCommit': BASELINE, 'scope': ['2:142', '2:252'],
                      'restoredOriginalFileSha256': {path: sha(raw) for path, raw in restored.items()}},
                     indent=2))
