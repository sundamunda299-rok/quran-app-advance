"""Exact successors after accepted Para 30 joined the reviewed Para 23 branch.

Both earlier integration receipts and all original reading ledgers stay
immutable. This layer authenticates only the two recorded published parents
and preserves every accepted Para 30 data file and oracle without attributing
a new semantic reading of Para 30 to the Para 23 reviewers.
"""
import hashlib
import json
from pathlib import Path

import para22_23_integration as predecessor

ROOT = Path(__file__).resolve().parents[1]
RECORD = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/para30-integration.json'
RECORD_SHA256 = 'c79c599549a6d350dbe8df70f39719fb3c8b142dacace3c202f64662e351f363'
MAIN_PARENT = 'f13af502fe8d548843f4d1f4b8dbe600d68237b4'
PARA23_PARENT = '2b6b179a0999c148cd1d68bcbda31458f293e29e'
EDITION = '1.3.59'

require = predecessor.require
identity = predecessor.identity
para23_neighbor_digest = predecessor.para23_neighbor_digest
para22_neighbor_matches = predecessor.para22_neighbor_matches
archived_predecessors = predecessor.archived_predecessors


def record(repo=ROOT):
    raw = (Path(repo) / RECORD).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == RECORD_SHA256,
            'Para 23/30 integration record changed')
    value = json.loads(raw)
    require(value['acceptedMainCommit'] == MAIN_PARENT
            and value['reviewedPara23Commit'] == PARA23_PARENT
            and value['edition'] == EDITION, 'Exact Para 30 concurrent publication ancestry')
    allowed = {f'{directory}/{prefix}{surah:03}.json'
               for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                         ('data/easy-hindi', ''),
                                         ('app/src/main/assets/easy-hindi', ''))
               for surah in range(78, 115)}
    allowed |= {f'docs/easy-hindi-reviews/juz-29-30-review/{kind}-cases.json'
                for kind in ('literal', 'reverse', 'note')}
    allowed |= {'tools/para30_publication.py', 'tools/para30_predecessors.json.gz',
                'tools/test_easy_hindi_validation.py',
                'docs/easy-hindi-reviews/juz-29-30-review/README.md'}
    require(set(value['acceptedPara30Files']) == allowed,
            'Exact accepted Para 30 data, oracles and publication inputs')
    require(value['earlierIntegrationRecord']['path'] == predecessor.RECORD
            and value['earlierIntegrationRecord']['sha256'] == predecessor.RECORD_SHA256,
            'Original Para 22 integration receipt binding changed')
    return value


def advance_digest(path, expected):
    entry = record()['files'].get(path)
    if entry and expected in [before[0] for before in entry['before']]:
        return entry['after'][0]
    return expected


def advance_identity(path, digest, blob):
    entry = record()['files'].get(path)
    if entry and [digest, blob] in entry['before']:
        return tuple(entry['after'])
    return digest, blob


def published_digest(path, expected):
    advanced = advance_digest(path, expected)
    if advanced != expected:
        return advanced
    return advance_digest(path, predecessor.published_digest(path, expected))


def published_identity(path, digest, blob):
    advanced = advance_identity(path, digest, blob)
    if advanced != (digest, blob):
        return advanced
    return advance_identity(path, *predecessor.published_identity(path, digest, blob))


def verify_integration(repo=ROOT, successor=None):
    repo = Path(repo)
    value = record(repo)
    def advance(path, digest, blob):
        current = published_identity(path, digest, blob)
        return successor(path, *current) if successor is not None else current
    predecessor.verify_integration(repo, successor=advance)
    for path, entry in value['files'].items():
        expected = advance(path, *entry['after'])
        require(identity((repo / path).read_bytes()) == expected,
                'Integrated publication input changed: ' + path)
    for path, expected in value['acceptedPara30Files'].items():
        require(identity((repo / path).read_bytes()) == advance(path, *expected),
                'Accepted Para 30 input changed: ' + path)
    return value
