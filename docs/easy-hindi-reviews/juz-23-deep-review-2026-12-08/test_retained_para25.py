#!/usr/bin/env python3
"""Controls for exact two-parent preservation and authenticated replay."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import retained_para25 as replay

I = replay.integration


class RetainedPara25Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baselines, cls.restored = I.load_parents()

    def test_exact_live_parents_and189_named_methods_pass(self):
        baselines, restored = I.authenticate_live()
        self.assertEqual(set(baselines), {'para23', 'para25'})
        self.assertEqual(len(baselines['para23']['nativeMethodNames']), 185)
        self.assertEqual(len(baselines['para25']['nativeMethodNames']), 189)
        for label in baselines:
            self.assertEqual(I.tree_sha(baselines[label]['files']), I.PARENTS[label][1])
            self.assertEqual(set(restored[label]), set(I.record()['parents'][label]['overwrittenPaths']))

    def test_identity_and_archive_corruption_are_rejected(self):
        for target in (I.IDENTITY_PATH, I.ARCHIVE_PATH):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                return raw + b' ' if str(path).endswith(target) else raw
            with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'identity changed|archive changed'):
                I.load_parents()

    def test_unknown_or_mixed_parent_pairs_never_advance(self):
        for path, entry in I.record()['files'].items():
            self.assertEqual(I.published_digest(path, '0' * 64), '0' * 64)
            for before in entry['before']:
                self.assertEqual(I.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))

    def test_missing_or_redirected_published_input_is_rejected(self):
        target = '.github/workflows/verify-offline-content.yml'
        original = Path.is_file
        def is_file(path):
            return False if str(path).endswith(target) else original(path)
        with patch.object(Path, 'is_file', is_file), self.assertRaisesRegex(ValueError, 'Missing or redirected'):
            I.authenticate_live()
        original_symlink = Path.is_symlink
        def is_symlink(path):
            return True if str(path).endswith(target) else original_symlink(path)
        with patch.object(Path, 'is_symlink', is_symlink), self.assertRaisesRegex(ValueError, 'Missing or redirected'):
            I.authenticate_live()

    def test_live_data_renderer_and_original_receipts_cannot_drift(self):
        for target in ('source-vault/easy-hindi/surah-043.json',
                       'app/src/main/assets/easy-hindi/037.json',
                       'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                       replay.P23 + '/para18-integration.json'):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                return raw + b' ' if str(path).endswith(target) else raw
            with patch.object(Path, 'read_bytes', read), self.assertRaises(ValueError):
                I.verify_integration()

    def test_published_file_mode_cannot_change(self):
        original = Path.stat
        def stat(path, *args, **kwargs):
            result = original(path, *args, **kwargs)
            if str(path).endswith('.github/workflows/verify-offline-content.yml'):
                values = list(result); values[0] |= 0o111
                return type(result)(values)
            return result
        with patch.object(Path, 'stat', stat), self.assertRaisesRegex(ValueError, 'mode changed'):
            I.authenticate_live()

    def test_replay_inventory_cannot_expand(self):
        label = 'para23'
        wrong = dict(self.restored[label]); wrong['unreviewed/file'] = b'added'
        with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'restoration inventory'):
            replay.reconstruct(replay.ROOT, directory, label, self.baselines[label], wrong)

    def test_wrong_blob_cannot_be_rehashed_into_a_published_tree(self):
        label = 'para25'
        baseline = copy.deepcopy(self.baselines[label])
        path = next(iter(baseline['files']))
        baseline['files'][path]['gitBlob'] = '0' * 40
        with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'published parent Git tree'):
            replay.reconstruct(replay.ROOT, directory, label, baseline, self.restored[label])

    def test_current_workflow_cannot_replace_historical_bytes(self):
        for label in I.PARENTS:
            wrong = dict(self.restored[label])
            path = '.github/workflows/verify-offline-content.yml'
            wrong[path] = (replay.ROOT / path).read_bytes()
            with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'published (workflow )?Git object'):
                replay.reconstruct(replay.ROOT, directory, label, self.baselines[label], wrong)

    def test_original_command_cannot_be_dropped_or_reordered(self):
        for label in I.PARENTS:
            for field in ('replayCommands', 'replaySteps'):
                value = copy.deepcopy(I.record())
                value[field][label] = value[field][label][1:]
                with patch.object(I, 'record', return_value=value):
                    with tempfile.TemporaryDirectory() as directory, self.assertRaisesRegex(ValueError, 'Every original'):
                        replay.reconstruct(replay.ROOT, directory, label, self.baselines[label], self.restored[label])

    def test_disabled_duplicate_or_extra_native_method_is_rejected(self):
        for source in ('@Ignore @Test public void a() {}',
                       '@Test public void a() {} @Test public void a() {}'):
            with self.assertRaisesRegex(ValueError, 'enabled and unique'):
                I.native_methods(source)
        original = Path.read_text
        def read(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if str(path).endswith(I.NATIVE):
                raw += '\n@Test public void unreviewedFutureNativeMethod() {}\n'
            return raw
        with patch.object(Path, 'read_text', read), self.assertRaisesRegex(ValueError, 'All189'):
            I.authenticate_live()

    def test_live_authentication_runs_again_after_historical_failure(self):
        with patch.object(I, 'verify_integration') as authenticate, \
                patch.object(I, 'authenticate_live', return_value=(self.baselines, self.restored)), \
                patch.object(replay, 'verify_live_oracles'), \
                patch.object(replay, 'run_parent', side_effect=subprocess.CalledProcessError(1, ['historical'])):
            with self.assertRaises(subprocess.CalledProcessError):
                replay.replay()
        self.assertEqual(authenticate.call_count, 2)

    def test_old_and_new_native_bodies_must_match_their_published_parent(self):
        from para25_publication import ADDED_NATIVE_METHODS as CURRENT_ADDED_METHODS
        from para29_publication import native_method_bodies
        source = (replay.ROOT / I.NATIVE).read_text()
        bodies = native_method_bodies(source)
        for name in ('juzTwentyThreeShortHindiTapAndHoldKeepExactTarget',
                     sorted(CURRENT_ADDED_METHODS)[0], *sorted(I.ACCEPTED_NATIVE_REPLACEMENTS)):
            body = bodies[name]
            wrong = source.replace(body, body.replace('\n', '\n        // UNREVIEWED BODY EDIT\n', 1), 1)
            original = Path.read_text
            def read(path, *args, **kwargs):
                return wrong if str(path).endswith(I.NATIVE) else original(path, *args, **kwargs)
            with patch.object(Path, 'read_text', read), self.assertRaisesRegex(ValueError, 'Published native test body changed'):
                I.authenticate_live()

    def test_generated_sqlite_is_bound_without_allowing_other_metadata_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            manifest = snapshot / replay.MANIFEST
            database = snapshot / replay.DATABASE
            manifest.parent.mkdir(parents=True)
            accepted = {'sqlite_sha256': 'original', 'quran_source_sha256': 'unchanged'}
            pack = b'host serialization'
            database.write_bytes(pack)
            current = dict(accepted, sqlite_sha256=hashlib.sha256(pack).hexdigest())
            manifest.write_text(json.dumps(current))
            replay.validate_generated_pack(snapshot, json.dumps(accepted).encode())
            manifest.write_text(json.dumps(dict(current, quran_source_sha256='changed')))
            with self.assertRaisesRegex(ValueError, 'Only host SQLite'):
                replay.validate_generated_pack(snapshot, json.dumps(accepted).encode())
            manifest.write_text(json.dumps(current))
            database.write_bytes(pack + b' changed')
            with self.assertRaisesRegex(ValueError, 'authenticate its SQLite'):
                replay.validate_generated_pack(snapshot, json.dumps(accepted).encode())


if __name__ == '__main__':
    unittest.main(verbosity=2)
