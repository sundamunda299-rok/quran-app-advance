#!/usr/bin/env python3
"""Independent corruption/concurrency controls for the two-worker runner.

Use real temporary input trees, hashes, copy checks and XML parsing. Only the
Maven subprocess is synthetic; no Android SDK, Maven download or network is used.
"""
from collections import Counter
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest
from unittest import mock
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('parallel_reader_under_test', HERE / 'run_parallel_reader.py')
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class ParallelReaderChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='parallel-native-reader-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.repo, self.work, self.second = (self.base / name for name in ('repo', 'work-a', 'work-b'))
        self.output = self.work / 'results'
        self.repo.mkdir()
        self.work.mkdir()
        self.methods = [f'alpha{i:03d}' for i in range(40)]
        source = '\n'.join('@Test public void ' + name + '() {}' for name in self.methods)
        self.put(self.repo / runner.TEST_PATH, source)
        self.put(self.work / runner.PACKAGE / 'ReaderHitTest.java', source)
        for relative in runner.CONTROL_INPUTS:
            self.put(self.repo / relative, (HERE / relative.name).read_bytes())
        self.put(self.repo / 'docs/easy-hindi-reviews/native-reader/run_all.py',
                 runner.LEGACY_PATH.read_bytes())
        self.put(self.repo / 'docs/easy-hindi-reviews/native-reader/pom.xml', '<project/>')
        self.put(self.work / 'pom.xml', '<project/>')
        production = 'app/src/main/java/com/aaris/quran/Example.java'
        self.production = production
        self.put(self.repo / production, 'class Example {}')
        self.put(self.work / runner.PACKAGE / 'Example.java', 'class Example {}')
        self.put(self.work / 'prepared-inputs.sha256.json',
                 json.dumps({production: hashlib.sha256(b'class Example {}').hexdigest()}))
        for relative in ['source-vault/tanzil/quran-uthmani.txt', 'source-vault/tanzil/quran-data.js',
                         'app/src/main/assets/fatiha-hindi.json', 'app/src/main/assets/fonts/AmiriQuran.ttf',
                         'app/src/main/assets/quran.sqlite', 'app/src/main/assets/content-manifest.json',
                         'app/src/main/assets/easy-hindi/046.json',
                         'data/easy-hindi/004.json',
                         'source-vault/easy-hindi/surah-004.json',
                         'data/easy-hindi/005.json',
                         'source-vault/easy-hindi/surah-005.json',
                         'docs/easy-hindi-reviews/juz-06-fresh-reread-2026-12-10/native-fixture-transitions.json',
                         'data/easy-hindi/003.json',
                         'source-vault/easy-hindi/surah-003.json',
                         'docs/easy-hindi-reviews/juz-04-fresh-reread-2026-12-10/native-fixture-transitions.json',
                         'data/easy-hindi/002.json',
                         'source-vault/easy-hindi/surah-002.json',
                         'docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/native-fixture-transitions.json',
                         'data/easy-hindi/006.json', 'source-vault/easy-hindi/surah-006.json',
                         'data/easy-hindi/007.json', 'source-vault/easy-hindi/surah-007.json',
                         'data/easy-hindi/008.json', 'source-vault/easy-hindi/surah-008.json',
                         'data/easy-hindi/009.json', 'source-vault/easy-hindi/surah-009.json',
                         'data/easy-hindi/018.json', 'source-vault/easy-hindi/surah-018.json',
                         'data/easy-hindi/019.json', 'source-vault/easy-hindi/surah-019.json',
                         'data/easy-hindi/020.json', 'source-vault/easy-hindi/surah-020.json',
                         'data/easy-hindi/021.json', 'data/easy-hindi/022.json',
                         'source-vault/easy-hindi/surah-021.json', 'source-vault/easy-hindi/surah-022.json',
                         'docs/easy-hindi-reviews/juz-08-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-07-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-11-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09/fixture-successors.json',
                         'docs/easy-hindi-reviews/juz-16-fresh-reread-2026-12-09/fixture-migrations.json',
                         'docs/easy-hindi-reviews/juz-17-fresh-reread-2026-12-09/native-retained-transitions.json',
                         'docs/easy-hindi-reviews/juz-18-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-19-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-20-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09/inherited-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/inherited-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09/native-fixture-transitions.json',
                         'docs/easy-hindi-reviews/fixture-cases.json']:
            self.put(self.repo / relative, '{}')
        self.put(self.work / 'libs/runtime.jar', b'pinned library fixture')
        self.put(self.work / 'sdk/runtime.jar', b'pinned SDK fixture')
        self.calls, self.active, self.maximum_active = [], 0, 0
        self.guard = threading.Lock()
        self.overlap_barrier = threading.Barrier(2)
        self.failure_recorded = threading.Event()
        self.mode = 'pass'

    @staticmethod
    def put(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value.encode() if isinstance(value, str) else value)

    def arguments(self):
        return ['--repo', str(self.repo), '--workdir', str(self.work),
                '--worker-b', str(self.second), '--results-dir', str(self.output),
                '--maven', 'synthetic-maven', '--maven-arg=-Dfixture.path=a b',
                '--maven-arg=-Dsurefire.rerunFailingTestsCount=2']

    def maven(self, command, **kwargs):
        work = Path(command[command.index('-f') + 1]).parent
        selected = next(arg.split('#', 1)[1].split('+') for arg in command if arg.startswith('-Dtest='))
        batch = int(selected[0][5:]) // 8 + 1
        self.assertIn(work, (self.work, self.second))
        self.assertEqual(kwargs['cwd'], self.repo)
        self.assertFalse(kwargs.get('shell', False))
        self.assertEqual(command[0], 'synthetic-maven')
        self.assertIn('-Dfixture.path=a b', command)
        for arg in ('-DargLine=-Xmx1536m', '-DforkCount=1', '-DreuseForks=false',
                    '-Dsurefire.rerunFailingTestsCount=0', '-DfailIfNoTests=true',
                    '-Dsurefire.failIfNoSpecifiedTests=true'):
            self.assertIn(arg, command)
        self.assertGreater(command.index('-Dsurefire.rerunFailingTestsCount=0'),
                           command.index('-Dsurefire.rerunFailingTestsCount=2'))
        self.assertIn('-Xmx384m', kwargs['env']['MAVEN_OPTS'])
        generated = work / 'target/surefire-reports'
        self.assertFalse(generated.exists(), 'Another batch left stale XML in this worker')
        with self.guard:
            self.calls.append((batch, work, selected))
            self.active += 1
            self.maximum_active = max(self.maximum_active, self.active)
            if batch == 1:
                self.assertEqual(len(self.calls), 1)
                self.assertEqual(self.active, 1, 'The first batch must finish before parallel scheduling')
        try:
            if self.mode in ('concurrency', 'worker-failure') and batch in (2, 3):
                self.overlap_barrier.wait(timeout=5)
            if self.mode == 'worker-failure' and batch == 3:
                self.assertTrue(self.failure_recorded.wait(5))
            mode = self.mode if batch == 1 else 'pass'
            if self.mode == 'worker-failure' and batch == 2:
                mode = 'failure'
            if mode == 'subprocess-exception':
                raise RuntimeError('independent synthetic Maven launch failure')
            if mode == 'missing-report':
                return subprocess.CompletedProcess(command, 0)
            reported = list(selected)
            if mode == 'duplicate':
                reported[1] = reported[0]
            elif mode == 'missing-method':
                reported.pop()
            elif mode == 'extra-method':
                reported.append('notSelected')
            outcomes = ['passed'] * len(reported)
            if mode in ('failure', 'error', 'skipped'):
                outcomes[0] = mode
            suite = ET.Element('testsuite', name=runner.CLASS_NAME, tests=str(len(reported)),
                               failures=str(outcomes.count('failure')), errors=str(outcomes.count('error')),
                               skipped=str(outcomes.count('skipped')))
            for name, outcome in zip(reported, outcomes):
                case = ET.SubElement(suite, 'testcase', classname=runner.CLASS_NAME, name=name, time='0.01')
                if outcome != 'passed':
                    ET.SubElement(case, outcome)
                if name == reported[0] and mode in ('flakyFailure', 'flakyError', 'rerunFailure', 'rerunError'):
                    ET.SubElement(case, mode)
            if mode == 'wrong-count':
                suite.set('tests', '999')
            elif mode == 'wrong-class':
                suite.find('testcase').set('classname', 'unexpected.Class')
            generated.mkdir(parents=True)
            report = generated / ('TEST-' + runner.CLASS_NAME + '.xml')
            report.write_bytes(ET.tostring(suite))
            if mode == 'malformed-xml':
                report.write_text('<broken')
            elif mode == 'extra-suite':
                (generated / 'TEST-unexpected.Class.xml').write_bytes(ET.tostring(suite))
            if mode == 'repository-input-drift':
                self.put(self.repo / 'app/src/main/assets/easy-hindi/046.json', '{"changed":true}')
            elif mode == 'control-input-drift':
                path = self.repo / runner.CONTROL_INPUTS[0]
                path.write_bytes(path.read_bytes() + b'\n# changed during execution\n')
            elif mode == 'prepared-copy-drift':
                self.put(self.second / 'sdk/runtime.jar', 'changed SDK copy')
            return subprocess.CompletedProcess(command, 137 if mode == 'maven-failure' else 0)
        finally:
            with self.guard:
                self.active -= 1

    def execute(self, mode='pass'):
        self.mode = mode
        original_batch = runner.run_batch

        def tracked_batch(*args, **kwargs):
            try:
                return original_batch(*args, **kwargs)
            finally:
                if args[0] == 1:
                    self.failure_recorded.set()

        with mock.patch.object(runner.subprocess, 'run', side_effect=self.maven), \
                mock.patch.object(runner, 'run_batch', side_effect=tracked_batch), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = runner.main(self.arguments())
        result = json.loads((self.output / 'results.json').read_text())
        inputs = json.loads((self.output / 'inputs.json').read_text())
        return code, result, inputs

    def test_serial_warmup_then_two_real_overlapping_workers_and_exact_receipts(self):
        code, result, inputs = self.execute('concurrency')
        self.assertEqual(code, 0, result)
        self.assertEqual(self.maximum_active, 2)
        self.assertEqual(self.calls[0][0], 1)
        self.assertEqual(Counter(n for _, _, names in self.calls for n in names), Counter(self.methods))
        self.assertEqual(result['counts'], {'tests': 40, 'passed': 40, 'failures': 0, 'errors': 0, 'skipped': 0})
        self.assertEqual(result['workerQueues'], {'a': ['batch-001', 'batch-002', 'batch-004'],
                                                 'b': ['batch-003', 'batch-005']})
        self.assertTrue(result['completeBatchPlan'] and result['exactCoverage'] and inputs['unchanged'])
        self.assertEqual(inputs['before'], inputs['after'])
        for name, worker in inputs['workers'].items():
            self.assertEqual(worker['before'], worker['after'])
            self.assertEqual(worker['preparedBefore'], worker['preparedAfter'])
            self.assertTrue(worker['unchanged'], name)
        for path in runner.CONTROL_INPUTS:
            self.assertIn(str(path), inputs['before'])
        for row in result['batches']:
            self.assertEqual(row, json.loads((self.output / row['id'] / 'receipt.json').read_text()))
            report = self.output / row['id'] / 'surefire' / ('TEST-' + runner.CLASS_NAME + '.xml')
            self.assertEqual(Counter(t['name'] for t in runner.read_report(report)), Counter(row['selected']))
        self.assertFalse((self.work / 'target/surefire-reports').exists())
        self.assertFalse((self.second / 'target/surefire-reports').exists())

    def test_failure_stops_scheduling_but_collects_the_already_running_other_worker(self):
        code, result, _ = self.execute('worker-failure')
        self.assertEqual(code, 1)
        self.assertEqual({batch for batch, _, _ in self.calls}, {1, 2, 3})
        self.assertEqual(result['unexecutedBatches'], ['batch-004', 'batch-005'])
        self.assertEqual([r['status'] for r in result['batches']], ['passed', 'failed', 'passed'])
        self.assertFalse(result['completeBatchPlan'])

    def test_worker_exception_propagates_to_a_failed_aggregate(self):
        original = runner.run_batch

        def broken(index, *args, **kwargs):
            if index == 1:
                raise RuntimeError('worker exception must remain visible')
            return original(index, *args, **kwargs)

        with mock.patch.object(runner.subprocess, 'run', side_effect=self.maven), \
                mock.patch.object(runner, 'run_batch', side_effect=broken), \
                contextlib.redirect_stdout(io.StringIO()):
            code = runner.main(self.arguments())
        result = json.loads((self.output / 'results.json').read_text())
        self.assertEqual(code, 1)
        self.assertEqual(result['status'], 'failed')
        self.assertTrue(any('worker exception must remain visible' in problem for problem in result['problems']))
        self.assertIn('batch-002', result['unexecutedBatches'])

    def test_partitions_reject_missing_duplicate_reassigned_or_extra_batches(self):
        plan = runner.batches_for(self.methods, 8)
        for queues in ({'a': [1, 3], 'b': [2]}, {'a': [1, 3], 'b': [2, 3]},
                       {'a': [2, 4], 'b': [1, 3]}, {'a': [1, 3], 'b': [2, 4, 5]}):
            with self.subTest(queues=queues), self.assertRaises(ValueError):
                runner.validate_partition(self.methods, plan, queues)
        with self.assertRaises(ValueError):
            runner.validate_partition(self.methods, plan[:-1], runner.fixed_queues(plan[:-1]))

    def test_full_real_suite_uses_the_unchanged_original_batch_plan(self):
        methods = runner.discover_methods((HERE.parent / 'native-reader/ReaderHitTest.java').read_text())
        plan = runner.batches_for(methods, 8)
        runner.validate_partition(methods, plan, runner.fixed_queues(plan))
        self.assertEqual(Counter(name for batch in plan for name in batch), Counter(methods))

    def test_nonempty_worker_or_output_is_never_overwritten(self):
        for directory in (self.second, self.output):
            self.put(directory / 'keep.txt', 'existing evidence')
            with self.subTest(directory=directory), self.assertRaises(ValueError):
                runner.validate_paths(self.repo, self.work, self.second, self.output)
            self.assertEqual((directory / 'keep.txt').read_text(), 'existing evidence')
            (directory / 'keep.txt').unlink()

    def test_overlapping_and_redirected_paths_are_rejected(self):
        for second, output in ((self.work, self.output), (self.work / 'other', self.output),
                               (self.repo / 'other', self.output), (self.second, self.second / 'results'),
                               (self.second, self.work / 'target' / 'results'), (self.second, self.base)):
            with self.subTest(second=second, output=output), self.assertRaises(ValueError):
                runner.validate_paths(self.repo, self.work, second, output)
        alias = self.base / 'alias'
        alias.symlink_to(self.work, target_is_directory=True)
        with self.assertRaises(ValueError):
            runner.validate_paths(self.repo, alias, self.second, self.output)

    def test_stale_maven_reports_are_rejected_before_any_subprocess(self):
        self.put(self.work / 'target/surefire-reports/TEST-stale.xml', '<testsuite/>')
        with mock.patch.object(runner.subprocess, 'run') as process, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runner.main(self.arguments()), 1)
        process.assert_not_called()

    def test_worker_copy_is_verified_before_any_subprocess(self):
        original = shutil.copytree

        def altered_copy(source, target, **kwargs):
            with mock.patch.object(runner.shutil, 'copytree', original):
                result = original(source, target, **kwargs)
            self.put(Path(target) / runner.PACKAGE / 'Example.java', 'class Changed {}')
            return result

        with mock.patch.object(runner.shutil, 'copytree', side_effect=altered_copy), \
                mock.patch.object(runner.subprocess, 'run') as process, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runner.main(self.arguments()), 1)
        process.assert_not_called()


