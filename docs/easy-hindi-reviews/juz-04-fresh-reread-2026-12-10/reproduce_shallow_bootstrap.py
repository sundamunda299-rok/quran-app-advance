#!/usr/bin/env python3
"""Local-only reproduction of the immutable Para 6 parent-clone bootstrap."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path,
                    help='New directory for the isolated repositories and evidence; defaults to a temporary directory.')
args = parser.parse_args()
if args.output_dir is None:
    REPRO = Path(tempfile.mkdtemp(prefix='shallow-bootstrap-'))
else:
    REPRO = args.output_dir.resolve()
    REPRO.mkdir(parents=True, exist_ok=False)
RUNS = []


def git(repo, *args, check=True):
    command = ['git', '-c', 'user.name=Bootstrap Reproduction',
               '-c', 'user.email=bootstrap-reproduction@example.invalid']
    if repo is not None:
        command += ['-C', str(repo)]
    command += list(map(str, args))
    result = subprocess.run(command, text=True, capture_output=True)
    RUNS.append({'cwd': str(repo) if repo else None, 'args': list(map(str, args)),
                 'exitCode': result.returncode, 'stdout': result.stdout,
                 'stderr': result.stderr})
    if check and result.returncode:
        raise RuntimeError(json.dumps(RUNS[-1], indent=2))
    return result


origin = REPRO / 'origin'
git(None, 'init', '--initial-branch=main', origin)
commits = []
for index in range(1, 7):
    (origin / 'reviewed.txt').write_text(f'reviewed snapshot {index}\n')
    (origin / 'identity.txt').write_text('immutable companion\n')
    git(origin, 'add', 'reviewed.txt', 'identity.txt')
    git(origin, 'commit', '-m', f'fixture {index}')
    commits.append(git(origin, 'rev-parse', 'HEAD').stdout.strip())
accepted, current = commits[1], commits[-1]
accepted_tree = git(origin, 'rev-parse', accepted + '^{tree}').stdout.strip()
accepted_bytes = git(origin, 'show', accepted + ':reviewed.txt').stdout
cases = []


def prepare_source(name, older=None):
    repo = REPRO / name
    git(None, 'init', '--initial-branch=main', repo)
    git(repo, 'remote', 'add', 'origin', origin.as_uri())
    git(repo, 'fetch', '--no-tags', '--depth=1', 'origin', current)
    git(repo, 'checkout', '--detach', current)
    if older is not None:
        git(repo, 'fetch', '--no-tags', '--depth=1', 'origin', older)
        assert git(repo, 'cat-file', '-t', older).stdout.strip() == 'commit'
    git(repo, 'fetch', '--no-tags', '--depth=1', 'origin', accepted)
    assert git(repo, 'rev-parse', '--is-shallow-repository').stdout.strip() == 'true'
    assert git(repo, 'rev-parse', 'HEAD').stdout.strip() == current
    assert git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip() == accepted
    assert git(repo, 'cat-file', '-t', accepted).stdout.strip() == 'commit'
    assert git(repo, 'rev-parse', accepted + '^{tree}').stdout.strip() == accepted_tree
    assert not git(repo, 'show-ref', '--heads', check=False).stdout.strip()
    return repo


def clone_and_checkout(name, source, expect_success, snapshot_path=None):
    snapshot = snapshot_path if snapshot_path is not None else REPRO / (name + '-snapshot')
    cloned = git(source, 'clone', '--shared', '--no-checkout', source, snapshot)
    checkout = git(snapshot, 'checkout', '--detach', accepted, check=False)
    success = checkout.returncode == 0
    assert success == expect_success, (name, checkout.stderr)
    result = {'name': name, 'cloneExitCode': cloned.returncode,
              'cloneStderr': cloned.stderr,
              'checkoutExitCode': checkout.returncode,
              'checkoutStderr': checkout.stderr,
              'sourceHeadUnchanged': git(source, 'rev-parse', 'HEAD').stdout.strip() == current,
              'sourceTrackedTreeClean': git(source, 'diff', '--exit-code', current, '--').returncode == 0}
    if success:
        assert (snapshot / '.git').is_dir() and not (snapshot / '.git').is_symlink()
        assert git(snapshot, 'rev-parse', 'HEAD').stdout.strip() == accepted
        assert git(snapshot, 'rev-parse', 'HEAD^{tree}').stdout.strip() == accepted_tree
        assert (snapshot / 'reviewed.txt').read_text() == accepted_bytes
        assert (snapshot / 'identity.txt').read_text() == 'immutable companion\n'
        git(snapshot, 'diff', '--exit-code', accepted, '--')
        result.update(snapshotStandalone=True, exactAcceptedHead=True,
                      exactAcceptedTree=True, exactAcceptedFileBytes=True,
                      snapshotTrackedTreeClean=True)
    else:
        assert 'unable to read tree' in checkout.stderr
    cases.append(result)
    return snapshot


unfixed = prepare_source('unfixed')
clone_and_checkout('unfixed', unfixed, False)

unadvertised = prepare_source('custom-ref-control')
git(unadvertised, 'update-ref', 'refs/bootstrap/accepted-para6-parent', accepted)
clone_and_checkout('custom-ref-control', unadvertised, False)

fixed = prepare_source('named-head-fixed')
git(fixed, 'update-ref', 'refs/heads/accepted-para6-parent', accepted)
clone_and_checkout('named-head-fixed', fixed, True)

full = prepare_source('unshallow-alternative')
git(full, 'fetch', '--no-tags', '--unshallow', 'origin', 'main')
assert git(full, 'rev-parse', '--is-shallow-repository').stdout.strip() == 'false'
clone_and_checkout('unshallow-alternative', full, True)

# A successful accepted-parent checkout does not by itself preserve the other
# detached historical inputs that the unchanged nested replay needs.
older = commits[0]
historical_source = prepare_source('historical-input-source', older=older)
git(historical_source, 'update-ref', 'refs/heads/accepted-para6-parent', accepted)
job_temp = REPRO / 'historical-input-job'
job_temp.mkdir()
historical_snapshot = clone_and_checkout('named-head-with-historical-input', historical_source,
                                        True, job_temp / 'accepted-para6-parent')
fetched_commits = [current, older, accepted]
before_availability = {}
for commit in fetched_commits:
    assert git(historical_source, 'cat-file', '-t', commit).stdout.strip() == 'commit'
    before_availability[commit] = git(historical_snapshot, 'cat-file', '-e',
                                      commit + '^{tree}', check=False).returncode == 0
assert before_availability == {current: True, older: False, accepted: True}
older_before = git(historical_snapshot, 'ls-tree', '-r', older, check=False)
assert older_before.returncode != 0


def object_inventory(repo):
    return set(git(repo, 'cat-file', '--batch-all-objects',
                   '--batch-check=%(objectname) %(objecttype)').stdout.splitlines())


source_objects = object_inventory(historical_source)
snapshot_objects_before = object_inventory(historical_snapshot)
missing_before = sorted(source_objects - snapshot_objects_before)
assert missing_before
alternates = historical_snapshot / '.git/objects/info/alternates'
assert alternates.parent.is_dir() and not alternates.exists()
alternates_line = 'git rev-parse --path-format=absolute --git-path objects > "$RUNNER_TEMP/accepted-para6-parent/.git/objects/info/alternates"'
command = ['bash', '-euo', 'pipefail', '-c', alternates_line]
completed = subprocess.run(command, cwd=historical_source,
                           env={**os.environ, 'RUNNER_TEMP': str(job_temp)},
                           text=True, capture_output=True)
RUNS.append({'cwd': str(historical_source), 'args': command,
             'envOverrides': {'RUNNER_TEMP': str(job_temp)},
             'exitCode': completed.returncode, 'stdout': completed.stdout,
             'stderr': completed.stderr})
assert completed.returncode == 0
source_object_store = git(historical_source, 'rev-parse', '--path-format=absolute',
                          '--git-path', 'objects').stdout.strip()
assert Path(source_object_store).is_absolute() and Path(source_object_store).is_dir()
assert alternates.read_text() == source_object_store + '\n'
snapshot_objects_after = object_inventory(historical_snapshot)
assert source_objects == snapshot_objects_after
after_availability = {}
for commit in fetched_commits:
    assert git(historical_snapshot, 'cat-file', '-t', commit).stdout.strip() == 'commit'
    assert (git(historical_snapshot, 'rev-parse', commit + '^{tree}').stdout ==
            git(historical_source, 'rev-parse', commit + '^{tree}').stdout)
    assert (git(historical_snapshot, 'ls-tree', '-r', commit).stdout ==
            git(historical_source, 'ls-tree', '-r', commit).stdout)
    for filename in ['reviewed.txt', 'identity.txt']:
        assert (git(historical_snapshot, 'show', commit + ':' + filename).stdout ==
                git(historical_source, 'show', commit + ':' + filename).stdout)
    after_availability[commit] = True
assert git(historical_snapshot, 'rev-parse', 'HEAD').stdout.strip() == accepted
assert git(historical_snapshot, 'rev-parse', 'HEAD^{tree}').stdout.strip() == accepted_tree
assert (historical_snapshot / 'reviewed.txt').read_text() == accepted_bytes
assert (historical_snapshot / 'identity.txt').read_text() == 'immutable companion\n'
assert (historical_snapshot / '.git').is_dir() and not (historical_snapshot / '.git').is_symlink()
git(historical_snapshot, 'diff', '--exit-code', accepted, '--')
assert git(historical_source, 'rev-parse', 'HEAD').stdout.strip() == current
git(historical_source, 'diff', '--exit-code', current, '--')
historical_sharing = {
    'additionalOlderCommitFetchedBeforeAccepted': older,
    'allSeparatelyFetchedCommits': fetched_commits,
    'treeAvailabilityWithAcceptedPinOnly': before_availability,
    'olderLsTreeBeforeAlternates': {'exitCode': older_before.returncode, 'stderr': older_before.stderr},
    'rootObjectCount': len(source_objects),
    'snapshotObjectCountBeforeAlternates': len(snapshot_objects_before),
    'missingRootObjectsBeforeAlternates': missing_before,
    'exactExecutedBootstrapLine': alternates_line,
    'bootstrapLineExitCode': completed.returncode,
    'sourceObjectStore': source_object_store,
    'snapshotObjectCountAfterAlternates': len(snapshot_objects_after),
    'allRootObjectsAvailableAfterAlternates': True,
    'allHistoricalTreesAndFileBytesMatchSource': True,
    'treeAvailabilityAfterAlternates': after_availability,
    'snapshotAcceptedHeadTreeAndTrackedBytesUnchanged': True,
    'snapshotStandaloneAndTrackedTreeClean': True,
    'sourceHeadAndTrackedTreeUnchanged': True,
    'sourceRemainsShallow': git(historical_source, 'rev-parse', '--is-shallow-repository').stdout.strip() == 'true'
}

summary = {
    'gitVersion': git(None, '--version').stdout.strip(),
    'localOnly': True,
    'reproductionDirectory': str(REPRO),
    'acceptedCommit': accepted, 'acceptedTree': accepted_tree,
    'currentCommit': current,
    'cases': cases,
    'historicalObjectSharing': historical_sharing,
    'recommendedFix': 'Pin the accepted commit under refs/heads/accepted-para6-parent before the unchanged helper; afterward explicitly point the snapshot alternates file at the live root object store so every separately fetched historical input remains available.',
    'result': 'Unfixed and non-head-ref controls fail the initial checkout; the branch pin repairs it. The pin alone omits an older fetched baseline. The exact post-helper alternates line restores all root objects while preserving snapshot and source identities.',
    'commandLog': str(REPRO / 'commands.json')
}
(REPRO / 'commands.json').write_text(json.dumps(RUNS, indent=2) + '\n')
(REPRO / 'result.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
