#!/usr/bin/env python3
"""Run the dedicated Para 1 API 35 suite in bounded, fresh Maven JVMs.

First prepare the native-reader workspace with its existing prepare.py. This
runner refreshes all copied Java inputs, copies the separate ParaOneReviewTest,
and rejects changed inputs, incomplete XML coverage and skipped/failed tests.
Dependency or infrastructure failures are failures, never passing evidence.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET


CLASS_NAME = 'com.aaris.quran.ParaOneReviewTest'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_report(path):
    """Authenticate one ordinary Surefire suite without accepting rerun substitutes."""
    root = ET.parse(path).getroot()
    if root.tag != 'testsuite' or root.get('name') != CLASS_NAME:
        raise ValueError('Unexpected Surefire suite')
    cases = root.findall('testcase')
    if len(cases) != len(root.findall('.//testcase')):
        raise ValueError('Nested test cases are not supported')
    tests = []
    for case in cases:
        if case.get('classname') != CLASS_NAME:
            raise ValueError('Unexpected Surefire test class')
        if any(case.find(tag) is not None for tag in
               ('flakyFailure', 'flakyError', 'rerunFailure', 'rerunError')):
            raise ValueError('A rerun cannot replace an initially failing test')
        tests.append({'name': case.get('name'), 'class': case.get('classname'),
                      'seconds': float(case.get('time', '0')),
                      'failed': case.find('failure') is not None,
                      'error': case.find('error') is not None,
                      'skipped': case.find('skipped') is not None})
    counts = [('tests', len(tests)), ('failures', sum(test['failed'] for test in tests)),
              ('errors', sum(test['error'] for test in tests)),
              ('skipped', sum(test['skipped'] for test in tests))]
    for attribute, expected in counts:
        if int(root.get(attribute, '-1')) != expected:
            raise ValueError('Surefire count disagrees with test outcomes: ' + attribute)
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--workdir', type=Path, required=True)
    parser.add_argument('--results-dir', type=Path, required=True)
    parser.add_argument('--maven', default='mvn')
    parser.add_argument('--maven-arg', action='append', default=[])
    parser.add_argument('--methods', help='Explicit comma-separated subset; recorded as partial coverage.')
    args = parser.parse_args()
    repo, work, results = args.repo.resolve(), args.workdir.resolve(), args.results_dir.resolve()
    here = Path(__file__).resolve().parent
    common = repo / 'docs/easy-hindi-reviews/native-reader'
    if not (work / 'libs/monitor.jar').is_file() or not (work / 'libs/idling.jar').is_file():
        parser.error('Run native-reader/prepare.py for this workspace first.')
    if results.exists() and any(results.iterdir()):
        parser.error('--results-dir must be absent or empty; retain earlier evidence.')
    results.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location('native_prepare', common / 'prepare.py')
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    package = work / 'src/test/java/com/aaris/quran'
    package.mkdir(parents=True, exist_ok=True)
    paths = [repo / 'app/src/main/java/com/aaris/quran' / name for name in prepare.APP_SOURCES]
    paths += sorted((repo / 'core/src/main/java/com/aaris/quran/core').glob('*.java'))
    paths += [common / 'ReaderHitTest.java', common / 'prepare.py', common / 'pom.xml',
              here / 'ParaOneReviewTest.java', Path(__file__).resolve(),
              repo / 'app/src/main/assets/easy-hindi/002.json',
              repo / 'app/src/main/assets/easy-hindi/manifest.json',
              repo / 'app/src/main/assets/fatiha-hindi.json',
              repo / 'app/src/main/assets/fonts/AmiriQuran.ttf',
              repo / 'data/easy-hindi/001.json', repo / 'data/easy-hindi/002.json',
              repo / 'source-vault/easy-hindi/surah-002.json',
              repo / 'source-vault/tanzil/quran-uthmani.txt',
              repo / 'source-vault/tanzil/quran-data.js']
    paths += [repo / 'app/src/main/assets' / name for name in ('quran.sqlite', 'content-manifest.json')
              if (repo / 'app/src/main/assets' / name).is_file()]
    paths += [here / name for name in ['literal-cases.json', 'reverse-cases.json', 'note-cases.json', 'neutral-cases.json', 'clause-cases.json', 'native-inline-transition-cases.json']
              if (here / name).is_file()]
    copied = []
    for name in prepare.APP_SOURCES:
        source, target = repo / 'app/src/main/java/com/aaris/quran' / name, package / name
        shutil.copy2(source, target)
        copied.append((source, target))
    shutil.copytree(repo / 'core/src/main/java/com/aaris/quran/core', package / 'core', dirs_exist_ok=True)
    shutil.copy2(common / 'ReaderHitTest.java', package / 'ReaderHitTest.java')
    shutil.copy2(here / 'ParaOneReviewTest.java', package / 'ParaOneReviewTest.java')
    shutil.copy2(common / 'pom.xml', work / 'pom.xml')
    copied += [(source, package / 'core' / source.name)
               for source in sorted((repo / 'core/src/main/java/com/aaris/quran/core').glob('*.java'))]
    copied += [(common / 'ReaderHitTest.java', package / 'ReaderHitTest.java'),
               (here / 'ParaOneReviewTest.java', package / 'ParaOneReviewTest.java'),
               (common / 'pom.xml', work / 'pom.xml')]
    methods = re.findall(r'@Test\s+public\s+void\s+(\w+)\(', (here / 'ParaOneReviewTest.java').read_text())
    assert len(methods) == len(set(methods)) and methods, 'Unique test methods required'
    selected = args.methods.split(',') if args.methods else methods
    assert len(selected) == len(set(selected)) and set(selected) <= set(methods), 'Unknown or duplicate method'
    snapshot = {str(path.relative_to(repo)): sha256(path) for path in paths}
    assert all(sha256(target) == snapshot[str(source.relative_to(repo))]
               for source, target in copied), 'Prepared Java/POM differ from recorded inputs'
    (results / 'inputs.json').write_text(json.dumps(snapshot, indent=2) + '\n')
    began = datetime.now(timezone.utc).isoformat()
    executions = []
    for index, method in enumerate(selected):
        batch = results / f'{index + 1:02d}-{method}'
        batch.mkdir()
        reportdir = work / 'target/surefire-reports'
        if reportdir.exists():
            shutil.rmtree(reportdir)
        command = [args.maven, '-B', '-ntp', *args.maven_arg, '-DargLine=-Xmx1400m',
                   '-Daaris.repo=' + str(repo), '-Dtest=ParaOneReviewTest#' + method, 'test']
        started = time.monotonic()
        with (batch / 'maven.log').open('w') as log:
            process = subprocess.run(command, cwd=work, stdout=log, stderr=subprocess.STDOUT)
        xml_paths = sorted(reportdir.glob('TEST-*.xml')) if reportdir.exists() else []
        tests, report_errors = [], []
        saved_reports = batch / 'surefire'
        saved_reports.mkdir()
        for path in xml_paths:
            # Keep the original XML even when its aggregate or outcomes are invalid.
            # The concise JSON receipt contains only the independently checked cases.
            shutil.copy2(path, saved_reports / path.name)
            try:
                tests.extend(read_report(path))
            except (ET.ParseError, ValueError, TypeError) as error:
                report_errors.append({'file': path.name, 'error': str(error)})
        stable = (all(path.is_file() and sha256(path) == snapshot[str(path.relative_to(repo))] for path in paths)
                  and all(target.is_file() and sha256(target) == snapshot[str(source.relative_to(repo))]
                          for source, target in copied))
        ok = (process.returncode == 0 and stable and len(xml_paths) == 1 and not report_errors
              and len(tests) == 1 and tests[0]['name'] == method
              and tests[0]['class'] == CLASS_NAME
              and not any(tests[0][key] for key in ('failed', 'error', 'skipped')))
        receipt = {'method': method, 'exitCode': process.returncode, 'inputHashesStable': stable,
                   'seconds': round(time.monotonic() - started, 3), 'passed': ok, 'tests': tests,
                   'reportErrors': report_errors}
        (batch / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        executions.append(receipt)
        print(json.dumps(receipt), flush=True)
        if not ok:
            break
    complete = not args.methods and len(executions) == len(methods)
    success = len(executions) == len(selected) and all(row['passed'] for row in executions)
    result = {'beganAtUtc': began, 'endedAtUtc': datetime.now(timezone.utc).isoformat(),
              'api': 35, 'engine': 'Robolectric 4.16.1 native Android text/graphics',
              'physicalDeviceTest': False, 'completeSuite': complete, 'passed': success,
              'declaredMethods': methods, 'selectedMethods': selected, 'executions': executions,
              'inputCount': len(snapshot), 'inputHashesFile': 'inputs.json'}
    (results / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    if not success:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
