#!/usr/bin/env python3
"""Authenticate the live union and replay both exact published workflows.

Only the original review commands and their original Hindi/SQLite setup run
inside the reconstructed parents. Current Hindi, core, packaging and all 189
native methods continue to run against the combined app in the main workflow.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import para23_25_integration as integration

P23 = 'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08'
P25 = 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'app/src/main/assets/content-manifest.json'
DATABASE = 'app/src/main/assets/quran.sqlite'
EXPECTED_COMMAND_COUNTS = {'para23': 19, 'para25': 3}
require = integration.require


def workflow_commands(raw):
    block = raw.decode().split("bash -euo pipefail <<'OFFLINE'\n", 1)[1].split('\n          OFFLINE', 1)[0]
    commands, steps = [], []
    for line in block.splitlines():
        line = line.strip()
        review = (line.startswith('python3 docs/easy-hindi-reviews/')
                  or line.startswith('python3 tools/test_para29_publication.py'))
        setup = line in ('python3 tools/build_easy_hindi.py', 'python3 tools/build_content.py')
        if review or setup:
            command = tuple(shlex.split(line)[1:])
            steps.append(command)
            if review:
                commands.append(command)
    return tuple(commands), tuple(steps)


def verify_command_inventory(repo, label, baseline, restored, value=None):
    repo = Path(repo)
    value = value if value is not None else integration.record(repo)
    raw = restored.get(WORKFLOW, (repo / WORKFLOW).read_bytes())
    entry = baseline['files'][WORKFLOW]
    require(integration.identity(raw) == (entry['sha256'], entry['gitBlob']),
            'Exact published workflow Git object required')
    commands, steps = workflow_commands(raw)
    require(len(commands) == EXPECTED_COMMAND_COUNTS[label]
            and [list(command) for command in commands] == value['replayCommands'][label]
            and [list(command) for command in steps] == value['replaySteps'][label],
            'Every original parent command and setup step must remain in order')
    require({command[0] for command in steps} <= baseline['files'].keys(),
            'Every original parent command is required')
    return commands, steps


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_live_oracles(repo=ROOT):
    repo = Path(repo)
    inherited = load_module(repo / P23 / 'retained_para18.py', 'retained_para18_latest_live')
    inherited.verify_live_oracles(repo)
    v = load_module(repo / P25 / 'verify.py', 'retained_para25_latest_live')
    layers = v.read_layers(repo)
    result = v.verify_oracles(layers, repo)
    result['inheritedExpectationUpdates'] = v.verify_lineage(repo)
    result['inheritedInlineExpectationUpdates'] = v.verify_inline_lineage(layers, repo)
    result['retainedJsonExpectations'] = v.verify_retained_expectations(layers, repo)
    scope = json.loads((repo / P25 / 'scope.json').read_text())
    ledger = json.loads((repo / P25 / 'reading-ledger.json').read_text())
    require([entry['ref'] for entry in ledger] == v.REFS, 'Every live Para25 reading identity is required')
    for entry in ledger:
        require(entry['readers'] == ['root', 'para25_independent_review']
                and entry['finalSourceRowSha256'] == v.row_sha(layers['source'][entry['ref']]),
                'Live accepted Para25 reading changed: ' + entry['ref'])
    second = json.loads((repo / P25 / 'independent-reading.json').read_text())
    require(second['status'] == 'independent_semantic_and_alignment_review_complete'
            and not second['remainingSemanticFindings']
            and [entry['ref'] for entry in second['coverage']] == v.REFS,
            'Complete accepted Para25 independent reading is required')
    for entry in second['coverage']:
        for layer, key in (('source', 'sourceRowSha256'), ('expanded', 'expandedRowSha256'),
                           ('runtime', 'runtimeRowSha256')):
            require(v.row_sha(layers[layer][entry['ref']]) == entry[key],
                    'Live Para25 independent reading changed: ' + entry['ref'])
    print('PASS: live inherited Para18/22/25 oracles, exact legacy replacements and reading identities')
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


def reconstruct(repo, snapshot, label, baseline, restored):
    repo, snapshot = Path(repo), Path(snapshot)
    value = integration.record(repo)
    commit, tree = integration.PARENTS[label]
    require(baseline['commit'] == commit and baseline['tree'] == tree
            and integration.tree_sha(baseline['files']) == tree,
            'Replay requires the exact published parent Git tree: ' + label)
    verify_command_inventory(repo, label, baseline, restored, value)
    require(set(restored) == set(value['parents'][label]['overwrittenPaths']),
            'Replay restoration inventory differs from authenticated archive: ' + label)
    for relative, entry in baseline['files'].items():
        path = PurePosixPath(relative)
        require(path.parts and not path.is_absolute() and '..' not in path.parts
                and path.as_posix() == relative, 'Unsafe published replay path')
        require(entry['mode'] in ('100644', '100755'), 'Unsupported published replay mode')
        raw = restored[relative] if relative in restored else (repo / relative).read_bytes()
        require(isinstance(raw, bytes)
                and integration.identity(raw) == (entry['sha256'], entry['gitBlob']),
                'Replay bytes differ from published Git object: ' + relative)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def validate_generated_pack(snapshot, accepted_manifest):
    manifest = (snapshot / MANIFEST).read_bytes()
    pack = (snapshot / DATABASE).read_bytes()
    expected, actual = json.loads(accepted_manifest), json.loads(manifest)
    require(actual['sqlite_sha256'] == hashlib.sha256(pack).hexdigest(),
            'Generated manifest must authenticate its SQLite bytes')
    require(dict(actual, sqlite_sha256=expected['sqlite_sha256']) == expected,
            'Only host SQLite serialization may change generated metadata')
    return hashlib.sha256(manifest).hexdigest(), hashlib.sha256(pack).hexdigest()


def run_parent(repo, label, baseline, restored, environment):
    _, steps = verify_command_inventory(repo, label, baseline, restored)
    with tempfile.TemporaryDirectory(prefix='para23-published-' + label + '-') as directory:
        snapshot = Path(directory)
        reconstruct(repo, snapshot, label, baseline, restored)
        reports = snapshot / 'build/parent-replay-reports'
        reports.mkdir(parents=True, exist_ok=True)
        accepted_manifest = (snapshot / MANIFEST).read_bytes()
        generated = None
        for command in steps:
            args = [arg.replace('$RUNNER_TEMP', str(reports)) for arg in command[1:]]
            print('Immutable ' + label + ' ' + integration.PARENTS[label][0][:7]
                  + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *args],
                           cwd=snapshot, env=environment, check=True)
            if command[0] == 'tools/build_content.py':
                generated = validate_generated_pack(snapshot, accepted_manifest)
        require(generated is not None and validate_generated_pack(snapshot, accepted_manifest) == generated,
                'Generated parent replay pack changed during inherited gates')
        (snapshot / MANIFEST).write_bytes(accepted_manifest)
        for path, entry in baseline['files'].items():
            require(integration.identity((snapshot / path).read_bytes()) == (entry['sha256'], entry['gitBlob']),
                    'Inherited replay modified published evidence: ' + path)


def replay(repo=ROOT, live_only=False):
    repo = Path(repo)
    integration.verify_integration(repo)
    baselines, restored = integration.authenticate_live(repo)
    try:
        verify_live_oracles(repo)
        if not live_only:
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for label in integration.PARENTS:
                run_parent(repo, label, baselines[label], restored[label], environment)
    finally:
        integration.verify_integration(repo)
    print('PASS: exact live publication and 189 native identities; '
          + ('live inherited oracles checked' if live_only else
             'both original parent workflow gate sequences and all nested replays passed'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live-only', action='store_true')
    replay(live_only=parser.parse_args().live_only)
