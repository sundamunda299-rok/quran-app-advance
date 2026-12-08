"""Exact live successors of the accepted Para23 and Para25 publications.

Both published parent trees remain authenticated and reconstructable. Original
receipts, transition tables and replay code are never repinned. Only exact
parent digest/blob pairs advance to the separately reviewed combined inputs.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import re

import para23_29_integration as predecessor

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
RECORD = DIRECTORY + '/para25-integration.json'
RECORD_SHA256 = 'b380fdc009f8711a94ed9bc96fdbc32cba8e7ddfc6538207c1129dbaee32746d'
IDENTITY_PATH = DIRECTORY + '/para25-parent-identities.json'
IDENTITY_SHA256 = 'ae13c7ddbdb7484e595e6dab1e5d5cd15044c358d6890cd0c687e0da77ab5040'
ARCHIVE_PATH = DIRECTORY + '/para25-parent-overwrites.json.gz'
ARCHIVE_SHA256 = 'f4a3287c978207ee350e20ebdd6c91ba515cbd558403d6d84161d6673026d528'
ADAPTER_PATH = 'tools/para23_25_integration.py'
EDITION = '1.3.62'
PARENTS = {
    'para23': ('91dd2a4082d9c69fec192bf0fb99a9cd9237d529',
               '32a17d6ebe47423abec403956562197a8cb2571e'),
    'para25': ('3550508d6b5e428d8e3413bb3f0bc05988b783b0',
               '605651e22146a1f31b806b358d7fcc37062aff5e'),
}
NEW_INPUTS = frozenset({IDENTITY_PATH, ARCHIVE_PATH,
    DIRECTORY + '/retained_para25.py', DIRECTORY + '/test_retained_para25.py'})
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ACCEPTED_NATIVE_REPLACEMENTS = frozenset({
    'juzTwentyToThirtyKeepsCompleteHindiMeanings',
    'reviewedBaseMeaningsAndOriginalNotesStayVisible',
})
PARA23_NATIVE_ENHANCEMENTS = frozenset({
    'juzTwentyThreeAndFourIndependentHindiReverseTargetsAtBothWidths',
    'juzTwentyThreeAndFourReviewedLiteralTargetsStayExactAtBothWidths',
    'juzTwentyThreeAndFourReviewedWordMeaningsAreVisibleAtBothWidths',
    'juzTwentyThreeShortHindiTapAndHoldKeepExactTarget',
})
require = predecessor.require
identity = predecessor.identity
tree_sha = predecessor.tree_sha
native_methods = predecessor.native_methods
para23_neighbor_digest = predecessor.para23_neighbor_digest
para22_neighbor_matches = predecessor.para22_neighbor_matches
archived_predecessors = predecessor.archived_predecessors


def record(repo=ROOT):
    repo = Path(repo)
    raw = (repo / RECORD).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == RECORD_SHA256,
            'Para23/25 integration record changed')
    value = json.loads(raw)
    require(value['edition'] == EDITION and set(value['parents']) == set(PARENTS),
            'Exact Para23/25 publication inventory required')
    for label, (commit, tree) in PARENTS.items():
        entry = value['parents'][label]
        require(entry['commit'] == commit and entry['tree'] == tree,
                'Exact published parent ancestry required: ' + label)
    require(value['parentIdentitySha256'] == IDENTITY_SHA256
            and value['parentArchiveSha256'] == ARCHIVE_SHA256,
            'Published parent snapshot bindings changed')
    require(set(value['newInputs']) == NEW_INPUTS, 'Exact new replay input inventory')
    template = re.sub(r"^RECORD_SHA256 = '[^']+'$", "RECORD_SHA256 = 'RECORD_DIGEST'",
                      (repo / ADAPTER_PATH).read_text(), count=1, flags=re.M).encode()
    require(hashlib.sha256(template).hexdigest() == value['adapterTemplateSha256'],
            'Para23/25 integration adapter changed')
    return value


def advance_digest(path, expected, value=None):
    entry = (value if value is not None else record())['files'].get(path)
    if entry and any(expected == before[0] for before in entry['before']):
        return entry['after'][0]
    return expected


def advance_identity(path, digest, blob, value=None):
    entry = (value if value is not None else record())['files'].get(path)
    if entry and [digest, blob] in entry['before']:
        return tuple(entry['after'])
    return digest, blob


def published_digest(path, expected):
    value = record()
    entry = value['files'].get(path)
    if entry and any(expected == before[0] for before in entry['before']):
        return entry['after'][0]
    return advance_digest(path, predecessor.published_digest(path, expected), value)


def published_identity(path, digest, blob):
    value = record()
    entry = value['files'].get(path)
    if entry and [digest, blob] in entry['before']:
        return tuple(entry['after'])
    return advance_identity(path, *predecessor.published_identity(path, digest, blob), value)


def load_parents(repo=ROOT):
    repo = Path(repo)
    expected = record(repo)
    raw = (repo / IDENTITY_PATH).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == IDENTITY_SHA256,
            'Published parent identity changed')
    baselines = json.loads(raw)
    raw = (repo / ARCHIVE_PATH).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == ARCHIVE_SHA256,
            'Published parent overwrite archive changed')
    archives = json.loads(gzip.decompress(raw))
    require(set(baselines) == set(archives) == set(PARENTS),
            'Exact two published parent snapshots required')
    restored = {}
    for label, (commit, tree) in PARENTS.items():
        baseline, archive = baselines[label], archives[label]
        require(baseline['commit'] == archive['commit'] == commit
                and baseline['tree'] == archive['tree'] == tree,
                'Published parent snapshot ancestry changed: ' + label)
        require(tree_sha(baseline['files']) == tree,
                'Published parent identity differs from its Git tree: ' + label)
        require(set(archive['files']) == set(expected['parents'][label]['overwrittenPaths']),
                'Exact published parent restoration inventory required: ' + label)
        restored[label] = {}
        for path, encoded in archive['files'].items():
            raw = base64.b64decode(encoded, validate=True)
            entry = baseline['files'][path]
            require(identity(raw) == (entry['sha256'], entry['gitBlob']),
                    'Archived bytes differ from published Git object: ' + label + ' ' + path)
            restored[label][path] = raw
    return baselines, restored


def authenticate_live(repo=ROOT, value=None):
    repo = Path(repo)
    value = value if value is not None else record(repo)
    baselines, restored = load_parents(repo)
    for label, baseline in baselines.items():
        changed = set()
        for path, entry in baseline['files'].items():
            actual = repo / path
            require(actual.is_file() and not actual.is_symlink(),
                    'Missing or redirected published input: ' + path)
            mode = '100755' if actual.stat().st_mode & 0o111 else '100644'
            require(mode == entry['mode'], 'Published input mode changed: ' + path)
            before = (entry['sha256'], entry['gitBlob'])
            expected = advance_identity(path, *before, value)
            require(identity(actual.read_bytes()) == expected,
                    'Integrated publication input changed: ' + path)
            if before != expected:
                changed.add(path)
        require(changed == set(value['parents'][label]['overwrittenPaths']),
                'Exact published parent live successor inventory required: ' + label)
        original = restored[label].get(NATIVE, (repo / NATIVE).read_bytes())
        require(native_methods(original.decode()) == baseline['nativeMethodNames'],
                'Published native inventory differs from its Git object: ' + label)
    accepted = set(baselines['para25']['nativeMethodNames'])
    previous = set(baselines['para23']['nativeMethodNames'])
    from para25_publication import ADDED_NATIVE_METHODS as CURRENT_ADDED_METHODS
    require(len(previous) == 185 and len(accepted) == 189
            and accepted == previous | CURRENT_ADDED_METHODS
            and not previous & CURRENT_ADDED_METHODS,
            'Exactly185 retained method names and four named Para25 additions are required')
    source = (repo / NATIVE).read_text()
    require(set(native_methods(source)) == accepted,
            'All189 accepted native methods must remain enabled')
    from para29_publication import native_method_bodies
    originals = {}
    for label in PARENTS:
        raw = restored[label].get(NATIVE, (repo / NATIVE).read_bytes())
        originals[label] = native_method_bodies(raw.decode())
    changed = {name for name in previous if originals['para23'][name] != originals['para25'][name]}
    require(changed == ACCEPTED_NATIVE_REPLACEMENTS | PARA23_NATIVE_ENHANCEMENTS,
            'Only the exact reviewed native body differences may be combined')
    expected_bodies = originals['para23'] | {
        name: originals['para25'][name]
        for name in CURRENT_ADDED_METHODS | ACCEPTED_NATIVE_REPLACEMENTS}
    actual_bodies = native_method_bodies(source)
    require(set(actual_bodies) == set(expected_bodies),
            'Exact native body union from both published parents required')
    for name, body in expected_bodies.items():
        require(actual_bodies[name] == body, 'Published native test body changed: ' + name)
    return baselines, restored


def verify_integration(repo=ROOT):
    repo = Path(repo)
    value = record(repo)
    # Authenticate every original immutable record independently. Their full
    # verifiers run unchanged in the exact published Para23 replay snapshot.
    layer = predecessor
    while layer is not None:
        prior = layer.record(repo)
        for path, expected in prior.get('retainedEvidence', {}).items():
            require(identity((repo / path).read_bytes()) == tuple(expected),
                    'Original review receipt or reading ledger changed: ' + path)
        layer = getattr(layer, 'predecessor', None)
    for path, entry in value['files'].items():
        require(identity((repo / path).read_bytes()) == tuple(entry['after']),
                'Integrated publication input changed: ' + path)
    for path, expected in value['newInputs'].items():
        require(identity((repo / path).read_bytes()) == tuple(expected),
                'New retained review input changed: ' + path)
    authenticate_live(repo, value)
    manifest = json.loads((repo / 'app/src/main/assets/easy-hindi/manifest.json').read_text())
    require(manifest['version'] == EDITION, 'Combined Para23/25 edition changed')
    return value
