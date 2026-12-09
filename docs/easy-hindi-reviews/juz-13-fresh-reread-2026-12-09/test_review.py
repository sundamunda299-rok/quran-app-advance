#!/usr/bin/env python3
"""Regression controls for the fresh semantic fixes and preservation boundary."""
import copy
import json
from pathlib import Path
import shlex
import unittest
from unittest.mock import patch

import integration
import verify as review


class SemanticControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.layers = review.layers()
        cls.cases = review.fixtures()

    def check(self, layers):
        return review.verify_layers(layers, self.cases, self.old)

    def test_current_full_scope(self):
        result = review.verify()
        self.assertEqual(result['ayahs'], 154)
        self.assertEqual(result['arabicBodyWords'], 2614)
        self.assertEqual(result['freshReadings'], 308)

    def test_huwa_cannot_reclaim_predicate_copula(self):
        changed = copy.deepcopy(self.layers)
        row = changed['source']['13:10']
        for c in row['clauses']:
            for part in c['hindi']:
                if part[1].strip() == 'हो':
                    part[0] = 10
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_pronoun_cannot_lose_shared_subject(self):
        changed = copy.deepcopy(self.layers)
        for c in changed['runtime']['13:10']['clauses']:
            for part in c['hindi']:
                if len(part) == 3 and 10 in part[2]:
                    del part[2]
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_shared_subject_must_not_include_emphasis(self):
        changed = copy.deepcopy(self.layers)
        for c in changed['source']['14:21']['clauses']:
            for part in c['hindi']:
                if part[0] == 8 and part[1].strip() == 'बेशक':
                    part.append([9])
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_relative_and_possessive_cannot_share_jis_again(self):
        changed = copy.deepcopy(self.layers)
        for c in changed['source']['13:43']['clauses']:
            for part in c['hindi']:
                if part[0] == 12 and part[1].strip() == 'जिस':
                    part.append([13])
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_min_cannot_own_lexical_bhar(self):
        changed = copy.deepcopy(self.layers)
        for c in changed['runtime']['13:33']['clauses']:
            for part in c['hindi']:
                if part[1].strip() == 'भर':
                    part[0] = 23
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_unlinked_hindi_letters_are_rejected(self):
        changed = copy.deepcopy(self.layers)
        changed['source']['12:53']['clauses'][0]['hindi'][0][0] = 0
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_runtime_must_not_drop_corrected_note(self):
        changed = copy.deepcopy(self.layers)
        for c in changed['runtime']['12:88']['clauses']:
            for link in c['links']:
                if link[0] == 15:
                    link[3] = 'अगले-पूर्व की क्रिया।'
        with self.assertRaises(ValueError):
            self.check(changed)

    def test_two_reads_must_identify_final_row(self):
        changed = copy.deepcopy(self.layers['source'])
        changed['13:10']['teacherSummary'] += ' बाद का बदलाव।'
        with self.assertRaisesRegex(ValueError, 'after fresh reading'):
            review.verify_readings(changed)

    def test_duplicate_reader_is_not_independent(self):
        original = review.json_file
        def load(root, path):
            value = original(root, path)
            if path.endswith('/reading-ledger.json'):
                value[0]['independentReading'] = value[0]['firstReading']
            return value
        with patch.object(review, 'json_file', side_effect=load):
            with self.assertRaisesRegex(ValueError, 'distinct fresh readers'):
                review.verify_readings(self.layers['source'])

    def test_inherited_fixture_bytes_cannot_change(self):
        original = review.read
        def altered(root, path):
            raw = original(root, path)
            return raw + b' ' if path == review.PRIOR + '/literal-cases.json' else raw
        with patch.object(review, 'read', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Inherited fixture bytes'):
                review.fixtures()

    def test_fixture_migration_needs_exact_predecessor(self):
        original = review.json_file
        def altered(root, path):
            value = original(root, path)
            if path.endswith('/fixture-successors.json'):
                item = next(x for x in value['replacements'] if x['file'] == 'shared-cases.json'
                            and x['before']['ref'] == '13:43')
                item['before']['owners'] = [12, 99]
            return value
        with patch.object(review, 'json_file', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'unique exact predecessor'):
                review.fixtures()


class PublicationControls(unittest.TestCase):
    def altered(self, wanted, transform):
        original = integration.safe_bytes
        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == wanted else raw
        return patch.object(integration, 'safe_bytes', side_effect=read)

    def test_complete_publication(self):
        self.assertEqual(integration.verify()['nativeMethodsRetained'], 281)

    def test_all_accepted_workflow_arguments_reach_previous_gate(self):
        accepted = integration.original(integration.WORKFLOW).decode().splitlines()
        prefix = f'python3 {integration.PREVIOUS}/integration.py'
        tails = [line.strip()[len(prefix):] for line in accepted
                 if line.strip() == prefix or line.strip().startswith(prefix + ' ')]
        self.assertEqual(len(tails), 14)
        snapshot = Path('/tmp/para13-routing-regression-snapshot')
        for tail in tails:
            forwarded = shlex.split(tail)
            with self.subTest(arguments=forwarded):
                with patch.object(integration.sys, 'argv', ['integration.py', '--snapshot', str(snapshot), *forwarded]), \
                     patch.object(integration, 'verify', return_value={'status': 'PASS'}) as live, \
                     patch.object(integration, 'authenticate_snapshot') as authenticate, \
                     patch.object(integration.subprocess, 'run') as replay, \
                     patch('builtins.print'):
                    integration.main()
                self.assertEqual(replay.call_args.args[0], [integration.sys.executable, '-B',
                                 str(snapshot / integration.PREVIOUS / 'integration.py'), *forwarded])
                self.assertEqual(replay.call_args.kwargs['cwd'], snapshot)
                self.assertTrue(replay.call_args.kwargs['check'])
                self.assertEqual(authenticate.call_count, 2)
                authenticate.assert_called_with(snapshot)
                self.assertEqual(live.call_count, 2)

    def test_previous_direct_review_runs_on_accepted_snapshot(self):
        snapshot = Path('/tmp/para13-routing-regression-snapshot')
        with patch.object(integration.sys, 'argv', ['integration.py', '--snapshot', str(snapshot),
                                                   '--accepted-check', 'test_review.py']), \
             patch.object(integration, 'verify', return_value={'status': 'PASS'}), \
             patch.object(integration, 'authenticate_snapshot'), \
             patch.object(integration.subprocess, 'run') as replay, \
             patch('builtins.print'):
            integration.main()
        self.assertEqual(replay.call_args.args[0], [integration.sys.executable, '-B',
                         str(snapshot / integration.PREVIOUS / 'test_review.py')])
        self.assertEqual(replay.call_args.kwargs['cwd'], snapshot)

    def test_outside_para13_file_is_preserved(self):
        receipt = integration.load_contract()
        with self.altered('source-vault/easy-hindi/surah-015.json', lambda raw: raw + b'\n'):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file'):
                integration.verify_files(receipt)

    def test_previous_para12_row_is_preserved(self):
        def changed(raw):
            rows = json.loads(raw)
            rows[51]['teacherSummary'] += ' बदला।'
            return json.dumps(rows, ensure_ascii=False).encode()
        with self.altered('source-vault/easy-hindi/surah-012.json', changed):
            with self.assertRaisesRegex(ValueError, 'Outside-Para13 row'):
                integration.verify_scope()

    def test_published_runtime_cannot_change(self):
        receipt = integration.load_contract()
        with self.altered('app/src/main/assets/easy-hindi/013.json', lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'Reviewed successor changed'):
                integration.verify_files(receipt)

    def test_publication_receipt_cannot_be_rehashed_silently(self):
        with self.altered(integration.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'Publication receipt changed'):
                integration.load_contract()

    def test_snapshot_must_be_separate(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            integration.authenticate_snapshot(integration.ROOT)


if __name__ == '__main__':
    unittest.main()
