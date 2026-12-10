#!/usr/bin/env python3
"""Failure controls for the Para 1 native execution receipt reader."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET


SPEC = importlib.util.spec_from_file_location(
    'para_one_native_runner', Path(__file__).with_name('run_native_review.py'))
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class SurefireReceiptControls(unittest.TestCase):
    def read(self, xml):
        with tempfile.TemporaryDirectory(prefix='para-one-receipt-') as directory:
            path = Path(directory) / 'TEST-ParaOneReviewTest.xml'
            path.write_text(xml)
            return RUNNER.read_report(path)

    def report(self, child='', suite_class=None, case_class=None, **counts):
        totals = dict(tests=1, failures=0, errors=0, skipped=0)
        totals.update(counts)
        attributes = ' '.join(f'{name}="{value}"' for name, value in totals.items())
        suite = suite_class or RUNNER.CLASS_NAME
        case = case_class or RUNNER.CLASS_NAME
        return (f'<testsuite name="{suite}" {attributes}>'
                f'<testcase classname="{case}" name="everyArabicWordTapAndHoldAt360" time="1.25">'
                f'{child}</testcase></testsuite>')

    def test_accepts_one_original_passing_execution(self):
        tests = self.read(self.report())
        self.assertEqual(len(tests), 1)
        self.assertEqual(tests[0]['name'], 'everyArabicWordTapAndHoldAt360')
        self.assertEqual(tests[0]['seconds'], 1.25)
        self.assertFalse(any(tests[0][key] for key in ('failed', 'error', 'skipped')))

    def test_each_rerun_or_flaky_marker_is_rejected_even_with_zero_failure_counts(self):
        for tag in ('flakyFailure', 'flakyError', 'rerunFailure', 'rerunError'):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, 'rerun'):
                self.read(self.report(f'<{tag}>Original attempt failed</{tag}>'))

    def test_each_aggregate_count_must_agree_with_actual_test_outcomes(self):
        for attribute in ('tests', 'failures', 'errors', 'skipped'):
            with self.subTest(attribute=attribute), self.assertRaisesRegex(ValueError, attribute):
                self.read(self.report(**{attribute: 2}))

    def test_failure_error_and_skip_are_retained_as_nonpassing_outcomes(self):
        for tag, total, result in [('failure', 'failures', 'failed'),
                                   ('error', 'errors', 'error'),
                                   ('skipped', 'skipped', 'skipped')]:
            with self.subTest(tag=tag):
                tests = self.read(self.report(f'<{tag}/>', **{total: 1}))
                self.assertTrue(tests[0][result])
                with self.assertRaisesRegex(ValueError, total):
                    self.read(self.report(f'<{tag}/>'))

    def test_another_suite_or_class_cannot_supply_evidence(self):
        with self.assertRaisesRegex(ValueError, 'suite'):
            self.read(self.report(suite_class='com.example.UnrelatedTest'))
        with self.assertRaisesRegex(ValueError, 'class'):
            self.read(self.report(case_class='com.example.UnrelatedTest'))

    def test_nested_cases_cannot_hide_under_consistent_outer_totals(self):
        hidden = '<unexpected><testcase classname="com.example.Hidden" name="hidden"/></unexpected>'
        with self.assertRaisesRegex(ValueError, 'Nested'):
            self.read(self.report().replace('</testsuite>', hidden + '</testsuite>'))

    def test_missing_or_non_numeric_aggregate_is_rejected(self):
        with self.assertRaises(ValueError):
            self.read(self.report().replace(' tests="1"', ''))
        with self.assertRaises(ValueError):
            self.read(self.report(tests='unknown'))

    def test_malformed_xml_cannot_be_a_passing_receipt(self):
        with self.assertRaises(ET.ParseError):
            self.read('<testsuite><testcase>')


if __name__ == '__main__':
    unittest.main(verbosity=2)
