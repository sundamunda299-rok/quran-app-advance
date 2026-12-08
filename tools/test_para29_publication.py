#!/usr/bin/env python3
"""Publication identity controls; these are not Android execution receipts."""
from pathlib import Path
import tempfile
import unittest

import para29_publication as P


class Para29PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = P.read_archive()
        cls.before = cls.record['predecessorNativeSource']
        cls.live = (P.ROOT / P.NATIVE).read_text()

    def test_exact_publication_retains_all_169_test_bodies_and_four_additions(self):
        result = P.validate_publication()
        self.assertEqual(result['retainedNativeTestBodies'], 169)
        self.assertEqual(result['newNativeMethods'], 4)
        self.assertEqual(result['currentNativeMethods'], 173)

    def test_only_the_exact_predecessor_receives_successor_credit(self):
        for path, (before, after) in P.TRANSITIONS.items():
            with self.subTest(path=path):
                self.assertEqual(P.published_digest(path, before[0]), after[0])
                self.assertEqual(P.published_digest(path, '0' * 64), '0' * 64)
                self.assertEqual(P.published_identity(path, *before), after)
                self.assertEqual(P.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))

    def test_an_accepted_native_assertion_cannot_be_changed(self):
        bodies = P.native_method_bodies(self.before)
        name, body = next((name, body) for name, body in bodies.items() if 'assertTrue(' in body)
        wrong = self.live.replace(body, body.replace('assertTrue(', 'assertFalse(', 1), 1)
        self.assertNotEqual(wrong, self.live)
        with self.assertRaisesRegex(ValueError, 'Accepted native test body changed: ' + name):
            P.verify_native_source(wrong, self.before)

    def test_unknown_extra_or_missing_native_methods_are_rejected(self):
        extra = '\n    @Test public void unreviewedFutureNativeMethod() throws Exception {\n        assertTrue(true);\n    }\n'
        unknown = self.live.rsplit('}', 1)[0] + extra + '}\n'
        bodies = P.native_method_bodies(self.live)
        missing = self.live.replace(bodies[sorted(P.ADDED_METHODS)[0]], '', 1)
        for source in (unknown, missing):
            with self.subTest(extra='unreviewedFutureNativeMethod' in source):
                with self.assertRaisesRegex(ValueError, 'exactly four Para 29 additions'):
                    P.verify_native_source(source, self.before)

    def test_predecessor_archive_cannot_be_refreshed_silently(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / P.ARCHIVE
            target.parent.mkdir(parents=True)
            target.write_bytes((P.ROOT / P.ARCHIVE).read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Immutable Para 29 predecessor archive changed'):
                P.read_archive(directory)


if __name__ == '__main__':
    unittest.main()
