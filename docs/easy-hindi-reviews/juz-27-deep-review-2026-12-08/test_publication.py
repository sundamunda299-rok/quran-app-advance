#!/usr/bin/env python3
"""Negative controls for preserved review evidence and exact historical replay.

Mutations are isolated in memory or in a temporary snapshot. No live Quran
source, reader fixture, generated asset or prior report is ever modified.
"""
import contextlib
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import publication as P
import prior_review as R


@contextlib.contextmanager
def override_bytes(overrides):
    original = Path.read_bytes

    def reader(path):
        return overrides[path] if path in overrides else original(path)

    with patch.object(Path, 'read_bytes', reader):
        yield


class PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.identity, cls.archive, cls.restored = P.authenticate_publication(ROOT)

    def reject_changed_file(self, relative, match):
        path = ROOT / relative
        with override_bytes({path: path.read_bytes() + b'\n'}):
            with self.assertRaisesRegex(ValueError, match):
                P.authenticate_publication(ROOT)

    def test_live_publication_authenticates_all_accepted_files(self):
        identity, archive, restored = P.authenticate_publication(ROOT)
        self.assertEqual(len(identity['files']), 2560)
        self.assertEqual(len(restored), 28)
        self.assertEqual(P.tree_sha(identity['files']), P.BASELINE_TREE)
        self.assertEqual(len(P.native_methods(restored[P.NATIVE_PATH])), 194)
        self.assertEqual(len(P.native_methods((ROOT / P.NATIVE_PATH).read_bytes())), 198)

    def test_replay_reconstructs_complete_tree_and_runs_every_prior_step(self):
        events = []
        checked = False
        authenticate = P.authenticate_publication

        def authenticated(repo):
            events.append('authenticate')
            return authenticate(repo)

        def child(command, *, cwd, env, check):
            nonlocal checked
            snapshot = Path(cwd)
            relative = Path(command[2]).relative_to(snapshot).as_posix()
            events.append(relative)
            self.assertEqual(command[:2], [sys.executable, '-B'])
            self.assertEqual(len(command), 3)
            self.assertTrue(check)
            self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')
            self.assertNotIn('PYTHONPATH', env)
            self.assertNotEqual(snapshot, ROOT)
            if not checked:
                observed = {path.relative_to(snapshot).as_posix() for path in snapshot.rglob('*') if path.is_file()}
                self.assertEqual(observed, set(self.identity['files']))
                for name, entry in self.identity['files'].items():
                    path = snapshot / name
                    self.assertFalse(path.is_symlink(), name)
                    raw = path.read_bytes()
                    self.assertEqual(P.sha(raw), entry['sha256'], name)
                    self.assertEqual(P.git_blob(raw), entry['gitBlob'], name)
                    self.assertEqual(bool(path.stat().st_mode & 0o111), entry['mode'] == '100755', name)
                checked = True

        with patch.object(P, 'authenticate_publication', side_effect=authenticated), \
                patch.object(R.subprocess, 'run', side_effect=child), \
                contextlib.redirect_stdout(io.StringIO()):
            R.replay(ROOT)
        self.assertTrue(checked)
        self.assertEqual(events, ['authenticate', *R.REPLAY_STEPS, 'authenticate'])

    def test_prior_gate_source_cannot_change(self):
        self.reject_changed_file('docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/verify_review.py',
                                 'Preserved input changed')

    def test_prior_evidence_archive_cannot_change(self):
        self.reject_changed_file('docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08/baseline-c0197189.json.gz',
                                 'Preserved input changed')

    def test_other_para_source_cannot_change(self):
        self.reject_changed_file('source-vault/easy-hindi/surah-058.json', 'Preserved input changed')

    def test_live_reviewed_source_cannot_change_after_publication(self):
        self.reject_changed_file('source-vault/easy-hindi/surah-057.json', 'Wrong exact publication transition')

    def test_inherited_reverse_cases_are_immutable(self):
        self.reject_changed_file(P.LEGACY_DIRECTORY + '/reverse-cases.json', 'Preserved input changed')

    def test_native_suite_cannot_change_after_publication(self):
        self.reject_changed_file(P.NATIVE_PATH, 'Wrong exact publication transition')

    def test_baseline_archive_and_transition_inventory_are_pinned(self):
        for filename, message in [('baseline-34142914.json.gz', 'Pinned baseline archive changed'),
                                  ('baseline-34142914-identity.json', 'Pinned baseline identity changed'),
                                  ('publication-transitions.json', 'Pinned publication transitions changed')]:
            with self.subTest(filename=filename):
                self.reject_changed_file(P.REVIEW_DIRECTORY + '/' + filename, message)

    def test_prior_workflow_cannot_drop_reorder_or_add_arguments_to_gates(self):
        path = '.github/workflows/verify-offline-content.yml'
        original = self.archive['files'][path]
        mutations = [
            original.replace('python3 ' + R.COMMANDS[0], '# omitted ' + R.COMMANDS[0], 1),
            original.replace('python3 ' + R.COMMANDS[0], 'python3 ' + R.COMMANDS[0] + ' --skip', 1),
            original.replace(R.COMMANDS[0], 'FIRST_TEMP').replace(R.COMMANDS[1], R.COMMANDS[0]).replace('FIRST_TEMP', R.COMMANDS[1]),
        ]
        for value in mutations:
            archive = copy.deepcopy(self.archive)
            archive['files'][path] = value
            with self.assertRaisesRegex(ValueError, 'All five prior gates'):
                R.verify_command_inventory(archive)

    def test_wrong_tree_and_incomplete_predecessors_are_rejected_before_replay(self):
        identity = copy.deepcopy(self.identity)
        identity['baseTree'] = '0' * 40
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, 'exact accepted-main'):
                R.reconstruct(ROOT, temporary, identity, self.archive, self.restored)
            restored = dict(self.restored)
            restored.pop(P.NATIVE_PATH)
            with self.assertRaisesRegex(ValueError, 'predecessor inventory'):
                R.reconstruct(ROOT, temporary, self.identity, self.archive, restored)

    def test_a_changed_predecessor_is_not_silently_reconstructed(self):
        restored = dict(self.restored)
        path = '.github/workflows/verify-offline-content.yml'
        restored[path] += b'\n'
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, 'Replay bytes differ from Git object'):
                R.reconstruct(ROOT, temporary, self.identity, self.archive, restored)

    def test_new_source_outside_review_directory_is_rejected(self):
        unexpected = [(str(ROOT / 'tools'), [], ['unexpected-para27-code.py'])]
        with patch.object(P.os, 'walk', return_value=iter(unexpected)):
            with self.assertRaisesRegex(ValueError, 'Unexpected new input outside Para 27 review'):
                P.verify_new_file_inventory(ROOT, self.identity['files'])

    def test_child_failure_propagates_and_live_publication_is_rechecked(self):
        calls = []
        authenticate = P.authenticate_publication

        def authenticated(repo):
            calls.append('authenticate')
            return authenticate(repo)

        with patch.object(P, 'authenticate_publication', side_effect=authenticated), \
                patch.object(R.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'prior-gate')), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                R.replay(ROOT)
        self.assertEqual(calls, ['authenticate', 'authenticate'])


if __name__ == '__main__':
    unittest.main()
