#!/usr/bin/env python3
"""Run the original Para 10 focused set plus the exact upstream Para 12 case."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parent / 'quran-app-advance'
OUT = HERE / 'evidence'
MAVEN = Path('/workspace/scratch/dd4a6823b53a/para19-native-deps/apache-maven-3.9.11/bin/mvn')
JAVA = Path('/workspace/scratch/dd4a6823b53a/para19-jdk/jdk-21.0.2')
SDK = Path('/workspace/scratch/dd4a6823b53a/para19-native-harness/sdk')
CACHE = HERE.parent / 'para10-maven-repo'
NATIVE = REPO / 'docs/easy-hindi-reviews/native-reader'
SPEC = importlib.util.spec_from_file_location('combined_native_helpers', NATIVE / 'run_all.py')
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)
EXTRA = [f'{directory}/{name}' for directory, names in [
    ('source-vault/easy-hindi', ('surah-011.json', 'surah-012.json')),
    ('data/easy-hindi', ('011.json', '012.json'))] for name in names]

def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def inputs(work):
    result = RUNNER.input_hashes(REPO, work)
    result.update({path: RUNNER.sha256(REPO / path) for path in EXTRA})
    return dict(sorted(result.items()))

def execute(label, selected):
    work = HERE / ('harness-' + label)
    output = OUT / ('batch-' + label)
    output.mkdir()
    assert not (work / 'target').exists(), 'The combined harness must have no previous execution'
    command = [str(MAVEN), '-B', '--no-transfer-progress', '-o', '-f', str(work / 'pom.xml'),
               '-Dmaven.repo.local=' + str(CACHE), '-Daaris.repo=' + str(REPO),
               '-Drobolectric.dependency.dir=' + str(SDK), '-DargLine=-Xmx1536m',
               '-DforkCount=1', '-DreuseForks=false', '-Dsurefire.rerunFailingTestsCount=0',
               '-DfailIfNoTests=true', '-Dsurefire.failIfNoSpecifiedTests=true',
               '-Dtest=ReaderHitTest#' + '+'.join(selected), 'test']
    dump(output / 'command.json', command)
    env = dict(os.environ, JAVA_HOME=str(JAVA), PATH=str(JAVA / 'bin') + ':' + os.environ['PATH'],
               MAVEN_OPTS='-Xmx384m -Djavax.net.ssl.trustStore=/etc/ssl/certs/java/cacerts')
    started = time.monotonic()
    print('Starting batch-' + label + ': ' + str(len(selected)) + ' methods', flush=True)
    with (output / 'maven.log').open('w') as log:
        done = subprocess.run(command, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT)
    reports = work / 'target/surefire-reports'
    if reports.exists():
        shutil.copytree(reports, output / 'surefire')
    row = {'batch':label, 'expectedMethods':selected, 'mavenExitCode':done.returncode,
           'wallSeconds':round(time.monotonic()-started,3), 'methods':[]}
    try:
        suites = list((output / 'surefire').glob('TEST-*.xml'))
        assert len(suites) == 1 and suites[0].name == 'TEST-' + RUNNER.CLASS_NAME + '.xml', 'Exactly one expected report'
        row['methods'] = RUNNER.read_report(suites[0])
        assert Counter(x['name'] for x in row['methods']) == Counter(selected), 'Every requested method exactly once'
        assert done.returncode == 0 and all(x['outcome']=='passed' for x in row['methods']), 'All cases must pass without skips or reruns'
        row['status'] = 'passed'
    except Exception as error:
        row.update(status='failed', problem=str(error))
    dump(output / 'receipt.json', row)
    print('Finished batch-' + label + ': ' + row['status'] + ' (' + str(row['wallSeconds']) + 's)', flush=True)
    return row

def main():
    assert not OUT.exists(), 'Preserve every prior execution; use a fresh directory'
    OUT.mkdir()
    previous = json.loads((REPO / 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09/tests/native-results.json').read_text())
    plan = {b['batch']:[t['name'] for t in b['tests']] for b in previous['batches']}
    assert sorted(map(len, plan.values())) == [7,8]
    plan['a'].append('juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners')
    expected = [name for selected in plan.values() for name in selected]
    assert len(expected) == len(set(expected)) == 16
    actual = RUNNER.discover_methods((NATIVE / 'ReaderHitTest.java').read_text())
    assert len(actual) == 285 and set(expected) <= set(actual)
    hashes = {label:inputs(HERE / ('harness-' + label)) for label in plan}
    assert hashes['a'] == hashes['b']
    dump(OUT / 'inputs-before.json', hashes['a'])
    dump(OUT / 'selection.json', {'basis':'The unchanged prior15 Para10 cases plus the new upstream Para12 regression', 'selected':plan, 'completeNativeInventoryCount':len(actual)})
    started = datetime.now(timezone.utc).isoformat()
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(execute,label,selected) for label,selected in plan.items()]
        for future in as_completed(futures): rows.append(future.result())
    after = {label:inputs(HERE / ('harness-' + label)) for label in plan}
    assert after['a'] == after['b']
    dump(OUT / 'inputs-after.json', after['a'])
    changes = sorted(path for path in hashes['a'].keys() | after['a'].keys() if hashes['a'].get(path) != after['a'].get(path))
    methods = [t for row in rows for t in row['methods']]
    exact = Counter(t['name'] for t in methods) == Counter(expected)
    counts = {'tests':len(methods), **{kind:sum(t['outcome']==kind for t in methods) for kind in ['passed','failure','error','skipped']}}
    passed = not changes and exact and all(row['status']=='passed' for row in rows)
    summary = {'status':'PASS' if passed else 'FAIL', 'startedUtc':started, 'finishedUtc':datetime.now(timezone.utc).isoformat(),
               'harness':'Robolectric4.16.1 / API35 native graphics', 'widthsPx':[360,510],
               'selectedCount':16, 'completeNativeInventoryCount':285, 'exactSelectionCoverage':exact,
               'counts':counts, 'inputFilesHashedBeforeAndAfter':len(hashes['a']),
               'allInputHashesUnchangedDuringExecution':not changes, 'changedInputPaths':changes,
               'additionalProvenancePaths':EXTRA, 'batches':sorted(rows,key=lambda row:row['batch']),
               'harnessSha256':RUNNER.sha256(NATIVE / 'ReaderHitTest.java'),
               'newEvidenceOnly':True, 'physicalDeviceRun':False}
    dump(OUT / 'results.json', summary)
    print(json.dumps({k:v for k,v in summary.items() if k!='batches'},ensure_ascii=False,indent=2),flush=True)
    return 0 if passed else 1

if __name__ == '__main__':
    raise SystemExit(main())
