#!/usr/bin/env python3
"""Authenticate this later Para 15 rereview without rewriting prior receipts.

Historical review adapters may use the returned predecessor bytes for their
historical *identity* checks. They must continue reading live rows for semantic
and reader assertions. This gate independently checks every current successor
byte, the exact reviewed row delta and both sides of the Para 15/16 boundary.
"""
import gzip
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path('docs/easy-hindi-reviews/juz-15-deep-rereview-2026-12-08')
BASELINE = '0fbb5720d13e34e6971e7b9830facc9f908377b1'
BASELINE_ARCHIVE_SHA256 = 'ccbce8aa10991e51fb1bc2ba919331bf6543d5d5c31d1cf8803fd45c81981434'
TRANSITION_SHA256 = '907e306bc9bf8cf53191815929cd6882072e5b6c15af17f1b1f6a36a863ac3a5'
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (17, 18))
METADATA_FILES = ('tools/build_easy_hindi.py', 'data/easy-hindi/manifest.json',
                  'app/src/main/assets/easy-hindi/manifest.json')
READER = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
REVIEW_FILES = (
    READER,
    'tools/validate_easy_hindi.py',
    'tools/test_easy_hindi_validation.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/concurrent_upstream.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/test_concurrent_upstream.py',
    '.github/workflows/verify-offline-content.yml',
)
FILES = CONTENT_FILES + METADATA_FILES + REVIEW_FILES
IMMUTABLE_FILES = (
    'source-vault/tanzil/quran-uthmani.txt',
    'source-vault/tanzil/quran-data.js',
    'source-vault/data-quran/word-text/uthmani-qurancom.json',
    'tools/para15_publication.py',
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def native_methods(raw):
    methods = re.findall(r'@Test\s+public void (\w+)\(', raw.decode())
    require(len(methods) == len(set(methods)), 'No duplicated native method names')
    return methods


def in_scope(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 17 and 1 <= ayah <= 111) or (surah == 18 and 1 <= ayah <= 74)


def rows(raw, path):
    data = json.loads(raw)
    surah = int(Path(path).stem.removeprefix('surah-'))
    if path.startswith('app/src/main/assets/'):
        require(data.get('format') == 2 and data.get('surah') == surah,
                'Known current runtime envelope: ' + path)
        indexed = {f'{surah}:{number}': row for number, row in data['verses'].items()}
    else:
        require(isinstance(data, list), 'Current source/export row list: ' + path)
        indexed = {row['ref']: row for row in data}
        require(len(indexed) == len(data), 'Unique current source/export references: ' + path)
    return data, indexed


def validate_content(path, before, current, changed_refs):
    """Check semantic scope independently of the immutable file-digest pins."""
    require(path in CONTENT_FILES, 'Known rereview content path: ' + path)
    old_data, old_rows = rows(before, path)
    new_data, new_rows = rows(current, path)
    require(list(old_rows) == list(new_rows), 'Unchanged canonical row order: ' + path)
    changed = [ref for ref in old_rows if old_rows[ref] != new_rows[ref]]
    require(all(in_scope(ref) for ref in changed), 'Outside-Para-15 row changed: ' + path)
    require(changed == changed_refs, 'Exact rereview row delta: ' + path)
    if isinstance(old_data, dict):
        require({k: v for k, v in old_data.items() if k != 'verses'}
                == {k: v for k, v in new_data.items() if k != 'verses'},
                'Runtime envelope changed: ' + path)
    elif path.startswith('data/easy-hindi/'):
        for ref in old_rows:
            def arabic(row):
                return [(word['id'], word['text']) for clause in row['clauses']
                        for word in clause['arTokens']]
            require(arabic(old_rows[ref]) == arabic(new_rows[ref]),
                    'Canonical Arabic word identity changed: ' + ref)


def baseline_inputs(repo=ROOT):
    raw = (Path(repo) / DIRECTORY / 'baseline-inputs.json.gz').read_bytes()
    require(sha(raw) == BASELINE_ARCHIVE_SHA256, 'Pinned Para 15 rereview baseline archive')
    archive = json.loads(gzip.decompress(raw))
    require(set(archive) == {'baseCommit', 'files', 'immutableSha256', 'nativeMethods'}
            and archive['baseCommit'] == BASELINE and set(archive['files']) == set(FILES)
            and set(archive['immutableSha256']) == set(IMMUTABLE_FILES),
            'Exact Para 15 rereview predecessor and paths')
    require(archive['nativeMethods'] == native_methods(archive['files'][READER].encode())
            and len(archive['nativeMethods']) == 165, 'Exact 165 baseline native methods')
    return archive


def transition(repo=ROOT):
    raw = (Path(repo) / DIRECTORY / 'publication-transition.json').read_bytes()
    require(sha(raw) == TRANSITION_SHA256, 'Pinned Para 15 rereview publication receipt')
    receipt = json.loads(raw)
    require(set(receipt) == {'baseCommit', 'baselineArchiveSha256', 'files', 'nativeMethods'}
            and receipt['baseCommit'] == BASELINE
            and receipt['baselineArchiveSha256'] == BASELINE_ARCHIVE_SHA256
            and set(receipt['files']) == set(FILES), 'Exact Para 15 rereview ancestry and paths')
    return receipt


def _original_published_digest(path, expected, repo=ROOT):
    """Authenticate the immutable first-publication digest transition."""
    entry = transition(repo)['files'].get(path)
    return entry['afterSha256'] if entry and expected == entry['beforeSha256'] else expected


def published_digest(path, expected, repo=ROOT):
    """Advance only exact original/sibling identities into the combined edition."""
    expected = _original_published_digest(path, expected, repo)
    from para15_rereview_integration import published_digest as integrated_digest
    return integrated_digest(path, expected, repo)


def _verified_original_publication(repo=ROOT, original_inputs=None):
    """Authenticate the unchanged first receipt, using an authenticated sibling snapshot."""
    repo = Path(repo)
    original_inputs = original_inputs or {}

    def original_input(path):
        return original_inputs[path] if path in original_inputs else (repo / path).read_bytes()

    archive, receipt = baseline_inputs(repo), transition(repo)
    predecessors = {path: value.encode() for path, value in archive['files'].items()}
    for path, entry in receipt['files'].items():
        expected_fields = {'beforeSha256', 'afterSha256', 'kind'}
        if path in CONTENT_FILES:
            expected_fields.add('changedRefs')
        require(set(entry) == expected_fields, 'Exact rereview entry fields: ' + path)
        require(entry['beforeSha256'] == sha(predecessors[path]),
                'Exact rereview predecessor identity: ' + path)
        current = original_input(path)
        require(entry['afterSha256'] == sha(current), 'Exact current rereview identity: ' + path)
        if path in CONTENT_FILES:
            require(entry['kind'] == 'reviewed_content', 'Reviewed content transition kind')
            validate_content(path, predecessors[path], current, entry['changedRefs'])
        else:
            kind = 'audit_metadata' if path in METADATA_FILES else 'review_integration'
            require(entry['kind'] == kind, 'Exact permitted metadata/review kind: ' + path)
    for path, expected in archive['immutableSha256'].items():
        require(sha(original_input(path)) == expected, 'Immutable Arabic/prior publication changed: ' + path)
    before = archive['nativeMethods']
    after = native_methods(original_input(READER))
    require(receipt['nativeMethods'] == {'before': before, 'after': after}
            and set(before).issubset(after), 'Exact current native methods, all prior methods retained')
    return {'files': receipt['files'], 'predecessors': predecessors,
            'beforeNativeMethods': before, 'nativeMethods': after}


def verified_publication(repo=ROOT):
    """Require the complete live sibling union before supplying historical identities."""
    from para15_rereview_integration import verified_publication as integrated_publication
    result = integrated_publication(repo)
    return {'files': {path: {'beforeSha256': entry['baselineSha256'],
                            'afterSha256': entry['afterSha256']}
                      for path, entry in result['files'].items()},
            'predecessors': result['baselineInputs'],
            'beforeNativeMethods': result['baselineNativeMethods'],
            'nativeMethods': result['nativeMethods']}


if __name__ == '__main__':
    result = verified_publication()
    print(json.dumps({'authenticatedFiles': len(result['files']),
                      'preservedNativeMethods': len(result['beforeNativeMethods']),
                      'currentNativeMethods': len(result['nativeMethods']),
                      'baseCommit': BASELINE}, indent=2))
