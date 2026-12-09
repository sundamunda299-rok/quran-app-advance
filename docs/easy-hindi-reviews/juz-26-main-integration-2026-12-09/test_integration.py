#!/usr/bin/env python3
"""Negative controls for preserving both parents and replaying their actual gates."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para26_main_integration_controls', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = gate.expected_parent_files()
        cls.native = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        cls.python = gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS)
        cls.manifest = gate.safe_bytes(gate.ROOT, gate.MANIFEST)
        sys.path.insert(0, str(gate.ROOT / 'tools'))
        cls.validation = gate.module('para26_integration_fixture_controls', gate.ROOT / gate.PYTHON_TESTS)
        cls.literal = gate.safe_bytes(gate.ROOT, gate.LITERAL)
        cls.predecessor = gate.safe_bytes(gate.ROOT, gate.PREDECESSOR)
        cls.migrations = gate.safe_bytes(gate.ROOT, gate.PARA26 + '/fixture-migrations.json')

    def test_fixture_compatibility_returns_only_the_exact_authenticated_predecessor(self):
        self.assertEqual(self.validation.para26_literal_predecessor(self.literal), self.predecessor)

    def test_fixture_compatibility_rejects_changed_current_bytes(self):
        with self.assertRaises(AssertionError):
            self.validation.para26_literal_predecessor(self.literal + b' ')

    def test_fixture_compatibility_rejects_changed_predecessor_bytes(self):
        with self.assertRaises(AssertionError):
            self.validation.para26_literal_predecessor(self.literal, predecessor_raw=self.predecessor + b' ')

    def test_fixture_compatibility_rejects_changed_migration_receipt(self):
        with self.assertRaises(AssertionError):
            self.validation.para26_literal_predecessor(self.literal, migrations_raw=self.migrations + b' ')

    def test_real_sealed_contract_and_predecessor_pass(self):
        self.assertEqual(gate.load_contract()['edition'], '1.3.74')
        self.assertEqual(gate.safe_bytes(gate.ROOT, gate.PREDECESSOR), gate.original(gate.MAIN, gate.LITERAL))

    def test_forged_parent_and_contract_cannot_bless_other_content(self):
        raw = gate.safe_bytes(gate.ROOT, gate.CONTRACT)
        changed = gate.read_json(raw)
        changed['parents']['main']['commit'] = gate.COMMON
        with self.assertRaisesRegex(ValueError, 'unsealed or changed'):
            gate.validate_contract(json.dumps(changed).encode(), gate.safe_bytes(gate.ROOT, gate.SELF),
                                   gate.CONTRACT_SHA256)

    def test_control_implementation_is_sealed(self):
        with self.assertRaisesRegex(ValueError, 'control changed'):
            gate.validate_contract(gate.safe_bytes(gate.ROOT, gate.CONTRACT),
                                   gate.safe_bytes(gate.ROOT, gate.SELF) + b'\n# unreviewed\n',
                                   gate.CONTRACT_SHA256)

    def test_wrong_parent_tree_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'fixed pin'):
            gate.entries(gate.MAIN, gate.COMMON_TREE)

    def test_para25_source_cannot_be_replaced_by_old_para26_parent(self):
        path = 'source-vault/easy-hindi/surah-041.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_para27_fresh_correction_cannot_be_reverted(self):
        path = 'source-vault/easy-hindi/surah-054.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_newly_accepted_para29_source_cannot_be_reverted(self):
        path = 'source-vault/easy-hindi/surah-067.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_newly_accepted_para20_source_cannot_be_reverted(self):
        path = 'source-vault/easy-hindi/surah-028.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_newly_accepted_para20_sealed_review_cannot_be_edited(self):
        path = gate.PARA20 + '/verify_integration.py'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.MAIN, path) + b'\n# changed\n', self.expected)

    def test_newly_accepted_continuation_renderer_cannot_be_reverted(self):
        path = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_para26_review_cannot_be_reverted_to_main(self):
        path = 'source-vault/easy-hindi/surah-046.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.MAIN, path), self.expected)

    def test_surah51_boundary_rejects_any_new_para27_row_change(self):
        path = 'source-vault/easy-hindi/surah-051.json'
        rows = gate.read_json(gate.original(gate.REVIEWED, path))
        next(row for row in rows if row['ref'] == '51:31')['teacherSummary'] += ' अनधिकृत बदलाव'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, json.dumps(rows, ensure_ascii=False).encode(), self.expected)

    def test_forged_scoped_source_is_not_a_contract_exception(self):
        path = 'source-vault/easy-hindi/surah-046.json'
        rows = gate.read_json(gate.original(gate.REVIEWED, path))
        rows[0]['teacherSummary'] += ' अपठित बदलाव'
        self.assertNotIn(path, gate.SHARED_PATHS)
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, json.dumps(rows, ensure_ascii=False).encode(), self.expected)

    def test_old_publication_control_cannot_be_resealed_or_edited(self):
        path = gate.PARA26 + '/publication.py'
        changed = gate.original(gate.REVIEWED, path).replace(gate.COMMON.encode(), gate.MAIN.encode(), 1)
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, changed, self.expected)

    def test_shared_literal_does_not_accept_loss_of_para26_migrations(self):
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(gate.LITERAL, gate.original(gate.MAIN, gate.LITERAL), self.expected)

    def test_complete_native_union_passes(self):
        self.assertEqual(gate.verify_native_inventory(self.native), 233)

    def test_newly_accepted_para20_opening_test_cannot_be_dropped(self):
        methods, _ = gate.retained_helper().native_methods(self.native)
        opening = methods['juzTwentyFreshRereadOpeningWordsAtBothWidths'].encode()
        changed = self.native.replace(opening, b'', 1)
        self.assertNotEqual(changed, self.native)
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_native_inventory(changed)

    def test_old_main_native_inventory_cannot_drop_para26_methods(self):
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_native_inventory(gate.original(gate.MAIN, gate.NATIVE))

    def test_old_para26_native_inventory_cannot_drop_incoming_methods(self):
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_native_inventory(gate.original(gate.REVIEWED, gate.NATIVE))

    def test_changed_or_disabled_native_method_is_rejected(self):
        changed = self.native.replace(b'@Test public void', b'@Test @org.junit.Ignore public void', 1)
        if changed == self.native:
            changed = self.native.replace(b'@Test\n', b'@Test\n    @org.junit.Ignore\n', 1)
        self.assertNotEqual(changed, self.native)
        with self.assertRaises(ValueError):
            gate.verify_native_inventory(changed)

    def test_complete_python_union_passes(self):
        self.assertEqual(gate.verify_python_inventory(self.python), 111)

    def test_python_assertion_cannot_be_silently_changed(self):
        changed = self.python.replace(b'self.assertEqual(', b'self.assertNotEqual(', 1)
        self.assertNotEqual(changed, self.python)
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_python_inventory(changed)

    def test_manifest_preserves_both_latest_reading_records(self):
        gate.verify_manifest(self.manifest)
        changed = gate.read_json(self.manifest)
        del changed['priorJuzTwentyFiveFreshRereadAudit']
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_manifest_cannot_relabel_the_old_review_edition(self):
        changed = gate.read_json(self.manifest)
        changed['paraTwentySixDeepReview20261209']['edition'] = '1.3.74'
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_manifest_cannot_change_an_unaffected_surah_digest(self):
        changed = gate.read_json(self.manifest)
        changed['surahs'][0]['sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_manifest_preserves_the_newly_accepted_para29_audit(self):
        changed = gate.read_json(self.manifest)
        del changed['priorJuzTwentyNineSecondReadingAudit']
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_manifest_preserves_the_newly_accepted_para20_audit(self):
        changed = gate.read_json(self.manifest)
        del changed['priorJuzTwentyFreshRereadAudit']
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_parent_offline_bodies_retain_builders_and_all_later_commands(self):
        for parent in gate.PARENTS:
            script = gate.parent_offline_script(parent)
            self.assertIn('python3 tools/build_easy_hindi.py\n', script)
            self.assertIn('python3 tools/build_content.py\n', script)
            self.assertIn('python3 tools/check_hadith_runtime.py --dependencies "$RUNNER_TEMP/hadith-host-search"\n', script)
            self.assertLess(script.index('python3 tools/build_easy_hindi.py\n'),
                            script.index('python3 tools/build_content.py\n'))

    def test_omitted_parent_command_is_rejected(self):
        plan = gate.replay_plan('main', '/tmp/accepted-main-before-para26')
        changed = copy.deepcopy(plan)
        changed['script'] = changed['script'].replace('python3 tools/build_easy_hindi.py\n', '', 1)
        with self.assertRaisesRegex(ValueError, 'commands, arguments, order'):
            gate.validate_replay_plan(changed, 'main', '/tmp/accepted-main-before-para26')

    def test_reordered_parent_commands_are_rejected(self):
        plan = gate.replay_plan('para26', '/tmp/reviewed-para26-before-main')
        changed = copy.deepcopy(plan)
        first = 'python3 tools/build_easy_hindi.py\n'
        second = 'python3 tools/build_content.py\n'
        changed['script'] = changed['script'].replace(first, '@FIRST@', 1).replace(second, first, 1).replace('@FIRST@', second, 1)
        with self.assertRaisesRegex(ValueError, 'commands, arguments, order'):
            gate.validate_replay_plan(changed, 'para26', '/tmp/reviewed-para26-before-main')

    def test_changed_parent_command_argument_is_rejected(self):
        plan = gate.replay_plan('main', '/tmp/accepted-main-before-para26')
        changed = copy.deepcopy(plan)
        changed['script'] = changed['script'].replace(' LiveReviewControls\n', '\n', 1)
        self.assertNotEqual(changed, plan)
        with self.assertRaisesRegex(ValueError, 'commands, arguments, order'):
            gate.validate_replay_plan(changed, 'main', '/tmp/accepted-main-before-para26')

    def test_wrong_parent_working_directory_is_rejected(self):
        plan = gate.replay_plan('main', '/tmp/accepted-main-before-para26')
        plan['cwd'] = str(gate.ROOT)
        with self.assertRaisesRegex(ValueError, 'working directory'):
            gate.validate_replay_plan(plan, 'main', '/tmp/accepted-main-before-para26')

    def test_unknown_parent_and_modified_shell_flags_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unknown historical'):
            gate.replay_plan('unreviewed', '/tmp/another')
        plan = gate.replay_plan('main', '/tmp/accepted-main-before-para26')
        plan['argv'] = ['bash']
        with self.assertRaisesRegex(ValueError, 'commands, arguments, order'):
            gate.validate_replay_plan(plan, 'main', '/tmp/accepted-main-before-para26')

    def test_live_checkout_cannot_be_a_historical_replay_target(self):
        with self.assertRaisesRegex(ValueError, 'separate from the live'):
            gate.authenticate_snapshot(gate.ROOT, gate.REVIEWED, gate.REVIEWED_TREE)

    def test_content_manifest_exception_is_only_for_authenticated_sqlite(self):
        current = gate.read_json(gate.original(gate.MAIN, gate.CONTENT_MANIFEST))
        current['unreviewedField'] = True
        with self.assertRaisesRegex(ValueError, 'outside generated SQLite'):
            gate.verify_content_manifest(json.dumps(current).encode(), gate.MAIN, gate.ROOT)
        with tempfile.TemporaryDirectory(prefix='para26-sqlite-control-') as name:
            root = Path(name)
            database = root / 'app/src/main/assets/quran.sqlite'
            database.parent.mkdir(parents=True)
            database.write_bytes(b'wrong database')
            current = gate.read_json(gate.original(gate.MAIN, gate.CONTENT_MANIFEST))
            current['sqlite_sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'SQLite digest'):
                gate.verify_content_manifest(json.dumps(current).encode(), gate.MAIN, root)


if __name__ == '__main__':
    unittest.main(verbosity=2)
