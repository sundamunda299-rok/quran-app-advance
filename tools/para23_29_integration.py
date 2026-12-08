"""Exact live successors of the accepted Para23 and Para29 publications.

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

import para18_23_integration as predecessor

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
RECORD = DIRECTORY + '/para29-integration.json'
RECORD_SHA256 = 'dae90d9dac229d5479f7e455f77c4d2722abbe06da3c183cac9a999234fdaf58'
IDENTITY_PATH = DIRECTORY + '/para29-parent-identities.json'
IDENTITY_SHA256 = 'acbd38029088b130d9a63b02c280ce80f624e6dd9a2e239a6f3f69094a8d44f2'
ARCHIVE_PATH = DIRECTORY + '/para29-parent-overwrites.json.gz'
ARCHIVE_SHA256 = '6ed8a23f4d1c468b67cb0a5c8c6d119259de99804b94ebe5d96b31e45f5c4e82'
ADAPTER_PATH = 'tools/para23_29_integration.py'
EDITION = '1.3.61'
PARENTS = {
    'para23': ('e2ca740de78f86c55be8c213694cfc7e5fe659bb',
               '35741fcf244e36d0e0432129153633a28289ce6c'),
    'para29': ('6a36f6e8c7b39085a868179df40db60900ca5509',
               'ca13e60048ccfdb28d0f591574be1fab929b5b55'),
}
NEW_INPUTS = frozenset({IDENTITY_PATH, ARCHIVE_PATH,
    DIRECTORY + '/retained_para29.py', DIRECTORY + '/test_retained_para29.py'})
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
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
            'Para23/29 integration record changed')
    value = json.loads(raw)
    require(value['edition'] == EDITION and set(value['parents']) == set(PARENTS),
            'Exact Para23/29 publication inventory required')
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
            'Para23/29 integration adapter changed')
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
    accepted = set(baselines['para29']['nativeMethodNames'])
    previous = set(baselines['para23']['nativeMethodNames'])
    from para29_publication import CURRENT_ADDED_METHODS
    require(len(previous) == 180 and len(accepted) == 185
            and accepted == previous | CURRENT_ADDED_METHODS
            and not previous & CURRENT_ADDED_METHODS,
            'Exactly180 retained methods and five named Para29 additions are required')
    source = (repo / NATIVE).read_text()
    require(set(native_methods(source)) == accepted,
            'All185 accepted native methods must remain enabled')
    from para29_publication import native_method_bodies
    originals = {}
    for label in PARENTS:
        raw = restored[label].get(NATIVE, (repo / NATIVE).read_bytes())
        originals[label] = native_method_bodies(raw.decode())
    expected_bodies = originals['para23'] | {
        name: originals['para29'][name] for name in CURRENT_ADDED_METHODS}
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
    require(manifest['version'] == EDITION, 'Combined Para23/29 edition changed')
    return value
