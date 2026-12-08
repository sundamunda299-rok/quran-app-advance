#!/usr/bin/env python3
"""Publication identity controls; these are not Android execution receipts."""
from pathlib import Path
import tempfile
import unittest

import para29_publication as P
import para22_29_publication as M
import para29_30_publication as N
import para18_29_publication as Q


class Para29PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = P.read_archive()
        cls.before = cls.record['predecessorNativeSource']
        cls.live = (P.ROOT / P.NATIVE).read_text()

    def test_exact_publication_retains_both_accepted_native_suites(self):
        result = P.validate_publication()
        self.assertEqual(result['retainedNativeTestBodies'], 167)
        self.assertEqual(result['acceptedUpstreamNativeTestBodies'], 180)
        self.assertEqual(result['historicalPara22NativeTestBodies'], 174)
        self.assertEqual(result['upstreamStrengthenedNativeTestBodies'], 1)
        self.assertEqual(result['newNativeMethods'], 5)
        self.assertEqual(result['para18NativeMethods'], 6)
        self.assertEqual(result['para18CorrectedNativeTestBodies'], 1)
        self.assertEqual(result['currentNativeMethods'], 185)

    def test_only_the_exact_predecessor_receives_successor_credit(self):
        for path, (before, after) in P.TRANSITIONS.items():
            with self.subTest(path=path):
                self.assertEqual(P.published_digest(path, before[0]), M.published_digest(path, after[0]))
                self.assertEqual(P.published_digest(path, '0' * 64), '0' * 64)
                self.assertEqual(P.published_identity(path, *before), M.published_identity(path, *after))
                self.assertEqual(P.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))
        for path, entry in M.TRANSITIONS.items():
            for before in entry['before']:
                with self.subTest(integratedPath=path, predecessor=before):
                    self.assertEqual(M.published_identity(path, *before), N.published_identity(path, *entry['after']))
                    self.assertEqual(M.published_digest(path, before[0]), N.published_digest(path, entry['after'][0]))
                    self.assertEqual(M.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))
                    self.assertEqual(M.published_digest(path, '0' * 64), '0' * 64)
        for path, entry in N.TRANSITIONS.items():
            for before in entry['before']:
                with self.subTest(para30Path=path, predecessor=before):
                    self.assertEqual(N.published_identity(path, *before), Q.published_identity(path, *entry['after']))
                    self.assertEqual(N.published_digest(path, before[0]), Q.published_digest(path, entry['after'][0]))
                    self.assertEqual(N.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))
                    self.assertEqual(N.published_digest(path, '0' * 64), '0' * 64)
        for path, entry in Q.TRANSITIONS.items():
            for before in entry['before']:
                with self.subTest(para18Path=path, predecessor=before):
                    self.assertEqual(Q.published_identity(path, *before), entry['after'])
                    self.assertEqual(Q.published_digest(path, before[0]), entry['after'][0])
                    self.assertEqual(Q.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))
                    self.assertEqual(Q.published_digest(path, '0' * 64), '0' * 64)

    def test_an_accepted_native_assertion_cannot_be_changed(self):
        bodies = P.native_method_bodies(self.before)
        name, body = next((name, body) for name, body in bodies.items()
                          if 'assertTrue(' in body and name != M.STRENGTHENED_METHOD)
        wrong = self.live.replace(body, body.replace('assertTrue(', 'assertFalse(', 1), 1)
        self.assertNotEqual(wrong, self.live)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_unknown_extra_or_missing_native_methods_are_rejected(self):
        extra = '\n    @Test public void unreviewedFutureNativeMethod() throws Exception {\n        assertTrue(true);\n    }\n'
        unknown = self.live.rsplit('}', 1)[0] + extra + '}\n'
        bodies = P.native_method_bodies(self.live)
        missing = self.live.replace(bodies[sorted(P.ADDED_METHODS)[0]], '', 1)
        missing_clause_note = self.live.replace(bodies[sorted(N.ADDED_NATIVE_METHODS)[0]], '', 1)
        for source in (unknown, missing, missing_clause_note):
            with self.subTest(extra='unreviewedFutureNativeMethod' in source):
                with self.assertRaisesRegex(ValueError, 'All180 accepted Para18 native methods and the five Para29 regressions'):
                    P.verify_native_source(source, self.before)

    def test_accepted_para18_ownership_correction_cannot_be_reverted(self):
        accepted = P.native_method_bodies(Q.accepted_para29_native())
        current = P.native_method_bodies(self.live)
        name = Q.CORRECTED_METHOD
        wrong = self.live.replace(current[name], accepted[name], 1)
        self.assertNotEqual(wrong, self.live)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_accepted_para18_new_body_cannot_be_changed(self):
        name = 'juzEighteenReviewedLiteralTargetsAtBothWidths'
        body = P.native_method_bodies(self.live)[name]
        wrong = self.live.replace(body, body.replace('18', '17', 1), 1)
        self.assertNotEqual(wrong, self.live)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_para18_merge_archive_cannot_be_refreshed_silently(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / Q.ARCHIVE
            target.parent.mkdir(parents=True)
            target.write_bytes((P.ROOT / Q.ARCHIVE).read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Immutable Para18/29 predecessor archive changed'):
                Q.read_archive(directory)

    def test_para18_historical_additions_do_not_replace_prior_restorations(self):
        from para20_publication import archived_predecessors
        added = Q.earlier_historical_inputs()
        self.assertEqual(set(added), set(Q.EARLIER_REPLAY_PATHS))
        combined = archived_predecessors(P.ROOT)
        for path, raw in added.items():
            self.assertEqual(combined[path], raw)
        self.assertEqual(set(Q.historical_inputs()), set(Q.REPLAY_PATHS))

    def test_predecessor_archive_cannot_be_refreshed_silently(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / P.ARCHIVE
            target.parent.mkdir(parents=True)
            target.write_bytes((P.ROOT / P.ARCHIVE).read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Immutable Para 29 predecessor archive changed'):
                P.read_archive(directory)

    def test_accepted_upstream_exhaustive_traversal_cannot_be_reverted(self):
        baseline = P.native_method_bodies(self.before)
        current = P.native_method_bodies(self.live)
        name = M.STRENGTHENED_METHOD
        wrong = self.live.replace(current[name], baseline[name], 1)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_new_upstream_native_body_cannot_be_changed(self):
        name = 'juzTwentyTwoReviewedLiteralTargetsAtBothWidths'
        body = P.native_method_bodies(self.live)[name]
        wrong = self.live.replace(body, body.replace(', 22, 22);', ', 21, 22);'), 1)
        self.assertNotEqual(wrong, self.live)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_both_branch_native_archive_is_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / M.ARCHIVE
            target.parent.mkdir(parents=True)
            target.write_bytes((P.ROOT / M.ARCHIVE).read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Immutable Para 22/29 integration archive changed'):
                M.read_archive(directory)

    def test_only_exact_shared_historical_fixture_bytes_can_be_deduplicated(self):
        from para30_publication import historical_inputs
        left, right = P.historical_inputs(), historical_inputs(P.ROOT)
        merged = N.merge_historical_inputs(left, right)
        self.assertEqual(set(merged), set(left) | set(right))
        wrong = dict(right)
        path = sorted(N.SHARED_HISTORICAL_SHA256)[0]
        wrong[path] += b'\n'
        with self.assertRaisesRegex(ValueError, 'Shared historical fixture bytes differ'):
            N.merge_historical_inputs(left, wrong)

    def test_unknown_historical_overlap_is_rejected_even_if_bytes_match(self):
        from para30_publication import historical_inputs
        left, right = P.historical_inputs(), historical_inputs(P.ROOT)
        left['unreviewed/path'] = right['unreviewed/path'] = b'same bytes'
        with self.assertRaisesRegex(ValueError, 'Only the three reviewed historical fixture overlaps'):
            N.merge_historical_inputs(left, right)

    def test_clause_note_app_archive_restores_only_the_exact_accepted_git_object(self):
        originals = N.historical_inputs()
        self.assertEqual(set(originals), {N.APP})
        raw = originals[N.APP]
        self.assertEqual((N.sha(raw), N.git_blob(raw)), N.APP_PREDECESSOR)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / N.APP_ARCHIVE
            target.parent.mkdir(parents=True)
            target.write_bytes((P.ROOT / N.APP_ARCHIVE).read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Immutable clause-note app predecessor archive changed'):
                N.historical_inputs(directory)


if __name__ == '__main__':
    unittest.main()
