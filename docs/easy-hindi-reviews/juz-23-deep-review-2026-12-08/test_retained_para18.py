#!/usr/bin/env python3
"""Mutation controls for the exact accepted Para 18 replay boundary."""
import copy
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import retained_para18 as replay

I = replay.integration


class RetainedPara18Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline, cls.restored = I.load_baseline()

    def test_exact_live_publication_and_native_inventory_pass(self):
        baseline, restored = I.authenticate_live()
        self.assertEqual(baseline['baseTree'], '411b4c66e4a801d13b989202a6bd2546f3325608')
        self.assertEqual(len(baseline['files']), 2286)
        self.assertEqual(len(baseline['nativeMethodNames']), 180)
        self.assertEqual(len(restored), 23)

    def test_identity_mutation_is_rejected(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if str(path).endswith(I.IDENTITY_PATH) else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'identity changed'):
            I.load_baseline()

    def test_predecessor_archive_mutation_is_rejected(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if str(path).endswith(I.ARCHIVE_PATH) else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'archive changed'):
            I.load_baseline()

    def test_missing_accepted_input_is_rejected(self):
        original = Path.is_file
        def is_file(path):
            return False if str(path).endswith('.github/workflows/verify-offline-content.yml') else original(path)
        with patch.object(Path, 'is_file', is_file), self.assertRaisesRegex(ValueError, 'Missing or redirected'):
            I.authenticate_live()

    def test_redirected_accepted_input_is_rejected(self):
        original = Path.is_symlink
        def is_symlink(path):
            return True if str(path).endswith('.github/workflows/verify-offline-content.yml') else original(path)
        with patch.object(Path, 'is_symlink', is_symlink), self.assertRaisesRegex(ValueError, 'Missing or redirected'):
            I.authenticate_live()

    def test_live_renderer_and_inherited_data_cannot_drift(self):
        for target in ('app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                       'app/src/main/assets/easy-hindi/023.json'):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                return raw + b' ' if str(path).endswith(target) else raw
            with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'successor changed'):
                I.authenticate_live()

    def test_disabled_or_duplicate_native_test_is_rejected(self):
        for source in ('@Ignore @Test public void a() {}',
                       '@Test public void a() {} @Test public void a() {}'):
            with self.assertRaisesRegex(ValueError, 'enabled and unique'):
                I.native_methods(source)

    def test_replay_cannot_drop_an_original_command(self):
        baseline = copy.deepcopy(self.baseline)
        del baseline['files'][replay.COMMANDS[2]]
        with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'four unchanged'):
            replay.reconstruct(replay.ROOT, directory, baseline, self.restored)

    def test_replay_archive_inventory_cannot_expand(self):
        restored = dict(self.restored)
        restored['tools/para18_publication.py'] = b'changed'
        with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'inventory differs'):
            replay.reconstruct(replay.ROOT, directory, self.baseline, restored)

    def test_replay_cannot_use_current_bytes_as_historical_workflow(self):
        restored = dict(self.restored)
        path = '.github/workflows/verify-offline-content.yml'
        restored[path] = (replay.ROOT / path).read_bytes()
        with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'Git object'):
            replay.reconstruct(replay.ROOT, directory, self.baseline, restored)

    def test_unsafe_snapshot_path_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unsafe accepted'):
            I.tree_sha({'../escape': {'mode': '100644', 'gitBlob': '0' * 40}})

    def test_live_inputs_are_reauthenticated_after_failed_historical_command(self):
        with patch.object(I, 'verify_integration') as authenticate, \
                patch.object(I, 'authenticate_live', return_value=(self.baseline, self.restored)), \
                patch.object(replay, 'verify_live_oracles'), \
                patch.object(replay, 'reconstruct'), \
                patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, ['historical'])):
            with self.assertRaises(subprocess.CalledProcessError):
                replay.replay()
        self.assertEqual(authenticate.call_count, 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
