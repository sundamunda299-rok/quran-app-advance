#!/usr/bin/env python3
"""Mutation controls for scope, authenticated history and current publication.

Every mutation is in memory or a temporary directory. Reviewed Quran data,
native fixtures and immutable earlier gates are never edited by these tests.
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

import publication as P
import prior_review as R


def payload(value):
    return json.dumps(value, ensure_ascii=False).encode()


@contextlib.contextmanager
def override_bytes(overrides):
    read = P.safe_bytes

    def overridden(root, path, mode=None):
        return overrides[path] if path in overrides else read(root, path, mode)

    with patch.object(P, 'safe_bytes', side_effect=overridden):
        yield


class PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = P.verify()
        cls.entries = P.authenticate_baseline()
        cls.contract = P.load_contract()
        cls.native = P.safe_bytes(P.ROOT, P.NATIVE)
        cls.methods, _ = P.native_methods(cls.native)
        cls.manifest = P.load_json(P.safe_bytes(P.ROOT, P.MANIFEST))

    def reject_file(self, path, raw, message):
        with self.assertRaisesRegex(ValueError, message):
            P.verify_file(path, raw, self.entries, self.contract)

    def test_complete_publication_preserves_baseline_and_exact_changes(self):
        self.assertEqual((self.report['exactTransitionFiles'], self.report['changedSourceRows'],
                          self.report['substantiveRows'], self.report['editorialOnlyRows']), (27, 56, 50, 6))
        self.assertEqual(self.report['baselineNativeMethods'], 211)
        self.assertEqual(self.report['nativeMethods'], self.contract['native']['methodCount'])

    def test_wrong_authenticated_tree_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Authenticated baseline Git tree'):
            P.authenticate_baseline('0' * 40)

    def test_contract_cannot_bless_an_altered_expected_digest(self):
        changed = copy.deepcopy(self.contract)
        changed['transitions']['source-vault/easy-hindi/surah-051.json']['sha256'] = '0' * 64
        with override_bytes({P.CONTRACT: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Pinned publication contract'):
                P.load_contract()

    def test_canonical_arabic_and_reference_sources_cannot_change(self):
        for path in ('source-vault/tanzil/quran-uthmani.txt', 'tools/source-lock.json'):
            with self.subTest(path=path):
                self.reject_file(path, P.original(path) + b'\n', 'Preserved accepted input')

    def test_other_para_sources_exports_and_runtime_cannot_change(self):
        for path in ('source-vault/easy-hindi/surah-058.json', 'data/easy-hindi/074.json',
                     'app/src/main/assets/easy-hindi/066.json'):
            with self.subTest(path=path):
                self.reject_file(path, P.original(path) + b'\n', 'Preserved accepted input')

    def test_earlier_51_rows_remain_outside_review(self):
        path = 'source-vault/easy-hindi/surah-051.json'
        rows = P.load_json(P.safe_bytes(P.ROOT, path))
        rows[0]['teacherSummary'] += ' changed'
        with override_bytes({path: payload(rows)}):
            with self.assertRaisesRegex(ValueError, 'Source row differs.*51:1'):
                P.verify_changes()

    def test_a_reviewed_source_row_cannot_roll_back(self):
        path = 'source-vault/easy-hindi/surah-054.json'
        self.reject_file(path, P.original(path), 'Exact reviewed publication transition')
        rows = P.load_json(P.safe_bytes(P.ROOT, path))
        baseline = P.load_json(P.original(path))
        rows[28] = baseline[28]
        with override_bytes({path: payload(rows)}):
            with self.assertRaisesRegex(ValueError, 'Exact changed rows or paragraphs'):
                P.verify_changes()

    def test_a_source_transition_cannot_substitute_a_different_meaning(self):
        path = 'source-vault/easy-hindi/surah-054.json'
        rows = P.load_json(P.safe_bytes(P.ROOT, path))
        rows[28]['fullAyahEasy'] = 'unreviewed meaning'
        with override_bytes({path: payload(rows)}):
            with self.assertRaisesRegex(ValueError, 'Source row differs.*54:29'):
                P.verify_changes()

    def test_old_gates_and_semantic_oracles_are_immutable(self):
        for path in ('docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/verify.py',
                     'docs/easy-hindi-reviews/juz-28-followup-2026-12-08/verify_integration.py',
                     'docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/reviewer-a-literal-cases.json'):
            with self.subTest(path=path):
                self.reject_file(path, P.original(path) + b'\n', 'Preserved accepted input')

    def test_fatiha_and_its_export_remain_exact(self):
        for path in ('app/src/main/assets/fatiha-hindi.json', 'data/easy-hindi/001.json'):
            with self.subTest(path=path):
                self.reject_file(path, P.original(path) + b'\n', 'Preserved accepted input')

    def test_builder_logic_cannot_hide_in_a_metadata_update(self):
        raw = P.safe_bytes(P.ROOT, P.BUILDER) + b'\nUNREVIEWED = True\n'
        with self.assertRaisesRegex(ValueError, 'Builder logic changed'):
            P.verify_builder(raw, self.contract['metadataUpdates'])

    def test_builder_and_json_duplicate_metadata_keys_are_rejected(self):
        raw = P.safe_bytes(P.ROOT, P.BUILDER)
        changed = raw.replace(b"'version': '1.3.69',", b"'version': '1.3.69', 'version': '1.3.69',", 1)
        self.assertNotEqual(raw, changed)
        with self.assertRaisesRegex(ValueError, 'Duplicate Python metadata key'):
            P.verify_builder(changed, self.contract['metadataUpdates'])
        changed_json = payload(self.manifest).replace(b'{', b'{"version":"1.3.69",', 1)
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            P.verify_manifest(changed_json, self.contract['metadataUpdates'])

    def test_old_audit_receipts_and_current_edition_cannot_be_rewritten(self):
        for key in ('paraTwentySevenWordReview', 'paraTwentyEightFollowupReview',
                    'priorJuzTwentyNineLineReviewAudit', 'priorJuzTwentyEightFollowupAudit', 'version'):
            changed = copy.deepcopy(self.manifest)
            del changed[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'Manifest lost accepted metadata'):
                P.verify_manifest(payload(changed), self.contract['metadataUpdates'])

    def test_other_surah_manifest_entry_cannot_change(self):
        changed = copy.deepcopy(self.manifest)
        changed['surahs'][0]['wordCount'] += 1
        with self.assertRaisesRegex(ValueError, 'Manifest lost accepted metadata'):
            P.verify_manifest(payload(changed), self.contract['metadataUpdates'])

    def test_stale_runtime_and_export_are_rejected_by_fresh_compilation(self):
        for path in ('data/easy-hindi/054.json', 'app/src/main/assets/easy-hindi/054.json'):
            with self.subTest(path=path), override_bytes({path: P.original(path)}):
                with self.assertRaisesRegex(ValueError, 'Generated Hindi file is stale'):
                    P.verify_generated()

    def test_preserved_51_prefix_cannot_acquire_generated_changes(self):
        path = 'app/src/main/assets/easy-hindi/051.json'
        changed = P.load_json(P.safe_bytes(P.ROOT, path))
        changed['verses']['1']['teacherSummary'] += ' changed'
        with override_bytes({path: payload(changed)}):
            with self.assertRaisesRegex(ValueError, 'Generated Hindi file is stale'):
                P.verify_generated()

    def test_existing_native_method_cannot_disappear(self):
        name = next(iter(P.native_methods(P.original(P.NATIVE))[0]))
        changed = self.native.replace(self.methods[name].encode(), b'', 1)
        with self.assertRaisesRegex(ValueError, 'Native method inventory'):
            P.verify_native(changed, self.contract['native'])

    def test_existing_native_assertion_cannot_weaken(self):
        name = next(iter(P.native_methods(P.original(P.NATIVE))[0]))
        body = self.methods[name]
        replacement = body.replace('assertTrue(', 'assertFalse(', 1)
        self.assertNotEqual(body, replacement)
        changed = self.native.replace(body.encode(), replacement.encode(), 1)
        with self.assertRaisesRegex(ValueError, 'Accepted native method changed'):
            P.verify_native(changed, self.contract['native'])

    def test_new_native_test_cannot_disappear_or_change(self):
        name = next(iter(self.contract['native']['additions']))
        body = self.methods[name]
        for replacement, message in ((b'', 'Native method inventory'),
                                     (body.replace('{', '{ /* weakened */', 1).encode(), 'Reviewed new native method changed')):
            changed = self.native.replace(body.encode(), replacement, 1)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_native(changed, self.contract['native'])

    def test_native_helpers_cannot_skip_assertions(self):
        changed = self.native.replace(b'5743, hindiTouches', b'0, hindiTouches', 1)
        self.assertNotEqual(self.native, changed)
        with self.assertRaisesRegex(ValueError, 'Reviewed native helpers changed'):
            P.verify_native(changed, self.contract['native'])


    def test_existing_python_tests_cannot_disappear_or_change(self):
        raw = P.safe_bytes(P.ROOT, P.PYTHON_TESTS)
        methods, _ = P.python_tests(raw)
        name = next(iter(P.python_tests(P.original(P.PYTHON_TESTS))[0]))
        body = methods[name]
        for replacement, message in ((b'', 'method inventory'),
                                     (body.replace('self.assertEqual', 'self.assertNotEqual', 1).encode(), 'method changed')):
            changed = raw.replace(body.encode(), replacement, 1)
            self.assertNotEqual(raw, changed)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_python_tests(changed, self.contract['pythonTests'])

    def test_workflow_cannot_remove_live_checks_or_change_replay_arguments(self):
        raw = P.safe_bytes(P.ROOT, P.WORKFLOW)
        old = b'          python3 tools/test_easy_hindi_validation.py\n'
        for changed in (raw.replace(old, b'', 1), raw.replace(b'prior_review.py --snapshot', b'prior_review.py --skip --snapshot', 1),
                        raw.replace(b'test_semantics.py', b'verify_semantics.py', 1)):
            self.assertNotEqual(raw, changed)
            with self.assertRaisesRegex(ValueError, 'Workflow changed beyond exact'):
                P.verify_workflow(changed)

    def test_sqlite_exception_requires_real_pack_digest_and_no_other_metadata_change(self):
        metadata = P.load_json(P.original(P.CONTENT_MANIFEST))
        with tempfile.TemporaryDirectory() as temporary:
            database = Path(temporary) / 'app/src/main/assets/quran.sqlite'
            database.parent.mkdir(parents=True)
            database.write_bytes(b'isolated generated pack control\n')
            metadata['sqlite_sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'SQLite digest'):
                P.verify_content_manifest(payload(metadata), temporary)
            metadata['sqlite_sha256'] = P.sha(database.read_bytes())
            P.verify_content_manifest(payload(metadata), temporary)
            key = next(key for key in metadata if key != 'sqlite_sha256')
            metadata[key] = 'changed'
            with self.assertRaisesRegex(ValueError, 'outside its generated SQLite digest'):
                P.verify_content_manifest(payload(metadata), temporary)

    def test_unlisted_new_file_and_redirected_input_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'unreviewed.py').write_text('pass\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected publication input'):
                P.verify_extra_paths(root, set())
            (root / 'redirect.py').symlink_to(root / 'unreviewed.py')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected input'):
                P.safe_bytes(root, 'redirect.py')

    def test_executable_mode_cannot_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'accepted.py'
            path.write_text('pass\n')
            path.chmod(0o755)
            with self.assertRaisesRegex(ValueError, 'Accepted file mode changed'):
                P.safe_bytes(temporary, 'accepted.py', '100644')

    def test_replay_inventory_keeps_exact_old_gate_arguments(self):
        original = P.original(P.WORKFLOW)
        R.verify_command_inventory(original)
        for changed in (original.replace(b'verify.py --current\n', b'verify.py --current --skip\n', 1),
                        original.replace(b'python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/test_integration.py',
                                         b'# omitted integration mutations', 1)):
            with self.assertRaisesRegex(ValueError, 'Accepted replay command'):
                R.verify_command_inventory(changed)

    def test_replay_refuses_the_live_checkout(self):
        with self.assertRaisesRegex(ValueError, 'cannot use the live checkout'):
            R.authenticate_snapshot(P.ROOT, {})

    def test_replay_cannot_use_modified_accepted_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            snapshot = Path(temporary).resolve()
            (snapshot / 'input.txt').write_bytes(b'changed\n')
            with patch.object(P, 'git', side_effect=[str(snapshot).encode(), P.BASELINE.encode()]):
                with self.assertRaisesRegex(ValueError, 'Accepted replay file changed'):
                    R.authenticate_snapshot(snapshot, {'input.txt': ('100644', P.blob(b'accepted\n'))})

    def test_replay_runs_every_command_and_authenticates_both_sides(self):
        events = []

        def child(command, *, cwd, env, check):
            events.append(tuple([Path(command[2]).relative_to(cwd).as_posix(), *command[3:]]))
            self.assertEqual(command[:2], [sys.executable, '-B'])
            self.assertTrue(check)
            self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')
            self.assertNotIn('PYTHONPATH', env)

        with patch.object(P, 'verify', side_effect=lambda: events.append('live')), \
                patch.object(P, 'authenticate_baseline', return_value={}), \
                patch.object(R, 'authenticate_snapshot', side_effect=lambda *_: events.append('snapshot')), \
                patch.object(R.subprocess, 'run', side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            report = R.replay('/tmp/isolated-accepted-para27-control')
        self.assertEqual(events, ['live', 'snapshot', *R.REPLAY_STEPS, 'snapshot', 'live'])
        self.assertEqual(report['status'], 'PASS')

    def test_child_failure_propagates_and_rechecks_both_sides(self):
        events = []
        with patch.object(P, 'verify', side_effect=lambda: events.append('live')), \
                patch.object(P, 'authenticate_baseline', return_value={}), \
                patch.object(R, 'authenticate_snapshot', side_effect=lambda *_: events.append('snapshot')), \
                patch.object(R.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, ['failed-gate'])), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                R.replay('/tmp/isolated-accepted-para27-control')
        self.assertEqual(events, ['live', 'snapshot', 'snapshot', 'live'])


if __name__ == '__main__':
    unittest.main()
