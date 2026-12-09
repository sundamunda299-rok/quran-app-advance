#!/usr/bin/env python3
"""Execute the unchanged complete native batch plan on two isolated harnesses.

The first batch runs alone to resolve the shared Maven cache. The remaining
original batches have fixed, disjoint queues; each worker starts a fresh JVM
for each batch. Failure stops new scheduling, never retries a failed batch,
and cannot produce a passing aggregate with incomplete evidence.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time


HERE = Path(__file__).resolve().parent
RELATIVE = Path('docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09')
LEGACY_PATH = HERE.parent / 'native-reader/run_all.py'
SPEC = importlib.util.spec_from_file_location('preserved_native_reader_runner', LEGACY_PATH)
legacy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(legacy)
discover_methods = legacy.discover_methods
batches_for = legacy.batches_for
input_hashes = legacy.input_hashes
read_report = legacy.read_report
write_json = legacy.write_json
sha256 = legacy.sha256
TEST_PATH, PACKAGE, CLASS_NAME = legacy.TEST_PATH, legacy.PACKAGE, legacy.CLASS_NAME
CONTROL_INPUTS = (RELATIVE / 'run_parallel_reader.py', RELATIVE / 'test_parallel_reader.py')


def require(value, message):
    if not value:
        raise ValueError(message)


def overlap(first, second):
    return first == second or first in second.parents or second in first.parents


def validate_paths(repo, work, second, output):
    paths = [Path(p).absolute() for p in (repo, work, second, output)]
    require(all(p == p.resolve() for p in paths), 'Paths must not contain redirects or parent traversal')
    repo, work, second, output = paths
    require(repo.is_dir() and work.is_dir(), 'Checkout and prepared first harness must exist')
    require(not overlap(repo, work) and not overlap(repo, second)
            and not overlap(repo, output), 'Harnesses and output must be outside the checkout')
    require(not overlap(work, second), 'The two worker directories must be disjoint')
    require(not overlap(second, output), 'The second worker and output must be disjoint')
    require(not overlap(work, output) or output == work / 'results',
            'Only the reserved first-worker results directory may contain output')
    for path, label in ((second, 'Second worker'), (output, 'Results')):
        require(not path.exists() or path.is_dir() and not any(path.iterdir()),
                label + ' directory must be absent or empty; evidence is never overwritten')
    target = work / 'target'
    require(not target.exists() or target.is_dir() and not any(target.iterdir()),
            'The first prepared harness must not contain old Maven output')
    return repo, work, second, output


def captured_inputs(repo, work):
    result = input_hashes(repo, work)
    require(sha256(repo / 'docs/easy-hindi-reviews/native-reader/run_all.py') == sha256(LEGACY_PATH),
            'The imported original runner differs from the captured checkout')
    for relative in CONTROL_INPUTS:
        digest = sha256(repo / relative)
        require(digest == sha256(HERE / relative.name),
                'Executing runner/control source differs from the checkout: ' + str(relative))
        result[str(relative)] = digest
    return dict(sorted(result.items()))


def prepared_hashes(work):
    """Authenticate all copied harness inputs, including AAR/JAR/SDK bytes."""
    result = {}
    for path in sorted(work.rglob('*')):
        relative = path.relative_to(work)
        if relative.parts[0] in ('target', 'results'):
            continue
        require(not path.is_symlink(), 'Prepared harness contains a redirected input: ' + str(relative))
        if path.is_file():
            result[str(relative)] = sha256(path)
        else:
            require(path.is_dir(), 'Prepared harness contains an unsupported input')
    require(result, 'The prepared harness is empty')
    return result


def fixed_queues(plan):
    return {'a': list(range(1, len(plan), 2)), 'b': list(range(2, len(plan), 2))}


def validate_partition(methods, plan, queues):
    require(plan == batches_for(methods, 8), 'The complete original size-eight batch plan changed')
    require(Counter(name for batch in plan for name in batch) == Counter(methods),
            'The original plan does not cover each expected method exactly once')
    require(queues == fixed_queues(plan), 'Worker queues must be the exact fixed disjoint partition')
    indices = [0] + queues['a'] + queues['b']
    require(Counter(indices) == Counter(range(len(plan))),
            'A batch is missing, duplicated or outside the original plan')


def run_batch(index, selected, worker, work, repo, output, args, stop):
    label = f'batch-{index + 1:03d}'
    directory = output / label
    directory.mkdir()
    reports = directory / 'surefire'
    generated = work / 'target/surefire-reports'
    row = {'id': label, 'selected': selected, 'mavenExit': None,
           'wallSeconds': 0, 'methods': [], 'worker': worker}
    started = time.monotonic()
    try:
        require(not generated.exists(), 'Stale Surefire reports survived into a new batch')
        command = [args.maven, '-B', '--no-transfer-progress', '-f', str(work / 'pom.xml'),
                   *args.maven_arg, '-Daaris.repo=' + str(repo),
                   '-DargLine=-Xmx1536m', '-DforkCount=1', '-DreuseForks=false',
                   '-Dsurefire.rerunFailingTestsCount=0',
                   '-DfailIfNoTests=true', '-Dsurefire.failIfNoSpecifiedTests=true',
                   '-Dtest=ReaderHitTest#' + '+'.join(selected), 'test']
        # Limit the two Maven coordinator JVMs; the reviewed test-JVM heap and
        # fresh-fork behavior remain exactly those of the original runner.
        environment = dict(os.environ)
        environment['MAVEN_OPTS'] = (environment.get('MAVEN_OPTS', '')
                                     + ' -Xmx384m -XX:MaxMetaspaceSize=256m').strip()
        print(f'{label}: worker {worker}, {len(selected)} methods', flush=True)
        with (directory / 'maven.log').open('w') as log:
            completed = subprocess.run(command, cwd=repo, stdout=log,
                                       stderr=subprocess.STDOUT, env=environment)
        row['mavenExit'] = completed.returncode
        if generated.exists():
            shutil.move(str(generated), str(reports))
        require(sorted(p.name for p in reports.glob('TEST-*.xml')) == ['TEST-' + CLASS_NAME + '.xml'],
                'Missing or additional Surefire suite reports')
        row['methods'] = read_report(reports / ('TEST-' + CLASS_NAME + '.xml'))
        require(Counter(t['name'] for t in row['methods']) == Counter(selected),
                'Batch method coverage is not exact')
        require(not completed.returncode and all(t['outcome'] == 'passed' for t in row['methods']),
                'Batch has a Maven failure or a non-passing test')
        row['status'] = 'passed'
    except Exception as error:
        stop.set()
        row.update(status='failed', problem=type(error).__name__ + ': ' + str(error))
        if generated.exists() and not reports.exists():
            shutil.move(str(generated), str(reports))
    row['wallSeconds'] = round(time.monotonic() - started, 3)
    write_json(directory / 'receipt.json', row)
    print(f"{label}: {row['status']}, {len(row['methods'])} reported, {row['wallSeconds']:.1f}s", flush=True)
    return row


def changed_paths(before, after):
    return sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))


def run_suite(args):
    repo, first, second, output = validate_paths(args.repo, args.workdir, args.worker_b, args.results_dir)
    methods = discover_methods((repo / TEST_PATH).read_text())
    plan = batches_for(methods, 8)
    queues = fixed_queues(plan)
    validate_partition(methods, plan, queues)
    before = captured_inputs(repo, first)
    prepared = prepared_hashes(first)
    shutil.copytree(first, second, dirs_exist_ok=True,
                    ignore=lambda directory, names: set(names) & {'target', 'results'}
                    if Path(directory) == first else set())
    works = {'a': first, 'b': second}
    for worker, work in works.items():
        require(captured_inputs(repo, work) == before,
                'Worker ' + worker + ' captured inputs differ before execution')
        require(prepared_hashes(work) == prepared,
                'Worker ' + worker + ' prepared copies differ before execution')
    output.mkdir(parents=True, exist_ok=True)
    inputs = {'algorithm': 'sha256', 'before': before,
              'workers': {name: {'workdir': str(work), 'before': before,
                                 'preparedBefore': prepared} for name, work in works.items()}}
    write_json(output / 'inputs.json', inputs)
    summary = {'schemaVersion': 1, 'runner': 'Robolectric 4.16.1', 'androidApi': 35,
               'graphicsMode': 'NATIVE', 'juzSixWidthsPx': [360, 510],
               'juzSixLayouts': ['collapsed', 'expanded'],
               'execution': 'fresh JVM for every bounded Maven batch',
               'startedUtc': datetime.now(timezone.utc).isoformat(),
               'expectedMethods': methods, 'expectedCount': len(methods),
               'batchCount': len(plan), 'batches': [], 'status': 'running',
               'parallelWorkers': 2, 'serialWarmupBatch': 'batch-001',
               'workerQueues': {name: [f'batch-{i + 1:03d}' for i in ([0] if name == 'a' else []) + queue]
                                for name, queue in queues.items()},
               'workerDirectories': {name: str(work) for name, work in works.items()}}
    write_json(output / 'results.json', summary)
    stop, lock = threading.Event(), threading.Lock()
    rows, problems = {}, []
    started = time.monotonic()

    def record(index, row):
        with lock:
            require(index not in rows, 'A batch completed more than once')
            rows[index] = row
            summary['batches'] = [rows[i] for i in sorted(rows)]
            write_json(output / 'results.json', summary)

    def worker_loop(worker):
        try:
            for index in queues[worker]:
                if stop.is_set():
                    break
                row = run_batch(index, plan[index], worker, works[worker], repo, output, args, stop)
                record(index, row)
                if row['status'] != 'passed':
                    stop.set()
                    break
        except Exception:
            stop.set()
            raise

    try:
        warmup = run_batch(0, plan[0], 'a', first, repo, output, args, stop)
        record(0, warmup)
        if warmup['status'] == 'passed':
            with ThreadPoolExecutor(max_workers=2, thread_name_prefix='native-reader') as pool:
                futures = {name: pool.submit(worker_loop, name) for name in works}
                for name, future in futures.items():
                    try:
                        future.result()
                    except Exception as error:
                        stop.set()
                        problems.append('Worker ' + name + ': ' + type(error).__name__ + ': ' + str(error))
    except Exception as error:
        stop.set()
        problems.append(type(error).__name__ + ': ' + str(error))

    all_changed = set()
    for name, work in works.items():
        worker = inputs['workers'][name]
        after, prepared_after = {}, {}
        worker_problems = []
        try:
            after = captured_inputs(repo, work)
        except Exception as error:
            worker_problems.append(type(error).__name__ + ': ' + str(error))
        try:
            prepared_after = prepared_hashes(work)
        except Exception as error:
            worker_problems.append(type(error).__name__ + ': ' + str(error))
        changed = changed_paths(before, after)
        prepared_changed = changed_paths(prepared, prepared_after)
        all_changed.update(changed)
        all_changed.update('worker-' + name + ':' + p for p in prepared_changed)
        worker.update(after=after, preparedAfter=prepared_after, changedPaths=changed,
                      changedPreparedPaths=prepared_changed, problems=worker_problems,
                      unchanged=not changed and not prepared_changed and not worker_problems)
    inputs.update(after=inputs['workers']['a']['after'],
                  unchanged=all(worker['unchanged'] for worker in inputs['workers'].values()),
                  changedPaths=sorted(all_changed))
    write_json(output / 'inputs.json', inputs)
    observed = [method for index in sorted(rows) for method in rows[index]['methods']]
    exact = Counter(t['name'] for t in observed) == Counter(methods)
    complete = set(rows) == set(range(len(plan)))
    exact_batches = all(row['id'] == f'batch-{index + 1:03d}'
                        and row['selected'] == plan[index]
                        and row['worker'] == ('a' if index == 0 or index % 2 else 'b')
                        and Counter(t['name'] for t in row['methods']) == Counter(plan[index])
                        for index, row in rows.items())
    summary.update(finishedUtc=datetime.now(timezone.utc).isoformat(),
                   wallSeconds=round(time.monotonic() - started, 3),
                   testSeconds=round(sum(t['seconds'] for t in observed), 3),
                   exactCoverage=exact, inputsUnchanged=inputs['unchanged'],
                   completeBatchPlan=complete and exact_batches,
                   unexecutedBatches=[f'batch-{i + 1:03d}' for i in range(len(plan)) if i not in rows],
                   problems=problems,
                   counts={'tests': len(observed), 'passed': sum(t['outcome'] == 'passed' for t in observed),
                           'failures': sum(t['outcome'] == 'failure' for t in observed),
                           'errors': sum(t['outcome'] == 'error' for t in observed),
                           'skipped': sum(t['outcome'] == 'skipped' for t in observed)})
    passed = (exact and complete and exact_batches and inputs['unchanged'] and not problems
              and all(row['status'] == 'passed' and row['mavenExit'] == 0
                      and all(t['outcome'] == 'passed' for t in row['methods'])
                      for row in rows.values()))
    summary['status'] = 'passed' if passed else 'failed'
    write_json(output / 'results.json', summary)
    print(f"Full reader suite: {summary['status']}; {summary['counts']}; "
          f"exact coverage={exact}; inputs unchanged={inputs['unchanged']}; problems={problems}", flush=True)
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--workdir', type=Path, required=True)
    parser.add_argument('--worker-b', type=Path, required=True)
    parser.add_argument('--results-dir', type=Path, required=True)
    parser.add_argument('--maven', default='mvn')
    parser.add_argument('--maven-arg', action='append', default=[])
    args = parser.parse_args(argv)
    try:
        return run_suite(args)
    except (ValueError, OSError) as error:
        print(type(error).__name__ + ': ' + str(error), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
