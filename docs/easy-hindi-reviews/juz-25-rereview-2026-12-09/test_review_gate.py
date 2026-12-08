#!/usr/bin/env python3
"""Negative controls for the exact Para 25 selections and publication scope."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import py_compile
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


review = module('fresh_para25_gate', 'verify_review.py')
publication = module('fresh_para25_publication', 'prior_review.py')


class FreshReviewGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_layers = review.previous.read_layers(review.ROOT)

    def layers(self):
        return copy.deepcopy(self.original_layers)

    def test_reviewed_sources_and_all_existing_oracles_pass(self):
        report = review.verify()
        self.assertEqual(report['changedAyahs'], 37)
        self.assertEqual(report['changedHindiParagraphs'], 13)
        self.assertEqual(report['coverage']['bodyWords'], 2668)
        self.assertEqual(report['coverage']['totalLocalHindiTargets'], 5738)
        self.assertEqual(report['coverage']['neutralHindiTargets'], 0)

    def test_people_cannot_move_back_to_power_in_43_8(self):
        layers = self.layers()
        for layer in ('source', 'runtime'):
            for clause in layers[layer]['43:8']['clauses']:
                for part in clause['hindi']:
                    if 'लोगों को' in part[1]:
                        part[0] = 4
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection 43:8'):
            review.verify_fresh_cases(layers)

    def test_shared_case_marker_does_not_select_neighbor_noun(self):
        layers = self.layers()
        for layer in ('source', 'runtime'):
            for clause in layers[layer]['44:7']['clauses']:
                for part in clause['hindi']:
                    if part[1].strip() == 'और ज़मीन':
                        part.append([2])
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection 44:7'):
            review.verify_fresh_cases(layers)

    def test_both_verbs_keep_the_shared_subject_in_45_24(self):
        layers = self.layers()
        for layer in ('source', 'runtime'):
            for clause in layers[layer]['45:24']['clauses']:
                for part in clause['hindi']:
                    if part[1].strip() == 'हम':
                        del part[2:]
        with self.assertRaisesRegex(ValueError, 'Exact Hindi selection 45:24 w8'):
            review.verify_fresh_cases(layers)

    def test_reverse_primary_is_checked_independently_of_shared_owners(self):
        layers = self.layers()
        for layer in ('source', 'runtime'):
            for clause in layers[layer]['45:22']['clauses']:
                for part in clause['hindi']:
                    if part[1].strip() == 'को' and part[0] == 4:
                        part[0], part[2] = 3, [4]
        with self.assertRaisesRegex(ValueError, 'Exact primary owner 45:22'):
            review.verify_fresh_cases(layers)

    def test_unowned_meaningful_hindi_is_rejected(self):
        layers = self.layers()
        row = layers['runtime']['42:1']
        row['clauses'][0]['hindi'][0][0] = 0
        with self.assertRaisesRegex(ValueError, 'no visible Hindi|Unlinked meaningful Hindi'):
            review.previous.verify_oracles(layers, review.ROOT)

    def test_matching_stale_outputs_cannot_replace_the_source_rebuild(self):
        layers = self.layers()
        for layer in ('runtime', 'expanded'):
            layers[layer]['42:2']['teacherSummary'] = 'Unreviewed stale sentence'
        with self.assertRaisesRegex(ValueError, 'Stale expanded row 42:2'):
            review.previous.verify_oracles(layers, review.ROOT)

    def test_reviewed_full_paragraph_cannot_silently_change(self):
        layers = self.layers()
        layers['expanded']['43:43']['fullAyahEasy'] = 'A generic message without revelation'
        with self.assertRaisesRegex(ValueError, 'complete Hindi paragraph differs: 43:43'):
            review.verify_fresh_cases(layers)

    def test_para_24_row_in_shared_surah_cannot_change(self):
        original_read = review.read

        def changed_read(path):
            result = original_read(path)
            if str(path).endswith('source-vault/easy-hindi/surah-041.json'):
                result[0]['teacherSummary'] += ' Unreviewed'
            return result

        with patch.object(review, 'read', changed_read):
            with self.assertRaisesRegex(ValueError, 'Unreviewed changed ayah: 41:1'):
                review.verify_content_scope(self.original_layers)

    def test_before_and_after_rows_bind_the_saved_edit(self):
        original_read = review.read

        def changed_read(path):
            result = original_read(path)
            if path.name == 'changes.json':
                result['changes'][0]['after']['teacherSummary'] += ' Unreviewed'
            return result

        with patch.object(review, 'read', changed_read):
            with self.assertRaisesRegex(ValueError, 'no longer matches the reviewed edit'):
                review.verify_content_scope(self.original_layers)

    def test_unlisted_publication_file_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para25-extra-') as directory:
            root = Path(directory)
            (root / 'unreviewed.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'Unlisted publication input'):
                publication.verify_extra_paths(root, set())

    def test_redirected_publication_input_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para25-link-') as directory:
            root = Path(directory)
            (root / 'source.json').write_text('{}')
            (root / 'alias.json').symlink_to(root / 'source.json')
            with self.assertRaisesRegex(ValueError, 'Redirected extra input'):
                publication.verify_extra_paths(root, {'source.json', 'alias.json'})

    def test_historical_command_arguments_cannot_be_weakened(self):
        original = publication.original(publication.WORKFLOW)
        changed = original.replace(b'--snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"',
                                   b'--skip-review', 1)
        with self.assertRaisesRegex(ValueError, 'Accepted command or arguments differ'):
            publication.verify_command_inventory(changed)

    def test_no_other_live_gate_can_move_or_disappear(self):
        actual = publication.safe_bytes(publication.ROOT, publication.WORKFLOW)
        publication.verify_workflow(actual)
        changed = actual.replace(b'python3 tools/test_easy_hindi_validation.py',
                                 b'true # removed validation')
        self.assertNotEqual(actual, changed)
        with self.assertRaisesRegex(ValueError, 'Workflow changed beyond'):
            publication.verify_workflow(changed)

    def test_authenticated_python_source_cannot_be_shadowed_by_stale_bytecode(self):
        with tempfile.TemporaryDirectory(prefix='para25-bytecode-') as directory:
            source = Path(directory) / 'cache_probe.py'
            source.write_text("answer = 'CACHED'\n")
            stamp = source.stat()
            py_compile.compile(str(source), doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
            source.write_text("answer = 'SOURCE'\n")
            os.utime(source, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))

            def load_probe():
                spec = importlib.util.spec_from_file_location('para25_cache_probe', source)
                result = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(result)
                return result.answer

            self.assertEqual(load_probe(), 'CACHED')
            with publication.isolated_python_cache():
                self.assertEqual(load_probe(), 'SOURCE')


if __name__ == '__main__':
    unittest.main(verbosity=2)
