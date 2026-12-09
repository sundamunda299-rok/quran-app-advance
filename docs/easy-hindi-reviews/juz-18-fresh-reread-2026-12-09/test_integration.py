#!/usr/bin/env python3
"""Mutation controls for Para18 scope, fixed successors and complete old replay."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para18_integration_controls', HERE / 'integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class IntegrationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control = (HERE / 'integration.py').read_bytes()
        cls.receipt = {
            'schemaVersion': 1, 'baselineCommit': gate.BASELINE, 'baselineTree': gate.BASELINE_TREE,
            'successors': {path: {'beforeSha256': gate.sha(gate.original(path)),
                                  'afterSha256': gate.sha(gate.original(path) + b'\n'),
                                  'reason': 'Independently reviewed test successor.'}
                           for path in gate.REQUIRED_SUCCESSORS},
            'addedFiles': {path: None if path == gate.CONTRACT else '1' * 64
                           for path in gate.REQUIRED_ADDITIONS},
        }
        cls.receipt['addedFiles'][gate.SELF] = gate.sha(gate.normalized_control(cls.control))

    def validate(self, receipt, control=None):
        raw = gate.json.dumps(receipt, ensure_ascii=False, sort_keys=True).encode()
        return gate.validate_contract(raw, self.control if control is None else control, gate.sha(raw))

    def test_fixed_accepted_main_tree_and_complete_202_ayah_scope(self):
        entries = gate.baseline_entries()
        self.assertEqual(gate.BASELINE, '363add2e85716f52d06115f24e80ca88079acf4e')
        self.assertEqual(gate.BASELINE_TREE, '4d4f105d056ad61acb2c9b4ab140452d521b6f4d')
        self.assertTrue(gate.ALLOWED_SUCCESSORS <= entries.keys())
        self.assertEqual(gate.REFS, {f'23:{v}' for v in range(1, 119)}
                         | {f'24:{v}' for v in range(1, 65)} | {f'25:{v}' for v in range(1, 21)})
        self.assertEqual(len(gate.REFS), 202)
        self.assertNotIn(gate.PYTHON_TESTS, gate.ALLOWED_SUCCESSORS)

    def test_only_para18_rows_can_change_inside_shared_surah25(self):
        path = 'source-vault/easy-hindi/surah-025.json'
        before = gate.read_json(gate.original(path))
        allowed = copy.deepcopy(before)
        allowed[19]['teacherSummary'] += ' reviewed boundary'
        self.assertEqual(gate.check_scoped_rows(before, allowed, path), {'25:20'})
        for number in (21, 77):
            after = copy.deepcopy(before)
            after[number - 1]['teacherSummary'] += ' changed neighbouring para'
            with self.subTest(number=number), self.assertRaisesRegex(ValueError, 'A row outside Para 18 changed'):
                gate.check_scoped_rows(before, after, path)

    def test_generated_neighbouring_rows_are_independently_protected(self):
        for path in ('app/src/main/assets/easy-hindi/025.json', 'data/easy-hindi/025.json'):
            before = gate.read_json(gate.original(path))
            after = copy.deepcopy(before)
            row = after['verses']['21'] if path.startswith('app/') else after[20]
            row['teacherSummary'] += ' changed neighbouring verse'
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'A row outside Para 18 changed'):
                gate.check_scoped_rows(before, after, path)

    def test_removed_or_duplicated_ayah_is_rejected(self):
        path = 'source-vault/easy-hindi/surah-023.json'
        before = gate.read_json(gate.original(path))
        with self.assertRaisesRegex(ValueError, 'Ayah inventory changed'):
            gate.check_scoped_rows(before, before[:-1], path)
        with self.assertRaisesRegex(ValueError, 'Duplicate ayah'):
            gate.check_scoped_rows(before, before + before[:1], path)

    def test_preserved_files_cannot_be_changed_or_blanket_exempted(self):
        for path in (gate.PREVIOUS_GATE, gate.PREVIOUS + '/verify.py', gate.PYTHON_TESTS,
                     'source-vault/easy-hindi/surah-026.json', 'data/easy-hindi/027.json',
                     'app/src/main/assets/easy-hindi/037.json'):
            raw = gate.original(path)
            gate.check_publication_file(path, raw, gate.blob(raw), self.receipt['successors'])
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Preserved accepted input changed'):
                gate.check_publication_file(path, raw + b'\n', gate.blob(raw), self.receipt['successors'])
            altered = copy.deepcopy(self.receipt)
            altered['successors'][path] = {'beforeSha256': gate.sha(raw),
                                          'afterSha256': gate.sha(raw + b'\n'),
                                          'reason': 'Attempted exemption for an old accepted input.'}
            with self.subTest(exemption=path), self.assertRaisesRegex(ValueError, 'Exact reviewed successor inventory differs'):
                self.validate(altered)

    def test_stale_runtime_is_rejected_even_with_the_same_row_scope(self):
        path = 'app/src/main/assets/easy-hindi/024.json'
        raw = gate.original(path)
        successor = {path: {'afterSha256': gate.sha(raw + b'\n')}}
        with self.assertRaisesRegex(ValueError, 'Exact reviewed successor changed'):
            gate.check_publication_file(path, raw, gate.blob(raw), successor)

    def test_receipt_cannot_learn_new_expectations_without_the_fixed_seal(self):
        raw = gate.json.dumps(self.receipt, sort_keys=True).encode()
        gate.validate_contract(raw, self.control, gate.sha(raw))
        altered = copy.deepcopy(self.receipt)
        altered['successors'][gate.NATIVE]['afterSha256'] = 'f' * 64
        with self.assertRaisesRegex(ValueError, 'Integration receipt is unsealed or changed'):
            gate.validate_contract(gate.json.dumps(altered, sort_keys=True).encode(), self.control, gate.sha(raw))
        with self.assertRaisesRegex(ValueError, 'Integration receipt is unsealed or changed'):
            gate.validate_contract(raw, self.control, '0' * 64)

    def test_receipt_authenticates_control_and_exact_predecessor(self):
        self.validate(self.receipt)
        altered = copy.deepcopy(self.receipt)
        altered['successors'][gate.NATIVE]['beforeSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Exact accepted predecessor differs'):
            self.validate(altered)
        with self.assertRaisesRegex(ValueError, 'Integration control changed outside its seal'):
            self.validate(self.receipt, self.control + b'\n# unreviewed edit\n')

    def test_new_review_inventory_cannot_escape_or_overwrite_accepted_files(self):
        for path in ('docs/easy-hindi-reviews/unreviewed.py', gate.PREVIOUS + '/test_verification.py'):
            altered = copy.deepcopy(self.receipt)
            altered['addedFiles'][path] = '2' * 64
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'New review evidence overwrites or escapes its directory'):
                self.validate(altered)
        altered = copy.deepcopy(self.receipt)
        del altered['addedFiles'][gate.DIRECTORY + '/verify.py']
        with self.assertRaisesRegex(ValueError, 'Complete new review inventory is required'):
            self.validate(altered)

    def test_unsafe_or_redirected_publication_inputs_are_rejected(self):
        for path in ('../outside', '/outside', 'a/../outside', './outside'):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Unsafe publication path'):
                gate.safe_relative(path)
        with tempfile.TemporaryDirectory(prefix='para18-redirected-input-') as directory:
            root = Path(directory)
            (root / 'target').write_bytes(b'accepted')
            (root / 'redirect').symlink_to('target')
            with self.assertRaisesRegex(ValueError, 'Missing or redirected input'):
                gate.safe_bytes(root, 'redirect')
            (root / 'target').chmod(0o755)
            with self.assertRaisesRegex(ValueError, 'File mode changed'):
                gate.safe_bytes(root, 'target', '100644')

    def test_duplicate_json_receipt_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            gate.read_json(b'{"baselineCommit":"accepted","baselineCommit":"substitute"}')

    def test_replay_requires_exact_accepted_main_and_a_separate_worktree(self):
        gate.check_snapshot_identity(gate.BASELINE, gate.BASELINE_TREE)
        for commit, tree in (('f' * 40, gate.BASELINE_TREE), (gate.BASELINE, '0' * 40)):
            with self.subTest(commit=commit, tree=tree), self.assertRaisesRegex(ValueError, 'Historical replay requires its exact accepted'):
                gate.check_snapshot_identity(commit, tree)
        with self.assertRaisesRegex(ValueError, 'Historical replay requires a separate accepted-main worktree'):
            gate.authenticate_snapshot(gate.ROOT)

    def test_complete_old19_gates_tests_and_old23_route_are_retained(self):
        commands = gate.replay_commands(prior_accepted_snapshot='/accepted384')
        self.assertEqual(commands, [[gate.PREVIOUS_GATE],
                                   [gate.PREVIOUS + '/test_integration.py'],
                                   [gate.PREVIOUS + '/test_verification.py'],
                                   [gate.PREVIOUS_GATE, '--replay-accepted', '/accepted384']])
        for path in (gate.PREVIOUS_GATE, gate.PREVIOUS + '/verify.py',
                     gate.PREVIOUS + '/test_integration.py', gate.PREVIOUS + '/test_verification.py',
                     'docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/verify.py',
                     'docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/test_review.py'):
            self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        with self.assertRaisesRegex(ValueError, 'requires --prior-accepted-snapshot'):
            gate.replay_commands()

    def test_existing_parent_replay_arguments_are_forwarded_without_weakening(self):
        paths = {'accepted-publication-snapshot': '/accepted31',
                 'accepted-main-snapshot': '/accepted22', 'para26-publication-snapshot': '/accepted26',
                 'main-snapshot': '/accepted-main', 'para26-snapshot': '/reviewed26'}
        command, = gate.replay_commands(replay_parent='main', prior_accepted_snapshot='/accepted384', **paths)
        self.assertEqual(command, [gate.PREVIOUS_GATE, '--replay-accepted', '/accepted384', '--replay-parent', 'main',
                                   '--accepted-publication-snapshot', '/accepted31',
                                   '--accepted-main-snapshot', '/accepted22',
                                   '--para26-publication-snapshot', '/accepted26',
                                   '--main-snapshot', '/accepted-main', '--para26-snapshot', '/reviewed26'])
        partial = dict(paths)
        del partial['accepted-main-snapshot']
        with self.assertRaisesRegex(ValueError, 'Historical matrix replay requires accepted31, both publications'):
            gate.replay_commands(replay_parent='main', prior_accepted_snapshot='/accepted384', **partial)
        with self.assertRaisesRegex(ValueError, 'Historical snapshot arguments require an explicit replay mode'):
            gate.replay_commands(prior_accepted_snapshot='/accepted384', **paths)
        publication = {name: '/accepted/' + name for name in gate.SNAPSHOT_ARGUMENTS if name != 'para26-snapshot'}
        command, = gate.replay_commands(publication_checks=True, prior_accepted_snapshot='/accepted384', **publication)
        self.assertEqual(command[:4], [gate.PREVIOUS_GATE, '--replay-accepted', '/accepted384', '--publication-checks'])
        self.assertEqual(command[4::2], ['--' + name for name in gate.SNAPSHOT_ARGUMENTS if name != 'para26-snapshot'])
        with self.assertRaisesRegex(ValueError, 'Publication checks require the accepted31 publication and exactly seven'):
            gate.replay_commands(publication_checks=True, prior_accepted_snapshot='/accepted384', **paths)

    def test_distinct_old_and_new_snapshot_paths_are_required_before_execution(self):
        with patch.object(gate, 'verify') as verify, patch.object(gate, 'authenticate_snapshot') as authenticate:
            with self.assertRaisesRegex(ValueError, 'publication worktrees must be distinct'):
                gate.replay_accepted('/accepted363', prior_accepted_snapshot='/accepted363')
            verify.assert_not_called()
            authenticate.assert_not_called()

    def test_workflow_keeps_native_job_and_all_unrelated_prior_commands(self):
        workflow = gate.expected_workflow().decode()
        old = gate.original(gate.WORKFLOW).decode()
        self.assertEqual(workflow.count('accepted=' + gate.BASELINE), 2)
        self.assertEqual(workflow.count('--replay-accepted "$RUNNER_TEMP/accepted-para19-publication"'), 3)
        self.assertEqual(workflow.count('--prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'), 3)
        self.assertEqual(workflow.count('--accepted-publication-snapshot'), old.count('--accepted-publication-snapshot'))
        self.assertEqual(workflow.count('--para26-publication-snapshot'), old.count('--para26-publication-snapshot'))
        self.assertIn('parent: [main, para26]', workflow)
        adapter = gate.retained_module('para18_test_workflow', gate.MAIN26 + '/verify_integration.py')
        self.assertEqual(adapter.workflow_jobs(workflow.encode())['reader-taps'],
                         adapter.workflow_jobs(old.encode())['reader-taps'])
        before = [line for line in old.splitlines() if 'python3 ' in line and gate.PREVIOUS not in line]
        after = [line for line in workflow.splitlines() if 'python3 ' in line and gate.DIRECTORY not in line]
        self.assertEqual(before, after)

    def test_complete_historical_route_cannot_be_omitted(self):
        raw = gate.expected_workflow()
        gate.verify_workflow(raw)
        line = (f'          python3 {gate.DIRECTORY}/integration.py'
                ' --replay-accepted "$RUNNER_TEMP/accepted-para19-publication"'
                ' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"\n').encode()
        self.assertEqual(raw.count(line), 1)
        with self.assertRaisesRegex(ValueError, 'Workflow differs beyond the exact accepted-publication replay route'):
            gate.verify_workflow(raw.replace(line, b''))

    def test_unrelated_accepted_native_procedures_cannot_be_removed_or_rewritten(self):
        helper = gate.retained_module('para18_native_inventory_mutation', gate.HELPER)
        raw = gate.original(gate.NATIVE)
        methods, _ = helper.native_methods(raw)
        self.assertEqual(len(methods), 257)
        self.assertEqual(gate.PERMITTED_NATIVE_MIGRATIONS,
                         {'juzEighteenReviewedClausesKeepTheirBoundariesAndNotes',
                          'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds'})
        name = 'juzTwentyThreeFreshRereadWordCardsAtBothWidths'
        body = methods[name].encode()
        changes = ((raw.replace(body, b'', 1), 'An accepted native reader test was removed'),
                   (raw.replace(body, body + b' ', 1).replace(body, body.replace(b'{', b'{ ', 1), 1),
                    'An unrelated accepted native test body changed'),
                   (raw.replace(body, b'@Ignore\n    ' + body, 1), 'Native reader procedures must remain enabled'))
        for changed, error in changes:
            def source(root, path, mode=None):
                return changed if path == gate.NATIVE else gate.original(path)
            with self.subTest(error=error), patch.object(gate, 'safe_bytes', side_effect=source), self.assertRaisesRegex(ValueError, error):
                gate.verify_test_inventory(helper)


if __name__ == '__main__':
    unittest.main()
