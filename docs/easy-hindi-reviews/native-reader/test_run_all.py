#!/usr/bin/env python3
"""Fast reader-runner corruption tests; no Maven, Android SDK or network.

The eighteen aggregate scenarios run the real runner entry point with a mocked
Maven process. All synthetic checkout, harness and report files stay in temp.
"""
from collections import Counter
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("reader_runner_under_test", HERE / "run_all.py")
runner = importlib.util.module_from_spec(SPEC)
with mock.patch.object(sys, "dont_write_bytecode", True):
    SPEC.loader.exec_module(runner)


class MethodDiscoveryChecks(unittest.TestCase):
    def test_supported_declarations_have_exact_independent_names(self):
        source = """
            // @Test public void commentedOut() {}
            @Test public void zebra() {}
            /* @Test public void oldTest() {} */
            @Test(expected = IllegalStateException.class)
            public void alpha() throws Exception {}
        """
        self.assertEqual(runner.discover_methods(source), ["alpha", "zebra"])

    def test_unsupported_duplicate_and_empty_discovery_fail_closed(self):
        for source in ("@Test protected void hidden() {}",
                       "@Test public void same() {} @Test public void same() {}",
                       "class Empty {}"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                runner.discover_methods(source)

    def test_current_suite_is_covered_once_in_bounded_batches(self):
        source = (HERE / "ReaderHitTest.java").read_text()
        methods = runner.discover_methods(source)
        self.assertEqual(len(methods), len(re.findall(r"^\s*@Test\b", source, re.M)))
        self.assertEqual(len(methods), len(set(methods)))
        for size in (1, 8):
            batches = runner.batches_for(methods, size)
            self.assertEqual(Counter(method for batch in batches for method in batch), Counter(methods))
            for batch in batches:
                self.assertGreater(len(batch), 0)
                self.assertLessEqual(len(batch), size)
                self.assertLessEqual(sum(map(runner.is_traversal, batch)), 1)
                if any(map(runner.needs_own_batch, batch)):
                    self.assertEqual(len(batch), 1)


class AggregateReportChecks(unittest.TestCase):
    def exercise(self, mode):
        with tempfile.TemporaryDirectory(prefix="native-reader-runner-check-") as temp:
            base = Path(temp)
            repo, work, output = base / "repo", base / "work", base / "results"
            source = repo / runner.TEST_PATH
            source.parent.mkdir(parents=True)
            source.write_text("@Test public void alpha() {}\n@Test public void beta() {}\n")
            work.mkdir()
            generated = work / "target/surefire-reports"
            generated.mkdir(parents=True)
            suite_name = "TEST-" + runner.CLASS_NAME + ".xml"
            (generated / suite_name).write_text("PREEXISTING-EVIDENCE")
            calls = []

            def fake_maven(command, **kwargs):
                calls.append(command)
                self.assertEqual(command[0], "fake-maven")
                self.assertEqual(kwargs["cwd"], repo)
                self.assertFalse(kwargs.get("shell", False))
                self.assertIn("-Dfixture.path=a b", command)
                self.assertGreater(command.index("-Dsurefire.rerunFailingTestsCount=0"),
                                   command.index("-Dsurefire.rerunFailingTestsCount=2"))
                for argument in ("-DargLine=-Xmx1536m", "-DforkCount=1", "-DreuseForks=false"):
                    self.assertIn(argument, command)
                self.assertFalse(generated.exists(), "Old reports survived into the next batch")
                if mode == "missing":
                    return subprocess.CompletedProcess(command, 0)
                selected = next(arg.split("#", 1)[1].split("+") for arg in command
                                if arg.startswith("-Dtest="))
                if mode == "duplicate":
                    selected = [selected[0], selected[0]]
                elif mode == "extra-method":
                    selected.append("unexpected")
                elif mode == "missing-method":
                    selected = selected[:1]
                outcomes = ["passed"] * len(selected)
                if mode in ("failure", "error", "skipped"):
                    outcomes[0] = mode
                suite = ET.Element("testsuite", name=runner.CLASS_NAME, tests=str(len(selected)),
                                   failures=str(outcomes.count("failure")),
                                   errors=str(outcomes.count("error")),
                                   skipped=str(outcomes.count("skipped")))
                for name, outcome in zip(selected, outcomes):
                    case = ET.SubElement(suite, "testcase", name=name,
                                         classname=runner.CLASS_NAME, time="0.01")
                    if outcome != "passed":
                        ET.SubElement(case, outcome)
                    if mode in ("flakyFailure", "flakyError", "rerunFailure", "rerunError") \
                            and name == selected[0]:
                        ET.SubElement(case, mode)
                if mode == "wrong-count":
                    suite.set("tests", "999")
                elif mode == "wrong-class":
                    suite.find("testcase").set("classname", "another.Class")
                generated.mkdir()
                report = generated / suite_name
                report.write_bytes(ET.tostring(suite))
                if mode == "malformed-xml":
                    report.write_text("<broken")
                elif mode == "extra-suite":
                    (generated / "TEST-another.Class.xml").write_bytes(ET.tostring(suite))
                return subprocess.CompletedProcess(command, 137 if mode == "killed" else 0)

            hashes = [{"input": "before"}, {"input": "after" if mode == "input-drift" else "before"}]
            argv = ["run_all.py", "--repo", str(repo), "--workdir", str(work),
                    "--results-dir", str(output), "--maven", "fake-maven",
                    "--maven-arg=-Dfixture.path=a b", "--maven-arg=-Dsurefire.rerunFailingTestsCount=2"]
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(runner, "input_hashes", side_effect=hashes), \
                    mock.patch.object(runner.subprocess, "run", side_effect=fake_maven), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = runner.main()
            result = json.loads((output / "results.json").read_text())
            self.assertEqual(code, 0 if mode == "pass" else 1, result)
            self.assertEqual(result["status"], "passed" if mode == "pass" else "failed")
            self.assertEqual((output / "previous-surefire-reports" / suite_name).read_text(),
                             "PREEXISTING-EVIDENCE")
            self.assertFalse(generated.exists())
            self.assertEqual(len(calls), 1)
            if mode in ("failure", "error", "skipped"):
                key = {"failure": "failures", "error": "errors", "skipped": "skipped"}[mode]
                self.assertEqual(result["counts"][key], 1)
                self.assertEqual(result["counts"]["tests"], 2)


# Keep each aggregate failure mode visible as a separate unittest result.
def scenario_test(mode):
    def test(self):
        self.exercise(mode)
    test.__doc__ = "Aggregate scenario: " + mode
    return test


for scenario in ("pass", "missing", "duplicate", "extra-method", "missing-method", "failure",
                 "error", "skipped", "flakyFailure", "flakyError", "rerunFailure", "rerunError",
                 "wrong-count", "wrong-class", "malformed-xml", "extra-suite", "killed", "input-drift"):
    setattr(AggregateReportChecks, "test_" + scenario.replace("-", "_"), scenario_test(scenario))


if __name__ == "__main__":
    unittest.main()