def scenario(mode):
    def test(self):
        code, result, inputs = self.execute(mode)
        self.assertEqual(code, 1, result)
        self.assertEqual(result['status'], 'failed')
        if mode.endswith('drift'):
            self.assertFalse(inputs['unchanged'])
            self.assertTrue(inputs['changedPaths'])
            self.assertEqual(result['counts']['passed'], 40)
        else:
            self.assertEqual(len(self.calls), 1, 'A failed warmup must not start either queue')
            self.assertEqual(result['batches'][0]['status'], 'failed')
            self.assertEqual(len(result['unexecutedBatches']), 4)
    return test


for mode in ('missing-report', 'duplicate', 'missing-method', 'extra-method', 'failure',
             'error', 'skipped', 'flakyFailure', 'flakyError', 'rerunFailure', 'rerunError',
             'wrong-count', 'wrong-class', 'malformed-xml', 'extra-suite', 'maven-failure',
             'subprocess-exception', 'repository-input-drift', 'control-input-drift', 'prepared-copy-drift'):
    setattr(ParallelReaderChecks, 'test_' + mode.replace('-', '_'), scenario(mode))


def forged_receipt(field):
    def test(self):
        original = runner.run_batch

        def falsified(index, *args, **kwargs):
            row = original(index, *args, **kwargs)
            if index == 0:
                if field == 'worker':
                    row['worker'] = 'b'
                elif field == 'maven_exit':
                    row['mavenExit'] = 137
                else:
                    row['methods'][0]['outcome'] = 'failure'
                self.assertEqual(row['status'], 'passed')
                runner.write_json(self.output / row['id'] / 'receipt.json', row)
            return row

        with mock.patch.object(runner.subprocess, 'run', side_effect=self.maven), \
                mock.patch.object(runner, 'run_batch', side_effect=falsified), \
                contextlib.redirect_stdout(io.StringIO()):
            code = runner.main(self.arguments())
        result = json.loads((self.output / 'results.json').read_text())
        self.assertEqual(len(self.calls), 5)
        self.assertTrue(all(row['status'] == 'passed' for row in result['batches']))
        self.assertEqual(code, 1, 'A passing status label cannot override contradictory batch evidence')
        self.assertEqual(result['status'], 'failed')
    return test


for field in ('worker', 'maven_exit', 'method_outcome'):
    setattr(ParallelReaderChecks, 'test_falsified_passing_receipt_' + field, forged_receipt(field))


if __name__ == '__main__':
    unittest.main()
