"""Exact combined successors and an immutable accepted Para 18 snapshot.

The original Para 18 gate authenticates its whole accepted Git tree. Its
receipts and verifier remain unchanged; a separate replay reconstructs that
publication while the live suite exercises all 180 production reader methods.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

import para23_30_integration as predecessor

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
RECORD = DIRECTORY + '/para18-integration.json'
RECORD_SHA256 = 'e12c6561036eba160c64cd89cd1c060124a06128f6fc61c5c94bc969213a0eda'
MAIN_PARENT = 'ff72bb15fc462d1f83ea4fdd48703e4284871b50'
MAIN_TREE = '411b4c66e4a801d13b989202a6bd2546f3325608'
PARA23_PARENT = 'f23cec81e910863ea8a7ac65ebd3df587b573b49'
EDITION = '1.3.60'
IDENTITY_PATH = DIRECTORY + '/accepted-main-ff72-identity.json'
IDENTITY_SHA256 = '4c622eb365f82a8620b5677c11c55a6ef54de62ed21801e0c1370028ccef1b3a'
ARCHIVE_PATH = DIRECTORY + '/accepted-main-ff72-overwritten.json.gz'
ARCHIVE_SHA256 = '1e93154b512bdad7398b3090d872d66860015648a4513c4569f1c9410f06c605'
ADAPTER_PATH = 'tools/para18_23_integration.py'
NEW_INPUTS = frozenset({IDENTITY_PATH, ARCHIVE_PATH,
    DIRECTORY + '/retained_para18.py', DIRECTORY + '/test_retained_para18.py'})
OVERWRITTEN_PATHS = frozenset({
    '.github/workflows/verify-offline-content.yml',
    'app/src/main/assets/easy-hindi/manifest.json',
    'data/easy-hindi/manifest.json',
    'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json',
    'docs/easy-hindi-reviews/juz-23-24-review/note-cases.json',
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
    'tools/build_easy_hindi.py',
} | {f'{directory}/{prefix}{surah:03}.json'
     for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                               ('data/easy-hindi', ''),
                               ('app/src/main/assets/easy-hindi', ''))
     for surah in (36, 37, 38, 39)})

require = predecessor.require
identity = predecessor.identity
para23_neighbor_digest = predecessor.para23_neighbor_digest
para22_neighbor_matches = predecessor.para22_neighbor_matches
archived_predecessors = predecessor.archived_predecessors


def record(repo=ROOT):
    raw = (Path(repo) / RECORD).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == RECORD_SHA256,
            'Para 18/23 integration record changed')
    value = json.loads(raw)
    require(value['acceptedMainCommit'] == MAIN_PARENT
            and value['acceptedMainTree'] == MAIN_TREE
            and value['reviewedPara23Commit'] == PARA23_PARENT
            and value['edition'] == EDITION, 'Exact Para 18 concurrent ancestry')
    require(value['baselineIdentitySha256'] == IDENTITY_SHA256
            and value['baselineArchiveSha256'] == ARCHIVE_SHA256,
            'Accepted Para 18 snapshot binding changed')
    require(set(value['overwrittenPaths']) == OVERWRITTEN_PATHS,
            'Exact accepted Para 18 overwritten inventory')
    require(set(value['newInputs']) == NEW_INPUTS, 'Exact new replay input inventory')
    template = re.sub(r"^RECORD_SHA256 = '[^']+'$", "RECORD_SHA256 = 'RECORD_DIGEST'",
                      (Path(repo) / ADAPTER_PATH).read_text(), count=1, flags=re.M).encode()
    require(hashlib.sha256(template).hexdigest() == value['adapterTemplateSha256'],
            'Para 18/23 integration adapter changed')
    return value


def advance_digest(path, expected, value=None):
    entry = (value if value is not None else record())['files'].get(path)
    if entry and expected in [before[0] for before in entry['before']]:
        return entry['after'][0]
    return expected


def advance_identity(path, digest, blob, value=None):
    entry = (value if value is not None else record())['files'].get(path)
    if entry and [digest, blob] in entry['before']:
        return tuple(entry['after'])
    return digest, blob


def published_digest(path, expected):
    value = record()
    advanced = advance_digest(path, expected, value)
    if advanced != expected:
        return advanced
    return advance_digest(path, predecessor.published_digest(path, expected), value)


def published_identity(path, digest, blob):
    value = record()
    advanced = advance_identity(path, digest, blob, value)
    if advanced != (digest, blob):
        return advanced
    return advance_identity(path, *predecessor.published_identity(path, digest, blob), value)


def tree_sha(files):
    tree = {}
    for relative, entry in files.items():
        path = PurePosixPath(relative)
        require(path.parts and not path.is_absolute() and '..' not in path.parts
                and path.as_posix() == relative, 'Unsafe accepted Para 18 path')
        require(entry['mode'] in ('100644', '100755'), 'Unsupported accepted Para 18 mode')
        node = tree
        for part in path.parts[:-1]:
            node = node.setdefault(part, {})
            require(isinstance(node, dict), 'Conflicting accepted Para 18 paths')
        require(path.parts[-1] not in node, 'Duplicate accepted Para 18 path')
        node[path.parts[-1]] = (entry['mode'], entry['gitBlob'])

    def digest(node):
        entries = []
        for name, child in node.items():
            if isinstance(child, dict):
                entries.append((name + '/', b'40000 ' + name.encode() + b'\0'
                                + bytes.fromhex(digest(child))))
            else:
                mode, blob = child
                entries.append((name, mode.encode() + b' ' + name.encode() + b'\0'
                                + bytes.fromhex(blob)))
        raw = b''.join(value for _, value in sorted(entries))
        return hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    return digest(tree)


def load_baseline(repo=ROOT):
    repo = Path(repo)
    raw = (repo / IDENTITY_PATH).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == IDENTITY_SHA256,
            'Accepted Para 18 identity changed')
    baseline = json.loads(raw)
    require(baseline['baseCommit'] == MAIN_PARENT and baseline['baseTree'] == MAIN_TREE
            and baseline['archiveSha256'] == ARCHIVE_SHA256,
            'Accepted Para 18 baseline binding changed')
    require(tree_sha(baseline['files']) == MAIN_TREE,
            'Accepted Para 18 identity differs from its fixed Git tree')
    raw = (repo / ARCHIVE_PATH).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == ARCHIVE_SHA256,
            'Accepted Para 18 overwritten archive changed')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baseCommit'] == MAIN_PARENT and archive['baseTree'] == MAIN_TREE
            and set(archive['files']) == OVERWRITTEN_PATHS,
            'Accepted Para 18 archive inventory changed')
    restored = {path: base64.b64decode(text, validate=True)
                for path, text in archive['files'].items()}
    for path, raw in restored.items():
        entry = baseline['files'][path]
        require(identity(raw) == (entry['sha256'], entry['gitBlob']),
                'Archived bytes differ from accepted Para 18 Git object: ' + path)
    return baseline, restored


def native_methods(source):
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', source)
    require('@Ignore' not in source and len(methods) == len(set(methods))
            == len(re.findall(r'@Test\b', source)), 'Every native test remains enabled and unique')
    return methods


def authenticate_live(repo=ROOT, value=None):
    repo = Path(repo)
    value = value if value is not None else record(repo)
    baseline, restored = load_baseline(repo)
    changed = set()
    for path, entry in baseline['files'].items():
        actual = repo / path
        require(actual.is_file() and not actual.is_symlink(),
                'Missing or redirected accepted Para 18 input: ' + path)
        mode = '100755' if actual.stat().st_mode & 0o111 else '100644'
        require(mode == entry['mode'], 'Accepted Para 18 file mode changed: ' + path)
        before = (entry['sha256'], entry['gitBlob'])
        expected = advance_identity(path, *before, value)
        require(identity(actual.read_bytes()) == expected,
                'Accepted Para 18 successor changed: ' + path)
        if expected != before:
            changed.add(path)
    require(changed == OVERWRITTEN_PATHS,
            'Exact accepted Para 18 live successor inventory')
    native = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
    expected_methods = baseline['nativeMethodNames']
    require(native_methods(restored[native].decode()) == expected_methods,
            'Accepted Para 18 native inventory differs from its Git object')
    live_methods = native_methods((repo / native).read_text())
    require(len(live_methods) == 180 and set(live_methods) == set(expected_methods),
            'All 180 accepted native methods are required')
    return baseline, restored


def verify_integration(repo=ROOT):
    repo = Path(repo)
    value = record(repo)
    predecessor.verify_integration(repo,
        successor=lambda path, digest, blob: advance_identity(path, digest, blob, value))
    for path, entry in value['files'].items():
        require(identity((repo / path).read_bytes()) == tuple(entry['after']),
                'Integrated publication input changed: ' + path)
    for path, expected in value['newInputs'].items():
        require(identity((repo / path).read_bytes()) == tuple(expected),
                'New retained review input changed: ' + path)
    authenticate_live(repo, value)
    manifest = json.loads((repo / 'app/src/main/assets/easy-hindi/manifest.json').read_text())
    require(manifest['version'] == EDITION, 'Combined Para 18/23 edition changed')
    return value
