#!/usr/bin/env python3
"""Run every unchanged inherited review command at authenticated accepted main.

The complete current tree is authenticated before and after this replay. All
reader taps and the Hindi/core/packaging suites run against the live combined
app. Inherited review commands use this exact predecessor snapshot.
"""
import gzip
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import verify as gate

COMMAND_RECORD=json.loads((gate.HERE/'prior-commands.json').read_text())
COMMANDS=tuple(tuple(command) for command in COMMAND_RECORD['commands'])
REPLAY_STEPS=tuple(tuple(command) for command in COMMAND_RECORD['replaySteps'])

def verify_command_inventory(identity,archive):
    path='.github/workflows/verify-offline-content.yml'
    workflow=archive['before'][path]
    gate.require(COMMAND_RECORD['baselineCommit']==gate.BASELINE,'Inherited command baseline')
    gate.require(gate.sha(workflow.encode())==identity['files'][path][0]
                 ==COMMAND_RECORD['workflowSha256'],'Exact accepted workflow')
    block=workflow.split("bash -euo pipefail <<'OFFLINE'\n",1)[1].split('\n          OFFLINE',1)[0]
    expected=tuple(tuple(shlex.split(line.strip())[1:]) for line in block.splitlines()
                   if line.strip().startswith('python3 docs/easy-hindi-reviews/')
                   or line.strip().startswith('python3 tools/test_para29_publication.py'))
    gate.require(COMMANDS==expected and len(COMMANDS)==25,'Every inherited command retained in order')
    steps=tuple(tuple(shlex.split(line.strip())[1:]) for line in block.splitlines()
                if line.strip().startswith('python3 docs/easy-hindi-reviews/')
                or line.strip().startswith('python3 tools/test_para29_publication.py')
                or line.strip() in ('python3 tools/build_easy_hindi.py','python3 tools/build_content.py'))
    gate.require(REPLAY_STEPS==steps,'Accepted setup and review ordering required')

def validate_generated_pack(snapshot,accepted_manifest):
    manifest=(snapshot/'app/src/main/assets/content-manifest.json').read_bytes()
    pack=(snapshot/'app/src/main/assets/quran.sqlite').read_bytes()
    expected=json.loads(accepted_manifest);actual=json.loads(manifest)
    gate.require(actual['sqlite_sha256']==gate.sha(pack),'Generated manifest must bind its SQLite bytes')
    comparable=dict(actual,sqlite_sha256=expected['sqlite_sha256'])
    gate.require(comparable==expected,'Only host SQLite serialization may change generated metadata')
    return gate.sha(manifest),gate.sha(pack)

def reconstruct(repo,snapshot,identity,archive):
    gate.require(identity['commit']==gate.BASELINE and gate.tree_sha(identity)==gate.BASELINE_TREE,
                 'Exact accepted main commit/tree required')
    verify_command_inventory(identity,archive)
    gate.require({command[0] for command in COMMANDS}<=identity['files'].keys(),'Every inherited command required')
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
            reports=snapshot/'build/para25-replay-reports';reports.mkdir(parents=True,exist_ok=True)
            manifest=snapshot/'app/src/main/assets/content-manifest.json'
            accepted_manifest=manifest.read_bytes();generated=None
            for command in REPLAY_STEPS:
                args=[arg.replace('$RUNNER_TEMP',str(reports)) for arg in command[1:]]
                print('Authenticated accepted main '+gate.BASELINE[:7]+': '+' '.join(command),flush=True)
                subprocess.run([sys.executable,'-B',str(snapshot/command[0]),*args],cwd=snapshot,env=environment,check=True)
                if command[0]=='tools/build_content.py':
                    generated=validate_generated_pack(snapshot,accepted_manifest)
            gate.require(generated is not None and validate_generated_pack(snapshot,accepted_manifest)==generated,
                         'Generated replay pack changed during inherited gates')
            # The accepted manifest is an input; the host-specific manifest above
            # is a validated build output. Restore only that input after every
            # inherited gate has used the consistent rebuilt pack/manifest pair.
            manifest.write_bytes(accepted_manifest)
            for path,pair in identity['files'].items():
                gate.require(gate.sha((snapshot/path).read_bytes())==pair[0],
                             'Inherited replay modified accepted evidence: '+path)
    finally:
        gate.verify_publication(gate.read_layers(repo),repo)
    print('PASS: all inherited publication gates retained; live combined checkout authenticated before/after replay')

if __name__=='__main__':replay()
