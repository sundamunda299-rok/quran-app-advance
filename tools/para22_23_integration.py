"""Authenticate the combined Para 22/23 publication without rewriting receipts.

The original review scopes, reading ledgers, transition tables and predecessor
archives remain intact. The two branches shared a parent, so a sequential
publication number alone cannot authenticate their shared-file successors.
This adapter accepts only the recorded SHA-256/Git-blob pairs from either
published parent. The live gates still validate current data and all oracles.
"""

import hashlib
import json
from pathlib import Path

import para23_publication

ROOT = Path(__file__).resolve().parents[1]
RECORD = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/para22-integration.json'
RECORD_SHA256 = 'a688baa1cb581d778e53f7837152b3b73bd93ef9499a946f78c7efb2e3a45b7a'
MAIN_PARENT = 'f977b4fb466a6efc5be9717185d7547c04df9a33'
PARA23_PARENT = '6ece1299e4cccf9b6d756a67610335b6b8230e5e'
EDITION = '1.3.58'
SURAH36_PATHS = (
    'source-vault/easy-hindi/surah-036.json',
    'data/easy-hindi/036.json',
    'app/src/main/assets/easy-hindi/036.json',
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return (hashlib.sha256(raw).hexdigest(),
            hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def row_digest(row):
    return hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def record(repo=ROOT):
    raw = (Path(repo) / RECORD).read_bytes()
    require(identity(raw)[0] == RECORD_SHA256, 'Para 22/23 integration record changed')
    value = json.loads(raw)
    require(value['acceptedMainCommit'] == MAIN_PARENT
            and value['reviewedPara23Commit'] == PARA23_PARENT
            and value['edition'] == EDITION, 'Exact concurrent publication ancestry')
    require(set(value['surah36Rows']) == set(SURAH36_PATHS),
            'Exact three-layer Surah 36 integration inventory')
    require(set(value['para23NeighborSourceRows']) == {f'36:{n}' for n in range(1, 28)},
            'Only the accepted Para 22 neighbors may advance')
    require(set(value['para22NeighborRows']) == set(SURAH36_PATHS),
            'Only the three shared Surah 36 files may advance neighboring rows')
    for entries in value['para22NeighborRows'].values():
        require(set(entries) == {f'36:{n}' for n in range(28, 84)},
                'Only the previously reviewed Para 23 neighbors may advance')
    return value


def advance_identity(path, digest, blob):
    entry = record()['files'].get(path)
    if entry and [digest, blob] in entry['before']:
        return tuple(entry['after'])
    return digest, blob


def published_digest(path, expected):
    # This layer remains an independently testable historical publication edge.
    # Later accepted main can advance older shared inputs through Para 30, so
    # recognize our exact recorded parent first, before walking older helpers.
    entry = record()['files'].get(path)
    if entry and expected in [before[0] for before in entry['before']]:
        return entry['after'][0]
    expected = para23_publication.published_digest(path, expected)
    entry = record()['files'].get(path)
    if entry and expected in [before[0] for before in entry['before']]:
        return entry['after'][0]
    return expected


def published_identity(path, digest, blob):
    advanced = advance_identity(path, digest, blob)
    if advanced != (digest, blob):
        return advanced
    digest, blob = para23_publication.published_identity(path, digest, blob)
    return advance_identity(path, digest, blob)


def archived_predecessors(repo):
    # Para 22 and Para 23 archive Surah 36's identical shared predecessor.
    # The underlying helper authenticates both archives and rejects differing
    # duplicate bytes; no retained archive is overwritten or repinned.
    return para23_publication.archived_predecessors(repo)


def para23_neighbor_digest(ref, expected):
    entry = record()['para23NeighborSourceRows'].get(ref)
    return entry['after'] if entry and expected == entry['before'] else expected


def para22_neighbor_matches(path, ref, before, after):
    entry = record()['para22NeighborRows'].get(path, {}).get(ref)
    return bool(entry and row_digest(before) == entry['before']
                and row_digest(after) == entry['after'])


def rows(raw, path):
    value = json.loads(raw)
    return ({f"36:{n}": row for n, row in value['verses'].items()}
            if path.startswith('app/') else {row['ref']: row for row in value})


def verify_integration(repo=ROOT, successor=None):
    repo = Path(repo)
    value = record(repo)
    for path, entry in value['files'].items():
        expected = tuple(entry['after'])
        if successor is not None:
            expected = successor(path, *expected)
        require(identity((repo / path).read_bytes()) == expected,
                'Integrated publication input changed: ' + path)
    for path, expected in value['retainedEvidence'].items():
        require(identity((repo / path).read_bytes()) == tuple(expected),
                'Original review receipt or reading ledger changed: ' + path)
    for path, entries in value['surah36Rows'].items():
        current = rows((repo / path).read_bytes(), path)
        require(list(current) == [f'36:{n}' for n in range(1, 84)],
                'Canonical Surah 36 row order changed')
        require(list(entries) == list(current), 'Complete inherited Surah 36 row inventory')
        for ref, entry in entries.items():
            parent = MAIN_PARENT if int(ref.split(':')[1]) <= 27 else PARA23_PARENT
            require(entry['parent'] == parent and row_digest(current[ref]) == entry['sha256'],
                    'A reviewed parent row changed during integration: ' + path + ' ' + ref)
    return value
