#!/usr/bin/env python3
"""Negative controls for preserving both parents and replaying their actual gates."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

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
        cls.workflow = gate.safe_bytes(gate.ROOT, gate.WORKFLOW)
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
        self.assertEqual(gate.load_contract()['edition'], '1.3.76')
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

    def test_newly_accepted_para24_source_cannot_be_reverted(self):
        path = 'source-vault/easy-hindi/surah-040.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_newly_accepted_para24_sealed_review_cannot_be_edited(self):
        path = gate.PARA24 + '/verify_integration.py'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.MAIN, path) + b'\n# changed\n', self.expected)

    def test_newly_accepted_para21_source_cannot_be_reverted(self):
        path = 'source-vault/easy-hindi/surah-030.json'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.REVIEWED, path), self.expected)

    def test_newly_accepted_para21_sealed_review_cannot_be_edited(self):
        path = gate.PARA21 + '/verify_review.py'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, gate.original(gate.MAIN, path) + b'\n# changed\n', self.expected)

    def test_para21_continuation_renderer_cannot_be_broadened(self):
        path = 'app/src/main/java/com/aaris/quran/MainActivity.java'
        raw = gate.original(gate.MAIN, path)
        changed = raw.replace(b'|| (a.surah == 30 && a.number == 18)', b'|| (a.surah == 30)', 1)
        self.assertNotEqual(changed, raw)
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, changed, self.expected)

    def test_surah29_boundary_preserves_both_accepted_paras(self):
        adapter = gate.module('para26_surah29_control', gate.ROOT / gate.PARA21 / 'para20_integration.py')
        previous, _ = adapter.accepted_gate(gate.ROOT)
        layers, _ = previous.verify_compilation(gate.ROOT)
        layers['source']['29:45']['teacherSummary'] += ' unreviewed'
        with self.assertRaisesRegex(ValueError, 'Accepted Para 20 row changed'):
            adapter.verify_preserved_rows(layers, previous, gate.ROOT)
        path = 'source-vault/easy-hindi/surah-029.json'
        rows = gate.read_json(gate.original(gate.MAIN, path))
        next(row for row in rows if row['ref'] == '29:46')['teacherSummary'] += ' unreviewed'
        with self.assertRaisesRegex(ValueError, 'reviewed parent'):
            gate.check_parent_file(path, json.dumps(rows, ensure_ascii=False).encode(), self.expected)

    def test_surah41_boundary_is_authenticated_on_both_sides(self):
        para25 = gate.module('para26_boundary_control', gate.ROOT / gate.PARA25 / 'verify_integration.py')
        source = 'source-vault/easy-hindi/surah-041.json'
        with tempfile.TemporaryDirectory(prefix='para26-surah41-control-') as name:
            root = Path(name)
            ledger = root / gate.PARA25 / 'changes.json'
            ledger.parent.mkdir(parents=True)
            ledger.write_bytes(gate.safe_bytes(gate.ROOT, gate.PARA25 + '/changes.json'))
            target = root / source
            target.parent.mkdir(parents=True)
            for ref in ('41:46', '41:47'):
                with self.subTest(ref=ref):
                    rows = gate.read_json(gate.original(gate.MAIN, source))
                    next(row for row in rows if row['ref'] == ref)['teacherSummary'] += ' unreviewed'
                    target.write_text(json.dumps(rows, ensure_ascii=False))
                    with self.assertRaisesRegex(ValueError, 'Complete accepted main source changed'):
                        gate.live_para25_changes(para25, root)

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
        self.assertEqual(gate.verify_native_inventory(self.native), 243)

    def test_newly_accepted_para20_opening_test_cannot_be_dropped(self):
        methods, _ = gate.retained_helper().native_methods(self.native)
        opening = methods['juzTwentyFreshRereadOpeningWordsAtBothWidths'].encode()
        changed = self.native.replace(opening, b'', 1)
        self.assertNotEqual(changed, self.native)
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_native_inventory(changed)

    def test_newly_accepted_para24_addendum_test_cannot_be_dropped(self):
        methods, _ = gate.retained_helper().native_methods(self.native)
        addition = methods['juzTwentyFourFinalAddendumTargetsAndCardsAtBothWidths'].encode()
        changed = self.native.replace(addition, b'', 1)
        with self.assertRaisesRegex(ValueError, 'complete reviewed parent union'):
            gate.verify_native_inventory(changed)

    def test_newly_accepted_para21_continuation_test_cannot_be_dropped(self):
        methods, _ = gate.retained_helper().native_methods(self.native)
        addition = methods['juzTwentyOneContinuedPraiseOpensItsExactEarlierWords'].encode()
        changed = self.native.replace(addition, b'', 1)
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
        changed['paraTwentySixDeepReview20261209']['edition'] = '1.3.76'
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

    def test_manifest_preserves_both_para24_reading_generations(self):
        for key in ('priorJuzTwentyFourFreshRereadAudit', 'priorJuzTwentyFourFinalRereadAudit'):
            with self.subTest(key=key):
                changed = gate.read_json(self.manifest)
                del changed[key]
                with self.assertRaisesRegex(ValueError, 'accepted review history'):
                    gate.verify_manifest(json.dumps(changed).encode())

    def test_manifest_preserves_the_newly_accepted_para21_audit(self):
        changed = gate.read_json(self.manifest)
        del changed['priorJuzTwentyOneDeepReviewAudit']
        with self.assertRaisesRegex(ValueError, 'accepted review history'):
            gate.verify_manifest(json.dumps(changed).encode())

    def test_parallel_reader_invocation_cannot_revert_to_serial_runner(self):
        changed = self.workflow.replace(
            (gate.DIRECTORY + '/run_parallel_reader.py').encode(),
            b'docs/easy-hindi-reviews/native-reader/run_all.py', 1)
        with self.assertRaisesRegex(ValueError, 'exact accepted setup and parallel invocation'):
            gate.verify_reader_workflow(changed)

    def test_parallel_reader_controls_cannot_be_omitted(self):
        command = ('          python3 ' + gate.DIRECTORY + '/test_parallel_reader.py\n').encode()
        changed = self.workflow.replace(command, b'', 1)
        self.assertNotEqual(changed, self.workflow)
        with self.assertRaisesRegex(ValueError, 'exact accepted setup and parallel invocation'):
            gate.verify_reader_workflow(changed)

    def test_native_runtime_arguments_and_worker_isolation_cannot_change(self):
        transitions = [
            (b'--worker-b "$RUNNER_TEMP/native-reader-worker-b"', b'--worker-b "$work"'),
            (b'--maven-arg="-Drobolectric.dependency.dir=$work/sdk"',
             b'--maven-arg="-Drobolectric.dependency.dir=$work/unreviewed-sdk"'),
        ]
        for before, after in transitions:
            changed = self.workflow.replace(before, after, 1)
            self.assertNotEqual(changed, self.workflow)
            with self.assertRaisesRegex(ValueError, 'exact accepted setup and parallel invocation'):
                gate.verify_reader_workflow(changed)

    def test_historical_matrix_cannot_drop_either_parent(self):
        for matrix in (b'parent: [main]', b'parent: [para26]'):
            with self.assertRaisesRegex(ValueError, 'Both historical parents'):
                gate.verify_replay_workflow(self.workflow.replace(b'parent: [main, para26]', matrix))

    def test_historical_matrix_and_steps_cannot_be_optional(self):
        historical = gate.workflow_jobs(self.workflow)['historical-replays']
        variants = [historical.replace('    runs-on:', '    if: false\n    runs-on:', 1),
                    historical.replace('    runs-on:', '    continue-on-error: true\n    runs-on:', 1),
                    historical.replace('      - name: Replay the exact historical offline workflow\n',
                                       '      - name: Replay the exact historical offline workflow\n        if: false\n', 1)]
        for changed in variants:
            with self.assertRaises(ValueError):
                gate.verify_replay_workflow(self.workflow.replace(historical.encode(), changed.encode(), 1))

    def test_historical_matrix_cannot_ignore_its_parent_selection(self):
        changed = self.workflow.replace(b'--replay-parent "${{ matrix.parent }}"', b'--replay-parent main')
        with self.assertRaisesRegex(ValueError, 'selected exact parent once'):
            gate.verify_replay_workflow(changed)

    def test_historical_runner_cannot_omit_its_snapshot_preparation(self):
        historical = gate.workflow_jobs(self.workflow)['historical-replays']
        preparation = gate.workflow_preparation(historical, 'Replay the exact historical offline workflow')
        changed = historical.replace(preparation, '', 1)
        with self.assertRaisesRegex(ValueError, 'prepare every exact parent'):
            gate.verify_replay_workflow(self.workflow.replace(historical.encode(), changed.encode(), 1))

    def test_replay_selection_cannot_be_empty_unknown_duplicated_or_reordered(self):
        for selection in ((), ('unknown',), ('main', 'main'), ('para26', 'main')):
            with self.assertRaisesRegex(ValueError, 'known historical parent'):
                gate.validate_replay_selection(selection)

    def capture_replay(self, selected, *, fail=False):
        scripts = {name: gate.parent_offline_script(name).encode() for name in gate.PARENTS}
        events = []
        with tempfile.TemporaryDirectory(prefix='para26-replay-control-') as directory:
            temporary = Path(directory).resolve()
            locations = {'main': temporary / 'main-parent', 'para26': temporary / 'para26-parent'}
            expected_inputs = {(str(locations[name]), *pin, True) for name, pin in gate.PARENTS.items()}
            expected_inputs |= {(str(temporary / name), *pin) for name, pin in gate.SNAPSHOTS.items()}

            def authenticate(path, commit, tree, require_git=True):
                events.append(('authenticate', (str(path), commit, tree, require_git)))

            def execute(argv, *, input, cwd, env, check):
                events.append(('execute', input))
                parent = selected[sum(event[0] == 'execute' for event in events) - 1]
                self.assertEqual(argv, ['bash', '-euo', 'pipefail'])
                self.assertEqual(input, scripts[parent])
                self.assertEqual(cwd, str(locations[parent]))
                self.assertEqual(env['RUNNER_TEMP'], str(temporary))
                self.assertTrue(check)
                if fail:
                    raise gate.subprocess.CalledProcessError(1, argv)

            def invoke():
                return (gate.replay_both(locations['main'], locations['para26']) if len(selected) == 2 else
                        gate.replay_parent(selected[0], locations['main'], locations['para26']))

            with patch.dict(gate.os.environ, {'RUNNER_TEMP': str(temporary)}), \
                    patch.object(gate, 'authenticate_snapshot', side_effect=authenticate), \
                    patch.object(gate, 'verify', side_effect=lambda: events.append(('live',))), \
                    patch.object(gate.subprocess, 'run', side_effect=execute):
                if fail:
                    with self.assertRaises(gate.subprocess.CalledProcessError):
                        invoke()
                    result = None
                else:
                    result = invoke()
            boundaries = [-1] + [i for i, event in enumerate(events) if event[0] == 'execute'] + [len(events)]
            for left, right in zip(boundaries, boundaries[1:]):
                phase = events[left + 1:right]
                self.assertEqual({event[1] for event in phase if event[0] == 'authenticate'}, expected_inputs)
                self.assertIn(('live',), phase)
        return events, result

    def test_each_single_parent_replay_authenticates_all_inputs_before_and_after(self):
        for parent in gate.PARENTS:
            events, result = self.capture_replay((parent,))
            self.assertEqual(sum(event[0] == 'execute' for event in events), 1)
            self.assertEqual([item['parent'] for item in result['parentWorkflows']], [parent])
            self.assertTrue(result['bothParentsAndLiveInputsAuthenticatedBeforeAndAfter'])

    def test_replay_both_retains_each_exact_parent_in_original_order(self):
        events, result = self.capture_replay(('main', 'para26'))
        self.assertEqual(sum(event[0] == 'execute' for event in events), 2)
        self.assertEqual([item['parent'] for item in result['parentWorkflows']], ['main', 'para26'])

    def test_failed_parent_replay_still_authenticates_all_inputs(self):
        self.capture_replay(('main',), fail=True)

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
