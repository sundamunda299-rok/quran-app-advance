"""Authenticate the Para 30 publication and preserve earlier review inputs."""
from functools import cache
import gzip
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'tools/para30_predecessors.json.gz'
ARCHIVE_SHA256 = '60e35d1715a8e001964bc9d332127fe58112c804137a63be5e20b7028dd3ff4f'


def read_archive(repo):
    raw = (repo / ARCHIVE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 30 publication archive changed')
    return json.loads(gzip.decompress(raw))


@cache
def transitions():
    return read_archive(ROOT)['transitions']


def published_digest(path, expected):
    transition = transitions().get(path)
    if transition and expected == transition[0][0]:
        return transition[1][0]
    return expected


def published_identity(path, digest, blob):
    transition = transitions().get(path)
    if transition and [digest, blob] == transition[0]:
        return tuple(transition[1])
    return digest, blob


def historical_inputs(repo):
    return {path: text.encode() for path, text in read_archive(repo)['historical'].items()}
