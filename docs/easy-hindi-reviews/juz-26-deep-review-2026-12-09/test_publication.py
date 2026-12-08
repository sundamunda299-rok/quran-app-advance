#!/usr/bin/env python3
"""Mutation checks for the sealed Para 26 scope and historical replay adapter."""
import contextlib
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import publication as P


def payload(value):
    return json.dumps(value, ensure_ascii=False).encode()


@contextlib.contextmanager
def override_bytes(overrides):
    read = P.safe_bytes
    with patch.object(P, 'safe_bytes', side_effect=lambda root, path, mode=None:
                      overrides[path] if path in overrides else read(root, path, mode)):
        yield


class PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = P.verify()
        cls.entries = P.authenticate_baseline()
        cls.contract = P.load_contract()
        cls.manifest = P.load_json(P.safe_bytes(P.ROOT, P.MANIFEST))

    def reject_file(self, path, raw, message):
        with self.assertRaisesRegex(ValueError, message):
            P.verify_file(path, raw, self.entries, self.contract)

    def test_complete_publication_and_outside_scope_are_verified(self):
        self.assertEqual(self.report['status'], 'PASS')
        self.assertEqual(self.report['baselineCommit'], P.BASELINE)
        self.assertTrue(self.report['outsidePara26Preserved'])
        self.assertGreater(self.report['changedSourceRows'], 0)
        self.assertGreaterEqual(self.report['nativeTestCount'], 217)

    def test_wrong_tree_cannot_authenticate_history(self):
        with self.assertRaisesRegex(ValueError, 'Authenticated baseline Git tree'):
            P.authenticate_baseline('0' * 40)

    def test_contract_cannot_bless_candidate_content(self):
        changed = copy.deepcopy(self.contract)
        changed['transitions']['source-vault/easy-hindi/surah-051.json']['sha256'] = '0' * 64
        with override_bytes({P.CONTRACT: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Pinned publication contract'):
                P.load_contract()

    def test_control_implementation_has_a_separate_seal(self):
        raw = P.safe_bytes(P.ROOT, P.SELF) + b'\nUNREVIEWED = True\n'
        with override_bytes({P.SELF: raw}):
            with self.assertRaisesRegex(ValueError, 'control implementation differs'):
                P.load_contract()

    def test_canonical_arabic_prior_controls_and_other_paras_are_immutable(self):
        for path in ('source-vault/tanzil/quran-uthmani.txt', 'tools/source-lock.json',
                     'source-vault/easy-hindi/surah-052.json', 'data/easy-hindi/045.json',
                     'app/src/main/assets/easy-hindi/057.json', 'app/src/main/assets/fatiha-hindi.json',
                     P.OLD + '/publication.py', P.OLD + '/test_publication.py', P.OLD + '/prior_review.py'):
            with self.subTest(path=path):
                self.reject_file(path, P.original(path) + b'\n', 'Preserved accepted input')

    def test_51_suffix_cannot_change_in_source_or_generated_layers(self):
        for path in ('source-vault/easy-hindi/surah-051.json', 'data/easy-hindi/051.json',
                     'app/src/main/assets/easy-hindi/051.json'):
            changed = P.load_json(P.safe_bytes(P.ROOT, path))
            row = changed[30] if isinstance(changed, list) else changed['verses']['31']
            row['teacherSummary'] += ' unreviewed'
            with self.subTest(path=path), override_bytes({path: payload(changed)}):
                with self.assertRaisesRegex(ValueError, 'Outside Para 26|Preserved Para 27'):
                    P.verify_source_scope()

    def test_source_ayah_inventory_cannot_lose_a_row(self):
        path = 'source-vault/easy-hindi/surah-050.json'
        changed = P.load_json(P.safe_bytes(P.ROOT, path))[:-1]
        with override_bytes({path: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Source ayah inventory'):
                P.verify_source_scope()

    def test_reviewed_source_cannot_roll_back_or_replace_a_meaning(self):
        path = 'source-vault/easy-hindi/surah-050.json'
        self.reject_file(path, P.original(path), 'Exact reviewed publication transition')
        changed = P.load_json(P.safe_bytes(P.ROOT, path))
        changed[2]['fullAyahEasy'] = 'unreviewed replacement'
        self.reject_file(path, payload(changed), 'Exact reviewed publication transition')

    def test_inherited_fixture_cases_cannot_be_removed_or_moved(self):
        path = 'docs/easy-hindi-reviews/juz-25-26-review/literal-cases.json'
        accepted = P.load_json(P.safe_bytes(P.ROOT, path))
        with override_bytes({path: payload(accepted[:-1])}):
            with self.assertRaisesRegex(ValueError, 'Inherited fixture inventory'):
                P.verify_prior_fixtures()
        changed = copy.deepcopy(accepted)
        changed[0]['ref'] = '46:1'
        with override_bytes({path: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Inherited fixture coordinate'):
                P.verify_prior_fixtures()

    def test_outside_scope_prior_fixture_cannot_be_migrated(self):
        path = 'docs/easy-hindi-reviews/juz-25-26-review/literal-cases.json'
        changed = P.load_json(P.safe_bytes(P.ROOT, path))
        target = next(case for case in changed if not P.in_scope(case['ref']))
        target['pieces'][0]['text'] += ' changed'
        with override_bytes({path: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Outside Para 26 inherited fixture'):
                P.verify_prior_fixtures()

    def test_builder_logic_cannot_hide_in_edition_metadata(self):
        raw = P.safe_bytes(P.ROOT, P.BUILDER) + b'\nUNREVIEWED = True\n'
        with self.assertRaisesRegex(ValueError, 'Builder logic changed'):
            P.verify_builder(raw, self.contract['metadataUpdates'])

    def test_duplicate_json_and_python_metadata_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            P.load_json(b'{"version":1,"version":2}')
        raw = P.safe_bytes(P.ROOT, P.BUILDER)
        changed = raw.replace(b"'version': '1.3.70',", b"'version': '1.3.70', 'version': '1.3.70',", 1)
        self.assertNotEqual(raw, changed)
        with self.assertRaisesRegex(ValueError, 'Duplicate Python metadata key'):
            P.verify_builder(changed, self.contract['metadataUpdates'])

    def test_previous_metadata_receipts_and_other_surah_hashes_are_preserved(self):
        for key in ('paraTwentySevenSecondReview', 'version'):
            changed = copy.deepcopy(self.manifest)
            del changed[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'Manifest lost accepted metadata'):
                P.verify_manifest(payload(changed), self.contract['metadataUpdates'])
        changed = copy.deepcopy(self.manifest)
        changed['surahs'][0]['wordCount'] += 1
        with self.assertRaisesRegex(ValueError, 'Manifest lost accepted metadata'):
            P.verify_manifest(payload(changed), self.contract['metadataUpdates'])

    def test_stale_runtime_or_export_is_detected_by_actual_compilation(self):
        for path in ('data/easy-hindi/050.json', 'app/src/main/assets/easy-hindi/051.json'):
            with self.subTest(path=path), override_bytes({path: P.original(path)}):
                with self.assertRaisesRegex(ValueError, 'Generated Hindi file is stale'):
                    P.verify_generated()

    def test_native_and_python_test_removal_is_rejected(self):
        raw = P.safe_bytes(P.ROOT, P.NATIVE)
        changed = raw.replace(b'@Test public void ', b'public void ', 1)
        self.assertNotEqual(raw, changed)
        with override_bytes({P.NATIVE: changed}):
            with self.assertRaisesRegex(ValueError, 'Native test inventory'):
                P.verify_test_inventory()
        raw = P.safe_bytes(P.ROOT, P.PYTHON_TESTS)
        changed = raw.replace(b'def test_', b'def removed_', 1)
        self.assertNotEqual(raw, changed)
        with override_bytes({P.PYTHON_TESTS: changed}):
            with self.assertRaisesRegex(ValueError, 'Python test inventory'):
                P.verify_test_inventory()

    def test_any_post_review_native_assertion_mutation_is_rejected(self):
        raw = P.safe_bytes(P.ROOT, P.NATIVE)
        changed = raw.replace(b'assertTrue(', b'assertFalse(', 1)
        self.assertNotEqual(raw, changed)
        self.reject_file(P.NATIVE, changed, 'Exact reviewed publication transition')

    def test_workflow_cannot_skip_live_checks_or_change_replay_arguments(self):
        raw = P.safe_bytes(P.ROOT, P.WORKFLOW)
        for changed in (raw.replace(b'          python3 tools/test_easy_hindi_validation.py\n', b'', 1),
                        raw.replace(b'--prior-baseline ', b'--skip --prior-baseline ', 1),
                        raw.replace(b'          git -C "$snapshot" fetch --no-tags --depth=1 origin "$accepted" 0e39094e8b8f3c1006e3576400538d4b74d915b2 a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e 2b1a19b373ae9ee49368608422a9e580db32d74c 4a18c3fa57c26af364aeb6b8ea1116a10c4adb7a\n', b'', 1),
                        raw.replace((P.OLD + '/verify_semantics.py').encode(), b'unreviewed.py', 1)):
            self.assertNotEqual(raw, changed)
            with self.assertRaisesRegex(ValueError, 'Workflow changed beyond exact'):
                P.verify_workflow(changed)

    def test_sqlite_serialization_exception_requires_the_actual_pack(self):
        metadata = P.load_json(P.original(P.CONTENT_MANIFEST))
        with tempfile.TemporaryDirectory(dir='/tmp') as temporary:
            database = Path(temporary) / 'app/src/main/assets/quran.sqlite'
            database.parent.mkdir(parents=True)
            database.write_bytes(b'isolated SQLite control\n')
            metadata['sqlite_sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'SQLite digest'):
                P.verify_content_manifest(payload(metadata), temporary)
            metadata['sqlite_sha256'] = P.sha(database.read_bytes())
            P.verify_content_manifest(payload(metadata), temporary)
            key = next(k for k in metadata if k != 'sqlite_sha256')
            metadata[key] = 'changed'
            with self.assertRaisesRegex(ValueError, 'outside generated SQLite digest'):
                P.verify_content_manifest(payload(metadata), temporary)

    def test_unlisted_file_or_redirected_path_is_rejected(self):
        with tempfile.TemporaryDirectory(dir='/tmp') as temporary:
            root = Path(temporary)
            (root / 'unreviewed.py').write_text('pass\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected publication input'):
                P.verify_extra_paths(root, set())
            (root / 'redirect.py').symlink_to(root / 'unreviewed.py')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected input'):
                P.safe_bytes(root, 'redirect.py')

    def test_historical_replay_cannot_use_live_checkout(self):
        with self.assertRaisesRegex(ValueError, 'Historical replay cannot use the live checkout'):
            P.authenticate_snapshot(P.ROOT, self.entries)

    def test_replay_reauthenticates_both_trees_after_command_failure(self):
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            snapshot, prior = Path(tmp) / 'accepted', Path(tmp) / 'predecessor'
            snapshot.mkdir()
            prior.mkdir()
            def fake_git(*args, **kwargs):
                return ((P.PRIOR_TREE if args[1] == 'HEAD^{tree}' else P.PRIOR_BASELINE) + '\n').encode()
            with patch.object(P, 'verify', return_value={'status': 'PASS'}) as live, \
                 patch.object(P, 'authenticate_baseline', return_value=self.entries), \
                 patch.object(P, 'authenticate_snapshot') as historical, \
                 patch.object(P, 'git', side_effect=fake_git), \
                 patch.object(P.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'control')):
                with self.assertRaises(subprocess.CalledProcessError):
                    P.replay(snapshot, prior)
                self.assertEqual(live.call_count, 2)
                self.assertEqual(historical.call_count, 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
