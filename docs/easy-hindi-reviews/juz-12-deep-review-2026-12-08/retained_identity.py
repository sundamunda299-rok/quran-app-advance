#!/usr/bin/env python3
"""Authenticate the Para 12 successor before replaying historical file pins.

Earlier audits pin whole Surah files outside their own reading scopes. This
adapter validates the exact new publication, including every out-of-scope row,
then supplies the unchanged pre-Para-12 bytes to those historical identity
checks in memory. Production assets and original reading receipts stay intact.
The separate Para 12 verifier checks the current content and reading evidence.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from para15_publication import published_digest as first_para15_digest
from para15_rereview_publication import published_digest as rereview_para15_digest


def published_digest(path, expected):
    """Compose exact Para 15 publications, retaining both original receipts."""
    return rereview_para15_digest(path, first_para15_digest(path, expected))

DIRECTORY = Path('docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08')
BASELINE = 'bac85b8da8e24c829ba4aab88cf76fbda8e28f60'
ARCHIVE_SHA256 = 'f9aef2c2fde33c1a13cbd370a729321a194f72352b662638b67c49511748d873'
TRANSITION_SHA256 = '1da11bc881b3273b2b794b222d720a42bd8272e4861181fa7c4580ee35977c2b'
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (11, 12))
METADATA_FILES = ('tools/build_easy_hindi.py', 'data/easy-hindi/manifest.json',
                  'app/src/main/assets/easy-hindi/manifest.json')
REVIEW_FILES = (
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/retained_identity.py',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py',
)
FILES = CONTENT_FILES + METADATA_FILES + REVIEW_FILES


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 11 and 6 <= ayah <= 123) or (surah == 12 and 1 <= ayah <= 52)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in (11, 12), 'Known runtime envelope')
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Source/export row list')
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Unique source/export references')
    return rows


def validate_current_file(path, before, current, receipt):
    require(path in FILES, 'Known Para 12 transition path')
    require(sha(before) == receipt['beforeSha256'], 'Original prior-audit input identity: ' + path)
    require(sha(current) == receipt['afterSha256'], 'Exact Para 12 publication identity: ' + path)
    if path in CONTENT_FILES:
        original, published = rows_by_ref(before, path), rows_by_ref(current, path)
        require(list(original) == list(published), 'Unchanged canonical row order: ' + path)
        changed = [ref for ref in original if original[ref] != published[ref]]
        require(all(in_scope(ref) for ref in changed), 'Outside-Para-12 row changed: ' + path)
        require(changed == receipt['changedRefs'], 'Exact reviewed Para 12 row delta: ' + path)
        if path.startswith('app/src/main/assets/'):
            old_envelope, new_envelope = json.loads(before), json.loads(current)
            old_envelope.pop('verses')
            new_envelope.pop('verses')
            require(old_envelope == new_envelope, 'Runtime envelope changed: ' + path)
    else:
        require(receipt['kind'] == ('audit_metadata' if path in METADATA_FILES else 'review_integration'),
                'Only the explicit metadata and historical-review inputs may advance')
    return before


def baseline_inputs(repo):
    raw = (repo / DIRECTORY / 'baseline.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned Para 12 baseline archive')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE and set(archive['files']) == set(FILES),
            'Exactly thirteen original Para 12 content/metadata/review inputs')
    return {path: text.encode() for path, text in archive['files'].items()}


def verified_baseline_inputs(repo):
    originals = baseline_inputs(repo)
    raw = (repo / DIRECTORY / 'publication-transition.json').read_bytes()
    require(sha(raw) == TRANSITION_SHA256, 'Pinned Para 12 publication transition')
    transition = json.loads(raw)
    require(transition['baseCommit'] == BASELINE
            and transition['baselineArchiveSha256'] == ARCHIVE_SHA256
            and set(transition['files']) == set(FILES), 'Exact Para 12 transition ancestry and paths')
    successor_path = Path(__file__).resolve().parent.parent / 'juz-13-deep-review-2026-12-08/retained_identity.py'
    spec = importlib.util.spec_from_file_location('para13_retained_identity', successor_path)
    successor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(successor)
    retained = successor.verified_baseline_inputs(repo)
    return {path: validate_current_file(path, originals[path], retained.get(path, (repo / path).read_bytes()),
                                       transition['files'][path]) for path in FILES}
