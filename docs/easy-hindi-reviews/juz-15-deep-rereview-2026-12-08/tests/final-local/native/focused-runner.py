#!/usr/bin/env python3
"""Run the explicitly selected native impact checks after importing published Para 14 and 17 changes.

This is a focused follow-up, never a claim that all 173 tests ran on these inputs.
It reuses the unchanged repository runner's discovery, batch and XML validators.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET

BASE = Path('/workspace/scratch/749105721ee8')
REASONS = {
    'juzTenToTwentyFollowupKeepsCompletePredicatesAndSharedWords': 'Inline independent Surah 15/16/21/22 phrase expectations.',
    'reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings': 'Exact published Para 14 method update plus Surah 21/22 phrase expectations.',
    'juzFiveRoutingKeepsNeighboringRangesUnchanged': 'Explicit Surah 15/16/21 opening and end routing boundaries.',
    'productionTapsForEveryJuzSeventeenWord': 'Every updated Surah 21/22 Arabic and Hindi target at both widths/layouts.',
    'juzSeventeenToTwentyTouchScopePreservesReviewedNeighboringParas': 'Explicit Surah 21/22 and adjacent para routing boundaries.',
    'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds': 'The expanded juz-17-20-literal-cases.json consumer.',
    'regressionTapsForJuzSeventeenThroughTwenty': 'Full Surah 21:1 through 29:45 retained traversal at both widths.',
    'productionTapsForEveryJuzEighteenWord': 'Adjacent Para 18 full traversal guard.',
    'productionTapsForEveryJuzFifteenAndSixteenWord': 'Full Para 15/16 integration guard, including Para 15 tap/hold traversal.',
    'paraFifteenDeepReviewIndividualMeaningsAndNotesAtBothWidths': 'Para 15 independent cards and opening identities.',
    'paraFifteenDeepReviewIndependentReverseTargetsAtBothWidths': 'Para 15 independent reverse gestures.',
    'paraFifteenDeepReviewLiteralSelectionsAtBothWidths': 'Para 15 independent exact literal selections.',
    'paraFifteenDeepReviewSourceCompletionsKeepExactActions': 'Para 15 neutral and earlier-ayah continuation actions.',
    'productionTapAndLinkedSpansForEveryJuzTenToTwentyBodyAndOpeningWord': 'Broad 8:41 through 29:45 body/opening traversal includes every changed surah.',
    'reviewedBaseMeaningsAndOriginalNotesStayVisible': 'Independent original note/base expectations include Surah 16:76.',
    'juzFifteenAndSixteenSelectPreciseHindiPhrases': 'Caller of the published stronger generic Para 15 continuation helper.',
    'juzThirteenAndFourteenSelectPreciseHindiPhrases': 'Independent inline Surah 15/16 literal expectations.',
    'paraFourteenSeparatesParticlesAndPredicates': 'Exact updated method invokes new Para 14 particle and continuation helper.',
    'productionTapsForEveryJuzThirteenAndFourteenWord': 'Complete Para 13/14 traversal exercises the reviewed 5,679-target assertion.',
}
ALLOWED_NATIVE_INPUT_CHANGES = {
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
    'app/src/main/assets/easy-hindi/015.json',
    'app/src/main/assets/easy-hindi/016.json',
    'app/src/main/assets/easy-hindi/021.json',
    'app/src/main/assets/easy-hindi/022.json',
    'app/src/main/assets/easy-hindi/manifest.json',
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json',
}
HARNESS_SHA = '4db49563c048e97e9116fe872417707d6fbe4181583e8cd430a21ffd851ab473'


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=BASE / 'para15-upstream17')
    parser.add_argument('--workdir', type=Path, default=BASE / 'native-post-upstream')
    parser.add_argument('--results-dir', type=Path, default=BASE / 'native-post-upstream-results')
    parser.add_argument('--baseline-results', type=Path, default=BASE / 'native-merged-final-results')
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    repo, work, output, baseline = (p.resolve() for p in (args.repo, args.workdir, args.results_dir, args.baseline_results))
    runner_path = repo / 'docs/easy-hindi-reviews/native-reader/run_all.py'
    spec = importlib.util.spec_from_file_location('published_native_runner', runner_path)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    methods = runner.discover_methods((repo / runner.TEST_PATH).read_text())
    selected = sorted(REASONS)
    assert len(methods) == 173 and len(selected) == 19 and set(selected) <= set(methods)
    assert sha(repo / runner.TEST_PATH) == HARNESS_SHA, 'Reassess impact if Java changed'
    # Every follow-up batch is a subset of one already bounded full-suite batch.
    plan = [{'originalFullBatch': index, 'methods': [m for m in batch if m in REASONS]}
            for index, batch in enumerate(runner.batches_for(methods, 8), 1)]
    plan = [batch for batch in plan if batch['methods']]
    if not args.execute:
        print(json.dumps({'execution': False, 'coverageScope': 'focused impact and Para 15 union guards',
                          'fullSuiteExecuted': False, 'fullSuiteMethodCount': len(methods),
                          'selectedMethodCount': len(selected), 'reasons': REASONS, 'batches': plan}, indent=2))
        return 0
    assert not output.exists() or not any(output.iterdir()), 'Keep prior evidence intact'
    output.mkdir(parents=True, exist_ok=True)
    previous = json.loads((baseline / 'results.json').read_text())
    previous_inputs = json.loads((baseline / 'inputs.json').read_text())
    assert previous['status'] == 'passed' and previous['exactCoverage'] and previous['inputsUnchanged']
    assert previous['counts'] == {'tests': 173, 'passed': 173, 'failures': 0, 'errors': 0, 'skipped': 0}
    assert methods == previous['expectedMethods'], 'All pre-update native test identities remain present'
    assert previous_inputs['unchanged']
    before = runner.input_hashes(repo, work)
    old = previous_inputs['after']
    changes = sorted(path for path in old.keys() | before.keys() if old.get(path) != before.get(path))
    assert set(changes) == ALLOWED_NATIVE_INPUT_CHANGES, 'Unexpected native input delta: ' + repr(changes)
    inputs = {'algorithm': 'sha256', 'before': before,
              'baselineInputsSha256': sha(baseline / 'inputs.json'), 'changedSinceBaseline': changes}
    write(output / 'inputs.json', inputs)
    summary = {'schemaVersion': 1, 'status': 'running', 'runner': 'Robolectric 4.16.1',
               'androidApi': 35, 'graphicsMode': 'NATIVE', 'widthsPx': [360, 510],
               'repoAtExecution': str(repo),
               'gitHeadAtStart': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo).decode().strip(),
               'gitTreeAtStart': subprocess.check_output(['git', 'rev-parse', 'HEAD^{tree}'], cwd=repo).decode().strip(),
               'coverageScope': 'focused impact and Para 15 union guards', 'fullSuiteExecuted': False,
               'fullSuiteMethodCount': len(methods), 'expectedMethods': selected,
               'expectedCount': len(selected), 'methodReasons': REASONS, 'batchCount': len(plan),
               'startedUtc': datetime.now(timezone.utc).isoformat(),
               'repositoryRunnerSha256': sha(runner_path), 'focusedRunnerSha256': sha(Path(__file__).resolve()),
               'harnessSha256': HARNESS_SHA, 'priorFullResultsSha256': sha(baseline / 'results.json'),
               'integratedUpstream': '7c424a436025a85fb3f4b3a94ca7425663fa7b84', 'batches': []}
    write(output / 'results.json', summary)
    reports = work / 'target/surefire-reports'
    assert not reports.exists() or not any(reports.iterdir()), 'Prepare a fresh focused project'
    started = time.monotonic()
    observed = []
    for index, batch in enumerate(plan, 1):
        name = f'batch-{index:03d}'
        directory = output / name
        directory.mkdir()
        command = ['mvn', '-o', '-B', '--no-transfer-progress', '-f', str(work / 'pom.xml'),
                   '-Dmaven.repo.local=' + str(BASE / 'tooling/maven-repository'),
                   '-Drobolectric.dependency.dir=/workspace/scratch/ae3d25330b6a/tooling',
                   '-Daaris.repo=' + str(repo), '-DargLine=-Xmx1536m', '-DforkCount=1', '-DreuseForks=false',
                   '-Dsurefire.rerunFailingTestsCount=0', '-DfailIfNoTests=true', '-Dsurefire.failIfNoSpecifiedTests=true',
                   '-Dtest=ReaderHitTest#' + '+'.join(batch['methods']), 'test']
        print(f'{name}/{len(plan):03d}: {len(batch["methods"])} selected methods', flush=True)
        phase_start = time.monotonic()
        with (directory / 'maven.log').open('w') as log:
            completed = subprocess.run(command, cwd=repo, stdout=log, stderr=subprocess.STDOUT)
        target = directory / 'surefire'
        if reports.exists():
            shutil.move(str(reports), str(target))
        row = {'id': name, 'originalFullBatch': batch['originalFullBatch'], 'selected': batch['methods'],
               'command': command, 'mavenExit': completed.returncode,
               'wallSeconds': round(time.monotonic() - phase_start, 3), 'methods': []}
        try:
            assert sorted(p.name for p in target.glob('TEST-*.xml')) == ['TEST-' + runner.CLASS_NAME + '.xml']
            row['methods'] = runner.read_report(target / ('TEST-' + runner.CLASS_NAME + '.xml'))
            assert Counter(m['name'] for m in row['methods']) == Counter(batch['methods']), 'Exact selected batch coverage'
            assert completed.returncode == 0 and all(m['outcome'] == 'passed' for m in row['methods']), 'No failures/skips/reruns'
            row['status'] = 'passed'
        except (AssertionError, ValueError, OSError, ET.ParseError) as error:
            row['status'] = 'failed'
            row['problem'] = str(error)
        observed.extend(row['methods'])
        summary['batches'].append(row)
        write(directory / 'receipt.json', row)
        write(output / 'results.json', summary)
        print(f'{name}: {row["status"]}, {len(row["methods"])} reported, {row["wallSeconds"]}s', flush=True)
        if row['status'] != 'passed':
            break
    after = runner.input_hashes(repo, work)
    inputs.update(after=after, unchanged=before == after,
                  changedPaths=sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p)))
    write(output / 'inputs.json', inputs)
    exact = Counter(m['name'] for m in observed) == Counter(selected)
    counts = {'tests': len(observed), 'passed': sum(m['outcome'] == 'passed' for m in observed),
              'failures': sum(m['outcome'] == 'failure' for m in observed),
              'errors': sum(m['outcome'] == 'error' for m in observed),
              'skipped': sum(m['outcome'] == 'skipped' for m in observed)}
    passed = exact and inputs['unchanged'] and all(batch['status'] == 'passed' for batch in summary['batches'])
    summary.update(status='passed' if passed else 'failed', counts=counts, exactCoverage=exact,
                   inputsUnchanged=inputs['unchanged'], finishedUtc=datetime.now(timezone.utc).isoformat(),
                   wallSeconds=round(time.monotonic() - started, 3),
                   testSeconds=round(sum(m['seconds'] for m in observed), 3))
    write(output / 'results.json', summary)
    print(json.dumps({key: summary[key] for key in ('status', 'coverageScope', 'fullSuiteExecuted', 'counts', 'exactCoverage', 'inputsUnchanged')}, indent=2))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
