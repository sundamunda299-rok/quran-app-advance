"""Exact Para 25 publication successors and immutable historical inputs."""
from functools import cache
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'tools/para25_predecessors.json.gz'
ARCHIVE_SHA256 = 'c0b8ecea8ad11f56983e89ad81063a05d53a07479990b4affc1c189225608f71'
ADDED_NATIVE_METHODS = {
    'juzTwentyFiveRereviewLiteralTargetsAtBothWidths',
    'juzTwentyFiveRereviewReverseTargetsAtBothWidths',
    'juzTwentyFiveRereviewWordMeaningsAtBothWidths',
    'juzTwentyFiveContinuationsAndClauseNotesAtBothWidths',
}

def read_archive(repo=ROOT):
    raw = (Path(repo) / ARCHIVE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 25 publication archive changed')
    return json.loads(gzip.decompress(raw))

@cache
def transitions():
    return read_archive()['transitions']

def published_digest(path, expected):
    entry = transitions().get(path)
    return entry[1][0] if entry and expected == entry[0][0] else expected

def published_identity(path, digest, blob):
    entry = transitions().get(path)
    return tuple(entry[1]) if entry and [digest, blob] == entry[0] else (digest, blob)

def historical_inputs(repo):
    return {path: text.encode() for path, text in read_archive(repo)['historical'].items()}
