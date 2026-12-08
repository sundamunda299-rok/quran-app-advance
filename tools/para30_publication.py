"""Authenticate the Para 30 publication and preserve earlier review inputs."""
from functools import cache
import gzip
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'tools/para30_predecessors.json.gz'
ARCHIVE_SHA256 = '60e35d1715a8e001964bc9d332127fe58112c804137a63be5e20b7028dd3ff4f'

# Shared verification inputs reconciled against the accepted Para 22 publication.
INTEGRATED_TRANSITIONS = {'app/src/main/assets/easy-hindi/manifest.json': [['59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d',
                                                   '4e2708e173d746843e0043e55a9bef37d85c2a78'],
                                                  ['7d7ca974415ca4b35ef8eec4faf51e9abb31d6e8e4e77cf8934ada3120bc207f',
                                                   'ef5cdf6a5af5a80f3fc5af41ffda9dff0867cde7']],
 'data/easy-hindi/manifest.json': [['59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d',
                                    '4e2708e173d746843e0043e55a9bef37d85c2a78'],
                                   ['7d7ca974415ca4b35ef8eec4faf51e9abb31d6e8e4e77cf8934ada3120bc207f',
                                    'ef5cdf6a5af5a80f3fc5af41ffda9dff0867cde7']],
 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py': [['074ce46060d5020e8abfd4f4c7d105708bdb111e5ceaaa5d25d92181d2043069',
                                                                      '2101656943c2c7847376d4a44ca09281c309f601'],
                                                                     ['67511616d5746d69192146e7d2eef678789cda87966d7b79c200ac21d599e146',
                                                                      'c1a1df73e333280533bb94f214e9204cbc2eabce']],
 'docs/easy-hindi-reviews/juz-29-30-review/README.md': [['16f77e9b1b6645e4cb9f04e1d65a5fd7558684f03fc8ca6517d9bcaf8e165cea',
                                                         '6efb5ff5f0c03733417391d3b68c901586ca584b'],
                                                        ['cae266bd9edc1cf978c559ccd4b6e1cf2d9725e3e834dda8951ca41b5021c2ac',
                                                         '6b0eedfabefebf01872a15854da9819062468675']],
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': [['640f4afc5cf3a5e9270f80c3bbb24e5df2ed6f4d69aee71fa848011946fd7073',
                                                               '718178828b4fb425262592e3b9cc3404184acf05'],
                                                              ['88353771fc952b755d8760de2ecbc58d275f349e604f66747916408ce7503c98',
                                                               'fd522e3ea991c8424150bb3e0a0b8cfc621940f8']],
 'tools/build_easy_hindi.py': [['bccb565c8c20bb63d816eb1c8876734af3af46bc2452c4fc7a1d8bbe3238e7dc',
                                'cc3d7a49954847d1fc653672616e490e167024ac'],
                               ['ee5692cc84119c15fcae287ad8943a158806f8735836ab0de352f0af9dd2a911',
                                'dc2ead2cd4be6d2b0bc63a80bae42e5dd36617e9']],
 'tools/para22_publication.py': [['8d901fb7f31666bc5caa474707fb5d96997b0d7de11d1f8d8f729ec0015d22e8',
                                  '6547d4d1d333ffd6e9627cc81c54f0f18db2f0d1'],
                                 ['e1593d0a4887a72dc0f455188969448f257e661c61452ddbc3e5665d3a377701',
                                  '58f5f80a685407e8f0c2a7f2e2355f96b01ed016']]}


def read_archive(repo):
    raw = (repo / ARCHIVE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 30 publication archive changed')
    return json.loads(gzip.decompress(raw))


@cache
def transitions():
    return {**read_archive(ROOT)['transitions'], **INTEGRATED_TRANSITIONS}


def published_digest(path, expected):
    transition = transitions().get(path)
    if transition and expected == transition[0][0]:
        expected = transition[1][0]
    from para29_30_publication import published_digest as merged_digest
    return merged_digest(path, expected)


def published_identity(path, digest, blob):
    transition = transitions().get(path)
    if transition and [digest, blob] == transition[0]:
        digest, blob = transition[1]
    from para29_30_publication import published_identity as merged_identity
    return merged_identity(path, digest, blob)


def historical_inputs(repo):
    return {path: text.encode() for path, text in read_archive(repo)['historical'].items()}
