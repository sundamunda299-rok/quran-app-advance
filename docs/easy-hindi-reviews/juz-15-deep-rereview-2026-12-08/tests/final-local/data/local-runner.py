#!/usr/bin/env python3
"""Execute the current CI's Python data gates with local pinned test dependencies.

This local run does not claim a network namespace; GitHub CI enforces that part.
The default prints the exact plan. Add --execute only after all inputs are frozen.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import time


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def snapshot(repo):
    names = set()
    for args in (['git', 'ls-files', '-z'], ['git', 'ls-files', '--others', '--exclude-standard', '-z']):
        names.update(subprocess.check_output(args, cwd=repo).decode().strip('\0').split('\0'))
    return {name: digest(repo / name) for name in sorted(names) if name and (repo / name).is_file()}


def plan_from_ci(repo, work, sdk, dependencies):
    workflow = repo / '.github/workflows/verify-offline-content.yml'
    block = []
    active = False
    for line in workflow.read_text().splitlines():
        if "bash -euo pipefail <<'OFFLINE'" in line:
            active = True
            continue
        if active and line.strip() == 'OFFLINE':
            break
        if active:
            block.append(line.strip())
    if not active:
        raise ValueError('The expected CI offline block is missing')
    commands = []
    for line in block:
        if not line.startswith('python3 '):
            continue
        args = shlex.split(line)
        if args[1] == 'tools/check.py':
            if '--android-jar' not in args:
                continue
            args = ['python3', 'tools/check.py', '--android-jar', str(sdk / 'platforms/android-35/android.jar'),
                    '--aapt2', str(sdk / 'build-tools/35.0.0/aapt2')]
        else:
            args = [arg.replace('$RUNNER_TEMP/hadith-host-search', str(dependencies))
                        .replace('$RUNNER_TEMP', str(work)) for arg in args]
        if any('$' in arg for arg in args):
            raise ValueError('Unexpanded CI argument: ' + repr(args))
        commands.append(args)
    if not commands or commands[0] != ['python3', 'tools/build_content.py']:
        raise ValueError('The current CI data gate plan must start with build_content.py')
    if len(commands) != len({tuple(command) for command in commands}):
        raise ValueError('Duplicate CI gate command')
    if not any(command[1] == 'tools/check_hadith_runtime.py' for command in commands):
        raise ValueError('Production Hadith runtime gate is missing')
    return commands


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('/workspace/scratch/749105721ee8/quran-app-advance'))
    parser.add_argument('--results-dir', type=Path, required=True)
    parser.add_argument('--sdk', type=Path, default=Path('/workspace/scratch/749105721ee8/tooling/android-sdk'))
    parser.add_argument('--dependencies', type=Path, default=Path('/workspace/scratch/ae3d25330b6a/tooling/host-search'))
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--keep-going', action='store_true')
    args = parser.parse_args()
    repo, output, sdk, deps = (value.resolve() for value in (args.repo, args.results_dir, args.sdk, args.dependencies))
    commands = plan_from_ci(repo, output, sdk, deps)
    if not args.execute:
        print(json.dumps({'execution': False, 'networkNamespace': False, 'commands': commands}, indent=2))
        return 0
    if output.exists() and any(output.iterdir()):
        parser.error('--results-dir must be absent or empty')
    output.mkdir(parents=True, exist_ok=True)
    for relative in ('platforms/android-35/android.jar', 'build-tools/35.0.0/aapt2'):
        if not (sdk / relative).is_file():
            raise ValueError('Pinned Android tool is missing: ' + relative)
    dependency_hashes = {}
    for artifact in json.loads((repo / 'tools/host-search/dependencies.json').read_text())['artifacts']:
        dependency_hashes[artifact['file']] = digest(deps / artifact['file'])
        if dependency_hashes[artifact['file']] != artifact['sha256']:
            raise ValueError('Pinned host dependency mismatch: ' + artifact['file'])
    before = snapshot(repo)
    write(output / 'inputs.json', {'algorithm': 'sha256', 'before': before})
    summary = {'status': 'running', 'startedUtc': datetime.now(timezone.utc).isoformat(),
               'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo).decode().strip(),
               'networkNamespace': False, 'dependencySha256': dependency_hashes,
               'ciWorkflowSha256': digest(repo / '.github/workflows/verify-offline-content.yml'),
               'plannedCommands': commands, 'phases': []}
    write(output / 'results.json', summary)
    started = time.monotonic()
    for index, command in enumerate(commands, 1):
        name = f'{index:02d}-' + Path(command[1]).stem
        print(f'{name}: {shlex.join(command)}', flush=True)
        phase_start = time.monotonic()
        log_path = output / (name + '.log')
        with log_path.open('w') as log:
            completed = subprocess.run(command, cwd=repo, stdout=log, stderr=subprocess.STDOUT)
        result = {'name': name, 'command': command, 'exitCode': completed.returncode,
                  'seconds': round(time.monotonic() - phase_start, 3),
                  'log': log_path.name, 'logSha256': digest(log_path)}
        summary['phases'].append(result)
        write(output / 'results.json', summary)
        print(f'{name}: exit={completed.returncode}, {result["seconds"]}s', flush=True)
        if completed.returncode and not args.keep_going:
            break
    after = snapshot(repo)
    changed = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
    write(output / 'inputs.json', {'algorithm': 'sha256', 'before': before, 'after': after,
                                 'unchanged': before == after, 'changedPaths': changed})
    exact = len(summary['phases']) == len(commands)
    summary.update(finishedUtc=datetime.now(timezone.utc).isoformat(),
                   seconds=round(time.monotonic() - started, 3),
                   exactCommandCoverage=exact, inputsUnchanged=before == after, changedPaths=changed)
    passed = exact and before == after and all(phase['exitCode'] == 0 for phase in summary['phases'])
    summary['status'] = 'passed' if passed else 'failed'
    write(output / 'results.json', summary)
    print(json.dumps({k: summary[k] for k in ('status', 'exactCommandCoverage', 'inputsUnchanged', 'changedPaths', 'seconds')}, indent=2))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
