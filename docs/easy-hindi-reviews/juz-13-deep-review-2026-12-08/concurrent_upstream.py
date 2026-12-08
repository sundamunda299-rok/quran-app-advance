#!/usr/bin/env python3
"""Authenticate the two sibling publications without rewriting either receipt.

This module only supplies exact file identities. Reader and semantic checks must
continue to read the live source, export and Android data, never archive bytes.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from para15_rereview_publication import verified_publication as verified_rereview


DIRECTORY = Path('docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08')
BASELINE = '23160b24a604aee734f07bf6cd612562a80125a8'
FIRST_HEAD = '30766ca4471fefc100c2faa9134a4fea65959f43'
FIRST_TREE = 'd68de9370cbcdbdc2fe189587b62ae774da3a8af'
UPSTREAM_HEAD = 'df9bf2f7464056d071d3d8cd7e30392a1a50b47b'
UPSTREAM_TREE = '976569d0b5c69f5e86f296334c554d041c10afd9'
BASELINE_ARCHIVE_SHA256 = '3c0db1bba6c9adf2f7619ea5f2319889c180be2cb9f0f43dfffd328fa71978cb'
UPSTREAM_ARCHIVE_SHA256 = '19dad979c87cbdc615dc9e792da48becf63c01f7e845661305468765e895a8ab'
FIRST_ARCHIVE_SHA256 = '62fbe186c7d1db6137045a9832cde76403f3d99ac8b90731f7e8a319208cec0c'
ORIGINAL_TRANSITION_SHA256 = 'd3331b5ff5cf963d1953e587178d6d12dee630ac6cd43558af51163ad0df824e'
INTEGRATION_SHA256 = '8ef0ea13234b58ca1e039bb12353a05fc8500c200319cb4103e8ac856a3007f2'


def content_paths(surahs):
    return tuple(f'{directory}/{prefix}{surah:03}.json'
                 for directory, prefix in (
                     ('source-vault/easy-hindi', 'surah-'),
                     ('data/easy-hindi', ''),
                     ('app/src/main/assets/easy-hindi', ''))
                 for surah in surahs)


PARA13_CONTENT = content_paths((12, 13, 14))
PARA15_CONTENT = content_paths((17, 18))
SHARED_FILES = (
    'app/src/main/assets/easy-hindi/manifest.json',
    'data/easy-hindi/manifest.json',
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py',
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
)
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
UPSTREAM_MODULE = 'tools/para15_publication.py'
ORIGINAL_TRANSITION = str(DIRECTORY / 'publication-transition.json')
PARA13_CODE = tuple(str(DIRECTORY / name) for name in ('retained_identity.py', 'verify.py'))
INTEGRATION_FILES = SHARED_FILES + (WORKFLOW,) + PARA13_CODE
ORIGINAL_FILES = PARA13_CONTENT + SHARED_FILES + (WORKFLOW, BUILDER)
FIRST_ARCHIVE_FILES = (ORIGINAL_TRANSITION, str(DIRECTORY / 'scope.json'), *PARA13_CODE,
                       str(DIRECTORY / 'README.md'),
                       str(DIRECTORY / 'tests/local-verification-summary.json'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(repo, relative, expected):
    raw = (repo / DIRECTORY / relative).read_bytes()
    require(sha(raw) == expected, 'Pinned archive: ' + relative)
    return json.loads(gzip.decompress(raw))


def in_scope(ref, para):
    surah, ayah = map(int, ref.split(':'))
    if para == 13:
        return (surah == 12 and 53 <= ayah <= 111) or (surah == 13 and 1 <= ayah <= 43) or (surah == 14 and 1 <= ayah <= 52)
    return (surah == 17 and 1 <= ayah <= 111) or (surah == 18 and 1 <= ayah <= 74)


def rows(raw, path):
    data = json.loads(raw)
    surah = int(Path(path).stem.removeprefix('surah-'))
    if path.startswith('app/src/main/assets/'):
        require(data.get('format') == 2 and data.get('surah') == surah,
                'Known runtime envelope: ' + path)
        return data, {f'{surah}:{number}': row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Source/export row list: ' + path)
    indexed = {row['ref']: row for row in data}
    require(len(indexed) == len(data), 'Unique source/export references: ' + path)
    return data, indexed


def validate_content(path, before, after, para, changed_refs=None):
    """Check scope separately from hashes, including same-surah para boundaries."""
    require(para in (13, 15) and path in (PARA13_CONTENT if para == 13 else PARA15_CONTENT),
            'Known content transition path: ' + path)
    old_data, old_rows = rows(before, path)
    new_data, new_rows = rows(after, path)
    require(list(old_rows) == list(new_rows), 'Unchanged canonical row order: ' + path)
    changed = [ref for ref in old_rows if old_rows[ref] != new_rows[ref]]
    require(all(in_scope(ref, para) for ref in changed), f'Outside-Para-{para} row changed: ' + path)
    if changed_refs is not None:
        require(changed == changed_refs, 'Exact original reviewed row delta: ' + path)
    if isinstance(old_data, dict):
        require({k: v for k, v in old_data.items() if k != 'verses'}
                == {k: v for k, v in new_data.items() if k != 'verses'},
                'Runtime envelope changed: ' + path)


def _verified_original_publication(repo, predecessor_inputs=None):
    """Authenticate the immutable original sibling publications and receipts.

