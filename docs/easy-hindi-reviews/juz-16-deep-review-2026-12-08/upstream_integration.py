#!/usr/bin/env python3
"""Authenticate the accepted Para 13 merge without rewriting prior receipts.

The immutable record identifies the exact df9 -> 0fbb publication. A separately
reviewed successor map authenticates the nineteen overlapping files before any
pre-Para-16 bytes can be supplied to historical identity checks. Semantic readers
continue to read live source, export and runtime data.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re


DIRECTORY = Path('docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08')
PARA13 = 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/'
BASELINE = 'df9bf2f7464056d071d3d8cd7e30392a1a50b47b'
UPSTREAM = '0fbb5720d13e34e6971e7b9830facc9f908377b1'
UPSTREAM_TREE = '10e6e761994dc6df1b72dbdbf6719564bb0abd4a'
PARA16_HEAD = '901f69b19331cd597e9e9c0a37bfc29be4f8ec67'
PARA16_TREE = '41e67dfe9c15d6180efbea1998d77833856d91b3'
ARCHIVE_SHA256 = '380703945aff6fd6952985f9c6a28478da10a1805aa67bfbcbf97bd52f345c89'
RECORD_SHA256 = 'a38c5d747b662ad26c9943d35abdc4a0609067662fb326af29d1b9f5f6962213'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
MANIFESTS = ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json')


def content_paths(surahs):
    return tuple(f'{directory}/{prefix}{surah:03}.json'
                 for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                           ('data/easy-hindi', ''),
                                           ('app/src/main/assets/easy-hindi', ''))
                 for surah in surahs)


PARA13_CONTENT = content_paths((12, 13, 14))
PARA16_CONTENT = content_paths((18, 19, 20))
ORIGINAL_TRANSITION_FILES = PARA16_CONTENT + MANIFESTS + (WORKFLOW, BUILDER, NATIVE)
UPSTREAM_MODIFIED = PARA13_CONTENT + MANIFESTS + (WORKFLOW, BUILDER, NATIVE) + (
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py',
)
PARA13_ADAPTER_FILES = tuple(
    PARA13 + name for name in ('concurrent_upstream.py', 'retained_identity.py',
                              'verify.py', 'test_concurrent_upstream.py'))
REPLAY_FILES = PARA16_CONTENT + MANIFESTS + (WORKFLOW, BUILDER, NATIVE, 'tools/para15_publication.py') + PARA13_ADAPTER_FILES
INTEGRATION_INPUTS = tuple(str(DIRECTORY / name) for name in (
    'upstream_integration.py', 'upstream-integration.json', 'upstream-before-para16.json.gz'))
UPDATED_GATE_INPUTS = (str(DIRECTORY / 'verify.py'), str(DIRECTORY / 'test_review_gate.py'),
                       'tools/para16_publication.py')
ORIGINAL_SCOPE_FIELDS = ('baselineCommit', 'preservedFileSha256', 'preservedKahfRows',
                         'baselineNativeMethods', 'reviewedSourceRows', 'expectedCounts')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_records(repo):
    repo = Path(repo)
    raw_record = (repo / DIRECTORY / 'upstream-integration.json').read_bytes()
    require(sha(raw_record) == RECORD_SHA256, 'Pinned Para 13 integration record')
    record = json.loads(raw_record)
    raw_archive = (repo / DIRECTORY / 'upstream-before-para16.json.gz').read_bytes()
    require(sha(raw_archive) == ARCHIVE_SHA256 == record['archiveSha256'],
            'Pinned accepted upstream archive')
    archive = json.loads(gzip.decompress(raw_archive))
    metadata = {'format': 1, 'baselineCommit': BASELINE, 'upstreamCommit': UPSTREAM,
                'upstreamTree': UPSTREAM_TREE,
                'upstreamParents': [BASELINE, 'f07f1ef0232acaa59fc8a7f4d9a540a07cafa9d9'],
                'para16Head': PARA16_HEAD, 'para16Tree': PARA16_TREE}
    require({k: archive[k] for k in metadata} == metadata
            and {k: record[k] for k in metadata} == metadata,
            'Exact accepted upstream and Para 16 ancestry')
    require(set(archive) == set(metadata) | {'files', 'originalPara16Scope'},
            'Exact archived upstream fields')
    require(set(record) == set(metadata) | {'archiveSha256', 'originalPara16ScopeSha256',
                                           'files', 'identityReplaySha256', 'nativeMethods'},
            'Exact upstream record fields')
    require(set(archive['files']) == set(record['identityReplaySha256']) == set(REPLAY_FILES),
            'Exactly nineteen identity replay paths')
    for path, text in archive['files'].items():
        require(sha(text.encode()) == record['identityReplaySha256'][path],
                'Exact upstream archived input: ' + path)
    require(sha(archive['originalPara16Scope'].encode()) == record['originalPara16ScopeSha256'],
            'Original Para 16 preservation receipt')
    original_scope = json.loads(archive['originalPara16Scope'])
    require(original_scope['baselineCommit'] == BASELINE
            and len(original_scope['preservedFileSha256']) == 1164,
            'All original df9 preservation pins remain recorded')
    files = record['files']
    require(len(files) == 150
            and {p for p, entry in files.items() if entry['status'] == 'M'} == set(UPSTREAM_MODIFIED)
            and sum(entry['status'] == 'A' for entry in files.values()) == 132,
            'Exact accepted upstream publication scope')
    for path, entry in files.items():
        require(set(entry) == {'status', 'beforeSha256', 'upstreamSha256'},
                'Exact upstream transition fields: ' + path)
        require(entry['status'] in ('M', 'A') and (entry['status'] != 'A'
                or (path.startswith(PARA13) and entry['beforeSha256'] is None)),
                'Only recorded Para 13 additions and modifications')
        if path in archive['files']:
            require(entry['upstreamSha256'] == record['identityReplaySha256'][path],
                    'Consistent archived upstream identity: ' + path)
    old_pins = original_scope['preservedFileSha256']
    require(set(files).intersection(old_pins) == set(PARA13_CONTENT),
            'Only nine recorded Para 13 content files advance df9 preservation pins')
    for path in PARA13_CONTENT:
        require(files[path]['beforeSha256'] == old_pins[path],
                'Exact df9 content predecessor: ' + path)
    upstream_methods = re.findall(r'@Test\s+public void (\w+)\(', archive['files'][NATIVE])
    require(len(upstream_methods) == len(set(upstream_methods)) == 165
            and sorted(upstream_methods) == record['nativeMethods']
            and len(original_scope['baselineNativeMethods']) == 161
            and set(original_scope['baselineNativeMethods']).issubset(upstream_methods),
            'Accepted upstream retains 161 methods and contributes exactly four')
    return record, archive


def validate_para16_boundary(path, before, current):
    """Independently constrain each replayed Quran file to the reviewed para."""
    require(path in PARA16_CONTENT, 'Known Para 16 content replay path')
    original, published = json.loads(before), json.loads(current)
    surah = int(Path(path).stem.removeprefix('surah-'))
    if isinstance(original, dict):
        require(isinstance(published, dict), 'Runtime envelope type retained: ' + path)
        require({k: v for k, v in original.items() if k != 'verses'}
                == {k: v for k, v in published.items() if k != 'verses'},
                'Runtime envelope retained: ' + path)
        old_rows, new_rows = original['verses'], published['verses']
        in_scope = lambda ref: surah in (19, 20) or int(ref) >= 75
    else:
        old_rows = {row['ref']: row for row in original}
        new_rows = {row['ref']: row for row in published}
        require(len(old_rows) == len(original) and len(new_rows) == len(published),
                'Unique canonical references: ' + path)
        in_scope = lambda ref: surah in (19, 20) or int(ref.split(':')[1]) >= 75
    require(list(old_rows) == list(new_rows), 'Canonical row order retained: ' + path)
    require(all(in_scope(ref) or old_rows[ref] == new_rows[ref] for ref in old_rows),
            'Outside-Para-16 row changed: ' + path)


def verify_publication_files(repo, record, archive, transitions):
    repo = Path(repo)
    require(set(transitions) == set(REPLAY_FILES), 'Exactly nineteen current successor paths')
    retained = {}
    for path in REPLAY_FILES:
        transition = transitions[path]
        require(len(transition) == 2 and transition[0] == record['identityReplaySha256'][path],
                'Exact accepted upstream predecessor: ' + path)
        current = (repo / path).read_bytes()
        require(sha(current) == transition[1], 'Exact integrated successor identity: ' + path)
        before = archive['files'][path].encode()
        if path in PARA16_CONTENT:
            validate_para16_boundary(path, before, current)
        retained[path] = before
    for path, entry in record['files'].items():
        if path not in retained:
            require(sha((repo / path).read_bytes()) == entry['upstreamSha256'],
                    'Accepted upstream content or evidence changed: ' + path)
    return retained


def verify_prior_digest_chain(record, original, upstream):
    require(set(original) == set(ORIGINAL_TRANSITION_FILES), 'Exactly fourteen original digest transitions')
    for path, transition in original.items():
        predecessor = (record['files'][path]['beforeSha256'] if path in record['files']
                       else record['identityReplaySha256'][path])
        require(len(transition) == 2 and transition[0] == predecessor,
                'Exact original df9 digest predecessor: ' + path)
        require(path in upstream and transition[1] == upstream[path][1],
                'Both historical chains identify the same current successor: ' + path)


def publication_inputs(repo):
    """Return old bytes only after proving the exact live combined publication."""
    record, archive = read_records(repo)
    spec = importlib.util.spec_from_file_location('para16_integration_digests',
                                                Path(repo) / 'tools/para16_publication.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    verify_prior_digest_chain(record, module.TRANSITIONS, module.UPSTREAM_TRANSITIONS)
    return verify_publication_files(repo, record, archive, module.UPSTREAM_TRANSITIONS)


def verify_preserved_files(repo, scope):
    record, archive = read_records(repo)
    publication_inputs(repo)
    original = json.loads(archive['originalPara16Scope'])
    for field in ORIGINAL_SCOPE_FIELDS:
        require(scope[field] == original[field], 'Original Para 16 receipt changed: ' + field)
    original_inputs = original['finalInputSha256']
    require(len(original_inputs) == 28
            and set(scope['finalInputSha256']) == set(original_inputs) | set(PARA13_ADAPTER_FILES + INTEGRATION_INPUTS),
            'Exactly 28 retained and seven explicit additional final input pins')
    for path, expected in original_inputs.items():
        if path not in REPLAY_FILES + UPDATED_GATE_INPUTS:
            require(scope['finalInputSha256'][path] == expected,
                    'Original authored fixture pin changed: ' + path)
            require(sha((Path(repo) / path).read_bytes()) == expected,
                    'Original authored fixture input changed: ' + path)
    require(scope['upstreamIntegration'] == {
        'record': str(DIRECTORY / 'upstream-integration.json'), 'recordSha256': RECORD_SHA256,
        'upstreamCommit': UPSTREAM, 'upstreamTree': UPSTREAM_TREE},
        'Scope identifies exact accepted upstream publication')
    for path, expected in scope['preservedFileSha256'].items():
        if path in record['files']:
            entry = record['files'][path]
            require(entry['beforeSha256'] == expected, 'Exact preserved predecessor: ' + path)
            expected = entry['upstreamSha256']
        require(sha((Path(repo) / path).read_bytes()) == expected, 'Preserved file changed: ' + path)
    return record


def verify_native_methods(scope, methods, record):
    require(len(methods) == len(set(methods)) == 165
            and sorted(methods) == record['nativeMethods']
            and set(scope['baselineNativeMethods']).issubset(methods),
            'All 161 original and four accepted upstream native methods remain enabled')
