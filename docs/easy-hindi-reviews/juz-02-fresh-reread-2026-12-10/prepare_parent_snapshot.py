#!/usr/bin/env python3
"""Prepare the unchanged Para 6 parent guard from a shallow CI object store.

Git's local clone path does not retain --shared alternates for a shallow source.
An explicit standalone repository with the same object alternate preserves all
already fetched accepted commits, including commits absent from advertised refs.
The original Para 6 authenticator still checks its complete accepted checkout.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_CONTROL = 'docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10/integration.py'
PARENT_CONTROL_SHA256 = '0cbddce9914bbb90cee323fdf84619aa76c2c034a6fd2c8e9cce9797237f9ff4'
GIT_REDIRECTS = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR',
                 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_SHALLOW_FILE')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *arguments):
    return subprocess.check_output(['git', '-C', str(root), *arguments], env=environment())


def environment():
    result = dict(os.environ)
    for name in GIT_REDIRECTS:
        result.pop(name, None)
    return result


def prepare_shared_snapshot(source, destination, commit, tree):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    require(re.fullmatch('[0-9a-f]{40}', commit) and re.fullmatch('[0-9a-f]{40}', tree),
            'Snapshot identity must use exact commit and tree hashes')
    require(git(source, 'rev-parse', '--show-toplevel').decode().strip() == str(source),
            'Source must be a checkout root')
    require(destination != source and not destination.is_relative_to(source),
            'Parent snapshot must be outside the live checkout')
    require(not destination.exists() or destination.is_dir() and not any(destination.iterdir()),
            'Parent snapshot destination must be absent or empty')
    require(git(source, 'rev-parse', commit + '^{tree}').decode().strip() == tree,
            'Accepted parent tree changed')
    objects = Path(git(source, 'rev-parse', '--path-format=absolute', '--git-path', 'objects')
                   .decode().strip()).resolve(strict=True)
    require(objects.is_dir() and '\n' not in str(objects) and '\r' not in str(objects),
            'Invalid source object directory')
    subprocess.run(['git', 'init', '--quiet', str(destination)], env=environment(), check=True)
    (destination / '.git/objects/info/alternates').write_text(str(objects) + '\n')
    shallow = Path(git(source, 'rev-parse', '--path-format=absolute', '--git-path', 'shallow')
                   .decode().strip())
    if shallow.is_file():
        (destination / '.git/shallow').write_bytes(shallow.read_bytes())
    git(destination, 'checkout', '--quiet', '--detach', commit)
    require(git(destination, 'rev-parse', 'HEAD').decode().strip() == commit
            and git(destination, 'rev-parse', 'HEAD^{tree}').decode().strip() == tree,
            'Prepared parent identity changed')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('snapshot', type=Path)
    args = parser.parse_args()
    # Keep the unchanged authenticator's own Git subprocesses on this checkout too.
    for name in GIT_REDIRECTS:
        os.environ.pop(name, None)
    control = ROOT / PARENT_CONTROL
    require(hashlib.sha256(control.read_bytes()).hexdigest() == PARENT_CONTROL_SHA256,
            'Original Para 6 parent authenticator changed')
    spec = importlib.util.spec_from_file_location('accepted_para6_parent_control', control)
    parent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parent)
    parent.entries()
    snapshot = prepare_shared_snapshot(ROOT, args.snapshot, parent.BASELINE, parent.BASELINE_TREE)
    parent.authenticate_snapshot(snapshot)
    print(json.dumps({'status': 'PASS', 'parentSnapshot': str(snapshot), 'baseline': parent.BASELINE,
                      'tree': parent.BASELINE_TREE, 'originalAuthenticatorSha256': PARENT_CONTROL_SHA256,
                      'objectSharing': 'explicit-alternate', 'networkRequired': False}, indent=2))


if __name__ == '__main__':
    main()
