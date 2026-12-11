#!/usr/bin/env python3
"""Failure controls for the exact UI successor and unchanged historical gates."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    'reader_ui_successor_controls', Path(__file__).with_name('verify_reader_ui_successor.py'))
I = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(I)


class ReaderUiSuccessorControls(unittest.TestCase):
    def changed_bytes(self, changed_path, mutate):
        original = I.safe_bytes
        def changed(root, path, mode='100644'):
            raw = original(root, path, mode)
            return mutate(raw) if path == changed_path else raw
        return mock.patch.object(I, 'safe_bytes', side_effect=changed)

    def test_complete_current_successor_preserves_content_and_all_native_methods(self):
        result = I.verify_current()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['acceptedFiles'], 4273)
        self.assertEqual(result['exactSuccessorFiles'], 6)
        self.assertEqual(result['contentChanges'], 0)
        self.assertEqual((result['retainedNativeMethods'], result['currentNativeMethods']), (336, 338))

    def test_canonical_arabic_and_unrelated_app_code_cannot_change(self):
        for path in ('source-vault/tanzil/quran-uthmani.txt',
                     'source-vault/easy-hindi/surah-002.json',
                     'app/src/main/assets/easy-hindi/002.json',
                     'data/easy-hindi/002.json',
                     'app/src/main/java/com/aaris/quran/QuranText.java'):
            with self.subTest(path=path), self.changed_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    I.verify_current()

    def test_exact_reviewed_runtime_successor_cannot_drift(self):
        path = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        with self.changed_bytes(path, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed reader successor changed'):
                I.verify_current()

    def test_historical_receipts_and_verifiers_remain_immutable(self):
        for path in (I.HISTORICAL, I.HISTORICAL_TESTS, I.SEMANTIC, I.SEMANTIC_TESTS,
                     'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/scope-baseline.json',
                     'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/publication.json'):
            with self.subTest(path=path), self.changed_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    I.verify_current()

    def test_receipt_cannot_be_resealed_or_expand_its_own_scope(self):
        with self.changed_bytes(I.CONTRACT, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'receipt is unsealed or changed'):
                I.load_contract()
        with mock.patch.object(I, 'CONTRACT_SHA256', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'receipt is unsealed or changed'):
                I.load_contract()

    def test_successor_verifier_and_controls_are_themselves_sealed(self):
        for path in (I.SELF, I.CONTROLS):
            with self.subTest(path=path), self.changed_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Reader successor controls changed'):
                    I.load_contract()

    def test_accepted_workflow_has_only_exact_routing_and_control_additions(self):
        expected = I.expected_workflow()
        self.assertEqual(I.safe_bytes(I.ROOT, I.WORKFLOW), expected)
        self.assertEqual(expected.count(b'Prepare accepted publication for the reader UI successor'), 2)
        self.assertEqual(expected.count(('python3 ' + I.SELF).encode()), 7)
        self.assertIn(('python3 ' + I.SELF + ' --semantic\n').encode(), expected)
        self.assertIn(('python3 ' + I.SELF + ' --semantic-tests\n').encode(), expected)
        for gate in (b'python3 tools/validate_easy_hindi.py', b'python3 tools/test_easy_hindi_validation.py',
                     b':core:lint :app:lintDebug :app:lintRelease', b':app:assembleDebug',
                     b':app:assembleRelease', b':app:bundleRelease'):
            self.assertEqual(expected.count(gate), I.original(I.WORKFLOW).count(gate))
        with self.changed_bytes(I.WORKFLOW, lambda raw: raw.replace(b':core:lint ', b'', 1)):
            with self.assertRaisesRegex(ValueError, 'Reviewed reader successor changed'):
                I.verify_current()

    def test_global_checker_retains_every_gate_with_one_exact_semantic_dispatch(self):
        self.assertEqual(I.safe_bytes(I.ROOT, I.CHECKER), I.expected_checker())
        self.assertEqual(I.expected_checker().count(b"'--semantic'"), 1)
        with self.changed_bytes(I.CHECKER, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Reviewed reader successor changed'):
                I.verify_current()

    def test_native_method_removal_and_unreviewed_addition_are_rejected(self):
        for mutate in (
            lambda raw: raw.replace(b'@Test public void finalGlyphOfFirstFatihaWordSelectsTheWordAndWhitespaceDoesNot()',
                                    b'public void finalGlyphOfFirstFatihaWordSelectsTheWordAndWhitespaceDoesNot()', 1),
            lambda raw: raw + b'\n@Test public void unreviewedMethod() {}\n',
        ):
            with self.changed_bytes(I.NATIVE, mutate):
                with self.assertRaisesRegex(ValueError, 'Reader method inventory differs'):
                    I.verify_native_inventory(I.ROOT)

    def test_version_increment_cannot_change_other_build_configuration(self):
        with self.changed_bytes(I.BUILD, lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Build changed beyond'):
                I.verify_build(I.ROOT)

    def test_only_generated_sqlite_checksum_may_change_in_manifest(self):
        before = json.loads(I.original(I.CONTENT_MANIFEST))
        with tempfile.TemporaryDirectory(prefix='reader-manifest-control-') as directory:
            root = Path(directory)
            database = root / 'app/src/main/assets/quran.sqlite'
            database.parent.mkdir(parents=True)
            database.write_bytes(b'controlled generated database')
            after = {**before, 'sqlite_sha256': I.sha(database.read_bytes())}
            I.content_manifest(json.dumps(after).encode(), root)
            after['schema_version'] = -1
            with self.assertRaisesRegex(ValueError, 'Unrelated content manifest changed'):
                I.content_manifest(json.dumps(after).encode(), root)
            after = {**before, 'sqlite_sha256': '0' * 64}
            with self.assertRaisesRegex(ValueError, 'Generated corpus does not match'):
                I.content_manifest(json.dumps(after).encode(), root)

    def test_unlisted_new_inputs_and_redirected_paths_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='reader-successor-path-control-') as directory:
            root = Path(directory)
            (root / 'accepted').write_text('accepted')
            (root / 'redirected').symlink_to(root / 'accepted')
            with self.assertRaisesRegex(ValueError, 'Unsafe successor path'):
                I.safe_bytes(root, '../accepted')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected file'):
                I.safe_bytes(root, 'redirected')
            with self.assertRaisesRegex(ValueError, 'Unexpected publication input'):
                I.historical_helper().verify_extra_paths(root, {'accepted'})

    def test_historical_checks_cannot_use_the_live_checkout_or_wrong_commit(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            I.authenticate_snapshot(I.ROOT)
        path = Path('/accepted-reader-wrong-commit')
        with mock.patch.object(I, 'git', side_effect=[str(path).encode(), b'wrong']):
            with self.assertRaisesRegex(ValueError, 'not the exact accepted commit'):
                I.authenticate_snapshot(path)

    def test_original_historical_failure_propagates_and_snapshot_is_reauthenticated(self):
        path = Path('/accepted-reader-control-snapshot')
        for replay, parent, tests, semantic, semantic_tests in (
            (None, None, False, False, False), ('verify', None, False, False, False),
            ('historical', 'main', False, False, False), ('historical', 'para26', False, False, False),
            (None, None, True, False, False), (None, None, False, True, False),
            (None, None, False, False, True),
        ):
            with self.subTest(replay=replay, parent=parent, tests=tests,
                              semantic=semantic, semantic_tests=semantic_tests):
                with mock.patch.object(I, 'authenticate_snapshot') as authenticate:
                    with mock.patch.object(I.subprocess, 'run', side_effect=subprocess.CalledProcessError(7, 'gate')) as run:
                        with self.assertRaises(subprocess.CalledProcessError):
                            I.run_historical(path, replay, parent, tests, semantic, semantic_tests)
                        script = (I.SEMANTIC if semantic else I.SEMANTIC_TESTS if semantic_tests else
                                  I.HISTORICAL_TESTS if tests else I.HISTORICAL)
                        command = [sys.executable, str(path / script)]
                        if replay:
                            command += ['--replay', replay]
                        if parent:
                            command += ['--parent', parent]
                        self.assertEqual(run.call_args.args[0], command)
                        self.assertNotIn('--candidate', run.call_args.args[0])
                        self.assertEqual(run.call_args.kwargs['cwd'], path)
                        self.assertTrue(run.call_args.kwargs['check'])
                        self.assertEqual(run.call_args.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')
                        for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
                            self.assertNotIn(name, run.call_args.kwargs['env'])
                    self.assertEqual(authenticate.call_args_list, [mock.call(path), mock.call(path)])

    def test_manual_checks_create_and_clean_only_their_owned_private_worktree(self):
        for fail in (False, True):
            with self.subTest(fail=fail), mock.patch.dict(I.os.environ, {}, clear=True):
                with mock.patch.object(I, 'git', return_value=b'') as git:
                    try:
                        with I.snapshot_checkout() as snapshot:
                            self.assertEqual(snapshot.name, 'accepted')
                            self.assertTrue(snapshot.parent.name.startswith('aaris-reader-gate-'))
                            self.assertTrue(snapshot.parent.is_dir())
                            if fail:
                                raise RuntimeError('gate failed')
                    except RuntimeError as error:
                        self.assertTrue(fail)
                        self.assertEqual(str(error), 'gate failed')
                    self.assertFalse(snapshot.parent.exists())
                    self.assertEqual(git.call_args_list, [
                        mock.call('worktree', 'add', '--detach', str(snapshot), I.BASELINE),
                        mock.call('worktree', 'remove', '--force', str(snapshot)),
                    ])

    def test_explicit_and_ci_snapshots_are_reused_without_cleanup(self):
        with mock.patch.object(I, 'git') as git:
            explicit = Path('/caller-owned-snapshot')
            with I.snapshot_checkout(explicit) as snapshot:
                self.assertEqual(snapshot, explicit)
            with mock.patch.dict(I.os.environ, {'RUNNER_TEMP': '/ci-owned-temp'}, clear=True):
                with I.snapshot_checkout() as snapshot:
                    self.assertEqual(snapshot, Path('/ci-owned-temp/accepted-reader-ui-baseline'))
            git.assert_not_called()

    def test_historical_phase_cannot_accept_arbitrary_arguments(self):
        for replay, parent, tests in (('verify', 'main', False), ('historical', None, False),
                                      ('historical', 'main; false', False), ('unknown', None, False),
                                      ('verify', None, True)):
            with self.subTest(replay=replay, parent=parent, tests=tests):
                with self.assertRaisesRegex(ValueError, 'phase or parent differs'):
                    I.run_historical(Path('/unused'), replay, parent, tests)
        with self.assertRaisesRegex(ValueError, 'phase or parent differs'):
            I.run_historical(Path('/unused'), semantic=True, semantic_tests=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
