#!/usr/bin/env python3
"""Run unchanged inherited Para18/16/22 gates at authenticated accepted main.

The complete current tree is authenticated before and after this replay. All
reader taps and the Hindi/core/packaging suites run against the live combined
app. Only historical publication receipts use this exact predecessor snapshot.
"""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import verify as gate

COMMANDS=tuple('docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/'+name
               for name in ('verify.py','test_review_gate.py','test_prior_review.py','prior_review.py'))

def reconstruct(repo,snapshot,identity,archive):
    gate.require(identity['commit']==gate.BASELINE and gate.tree_sha(identity)==gate.BASELINE_TREE,
                 'Exact accepted main commit/tree required')
    gate.require(set(COMMANDS)<=identity['files'].keys(),'Every inherited command required')
    gate.require(set(archive['before'])==set(archive['transitions']),'Exact replay predecessor set')
    for path,pair in identity['files'].items():
        raw=(archive['before'][path].encode() if path in archive['before'] else (repo/path).read_bytes())
        gate.require([gate.sha(raw),gate.blob(raw)]==pair,'Wrong replay Git object: '+path)
        target=snapshot/path;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if identity['modes'][path]=='100755' else 0o644)

def replay(repo=gate.ROOT):
    repo=Path(repo);directory=repo/gate.HERE.relative_to(gate.ROOT)
    gate.verify_publication(gate.read_layers(repo),repo)
    identity=json.loads(gzip.decompress((directory/'accepted-main.json.gz').read_bytes()))
    archive=gate.read_archive(repo)
    try:
        with tempfile.TemporaryDirectory(prefix='para25-accepted-main-') as temporary:
            snapshot=Path(temporary);reconstruct(repo,snapshot,identity,archive)
            environment={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
            environment.pop('PYTHONPATH',None)
            for path in COMMANDS:
                print('Authenticated accepted main '+gate.BASELINE[:7]+': '+path,flush=True)
                subprocess.run([sys.executable,'-B',str(snapshot/path)],cwd=snapshot,env=environment,check=True)
    finally:
        gate.verify_publication(gate.read_layers(repo),repo)
    print('PASS: all inherited publication gates retained; live combined checkout authenticated before/after replay')

if __name__=='__main__':replay()
