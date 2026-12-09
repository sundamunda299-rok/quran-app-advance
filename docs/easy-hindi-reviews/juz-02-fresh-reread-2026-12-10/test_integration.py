#!/usr/bin/env python3
"""Negative controls for the current Para 2 publication/replay boundary.

Mutations are injected into reads in memory. Neither accepted history nor the
shared working tree is edited to test rejection paths.
"""
from __future__ import annotations
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('para2_integration_under_test', HERE / 'integration.py')
I = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = I
SPEC.loader.exec_module(I)
PREPARE_SPEC = importlib.util.spec_from_file_location('para2_parent_preparation', HERE / 'prepare_parent_snapshot.py')
P = importlib.util.module_from_spec(PREPARE_SPEC)
PREPARE_SPEC.loader.exec_module(P)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


class PublicationBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = I.load_contract()
        cls.helper = I.module('para2_negative_control_helpers', I.ROOT / I.HELPER)

    def replaced_read(self, changes):
        actual = I.safe_bytes

        def read(root, relative, mode=None):
            raw = actual(root, relative, mode)
            return changes.get(relative, raw)

        return patch.object(I, 'safe_bytes', side_effect=read)

    def test_live_publication_passes_with_all_accepted_methods(self):
        result = I.verify()
        self.assertEqual('PASS', result['status'])
        self.assertEqual(3919, result['preservedAcceptedFiles'])
        self.assertEqual(321, result['native']['preservedMethods'])
        self.assertEqual(325, result['native']['currentMethods'])
        self.assertEqual(54, result['retainedOfflineCommands'])
        self.assertEqual(525, result['scope']['preservedOtherRows'])
        self.assertEqual(0, result['historicalReadingCreditForCurrentRows'])

    def test_unrelated_accepted_bytes_cannot_change(self):
        path = 'tools/validate_easy_hindi.py'
        with self.replaced_read({path: I.safe_bytes(I.ROOT, path) + b'\n# mutation\n'}):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                I.verify_files(self.receipt)

    def test_reviewed_successor_cannot_be_silently_replaced(self):
        with self.replaced_read({I.SOURCE: I.safe_bytes(I.ROOT, I.SOURCE) + b' '}):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                I.verify_files(self.receipt)

    def test_new_semantic_evidence_is_sealed(self):
        path = I.DIRECTORY + '/native-literal-cases.json'
        with self.replaced_read({path: I.safe_bytes(I.ROOT, path) + b' '}):
            with self.assertRaisesRegex(ValueError, 'Current review evidence changed'):
                I.verify_files(self.receipt)

    def test_publication_receipt_cannot_be_rewritten(self):
        altered = copy.deepcopy(self.receipt)
        altered['successors'][I.SOURCE]['after'] = 'f' * 64
        with self.replaced_read({I.CONTRACT: encoded(altered)}):
            with self.assertRaisesRegex(ValueError, 'Publication receipt changed'):
                I.load_contract()

    def test_control_code_itself_is_sealed(self):
        raw = I.safe_bytes(I.ROOT, I.SELF)
        with self.replaced_read({I.SELF: raw + b'\n# unreviewed control change\n'}):
            with self.assertRaisesRegex(ValueError, 'Publication control changed'):
                I.load_contract()

    def test_neighboring_para_row_cannot_change(self):
        rows = I.read_json(I.safe_bytes(I.ROOT, I.SOURCE))
        rows[140]['fullAyahEasy'] += ' अतिरिक्त'
        with self.replaced_read({I.SOURCE: encoded(rows)}):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed: 2:141'):
                I.verify_scope()

    def test_missing_or_reordered_ayah_cannot_hide(self):
        rows = I.read_json(I.safe_bytes(I.ROOT, I.EXPORT))
        for changed in (rows[:-1], [rows[1], rows[0], *rows[2:]]):
            with self.subTest(kind='missing' if len(changed) != len(rows) else 'reordered'):
                with self.replaced_read({I.EXPORT: encoded(changed)}):
                    with self.assertRaisesRegex(ValueError, 'Baqarah ayah inventory changed'):
                        I.verify_scope()

    def test_existing_review_metadata_cannot_be_removed(self):
        manifest = I.read_json(I.safe_bytes(I.ROOT, I.MANIFEST))
        key = next(key for key in manifest if key.endswith('Review') and key != I.META_FIELD)
        del manifest[key]
        with self.replaced_read({I.MANIFEST: encoded(manifest), I.ASSET_MANIFEST: encoded(manifest)}):
            with self.assertRaisesRegex(ValueError, 'manifest fields added or removed'):
                I.verify_metadata(self.helper)

    def test_native_method_cannot_be_removed(self):
        raw = I.safe_bytes(I.ROOT, I.NATIVE)
        methods, _ = self.helper.native_methods(raw)
        name = 'productionTapsForEveryJuzTwoWord'
        altered = raw.replace(methods[name].encode(), b'', 1)
        with self.replaced_read({I.NATIVE: altered}):
            with self.assertRaisesRegex(ValueError, 'Native method inventory differs'):
                I.verify_native(self.helper)

    def test_old_native_assertion_cannot_be_weakened(self):
        raw = I.safe_bytes(I.ROOT, I.NATIVE)
        methods, _ = self.helper.native_methods(raw)
        name = 'paraTwoWordReviewIndependentReverseTargetsAtBothWidths'
        altered = raw.replace(methods[name].encode(),
                              methods[name].replace('verifyReviewedReverseTargets', 'verifyReviewedLiteralTargets').encode(), 1)
        with self.replaced_read({I.NATIVE: altered}):
            with self.assertRaisesRegex(ValueError, 'Accepted native method changed'):
                I.verify_native(self.helper)

    def test_all_historical_scripts_and_arguments_are_retained(self):
        text = I.expected_workflow().decode()
        observed = []
        pattern = re.compile(r'          python3 ' + re.escape(I.SELF)
                             + r' --accepted-script (docs/\S+\.py) --(.*)')
        for line in text.splitlines():
            match = pattern.fullmatch(line)
            if match:
                observed.append((match[1], match[2]))
        self.assertEqual(I.replay_commands(), observed)
        self.assertEqual(54, len(observed))
        self.assertEqual(2, text.count('name: Prepare accepted main before the fresh Para 2 reread'))
        self.assertEqual(2, text.count(f'python3 {I.DIRECTORY}/prepare_parent_snapshot.py'))
        self.assertIn('python3 tools/build_easy_hindi.py', text)
        self.assertIn('python3 tools/validate_easy_hindi.py', text)

    def test_same_live_checkout_cannot_masquerade_as_accepted_history(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            I.authenticate_snapshot(I.ROOT)

    def test_redirected_and_traversal_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para2-boundary-') as directory:
            root = Path(directory)
            (root / 'real.json').write_text('{}')
            (root / 'link.json').symlink_to(root / 'real.json')
            with self.assertRaisesRegex(ValueError, 'redirected'):
                I.safe_bytes(root, 'link.json')
            with self.assertRaisesRegex(ValueError, 'Unsafe review path'):
                I.safe_bytes(root, '../real.json')


class ShallowParentSnapshots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix='para2-shallow-parent-')
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        complete = cls.root / 'complete'
        subprocess.run(['git', 'init', '--quiet', str(complete)], check=True)
        P.git(complete, 'config', 'user.name', 'Snapshot regression')
        P.git(complete, 'config', 'user.email', 'snapshot-regression@example.invalid')
        cls.commits = []
        for value in ('accepted', 'other-fetched-history', 'current'):
            (complete / 'marker.txt').write_text(value)
            P.git(complete, 'add', 'marker.txt')
            P.git(complete, 'commit', '--quiet', '-m', value)
            cls.commits.append(P.git(complete, 'rev-parse', 'HEAD').decode().strip())
        cls.source = cls.root / 'shallow'
        subprocess.run(['git', 'clone', '--quiet', '--depth=1', '--no-local',
                        str(complete), str(cls.source)], check=True)
        for commit in cls.commits[:2]:
            P.git(cls.source, 'fetch', '--quiet', '--no-tags', '--depth=1', 'origin', commit)
        cls.accepted = cls.commits[0]
        cls.tree = P.git(cls.source, 'rev-parse', cls.accepted + '^{tree}').decode().strip()

    def test_detached_fetched_history_survives_shallow_parent_preparation(self):
        self.assertEqual('true', P.git(self.source, 'rev-parse', '--is-shallow-repository').decode().strip())
        refs = P.git(self.source, 'show-ref').decode()
        for commit in self.commits[:2]:
            self.assertNotIn(commit, refs)
        redirected = {'GIT_DIR': str(self.source / '.git'), 'GIT_WORK_TREE': str(self.source),
                      'GIT_INDEX_FILE': str(self.source / '.git/index'),
                      'GIT_COMMON_DIR': str(self.source / '.git'),
                      'GIT_OBJECT_DIRECTORY': str(self.root / 'wrong-object-directory'),
                      'GIT_ALTERNATE_OBJECT_DIRECTORIES': str(self.root / 'wrong-alternates'),
                      'GIT_SHALLOW_FILE': str(self.root / 'wrong-shallow-file')}
        with patch.dict(os.environ, redirected):
            snapshot = P.prepare_shared_snapshot(self.source, self.root / 'accepted-parent',
                                                 self.accepted, self.tree)
        self.assertEqual(self.commits[-1], P.git(self.source, 'rev-parse', 'HEAD').decode().strip())
        self.assertEqual('current', (self.source / 'marker.txt').read_text())
        self.assertTrue((snapshot / '.git').is_dir())
        self.assertEqual('accepted', (snapshot / 'marker.txt').read_text())
        self.assertEqual('other-fetched-history',
                         P.git(snapshot, 'show', self.commits[1] + ':marker.txt').decode())
        self.assertEqual(self.accepted, P.git(snapshot, 'rev-list', 'HEAD').decode().strip())
        self.assertEqual((self.source / '.git/shallow').read_bytes(),
                         (snapshot / '.git/shallow').read_bytes())

    def test_snapshot_cannot_replace_existing_files_or_nest_inside_live_tree(self):
        occupied = self.root / 'occupied'
        occupied.mkdir()
        marker = occupied / 'preserved.txt'
        marker.write_text('preserve me')
        for destination, reason in ((occupied, 'absent or empty'),
                                    (self.source / 'nested', 'outside the live checkout')):
            with self.subTest(destination=destination):
                with self.assertRaisesRegex(ValueError, reason):
                    P.prepare_shared_snapshot(self.source, destination, self.accepted, self.tree)
        self.assertEqual('preserve me', marker.read_text())

    def test_wrong_parent_tree_is_rejected_before_creating_snapshot(self):
        destination = self.root / 'wrong-tree'
        with self.assertRaisesRegex(ValueError, 'Accepted parent tree changed'):
            P.prepare_shared_snapshot(self.source, destination, self.accepted, '0' * 40)
        self.assertFalse(destination.exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
