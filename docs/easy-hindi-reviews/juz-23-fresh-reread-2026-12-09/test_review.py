#!/usr/bin/env python3
"""Concrete failure controls for the scoped Para23 publication successor."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('para23_publication_controls', HERE / 'verify.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = {s: gate.read_json(gate.original(f'source-vault/easy-hindi/surah-{s:03}.json'))
                      for s in gate.SURAHS}
        cls.after = {s: gate.read_json(gate.safe_bytes(gate.ROOT, f'source-vault/easy-hindi/surah-{s:03}.json'))
                     for s in gate.SURAHS}
        changes = gate.read_json((HERE / 'changes.json').read_bytes())
        cls.transitions = {row['ref']: {'beforeSha256': row['sourceRowBeforeSha256'],
                                        'afterSha256': row['sourceRowAfterSha256']}
                           for row in changes['changes']}
        cls.layers = gate.compile_scope()
        cls.builder = gate.module('para23_control_builder', gate.ROOT / gate.BUILDER)
        cls.canonical = cls.builder.canonical_words(gate.ROOT)
        cls.helper = gate.module('para23_control_publication_utilities', gate.ROOT / gate.HELPER)

    def test_reviewed_successors_keep_complete357_ayah_identity(self):
        changed = set()
        for surah in gate.SURAHS:
            changed |= gate.check_source_transition(self.before[surah], self.after[surah], self.transitions)
        self.assertEqual(set(self.transitions), changed)
        self.assertEqual(357, len(self.layers['source']))
        self.assertEqual(2628, sum(len(self.canonical[ref]) for ref in gate.REFS))
        gate.verify_identities(self.layers, self.canonical)

    def test_both_shared_surah_boundaries_reject_unreviewed_source_edits(self):
        for surah, number in ((36, 27), (39, 32), (39, 42)):
            after = copy.deepcopy(self.after[surah])
            after[number - 1]['teacherSummary'] += ' अनपढ़ा परिवर्तन'
            with self.subTest(ref=f'{surah}:{number}'), self.assertRaisesRegex(
                    ValueError, f'Unreviewed source ayah change: {surah}:{number}'):
                gate.check_source_transition(self.before[surah], after, self.transitions)

    def test_an_unlisted_in_scope_change_is_not_authorized_by_the_juz_range(self):
        after = copy.deepcopy(self.after[36])
        self.assertNotIn('36:28', self.transitions)
        after[27]['teacherSummary'] += ' नया दावा'
        with self.assertRaisesRegex(ValueError, 'Unreviewed source ayah change: 36:28'):
            gate.check_source_transition(self.before[36], after, self.transitions)

    def test_a_revised_row_must_match_its_independently_reviewed_successor(self):
        after = copy.deepcopy(self.after[37])
        after[59]['fullAyahEasy'] = after[59]['fullAyahEasy'].replace('यही', 'यही नहीं')
        with self.assertRaisesRegex(ValueError, 'Reviewed source successor differs: 37:60'):
            gate.check_source_transition(self.before[37], after, self.transitions)

    def test_reordered_or_missing_source_rows_are_rejected(self):
        for after in (self.after[37][1:], list(reversed(self.after[37]))):
            with self.assertRaisesRegex(ValueError, 'Source row inventory changed'):
                gate.check_source_transition(self.before[37], after, self.transitions)

    def test_concurrent_para24_successors_remain_exact_in_both_generated_layers(self):
        for path in ('data/easy-hindi/039.json', 'app/src/main/assets/easy-hindi/039.json'):
            _, before = gate.layer_rows(gate.original(path), path)
            _, after = gate.layer_rows(gate.safe_bytes(gate.ROOT, path), path)
            gate.check_preserved_rows(before, after, set(self.transitions), path)
            forged = copy.deepcopy(after)
            forged['39:42']['teacherSummary'] += ' बदला हुआ अर्थ'
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Unreviewed layer row changed: .*39:42'):
                gate.check_preserved_rows(before, forged, set(self.transitions), path)

    def test_same_length_arabic_substitution_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['expanded']['37:1']['clauses'][0]['arTokens'][0]['text'] = 'نص'
        with self.assertRaisesRegex(ValueError, 'Canonical Arabic identity differs: 37:1'):
            gate.verify_identities(layers, self.canonical)

    def test_stale_predecessor_runtime_cannot_masquerade_as_a_rebuild(self):
        path = 'app/src/main/assets/easy-hindi/037.json'
        current = gate.safe_bytes(gate.ROOT, path)
        self.assertNotEqual(gate.original(path), current)
        gate.check_compiled_bytes(path, current, current)
        with self.assertRaisesRegex(ValueError, 'Stale generated content'):
            gate.check_compiled_bytes(path, gate.original(path), current)

    def test_rehashed_candidate_receipt_cannot_change_the_manual_seal(self):
        with tempfile.TemporaryDirectory(prefix='para23-forged-receipt-') as directory:
            target = Path(directory) / gate.DIRECTORY / 'reviewed-inputs.json'
            target.parent.mkdir(parents=True)
            target.write_text('{"schemaVersion":1,"sourceTransitions":{"37:60":{"afterSha256":"forged"}}}')
            with self.assertRaisesRegex(ValueError, 'Final independently reviewed input seal differs'):
                gate.reviewed_inputs(Path(directory))

    def test_an_existing_native_test_cannot_be_removed_even_with_a_new_file_hash(self):
        raw = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        before, _ = self.helper.native_methods(gate.original(gate.NATIVE))
        name = 'productionTapsForEveryJuzTwentyThreeWord'
        self.assertIn(name, before)
        changed = raw.replace(before[name].encode(), b'', 1)
        receipt = {'nativeSourceSha256': gate.sha(changed)}
        with patch.object(gate, 'safe_bytes', return_value=changed), self.assertRaisesRegex(
                ValueError, 'Native method inventory differs'):
            gate.verify_native(self.helper, receipt)

    def test_existing_python_case_bodies_cannot_be_replaced_by_a_rehashed_adapter(self):
        native = gate.safe_bytes(gate.ROOT, gate.NATIVE)
        python = gate.safe_bytes(gate.ROOT, gate.PYTHON_TESTS)
        methods, _ = self.helper.python_tests(gate.original(gate.PYTHON_TESTS))
        body = next(iter(methods.values()))
        changed = python.replace(body.encode(), body.replace('def test_', 'def removed_test_', 1).encode(), 1)
        self.assertNotEqual(python, changed)
        receipt = {'nativeSourceSha256': gate.sha(native), 'pythonTestsSha256': gate.sha(changed)}
        actual_safe_bytes = gate.safe_bytes
        def source(root, path, mode=None):
            return changed if path == gate.PYTHON_TESTS else actual_safe_bytes(root, path, mode)
        with patch.object(gate, 'safe_bytes', side_effect=source), self.assertRaisesRegex(
                ValueError, 'An accepted Python test was removed or changed'):
            gate.verify_native(self.helper, receipt)

    def test_historical_routing_preserves_every_existing_parent_argument(self):
        workflow = gate.safe_bytes(gate.ROOT, gate.WORKFLOW)
        self.assertEqual(workflow, gate.expected_workflow())
        text = workflow.decode()
        self.assertEqual(2, text.count('--accepted-publication-snapshot "$RUNNER_TEMP/accepted-para24-main22-publication"'))
        self.assertEqual(2, text.count('accepted=' + gate.BASELINE))
        self.assertIn('--replay-parent "${{ matrix.parent }}"', text)
        self.assertIn('parent: [main, para26]', text)
        prior = gate.original(gate.WORKFLOW).decode()
        arguments = ('--accepted-main-snapshot', '--para24-snapshot', '--para26-publication-snapshot',
                     '--previous-para24-snapshot', '--main-snapshot', '--followup-snapshot', '--accepted-snapshot',
                     '--para26-snapshot')
        for argument in arguments:
            self.assertEqual(prior.count(argument), text.count(argument), argument)
        old = f'python3 {gate.PREVIOUS}/verify_integration.py'
        self.assertNotIn(old, text)
        self.assertIn(f'python3 {gate.DIRECTORY}/test_review.py', text)

    def test_another_commit_cannot_be_used_as_the_accepted_publication(self):
        with tempfile.TemporaryDirectory(prefix='para23-wrong-snapshot-') as directory:
            path = Path(directory).resolve()
            def fake_git(*args, root=gate.ROOT):
                if args == ('rev-parse', '--show-toplevel'):
                    return (str(path) + '\n').encode()
                if args == ('rev-parse', 'HEAD'):
                    return (gate.READING_BASELINE + '\n').encode()
                self.fail('Wrong publication should fail before accessing any tracked blobs')
            with patch.object(gate, 'git', side_effect=fake_git), self.assertRaisesRegex(
                    ValueError, 'Historical replay requires exact31aaaed publication'):
                gate.authenticate_snapshot(path)

    def test_untracked_python_module_cannot_shadow_an_exact_historical_gate(self):
        with tempfile.TemporaryDirectory(prefix='para23-shadowed-snapshot-') as directory:
            path = Path(directory).resolve()
            accepted = b'accepted historical text\n'
            (path / 'README.md').write_bytes(accepted)
            (path / 'hashlib.py').write_text('raise RuntimeError("unreviewed import")\n')
            def fake_git(*args, root=gate.ROOT):
                if args == ('rev-parse', '--show-toplevel'):
                    return (str(path) + '\n').encode()
                if args == ('rev-parse', 'HEAD'):
                    return (gate.BASELINE + '\n').encode()
                self.fail('Unexpected Git command during isolated snapshot check')
            # Cache the authenticated helper before mocking this one worktree's Git calls.
            gate.original(gate.HELPER)
            with patch.object(gate, 'git', side_effect=fake_git), patch.object(
                    gate, 'baseline_entries', return_value={'README.md': ('100644', gate.blob(accepted))}), self.assertRaisesRegex(
                    ValueError, 'Unexpected publication input: hashlib.py'):
                gate.authenticate_snapshot(path)

    def test_duplicate_json_keys_cannot_hide_an_owner_or_receipt_value(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key: word'):
            gate.read_json('{"word":2,"word":3}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
