#!/usr/bin/env python3
"""Freeze exact successor hashes after authoring; --initialize needs local Git.

CI does not run this generator. The generated archives and pinned helper make
verification entirely offline and independent of checkout history depth.
"""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = importlib.util.spec_from_file_location('precision_history_generator', HERE / 'historical_review.py')
H = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(H)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def pin(name, value):
    path = HERE / 'historical_review.py'
    text = path.read_text()
    text, count = re.subn(r"^" + name + r" = '[^']+'$", name + " = '" + value + "'", text, flags=re.M)
    if count != 1:
        raise ValueError('Cannot uniquely pin ' + name)
    path.write_text(text)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def initialize():
    if (HERE / H.IDENTITY_NAME).exists() or (HERE / H.ARCHIVE_NAME).exists():
        raise ValueError('Existing immutable identity must never be regenerated')
    files = {}
    restored = {}
    for line in git('ls-tree', '-r', H.BASELINE).decode().splitlines():
        metadata, path = line.split('\t', 1)
        mode, kind, blob = metadata.split()
        if kind != 'blob' or mode not in ('100644', '100755'):
            raise ValueError('Unexpected baseline tree item: ' + path)
        raw = git('cat-file', 'blob', blob)
        files[path] = {'mode': mode, 'gitBlob': blob, 'sha256': H.sha(raw)}
        if path in H.ALLOWED_FILES:
            restored[path] = base64.b64encode(raw).decode()
    if H.tree_sha(files) != H.BASELINE_TREE:
        raise ValueError('Accepted main Git tree mismatch')
    # The local integration commit was published with the exact same tree.
    local_precision = '9fa2a34999c7629d1faeebf715356e279c178664'
    if git('rev-parse', local_precision + '^{tree}').decode().strip() != H.PRECISION_TREE:
        raise ValueError('Original precision review tree mismatch')
    precision_scope = json.loads(git('show', local_precision + ':' + H.ORIGINAL_DIRECTORY + '/scope.json'))
    precision_fixtures = {}
    for kind in H.KINDS:
        path = H.ORIGINAL_DIRECTORY + '/' + kind + '-cases.json'
        result = subprocess.run(['git', 'show', local_precision + ':' + path], cwd=ROOT,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            precision_fixtures[kind] = json.loads(result.stdout)
    precision_rows = precision_scope['reviewedSourceRows']
    for surah in (18, 19, 20):
        raw = git('show', local_precision + f':source-vault/easy-hindi/surah-{surah:03}.json')
        for row in json.loads(raw):
            if row['ref'] in precision_rows and H.canonical_sha(row) != precision_rows[row['ref']]:
                raise ValueError('Original precision reading does not match source')
    native = git('show', H.BASELINE + ':' + H.NATIVE).decode()
    methods = H.native_methods(native)
    if not methods:
        raise ValueError('Accepted native method inventory must not be empty')
    fixture_hashes = {kind: H.canonical_sha(cases) for kind, cases in precision_fixtures.items()}
    common = {'baselineCommit': H.BASELINE, 'baselineTree': H.BASELINE_TREE,
              'precisionReviewCommit': H.PRECISION_REVIEW, 'precisionReviewTree': H.PRECISION_TREE,
              'precisionReviewedSourceRows': precision_rows,
              'precisionFixturesSha256': fixture_hashes}
    identity = {**common, 'files': files, 'nativeMethods': methods}
    archive = {**common, 'files': restored, 'precisionFixtures': precision_fixtures}
    write_json(HERE / H.IDENTITY_NAME, identity)
    raw = json.dumps(archive, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    (HERE / H.ARCHIVE_NAME).write_bytes(gzip.compress(raw, mtime=0))
    pin('IDENTITY_SHA256', H.sha((HERE / H.IDENTITY_NAME).read_bytes()))
    pin('ARCHIVE_SHA256', H.sha((HERE / H.ARCHIVE_NAME).read_bytes()))
    print('Initialized immutable accepted-main tree, overwritten bytes and both original fixture generations')


def finalize():
    identity, _, _ = H.authenticated_baseline()
    for path, entry in identity['files'].items():
        if path not in H.ALLOWED_FILES:
            H.verify_preserved_file(path, (ROOT / path).read_bytes(), entry)
    record = {'baselineCommit': H.BASELINE, 'baselineTree': H.BASELINE_TREE,
              'identitySha256': H.sha((HERE / H.IDENTITY_NAME).read_bytes()),
              'archiveSha256': H.sha((HERE / H.ARCHIVE_NAME).read_bytes()),
              'files': {}}
    for path in H.ALLOWED_FILES:
        entry = identity['files'][path]
        record['files'][path] = {'beforeSha256': entry['sha256'], 'beforeGitBlob': entry['gitBlob'],
                                 'afterSha256': H.sha((ROOT / path).read_bytes())}
    write_json(HERE / 'publication-transition.json', record)
    pin('TRANSITION_SHA256', H.sha((HERE / 'publication-transition.json').read_bytes()))
    print('Finalized 15 exact existing-path transitions; now refresh scope finalFileSha256 pins')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--initialize', action='store_true')
    args = parser.parse_args()
    initialize() if args.initialize else finalize()
