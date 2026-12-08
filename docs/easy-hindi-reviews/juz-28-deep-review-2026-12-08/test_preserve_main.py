#!/usr/bin/env python3
"""Controls for inherited-snapshot and live-scope preservation.

These tests alter only temporary files or in-memory copies, never Quran sources.
"""
import copy
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import preserve_main as P


def payload(value):
    return json.dumps(value, ensure_ascii=False).encode()


class PreserveMainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = P.git(P.ROOT, 'show', P.BASELINE + ':' + P.NATIVE)
        cls.manifest = P.git(P.ROOT, 'show', P.BASELINE + ':data/easy-hindi/manifest.json')
        cls.fixture = P.git(P.ROOT, 'show', P.BASELINE + ':' + P.LEGACY + '/literal-cases.json')
        cls.reverse = P.git(P.ROOT, 'show', P.BASELINE + ':' + P.LEGACY + '/reverse-cases.json')

    def test_all_194_original_methods_are_recognized(self):
        self.assertEqual(P.verify_native(self.native, self.native), 194)

    def test_deleting_an_original_test_is_rejected(self):
        body = next(iter(P.native_bodies(self.native).values())).encode()
        with self.assertRaisesRegex(ValueError, 'method was removed'):
            P.verify_native(self.native, self.native.replace(body, b'', 1))

    def test_changing_an_original_test_body_is_rejected(self):
        body = next(iter(P.native_bodies(self.native).values())).encode()
        changed = body.replace(b'{', b'{ /* changed expectation */', 1)
        with self.assertRaisesRegex(ValueError, 'method body changed'):
            P.verify_native(self.native, self.native.replace(body, changed, 1))

    def test_duplicate_tests_are_rejected(self):
        body = next(iter(P.native_bodies(self.native).values())).encode()
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            P.verify_native(self.native, self.native + b'\n' + body)

    def test_original_fixtures_remain_valid(self):
        self.assertEqual(P.verify_fixture(self.fixture, self.fixture), 0)

    def test_original_python_logic_is_preserved(self):
        for relative in ('tools/build_easy_hindi.py', 'tools/test_easy_hindi_validation.py'):
            raw = P.git(P.ROOT, 'show', P.BASELINE + ':' + relative)
            P.verify_python_scope(raw, raw, relative)

    def test_metadata_update_cannot_change_builder_logic(self):
        relative = 'tools/build_easy_hindi.py'
        raw = P.git(P.ROOT, 'show', P.BASELINE + ':' + relative)
        with self.assertRaisesRegex(ValueError, 'Python logic outside'):
            P.verify_python_scope(raw, raw + b'\nraise ValueError("unreviewed builder")\n', relative)

    def test_scoped_override_cannot_remove_an_existing_python_test(self):
        relative = 'tools/test_easy_hindi_validation.py'
        raw = P.git(P.ROOT, 'show', P.BASELINE + ':' + relative)
        changed = raw.replace(b'def test_final_reviewed_fixture_scope_and_counts(self):',
                              b'def disabled_final_reviewed_fixture_scope_and_counts(self):', 1)
        with self.assertRaisesRegex(ValueError, 'existing Para 27'):
            P.verify_python_scope(raw, changed, relative)

    def test_a_para27_fixture_cannot_be_replaced(self):
        changed = json.loads(self.fixture)
        case = next(row for row in changed if int(row['ref'].split(':')[0]) < 58)
        case['pieces'] = [{'anchor': 'unreviewed', 'text': 'unreviewed'}]
        with self.assertRaisesRegex(ValueError, 'outside Para 28'):
            P.verify_fixture(self.fixture, payload(changed))

    def test_fixture_identity_and_inventory_cannot_change(self):
        rows = json.loads(self.fixture)
        deleted = rows[:-1]
        changed = copy.deepcopy(rows)
        changed[0]['word'] += 1
        for value, message in ((deleted, 'removed'), (changed, 'identity/order')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_fixture(self.fixture, payload(value))

    def test_only_the_exact_reviewed_6413_reverse_migration_is_allowed(self):
        changed = json.loads(self.reverse)
        self.assertEqual(changed[1214], P.REVERSE_MIGRATION['before'])
        changed[1214] = copy.deepcopy(P.REVERSE_MIGRATION['after'])
        self.assertEqual(P.verify_fixture(self.reverse, payload(changed), P.REVERSE_MIGRATION['path']), 1)

    def test_migration_cannot_admit_other_identity_payload_index_or_file(self):
        changed = json.loads(self.reverse)
        changed[1214] = copy.deepcopy(P.REVERSE_MIGRATION['after'])
        wrong_payload = copy.deepcopy(changed)
        wrong_payload[1214]['anchor'] = 'अल्लाह'
        extra_change = copy.deepcopy(changed)
        extra_change[1213]['word'] += 1
        wrong_index = json.loads(self.reverse)
        wrong_index[1213] = copy.deepcopy(P.REVERSE_MIGRATION['after'])
        for value, relative in ((wrong_payload, P.REVERSE_MIGRATION['path']),
                                (extra_change, P.REVERSE_MIGRATION['path']),
                                (wrong_index, P.REVERSE_MIGRATION['path']),
                                (changed, P.LEGACY + '/literal-cases.json')):
            with self.subTest(path=relative), self.assertRaisesRegex(ValueError, 'identity/order'):
                P.verify_fixture(self.reverse, payload(value), relative)

    def test_reverse_migration_cannot_drop_forward_and_card_coverage(self):
        with tempfile.TemporaryDirectory(prefix='para28-migrated-word-control-') as temporary:
            directory = Path(temporary) / P.REVIEW_DIRECTORY
            directory.mkdir(parents=True)
            for filename in ('literal-cases.json', 'note-cases.json'):
                (directory / filename).write_text('[]')
            with self.assertRaisesRegex(ValueError, 'w5 forward oracle'):
                P.verify_migrated_word_coverage(temporary)

    def test_prior_audit_metadata_cannot_be_rewritten(self):
        changed = json.loads(self.manifest)
        changed['paraTwentyFourWordReview']['wordCount'] = 1
        with self.assertRaisesRegex(ValueError, 'audit metadata changed'):
            P.verify_manifest(self.manifest, payload(changed))

    def test_a_different_surah_manifest_entry_cannot_change(self):
        changed = json.loads(self.manifest)
        changed['surahs'][0]['wordCount'] = -1
        with self.assertRaisesRegex(ValueError, 'outside Para 28'):
            P.verify_manifest(self.manifest, payload(changed))

    def test_replacing_latest_audit_must_preserve_original_receipt(self):
        changed = json.loads(self.manifest)
        changed['latestAudit'] = {'juzRange': [28, 28]}
        with self.assertRaisesRegex(ValueError, 'prior latest-audit receipt'):
            P.verify_manifest(self.manifest, payload(changed))
        changed['priorJuzTwentyFourWordReviewAudit'] = json.loads(self.manifest)['latestAudit']
        P.verify_manifest(self.manifest, payload(changed))

    def test_historical_snapshot_cannot_change_a_git_object(self):
        with tempfile.TemporaryDirectory(prefix='para28-snapshot-control-') as temporary:
            (Path(temporary) / 'input.txt').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'accepted Git object'):
                P.authenticate_snapshot(temporary, {'input.txt': ('100644', P.git_blob(b'accepted'))})

    def test_new_production_file_is_not_a_review_artifact(self):
        with tempfile.TemporaryDirectory(prefix='para28-new-input-control-') as temporary:
            target = Path(temporary) / 'app/src/main/java/Unreviewed.java'
            target.parent.mkdir(parents=True)
            target.write_text('unreviewed')
            with self.assertRaisesRegex(ValueError, 'outside the Para 28 review'):
                P.extra_inputs(Path(temporary), {})

    def test_non_para28_source_change_is_rejected_before_replay(self):
        with tempfile.TemporaryDirectory(prefix='para28-live-scope-control-') as temporary:
            root, snapshot = Path(temporary) / 'live', Path(temporary) / 'snapshot'
            relative = 'source-vault/easy-hindi/surah-057.json'
            for directory, content in ((root, b'changed'), (snapshot, b'original')):
                path = directory / relative
                path.parent.mkdir(parents=True)
                path.write_bytes(content)
            with self.assertRaisesRegex(ValueError, 'outside Para 28 changed'):
                P.verify_live(root, snapshot, {relative: ('100644', P.git_blob(b'original'))})

    def test_historical_failure_propagates_and_both_sides_are_rechecked(self):
        with tempfile.TemporaryDirectory(prefix='para28-child-control-') as temporary:
            root, snapshot = Path(temporary) / 'live', Path(temporary) / 'snapshot'
            with patch.object(P, 'inventory', return_value={}), \
                    patch.object(P, 'authenticate_snapshot') as authenticate, \
                    patch.object(P, 'verify_historical_commands'), \
                    patch.object(P, 'verify_live', return_value=({'input': 'hash'}, {})) as live, \
                    patch.object(P.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'child')), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(subprocess.CalledProcessError):
                    P.run(root, snapshot)
                self.assertEqual(authenticate.call_count, 2)
                self.assertEqual(live.call_count, 2)

    def test_concurrent_live_change_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para28-concurrent-control-') as temporary:
            root, snapshot = Path(temporary) / 'live', Path(temporary) / 'snapshot'
            with patch.object(P, 'inventory', return_value={}), \
                    patch.object(P, 'authenticate_snapshot'), \
                    patch.object(P, 'verify_historical_commands'), \
                    patch.object(P, 'verify_live', side_effect=[({'input': 'before'}, {}), ({'input': 'after'}, {})]), \
                    patch.object(P.subprocess, 'run') as child, contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, 'Live inputs changed'):
                    P.run(root, snapshot)
                self.assertEqual(child.call_count, len(P.HISTORICAL_COMMANDS))

    def test_historical_replay_accepts_newer_live_checkouts(self):
        with tempfile.TemporaryDirectory(prefix='para28-history-control-') as temporary:
            root, snapshot = Path(temporary) / 'live', Path(temporary) / 'snapshot'
            with patch.object(P, 'inventory', return_value={}), \
                    patch.object(P, 'authenticate_snapshot') as authenticate, \
                    patch.object(P, 'verify_historical_commands'), \
                    patch.object(P, 'verify_live') as live, \
                    patch.object(P.subprocess, 'run') as child, contextlib.redirect_stdout(io.StringIO()):
                report = P.run(root, snapshot, history_only=True)
                live.assert_not_called()
                self.assertEqual(authenticate.call_count, 2)
                self.assertEqual(child.call_count, len(P.HISTORICAL_COMMANDS))
                self.assertTrue(report['historicalReplay'])


if __name__ == '__main__':
    unittest.main()
