#!/usr/bin/env python3
"""Run every native reader test in bounded, separately forked Maven batches.

Robolectric's native graphics allocations can outlive individual test methods.
A fresh JVM per batch bounds that retained state without reducing test coverage.
The aggregate receipt rejects missing, extra, duplicate, skipped or failed tests.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET


TEST_PATH = Path('docs/easy-hindi-reviews/native-reader/ReaderHitTest.java')
PACKAGE = Path('src/test/java/com/aaris/quran')
CLASS_NAME = 'com.aaris.quran.ReaderHitTest'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def discover_methods(source):
    # Fail closed when an annotation no longer has the supported JUnit 4 form.
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    annotations = re.findall(r'@Test\b', source)
    methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', source)
    if not methods or len(methods) != len(annotations) or len(set(methods)) != len(methods):
        raise ValueError('Cannot uniquely discover every @Test method')
    return sorted(methods)


def is_traversal(method):
    return method.startswith('productionTap') or method == 'juzTwentySevenAndTwentyEightBidirectionalWordTaps'


def needs_own_batch(method):
    return 'BodyAndOpeningWord' in method or method in {
        'productionTapAndLinkedSpansForEveryJuzTwentyToThirtyWordAtNarrowWidth',
        'lastTwoParasReverseOwnersAtBothWidths',
    }


def batches_for(methods, size):
    batches, current = [], []
    for method in methods:
        if needs_own_batch(method):
            if current:
                batches.append(current)
                current = []
            batches.append([method])
            continue
        if len(current) >= size or (is_traversal(method) and any(map(is_traversal, current))):
            batches.append(current)
            current = []
        current.append(method)
    if current:
        batches.append(current)
    return batches


def input_hashes(repo, work):
    paths = {
        TEST_PATH,
        Path('docs/easy-hindi-reviews/native-reader/pom.xml'),
        Path('docs/easy-hindi-reviews/native-reader/run_all.py'),
        Path('source-vault/tanzil/quran-uthmani.txt'),
        Path('source-vault/tanzil/quran-data.js'),
        # Paras 3 and 4 authenticate Baqarah/Aal Imran and exact fixture transitions.
        Path('source-vault/easy-hindi/surah-002.json'),
        Path('data/easy-hindi/002.json'),
        Path('docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/native-fixture-transitions.json'),
        Path('source-vault/easy-hindi/surah-003.json'),
        Path('data/easy-hindi/003.json'),
        Path('docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/native-fixture-transitions.json'),
        # Para 6 seals its reviewed source/export pairs and compares every Android card.
        Path('data/easy-hindi/004.json'),
        Path('source-vault/easy-hindi/surah-004.json'),
        Path('data/easy-hindi/005.json'),
        Path('source-vault/easy-hindi/surah-005.json'),
        # Para 8 additionally compares the Al-An'am source and export with Android cards.
        Path('data/easy-hindi/006.json'),
        Path('source-vault/easy-hindi/surah-006.json'),
        # Para 9 also compares the Al-A'raf source and export with Android cards.
        Path('data/easy-hindi/007.json'),
        Path('source-vault/easy-hindi/surah-007.json'),
        # Para 10 compares every Android-loaded word card with its reviewed export.
        Path('data/easy-hindi/008.json'),
        Path('data/easy-hindi/009.json'),
        Path('source-vault/easy-hindi/surah-008.json'),
        Path('source-vault/easy-hindi/surah-009.json'),
        # Para 16's Android-loaded card parity reads all three source/export pairs.
        Path('data/easy-hindi/018.json'),
        Path('source-vault/easy-hindi/surah-018.json'),
        Path('data/easy-hindi/019.json'),
        Path('source-vault/easy-hindi/surah-019.json'),
        Path('data/easy-hindi/020.json'),
        Path('source-vault/easy-hindi/surah-020.json'),
        # Para 17's card-parity checks read these four source/export files.
        Path('data/easy-hindi/021.json'),
        Path('data/easy-hindi/022.json'),
        Path('source-vault/easy-hindi/surah-021.json'),
        Path('source-vault/easy-hindi/surah-022.json'),
        # Record every transition file read by the composed fixture loaders.
        Path('docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-07-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json'),
        Path('docs/easy-hindi-reviews/juz-16-fresh-reread-2026-12-09/fixture-migrations.json'),
        Path('docs/easy-hindi-reviews/juz-17-fresh-reread-2026-12-09/native-retained-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09/inherited-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/inherited-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09/native-fixture-transitions.json'),
        Path('docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json'),
    }
    assets = repo / 'app/src/main/assets'
    paths.update(path.relative_to(repo) for path in (assets / 'easy-hindi').glob('*.json'))
    paths.update(Path('app/src/main/assets') / path for path in (
        'fatiha-hindi.json', 'fonts/AmiriQuran.ttf', 'quran.sqlite', 'content-manifest.json'))
    paths.update(path.relative_to(repo) for path in (repo / 'docs/easy-hindi-reviews').rglob('*cases.json'))
    prepared = json.loads((work / 'prepared-inputs.sha256.json').read_text())
    for relative, expected in prepared.items():
        source = repo / relative
        name = Path(relative).name
        copied = work / PACKAGE / ('core' if '/core/' in relative else '') / name
        if sha256(source) != expected or sha256(copied) != expected:
            raise ValueError('Prepared production source is stale: ' + relative)
        paths.add(Path(relative))
    if sha256(repo / TEST_PATH) != sha256(work / PACKAGE / 'ReaderHitTest.java'):
        raise ValueError('Prepared ReaderHitTest.java differs from the checkout')
    if sha256(repo / 'docs/easy-hindi-reviews/native-reader/pom.xml') != sha256(work / 'pom.xml'):
        raise ValueError('Prepared pom.xml differs from the checkout')
    return {str(path): sha256(repo / path) for path in sorted(paths)}


def read_report(path):
    root = ET.parse(path).getroot()
    if root.tag != 'testsuite' or root.get('name') != CLASS_NAME:
        raise ValueError('Unexpected Surefire suite')
    outcomes = []
    for case in root.findall('testcase'):
        if case.get('classname') != CLASS_NAME:
            raise ValueError('Unexpected Surefire test class')
        if any(case.find(tag) is not None for tag in ('flakyFailure', 'flakyError', 'rerunFailure', 'rerunError')):
            raise ValueError('A rerun cannot replace an initially failing test')
        outcome = next((name for name in ('failure', 'error', 'skipped') if case.find(name) is not None), 'passed')
        outcomes.append({'name': case.get('name'), 'outcome': outcome,
                         'seconds': float(case.get('time', '0'))})
    for name, expected in [('tests', len(outcomes)), ('failures', sum(t['outcome'] == 'failure' for t in outcomes)),
                           ('errors', sum(t['outcome'] == 'error' for t in outcomes)),
                           ('skipped', sum(t['outcome'] == 'skipped' for t in outcomes))]:
        if int(root.get(name, '-1')) != expected:
            raise ValueError('Surefire count disagrees with method outcomes: ' + name)
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--workdir', type=Path, required=True)
    parser.add_argument('--results-dir', type=Path, required=True)
    parser.add_argument('--maven', default='mvn')
    parser.add_argument('--maven-arg', action='append', default=[])
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--heap', default='1536m')
    args = parser.parse_args()
    if args.batch_size < 1 or args.batch_size > 8:
        parser.error('--batch-size must be between 1 and 8')
    if not re.fullmatch(r'[1-9][0-9]*[mMgG]', args.heap):
        parser.error('--heap must be a JVM memory size, for example 1536m')
    repo, work, output = args.repo.resolve(), args.workdir.resolve(), args.results_dir.resolve()
    generated_reports = work / 'target/surefire-reports'
    if output == generated_reports or generated_reports in output.parents:
        parser.error('--results-dir cannot be inside Maven\'s generated report directory')
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error('--results-dir must be absent or empty; existing evidence is never overwritten')
    methods = discover_methods((repo / TEST_PATH).read_text())
    before = input_hashes(repo, work)
    plan = batches_for(methods, args.batch_size)
    inputs = {'algorithm': 'sha256', 'before': before}
    write_json(output / 'inputs.json', inputs)
    summary = {'schemaVersion': 1, 'runner': 'Robolectric 4.16.1', 'androidApi': 35,
               'graphicsMode': 'NATIVE', 'juzSixWidthsPx': [360, 510],
               'juzSixLayouts': ['collapsed', 'expanded'],
               'execution': 'fresh JVM for every bounded Maven batch',
               'startedUtc': datetime.now(timezone.utc).isoformat(),
               'expectedMethods': methods, 'expectedCount': len(methods),
               'batchCount': len(plan), 'batches': [], 'status': 'running'}
    write_json(output / 'results.json', summary)
    # The pinned Surefire plugin has no reportsDirectory user property. Move its
    # standard output after each invocation, so no stale XML can satisfy a batch.
    if generated_reports.exists():
        shutil.move(str(generated_reports), str(output / 'previous-surefire-reports'))
    started = time.monotonic()
    observed = []
    for index, selected in enumerate(plan, 1):
        label = f'batch-{index:03d}'
        directory = output / label
        directory.mkdir()
        reports = directory / 'surefire'
        command = [args.maven, '-B', '--no-transfer-progress', '-f', str(work / 'pom.xml'),
                   *args.maven_arg, '-Daaris.repo=' + str(repo),
                   '-DargLine=-Xmx' + args.heap, '-DforkCount=1', '-DreuseForks=false',
                   '-Dsurefire.rerunFailingTestsCount=0',
                   '-DfailIfNoTests=true', '-Dsurefire.failIfNoSpecifiedTests=true',
                   '-Dtest=ReaderHitTest#' + '+'.join(selected), 'test']
        print(f'{label}/{len(plan):03d}: {len(selected)} methods', flush=True)
        batch_start = time.monotonic()
        with (directory / 'maven.log').open('w') as log:
            completed = subprocess.run(command, cwd=repo, stdout=log, stderr=subprocess.STDOUT)
        if generated_reports.exists():
            shutil.move(str(generated_reports), str(reports))
        row = {'id': label, 'selected': selected, 'mavenExit': completed.returncode,
               'wallSeconds': round(time.monotonic() - batch_start, 3), 'methods': []}
        try:
            if sorted(p.name for p in reports.glob('TEST-*.xml')) != ['TEST-' + CLASS_NAME + '.xml']:
                raise ValueError('Missing or additional Surefire suite reports')
            row['methods'] = read_report(reports / ('TEST-' + CLASS_NAME + '.xml'))
            if Counter(t['name'] for t in row['methods']) != Counter(selected):
                raise ValueError('Batch method coverage is not exact')
            if completed.returncode or any(t['outcome'] != 'passed' for t in row['methods']):
                raise ValueError('Batch has a Maven failure or a non-passing test')
            row['status'] = 'passed'
        except (ValueError, OSError, ET.ParseError) as error:
            row['status'] = 'failed'
            row['problem'] = str(error)
        observed.extend(row['methods'])
        summary['batches'].append(row)
        write_json(directory / 'receipt.json', row)
        write_json(output / 'results.json', summary)
        print(f"{label}: {row['status']}, {len(row['methods'])} reported, {row['wallSeconds']:.1f}s", flush=True)
        if row['status'] != 'passed':
            break
    after = input_hashes(repo, work)
    inputs.update(after=after, unchanged=before == after,
                  changedPaths=sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path)))
    write_json(output / 'inputs.json', inputs)
    exact = Counter(t['name'] for t in observed) == Counter(methods)
    summary.update(finishedUtc=datetime.now(timezone.utc).isoformat(),
                   wallSeconds=round(time.monotonic() - started, 3),
                   testSeconds=round(sum(t['seconds'] for t in observed), 3),
                   exactCoverage=exact, inputsUnchanged=inputs['unchanged'],
                   counts={'tests': len(observed), 'passed': sum(t['outcome'] == 'passed' for t in observed),
                           'failures': sum(t['outcome'] == 'failure' for t in observed),
                           'errors': sum(t['outcome'] == 'error' for t in observed),
                           'skipped': sum(t['outcome'] == 'skipped' for t in observed)})
    passed = exact and inputs['unchanged'] and all(b['status'] == 'passed' for b in summary['batches'])
    summary['status'] = 'passed' if passed else 'failed'
    write_json(output / 'results.json', summary)
    print(f"Full reader suite: {summary['status']}; {summary['counts']}; exact coverage={exact}; inputs unchanged={inputs['unchanged']}", flush=True)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
