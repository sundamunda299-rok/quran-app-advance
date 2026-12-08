#!/usr/bin/env python3
"""Authenticate Para 13 before replaying earlier whole-file review pins.

The earlier reviews include unrelated verses in their whole-Surah digests.
Only this separately recorded publication may advance those bytes. Every
outside-Para-13 row remains identical; the current verifier independently
checks all published Para 13 rows, reading receipts and semantic expectations.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

DIRECTORY = Path('docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08')
BASELINE = '23160b24a604aee734f07bf6cd612562a80125a8'
ARCHIVE_SHA256 = '3c0db1bba6c9adf2f7619ea5f2319889c180be2cb9f0f43dfffd328fa71978cb'
TRANSITION_SHA256 = 'd3331b5ff5cf963d1953e587178d6d12dee630ac6cd43558af51163ad0df824e'
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (12, 13, 14))
METADATA_FILES = ('tools/build_easy_hindi.py', 'data/easy-hindi/manifest.json',
                  'app/src/main/assets/easy-hindi/manifest.json')
REVIEW_FILES = (
    '.github/workflows/verify-offline-content.yml',
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py',
)
FILES = CONTENT_FILES + METADATA_FILES + REVIEW_FILES


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 12 and 53 <= ayah <= 111) or (surah == 13 and 1 <= ayah <= 43) or (surah == 14 and 1 <= ayah <= 52)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in (12, 13, 14), 'Known runtime envelope')
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Source/export row list')
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Unique source/export references')
    return rows


def validate_current_file(path, before, current, receipt):
    require(path in FILES, 'Known Para 13 transition path')
    require(sha(before) == receipt['beforeSha256'], 'Original prior-audit input identity: ' + path)
    require(sha(current) == receipt['afterSha256'], 'Exact Para 13 publication identity: ' + path)
    if path in CONTENT_FILES:
        original, published = rows_by_ref(before, path), rows_by_ref(current, path)
        require(list(original) == list(published), 'Unchanged canonical row order: ' + path)
        changed = [ref for ref in original if original[ref] != published[ref]]
        require(all(in_scope(ref) for ref in changed), 'Outside-Para-13 row changed: ' + path)
        require(changed == receipt['changedRefs'], 'Exact reviewed Para 13 row delta: ' + path)
        if path.startswith('app/src/main/assets/'):
            original_envelope, published_envelope = json.loads(before), json.loads(current)
            original_envelope.pop('verses')
            published_envelope.pop('verses')
            require(original_envelope == published_envelope, 'Runtime envelope changed: ' + path)
    else:
        expected = 'audit_metadata' if path in METADATA_FILES else 'review_integration'
        require(receipt['kind'] == expected, 'Only explicit metadata/review inputs may advance')
    return before


def baseline_inputs(repo):
    raw = (repo / DIRECTORY / 'baseline.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned Para 13 baseline archive')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == BASELINE and set(archive['files']) == set(FILES),
            'Exactly eighteen original Para 13 content/metadata/review inputs')
    return {path: text.encode() for path, text in archive['files'].items()}


def publication_inputs(repo):
    """Authenticate the later Para 16 merge before replaying these identities."""
    helper_path = repo / 'docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/upstream_integration.py'
    spec = importlib.util.spec_from_file_location('para16_upstream_integration', helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper.publication_inputs(repo)


def verified_baseline_inputs(repo):
    originals = baseline_inputs(repo)
    raw = (repo / DIRECTORY / 'publication-transition.json').read_bytes()
    require(sha(raw) == TRANSITION_SHA256, 'Pinned Para 13 publication transition')
    transition = json.loads(raw)
    require(transition['baseCommit'] == BASELINE
            and transition['baselineArchiveSha256'] == ARCHIVE_SHA256
            and set(transition['files']) == set(FILES), 'Exact Para 13 ancestry and paths')
    # Compose the concurrent main publication through a separate exact receipt;
    # the original Para 13 archive and transition remain immutable.
    helper_path = repo / DIRECTORY / 'concurrent_upstream.py'
    spec = importlib.util.spec_from_file_location('para13_concurrent_upstream', helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    retained = publication_inputs(repo)
    integration = helper.verified_publication(repo, retained)['integration']
    effective = {}
    for path in FILES:
        receipt = dict(transition['files'][path])
        if path in integration:
            require(receipt['afterSha256'] == integration[path]['beforeSha256'],
                    'Exact original Para 13 predecessor: ' + path)
            receipt['afterSha256'] = integration[path]['afterSha256']
        effective[path] = receipt
    return {path: validate_current_file(path, originals[path], retained.get(path, (repo / path).read_bytes()),
                                       effective[path]) for path in FILES}