When a successor supplies predecessor bytes, it must authenticate the complete
live successor first. This internal function never supplies semantic test data.
"""
    repo = Path(repo)
    predecessor_inputs = predecessor_inputs or {}

    def original_input(path):
        return predecessor_inputs[path] if path in predecessor_inputs else (repo / path).read_bytes()

    upstream = archive(repo, 'concurrent-upstream.json.gz', UPSTREAM_ARCHIVE_SHA256)
    first = archive(repo, 'readings/pre-integration-publication.json.gz', FIRST_ARCHIVE_SHA256)
    baseline = archive(repo, 'baseline.json.gz', BASELINE_ARCHIVE_SHA256)
    require({k: v for k, v in upstream.items() if k not in ('files', 'beforeFiles')} == {
        'baseCommit': BASELINE, 'upstreamCommit': UPSTREAM_HEAD, 'upstreamTree': UPSTREAM_TREE,
        'firstPara13Head': FIRST_HEAD}, 'Exact concurrent publication ancestry')
    require(set(upstream['files']) == set(PARA15_CONTENT + SHARED_FILES + (UPSTREAM_MODULE,))
            and set(upstream['beforeFiles']) == set(PARA15_CONTENT + SHARED_FILES),
            'Exact concurrent publication paths')
    require({k: v for k, v in first.items() if k != 'files'} == {
        'head': FIRST_HEAD, 'tree': FIRST_TREE} and set(first['files']) == set(FIRST_ARCHIVE_FILES),
        'Exact first publication ancestry and paths')
    require(set(baseline) == {'baseCommit', 'files'} and baseline['baseCommit'] == BASELINE
            and set(baseline['files']) == set(ORIGINAL_FILES), 'Exact original baseline ancestry and paths')

    original_raw = (repo / ORIGINAL_TRANSITION).read_bytes()
    require(sha(original_raw) == ORIGINAL_TRANSITION_SHA256
            and original_raw == first['files'][ORIGINAL_TRANSITION].encode(),
            'Original publication receipt remains unchanged')
    original = json.loads(original_raw)
    require(original['baseCommit'] == BASELINE
            and original['baselineArchiveSha256'] == BASELINE_ARCHIVE_SHA256
            and set(original['files']) == set(ORIGINAL_FILES), 'Exact original transition ancestry and paths')
    require((repo / UPSTREAM_MODULE).read_bytes() == upstream['files'][UPSTREAM_MODULE].encode(),
            'Immutable upstream publication module')

    for path, entry in original['files'].items():
        before = baseline['files'][path].encode()
        require(sha(before) == entry['beforeSha256'], 'Original transition predecessor: ' + path)
        if path in PARA13_CONTENT:
            current = original_input(path)
            require(sha(current) == entry['afterSha256'], 'Exact original Para 13 content: ' + path)
            validate_content(path, before, current, 13, entry['changedRefs'])
        elif path == BUILDER:
            require(sha(original_input(path)) == entry['afterSha256'], 'Original builder identity')
        if path in SHARED_FILES:
            require(upstream['beforeFiles'][path].encode() == before,
                    'Common sibling predecessor: ' + path)

    content = {}
    for path in PARA15_CONTENT:
        before, after = (upstream[key][path].encode() for key in ('beforeFiles', 'files'))
        require(original_input(path) == after, 'Exact upstream content: ' + path)
        validate_content(path, before, after, 15)
        content[path] = {'beforeSha256': sha(before), 'afterSha256': sha(after)}

    integration_raw = (repo / DIRECTORY / 'integration-publication.json').read_bytes()
    require(sha(integration_raw) == INTEGRATION_SHA256, 'Pinned integration publication receipt')
    integration = json.loads(integration_raw)
    require({k: v for k, v in integration.items() if k != 'files'} == {
        'baseCommit': BASELINE, 'firstPara13Head': FIRST_HEAD, 'firstPara13Tree': FIRST_TREE,
        'upstreamCommit': UPSTREAM_HEAD, 'upstreamTree': UPSTREAM_TREE,
        'concurrentArchiveSha256': UPSTREAM_ARCHIVE_SHA256,
        'firstPublicationArchiveSha256': FIRST_ARCHIVE_SHA256,
        'originalTransitionSha256': ORIGINAL_TRANSITION_SHA256}, 'Exact integration ancestry')
    require(set(integration['files']) == set(INTEGRATION_FILES), 'Exact integration publication paths')
    for path, entry in integration['files'].items():
        keys = {'beforeSha256', 'afterSha256'} | ({'upstreamSha256'} if path in SHARED_FILES else set())
        require(set(entry) == keys, 'Exact integration entry fields: ' + path)
        predecessor = (sha(first['files'][path].encode()) if path in PARA13_CODE
                       else original['files'][path]['afterSha256'])
        require(entry['beforeSha256'] == predecessor, 'Exact integration predecessor: ' + path)
        if path in SHARED_FILES:
            require(entry['upstreamSha256'] == sha(upstream['files'][path].encode()),
                    'Exact integration upstream identity: ' + path)
        require(entry['afterSha256'] == sha(original_input(path)),
                'Exact merged publication identity: ' + path)
    return {'content': content, 'integration': integration['files']}


def verified_publication(repo):
    """Authenticate current rereview bytes and compose their exact identities."""
    successor = verified_rereview(repo)
    original = _verified_original_publication(repo, successor['predecessors'])
    result = {kind: {path: dict(entry) for path, entry in values.items()}
              for kind, values in original.items()}
    for kind in ('content', 'integration'):
        for path, entry in result[kind].items():
            if path in successor['files']:
                followup = successor['files'][path]
                require(entry['afterSha256'] == followup['beforeSha256'],
                        'Exact rereview predecessor after sibling publication: ' + path)
                entry['afterSha256'] = followup['afterSha256']
    # The original sibling integration did not change the builder. The new
    # version metadata has its own exact successor identity; original_input()
    # above has already checked its predecessor against the original receipt.
    builder = successor['files'][BUILDER]
    result['integration'][BUILDER] = {key: builder[key] for key in ('beforeSha256', 'afterSha256')}
    return result
