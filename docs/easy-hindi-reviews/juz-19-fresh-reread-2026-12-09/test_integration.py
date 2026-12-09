#!/usr/bin/env python3
"""Regression controls for Para 19's narrow successor and historical replay."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para19_integration_controls', HERE / 'integration.py')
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

    def test_fixed_accepted_main_tree_is_available(self):
        entries = gate.baseline_entries()
        self.assertTrue(gate.ALLOWED_SUCCESSORS <= entries.keys())
        self.assertEqual(gate.git('rev-parse', gate.BASELINE + '^{tree}').decode().strip(), gate.BASELINE_TREE)
        self.assertIn(gate.PARA22 + '/test_review.py', entries)

    def test_only_the_reviewed_rows_can_change_inside_shared_surahs(self):
        for path, number in (('source-vault/easy-hindi/surah-025.json', 20),
                             ('source-vault/easy-hindi/surah-027.json', 56)):
            before = gate.read_json(gate.original(path))
            after = copy.deepcopy(before)
            after[number - 1]['teacherSummary'] += ' बदला हुआ पड़ोसी पारा'
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'A row outside Para 19 changed'):
                gate.check_scoped_rows(before, after, path)

    def test_generated_neighbouring_rows_are_independently_protected(self):
        for path in ('app/src/main/assets/easy-hindi/027.json', 'data/easy-hindi/027.json'):
            before = gate.read_json(gate.original(path))
            after = copy.deepcopy(before)
            row = after['verses']['56'] if path.startswith('app/') else after[55]
            row['teacherSummary'] += ' बदली हुई पड़ोसी आयत'
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'A row outside Para 19 changed'):
                gate.check_scoped_rows(before, after, path)

    def test_removed_or_duplicated_ayah_is_rejected(self):
        path = 'source-vault/easy-hindi/surah-026.json'
        before = gate.read_json(gate.original(path))
        with self.assertRaisesRegex(ValueError, 'Ayah inventory changed'):
            gate.check_scoped_rows(before, before[:-1], path)
        with self.assertRaisesRegex(ValueError, 'Duplicate ayah'):
            gate.check_scoped_rows(before, before + before[:1], path)

    def test_preserved_files_cannot_be_changed_or_blanket_exempted(self):
        path = gate.PREVIOUS_GATE
        raw = gate.original(path)
        gate.check_publication_file(path, raw, gate.blob(raw), self.receipt['successors'])
        with self.assertRaisesRegex(ValueError, 'Preserved accepted input changed'):
            gate.check_publication_file(path, raw + b'\n', gate.blob(raw), self.receipt['successors'])
        receipt = copy.deepcopy(self.receipt)
        receipt['successors'][path] = {'beforeSha256': gate.sha(raw),
                                      'afterSha256': gate.sha(raw + b'\n'),
                                      'reason': 'Attempted exemption for an old gate.'}
        with self.assertRaisesRegex(ValueError, 'Exact reviewed successor inventory differs'):
            self.validate(receipt)

    def test_stale_runtime_is_rejected_even_if_its_rows_have_the_same_scope(self):
        path = 'app/src/main/assets/easy-hindi/025.json'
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

    def test_receipt_authenticates_the_control_code_and_exact_predecessor(self):
        self.validate(self.receipt)
        altered = copy.deepcopy(self.receipt)
        altered['successors'][gate.NATIVE]['beforeSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Exact accepted predecessor differs'):
            self.validate(altered)
        with self.assertRaisesRegex(ValueError, 'Integration control changed outside its seal'):
            self.validate(self.receipt, self.control + b'\n# unreviewed control edit\n')

    def test_new_review_inventory_cannot_escape_or_overwrite_accepted_files(self):
        for path in ('docs/easy-hindi-reviews/unreviewed-helper.py', gate.PARA22 + '/test_review.py'):
            altered = copy.deepcopy(self.receipt)
            altered['addedFiles'][path] = '2' * 64
            with self.subTest(path=path), self.assertRaisesRegex(
                    ValueError, 'New review evidence overwrites or escapes its directory'):
                self.validate(altered)
        altered = copy.deepcopy(self.receipt)
        del altered['addedFiles'][gate.DIRECTORY + '/verify.py']
        with self.assertRaisesRegex(ValueError, 'Complete new review inventory is required'):
            self.validate(altered)

    def test_unsafe_or_redirected_publication_inputs_are_rejected(self):
        for path in ('../outside', '/outside', 'a/../outside', './outside'):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Unsafe publication path'):
                gate.safe_relative(path)
        with tempfile.TemporaryDirectory(prefix='para19-redirected-input-') as directory:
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
            with self.subTest(commit=commit, tree=tree), self.assertRaisesRegex(
                    ValueError, 'Historical replay requires its exact accepted'):
                gate.check_snapshot_identity(commit, tree)
        with self.assertRaisesRegex(ValueError, 'Historical replay requires a separate accepted-main worktree'):
            gate.authenticate_snapshot(gate.ROOT)

    def test_accepted_gate_and_its_para23_and_para22_tests_remain_unmodified(self):
        self.assertEqual(gate.replay_commands(), [[gate.PREVIOUS_GATE], [gate.PREVIOUS + '/test_review.py']])
        for path in (gate.PREVIOUS_GATE, gate.PREVIOUS + '/test_review.py',
                     gate.PARA22 + '/verify.py', gate.PARA22 + '/test_review.py'):
            self.assertEqual(gate.safe_bytes(gate.ROOT, path), gate.original(path))
        prior = gate.retained_module('para19_test_accepted_publication', gate.PREVIOUS_GATE)
        self.assertEqual(prior.BASELINE, '31aaaede180cda2b1ee81ca315a44479f3475b68')
        older = gate.retained_module('para19_test_accepted24_publication', gate.ACCEPTED24 + '/verify_integration.py')
        self.assertIn("(main22, [ACCEPTED + '/test_review.py'])", gate.original(gate.ACCEPTED24 + '/verify_integration.py').decode())
        self.assertEqual(older.MAIN, 'c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e')

    def test_existing_parent_replay_arguments_are_forwarded_without_weakening(self):
        paths = {'accepted-publication-snapshot': '/accepted31',
                 'accepted-main-snapshot': '/accepted22', 'para26-publication-snapshot': '/accepted26',
                 'main-snapshot': '/accepted-main', 'para26-snapshot': '/reviewed26'}
        command, = gate.replay_commands(replay_parent='main', **paths)
        self.assertEqual(command, [gate.PREVIOUS_GATE, '--replay-parent', 'main',
                                   '--accepted-publication-snapshot', '/accepted31',
                                   '--accepted-main-snapshot', '/accepted22',
                                   '--para26-publication-snapshot', '/accepted26',
                                   '--main-snapshot', '/accepted-main', '--para26-snapshot', '/reviewed26'])
        partial = dict(paths)
        del partial['accepted-main-snapshot']
        with self.assertRaisesRegex(ValueError, 'Historical matrix replay requires accepted31, both publications'):
            gate.replay_commands(replay_parent='main', **partial)
        with self.assertRaisesRegex(ValueError, 'Historical snapshot arguments require an explicit replay mode'):
            gate.replay_commands(**paths)
        publication = {name: '/accepted/' + name for name in gate.SNAPSHOT_ARGUMENTS if name != 'para26-snapshot'}
        command, = gate.replay_commands(publication_checks=True, **publication)
        self.assertEqual(command[:2], [gate.PREVIOUS_GATE, '--publication-checks'])
        self.assertEqual(command[2::2], ['--' + name for name in gate.SNAPSHOT_ARGUMENTS if name != 'para26-snapshot'])
        with self.assertRaisesRegex(ValueError, 'Publication checks require the accepted31 publication and exactly seven'):
            gate.replay_commands(publication_checks=True, **paths)

    def test_workflow_keeps_the_native_job_and_all_prior_semantic_suites(self):
        workflow = gate.expected_workflow().decode()
        old = gate.original(gate.WORKFLOW).decode()
        self.assertEqual(workflow.count('accepted=' + gate.BASELINE), 2)
        self.assertEqual(workflow.count('--replay-accepted "$RUNNER_TEMP/accepted-para23-publication"'), 3)
        self.assertEqual(workflow.count('--accepted-publication-snapshot "$RUNNER_TEMP/accepted-para24-main22-publication"'), 2)
        self.assertEqual(workflow.count('--para26-publication-snapshot'), old.count('--para26-publication-snapshot'))
        self.assertIn('parent: [main, para26]', workflow)
        adapter = gate.retained_module('para19_test_workflow', gate.MAIN26 + '/verify_integration.py')
        self.assertEqual(adapter.workflow_jobs(workflow.encode())['reader-taps'],
                         adapter.workflow_jobs(old.encode())['reader-taps'])
        for directory in ('juz-26-deep-review-2026-12-09', 'juz-28-deep-review-2026-12-08',
                          'juz-28-followup-2026-12-08', 'juz-29-line-review-2026-12-08'):
            before = [line for line in old.splitlines() if 'python3 ' in line and directory in line]
            after = [line for line in workflow.splitlines() if 'python3 ' in line and directory in line]
            self.assertEqual(before, after)

    def test_only_the_exact_gour_kiya_reverse_split_can_increase_the_inherited_inventory(self):
        inherited = gate.read_json(gate.original('docs/easy-hindi-reviews/juz-17-20-literal-cases.json'))
        contract = gate.read_json((HERE / 'native-fixture-transitions.json').read_bytes())
        self.assertEqual(gate.historical_reverse_count(inherited, contract), 747)
        altered = copy.deepcopy(contract)
        split = next(item for item in altered['transitions'] if item['index'] == 597)
        split['after']['reverse'][0]['text'] = 'ग़ौर नहीं'
        with self.assertRaisesRegex(ValueError, 'reverse split differs from its exact lexical targets'):
            gate.historical_reverse_count(inherited, altered)
        altered = copy.deepcopy(contract)
        other = next(item for item in altered['transitions'] if item['index'] != 597)
        other['after'].setdefault('reverse', []).append({'anchor': 'unreviewed', 'text': 'unreviewed', 'word': 1})
        with self.assertRaisesRegex(ValueError, 'An unrelated inherited reverse assertion was added or removed'):
            gate.historical_reverse_count(inherited, altered)


    def test_incoming_para23_packs_cannot_be_changed_or_added_to_successor_exemptions(self):
        for surah in (36, 37, 38, 39):
            paths = (f'source-vault/easy-hindi/surah-{surah:03}.json',
                     f'app/src/main/assets/easy-hindi/{surah:03}.json',
                     f'data/easy-hindi/{surah:03}.json')
            for path in paths:
                raw = gate.original(path)
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Preserved accepted input changed'):
                    gate.check_publication_file(path, raw + b'\n', gate.blob(raw), self.receipt['successors'])
                altered = copy.deepcopy(self.receipt)
                altered['successors'][path] = {'beforeSha256': gate.sha(raw),
                                              'afterSha256': gate.sha(raw + b'\n'),
                                              'reason': 'Unapproved incoming Para23 replacement.'}
                with self.subTest(exemption=path), self.assertRaisesRegex(
                        ValueError, 'Exact reviewed successor inventory differs'):
                    self.validate(altered)

    def test_incoming_para23_original_semantic_successor_controls_remain_live(self):
        prior = gate.retained_module('para19_incoming_semantic_mutation', gate.PREVIOUS_GATE)
        receipt = prior.reviewed_inputs(gate.ROOT)
        before = prior.read_json(prior.original('source-vault/easy-hindi/surah-037.json'))
        after = gate.read_json(gate.original('source-vault/easy-hindi/surah-037.json'))
        prior.check_source_transition(before, after, receipt['sourceTransitions'])
        changed = copy.deepcopy(after)
        changed[59]['fullAyahEasy'] += ' नहीं'
        with self.assertRaisesRegex(ValueError, 'Reviewed source successor differs: 37:60'):
            prior.check_source_transition(before, changed, receipt['sourceTransitions'])

    def test_incoming_para23_native_procedures_cannot_be_removed_or_rewritten(self):
        helper = gate.retained_module('para19_native_union_mutation', gate.HELPER)
        raw = gate.original(gate.NATIVE)
        methods, _ = helper.native_methods(raw)
        name = 'juzTwentyThreeFreshRereadWordCardsAtBothWidths'
        self.assertIn(name, methods)
        body = methods[name].encode()
        for changed, error in ((raw.replace(body, b'', 1), 'An accepted native reader test was removed'),
                               (raw.replace(body, body.replace(b', 23, 23)', b', 22, 23)', 1), 1),
                                'An unrelated accepted native test body changed')):
            self.assertTrue(changed != raw, 'Mutation must alter the accepted native procedure')
            def source(root, path, mode=None):
                return changed if path == gate.NATIVE else gate.original(path)
            with self.subTest(error=error), patch.object(gate, 'safe_bytes', side_effect=source), self.assertRaisesRegex(
                    ValueError, error):
                gate.verify_test_inventory(helper)

    def test_incoming_para23_complete_historical_route_cannot_be_omitted(self):
        raw = gate.expected_workflow()
        gate.verify_workflow(raw)
        line = (f'          python3 {gate.DIRECTORY}/integration.py'
                ' --replay-accepted "$RUNNER_TEMP/accepted-para23-publication"\n').encode()
        self.assertEqual(raw.count(line), 1)
        with self.assertRaisesRegex(ValueError, 'Workflow differs beyond the exact accepted-publication replay route'):
            gate.verify_workflow(raw.replace(line, b''))
        old_parents_only = {name: '/accepted/' + name for name in gate.SNAPSHOT_ARGUMENTS
                            if name not in ('accepted-publication-snapshot', 'para26-snapshot')}
        with self.assertRaisesRegex(ValueError, 'Publication checks require the accepted31 publication'):
            gate.replay_commands(publication_checks=True, **old_parents_only)


if __name__ == '__main__':
    unittest.main()
