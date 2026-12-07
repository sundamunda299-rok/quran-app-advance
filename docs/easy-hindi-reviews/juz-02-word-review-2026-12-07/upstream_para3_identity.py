#!/usr/bin/env python3
"""Authenticate the later Para 3 merge before applying the original Para 2 proof.

This separately pinned archive reverses only the exact incoming 2:253–286 row
delta. All 34 rows in that scope must match the recorded upstream commit, and
the resulting complete bytes must match the original Para 2 archive's reviewed
file identities. That original archive and its historical receipts stay intact.
Nothing is written to the shipped data or the earlier review evidence.
"""
import gzip
import hashlib
import json
from pathlib import Path

DIRECTORY = Path('docs/easy-hindi-reviews/juz-02-word-review-2026-12-07')
ARCHIVE = DIRECTORY / 'retained-upstream-para3-identity.json.gz'
ARCHIVE_SHA256 = 'f5e6ab4de8c997006f1a1d47fd9262338f0be53a5e126cfc0583562a57c96f31'
UPSTREAM_COMMIT = '380340729bd010ac000b136274833534c381ba79'
REVIEWED_COMMIT = 'c42342b4e1dc66902b130d9c55fe97e484f10473'
RETAINED_ARCHIVE_SHA256 = '5000e95059634d91df6c37fc9ed4e00bb343d90b3c0f3791834c7dd14e5a8b47'
FILES = (
    'source-vault/easy-hindi/surah-002.json',
    'data/easy-hindi/002.json',
    'app/src/main/assets/easy-hindi/002.json',
)
SCOPE = {'firstRef': '2:253', 'lastRef': '2:286', 'ayahs': 34}
SCOPE_REFS = tuple(f'2:{number}' for number in range(253, 287))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


def rows_by_ref(raw, path):
    value = json.loads(raw)
    if path == FILES[2]:
        require(isinstance(value, dict) and value.get('format') == 2 and value.get('surah') == 2,
                'Combined Surah 2 runtime envelope')
        result = {f'2:{number}': row for number, row in value['verses'].items()}
    else:
        require(isinstance(value, list), 'Combined Surah 2 row list')
        require(len(value) == len({row['ref'] for row in value}), 'Unique combined Surah 2 rows')
        result = {row['ref']: row for row in value}
    require(list(result) == [f'2:{number}' for number in range(1, 287)],
            'Ordered complete combined Surah 2 identity')
    return result


def scope_sha256(rows):
    """Digest every incoming-scope row in its fixed canonical coordinate order."""
    return sha(compact([rows[ref] for ref in SCOPE_REFS]))


def validate_overlay(overlay, retained):
    require(overlay.get('schemaVersion') == 1
            and overlay.get('upstreamCommit') == UPSTREAM_COMMIT
            and overlay.get('reviewedCommit') == REVIEWED_COMMIT,
            'Exact upstream Para 3 integration commits')
    require(overlay.get('retainedArchiveSha256') == RETAINED_ARCHIVE_SHA256,
            'Original Para 2 archive identity remains pinned')
    require(overlay.get('scope') == SCOPE, 'Exact incoming Para 3 scope')
    require(set(overlay['files']) == set(FILES), 'Exactly three incoming Surah 2 data layers')
    for path in FILES:
        require(overlay['files'][path]['beforeFileSha256'] == retained['files'][path]['afterFileSha256'],
                'Exact chain to original reviewed Para 2 file: ' + path)


def load_overlay(repo, retained):
    raw = (repo / ARCHIVE).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned upstream Para 3 reverse archive')
    overlay = json.loads(gzip.decompress(raw))
    validate_overlay(overlay, retained)
    return overlay


def restore_file(raw, path, overlay, retained):
    """Return the exact pre-merge reviewed file, rejecting any unrecorded byte."""
    require(path in FILES, 'Known incoming Surah 2 data layer')
    validate_overlay(overlay, retained)
    item = overlay['files'][path]
    require(sha(raw) == item['afterFileSha256'], 'Combined Surah 2 whole-file identity: ' + path)
    current = rows_by_ref(raw, path)
    require(scope_sha256(current) == item['upstreamScopeSha256'],
            'All 34 incoming rows match the pinned upstream scope: ' + path)
    entries = item['changedRows']
    refs = [entry['ref'] for entry in entries]
    require(refs and refs == [ref for ref in SCOPE_REFS if ref in refs],
            'Ordered unique in-scope incoming Para 3 delta: ' + path)
    restored = raw
    for entry in entries:
        ref = entry['ref']
        before, after = compact(entry['before']), compact(current[ref])
        require(sha(before) == entry['beforeSha256'], 'Pre-integration row identity: ' + ref)
        require(sha(after) == entry['afterSha256'], 'Incoming Para 3 row identity: ' + ref)
        require(before != after, 'Recorded incoming change must change a row: ' + ref)
        if path != FILES[2]:
            require(entry['before'].get('ref') == ref, 'Pre-integration row coordinate: ' + ref)
        require(restored.count(after) == 1, 'Exactly one serialized incoming row: ' + ref)
        restored = restored.replace(after, before, 1)
    require(sha(restored) == item['beforeFileSha256'],
            'Only recorded incoming Para 3 rows changed: ' + path)
    rows_by_ref(restored, path)
    return restored


def verify_overlay(repo, retained):
    overlay = load_overlay(repo, retained)
    return {path: restore_file((repo / path).read_bytes(), path, overlay, retained) for path in FILES}
