#!/usr/bin/env python3
"""Adversarial checks for exact sibling-publication authentication.

Each test pins its private fixture receipt. Production uses the independently
finalized constant in concurrent_upstream, checked by the normal review gate.
"""
import copy
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import concurrent_upstream as publication
import para15_rereview_publication as successor


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class ConcurrentPublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_directory = tempfile.TemporaryDirectory()
        cls.fixture = Path(cls.fixture_directory.name)
        # These tests concern the original sibling publication. Use its exact
        # predecessor bytes after authenticating the pinned rereview archive;
        # the separate successor tests exercise all live rereview mutations.
        from para15_rereview_integration import archive, version_inputs
        predecessors = version_inputs(archive(ROOT), 'baseline')
        paths = set(publication.ORIGINAL_FILES + publication.INTEGRATION_FILES
                    + publication.PARA15_CONTENT + (publication.UPSTREAM_MODULE, publication.ORIGINAL_TRANSITION))
        paths.update(str(publication.DIRECTORY / name) for name in (
            'baseline.json.gz', 'concurrent-upstream.json.gz', 'readings/pre-integration-publication.json.gz'))
        for path in paths:
            destination = cls.fixture / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if path in predecessors:
                destination.write_bytes(predecessors[path])
            else:
                shutil.copyfile(ROOT / path, destination)
        first = json.loads(gzip.decompress((HERE / 'readings/pre-integration-publication.json.gz').read_bytes()))
        upstream = json.loads(gzip.decompress((HERE / 'concurrent-upstream.json.gz').read_bytes()))
        original = json.loads(first['files'][publication.ORIGINAL_TRANSITION])
        receipt = {
            'baseCommit': '23160b24a604aee734f07bf6cd612562a80125a8',
            'firstPara13Head': '30766ca4471fefc100c2faa9134a4fea65959f43',
            'firstPara13Tree': 'd68de9370cbcdbdc2fe189587b62ae774da3a8af',
            'upstreamCommit': 'df9bf2f7464056d071d3d8cd7e30392a1a50b47b',
            'upstreamTree': '976569d0b5c69f5e86f296334c554d041c10afd9',
            'concurrentArchiveSha256': digest((HERE / 'concurrent-upstream.json.gz').read_bytes()),
            'firstPublicationArchiveSha256': digest((HERE / 'readings/pre-integration-publication.json.gz').read_bytes()),
            'originalTransitionSha256': digest(first['files'][publication.ORIGINAL_TRANSITION].encode()),
            'files': {},
        }
        for path in publication.INTEGRATION_FILES:
            before = (digest(first['files'][path].encode()) if path in publication.PARA13_CODE
                      else original['files'][path]['afterSha256'])
            entry = {'beforeSha256': before, 'afterSha256': digest((cls.fixture / path).read_bytes())}
            if path in publication.SHARED_FILES:
                entry['upstreamSha256'] = digest(upstream['files'][path].encode())
            receipt['files'][path] = entry
        raw = encoded(receipt)
        (cls.fixture / publication.DIRECTORY / 'integration-publication.json').write_bytes(raw)
        cls.fixture_pin = digest(raw)

    @classmethod
    def tearDownClass(cls):
        cls.fixture_directory.cleanup()

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.repo = Path(self.directory.name)
        shutil.copytree(self.fixture, self.repo, dirs_exist_ok=True)
        self.pin = self.fixture_pin

    def verify(self):
        with patch.object(publication, 'INTEGRATION_SHA256', self.pin):
            return publication._verified_original_publication(self.repo)

    def change_receipt(self, change, repin=False):
        path = self.repo / publication.DIRECTORY / 'integration-publication.json'
        receipt = json.loads(path.read_bytes())
        change(receipt)
        raw = encoded(receipt)
        path.write_bytes(raw)
        if repin:
            self.pin = digest(raw)

    def append(self, path):
        target = self.repo / path
        target.write_bytes(target.read_bytes() + b'\n')

    def test_exact_sibling_publications_succeed(self):
        result = self.verify()
        self.assertEqual({'content', 'integration'}, set(result))
        self.assertEqual(6, len(result['content']))
        self.assertEqual(10, len(result['integration']))
        self.assertEqual(7, sum('upstreamSha256' in entry for entry in result['integration'].values()))
        self.assertNotIn('source-vault/easy-hindi/surah-012.json', result['integration'])

    def test_unrelated_path_cannot_be_added_even_to_a_repinned_receipt(self):
        self.change_receipt(lambda r: r['files'].update({'unrelated.json': {
            'beforeSha256': '0' * 64, 'afterSha256': '0' * 64}}), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact integration publication paths'):
            self.verify()

    def test_mismatched_predecessor_is_rejected_for_both_kinds(self):
        for path in (publication.WORKFLOW, publication.PARA13_CODE[0]):
            with self.subTest(path=path):
                self.change_receipt(lambda r: r['files'][path].update(beforeSha256='0' * 64), repin=True)
                with self.assertRaisesRegex(ValueError, 'Exact integration predecessor'):
                    self.verify()
                shutil.copyfile(self.fixture / publication.DIRECTORY / 'integration-publication.json',
                                self.repo / publication.DIRECTORY / 'integration-publication.json')
                self.pin = self.fixture_pin

    def test_wrong_upstream_hash_is_rejected(self):
        self.change_receipt(lambda r: r['files'][publication.SHARED_FILES[0]].update(upstreamSha256='0' * 64), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact integration upstream identity'):
            self.verify()

    def test_wrong_parent_is_rejected_even_with_a_matching_receipt_pin(self):
        self.change_receipt(lambda r: r.update(upstreamCommit='0' * 40), repin=True)
        with self.assertRaisesRegex(ValueError, 'Exact integration ancestry'):
            self.verify()

    def test_modified_receipt_is_rejected(self):
        self.append(str(publication.DIRECTORY / 'integration-publication.json'))
        with self.assertRaisesRegex(ValueError, 'Pinned integration publication receipt'):
            self.verify()

    def test_modified_original_receipt_is_rejected(self):
        self.append(publication.ORIGINAL_TRANSITION)
        with self.assertRaisesRegex(ValueError, 'Original publication receipt remains unchanged'):
            self.verify()

    def test_modified_archive_is_rejected(self):
        self.append(str(publication.DIRECTORY / 'concurrent-upstream.json.gz'))
        with self.assertRaisesRegex(ValueError, 'Pinned archive'):
            self.verify()

    def test_modified_upstream_module_is_rejected(self):
        self.append(publication.UPSTREAM_MODULE)
        with self.assertRaisesRegex(ValueError, 'Immutable upstream publication module'):
            self.verify()

    def test_modified_shared_file_is_rejected(self):
        self.append(publication.SHARED_FILES[-1])
        with self.assertRaisesRegex(ValueError, 'Exact merged publication identity'):
            self.verify()

    def test_modified_source_export_and_runtime_are_rejected(self):
        for path in publication.PARA15_CONTENT:
            with self.subTest(path=path):
                self.append(path)
                with self.assertRaisesRegex(ValueError, 'Exact upstream content'):
                    self.verify()
                shutil.copyfile(self.fixture / path, self.repo / path)

    def test_modified_para13_source_is_rejected(self):
        self.append('source-vault/easy-hindi/surah-014.json')
        with self.assertRaisesRegex(ValueError, 'Exact original Para 13 content'):
            self.verify()

    def test_para15_boundary_is_checked_independently_of_file_hashes(self):
        for path in (p for p in publication.PARA15_CONTENT if '018.json' in p):
            with self.subTest(path=path):
                before = (self.repo / path).read_bytes()
                after = json.loads(before)
                row = after['verses']['75'] if isinstance(after, dict) else after[74]
                row['fullAyahEasy'] += ' बदला गया'
                with self.assertRaisesRegex(ValueError, 'Outside-Para-15 row changed'):
                    publication.validate_content(path, before, encoded(after), 15)

    def test_para13_boundary_is_checked_independently_of_file_hashes(self):
        path = 'source-vault/easy-hindi/surah-012.json'
        before = (self.repo / path).read_bytes()
        after = json.loads(before)
        after[51]['fullAyahEasy'] += ' बदला गया'
        with self.assertRaisesRegex(ValueError, 'Outside-Para-13 row changed'):
            publication.validate_content(path, before, encoded(after), 13)

    def test_row_order_and_runtime_envelope_are_preserved(self):
        path = 'app/src/main/assets/easy-hindi/018.json'
        before = (self.repo / path).read_bytes()
        after = json.loads(before)
        changed_order = copy.deepcopy(after)
        changed_order['verses'] = dict(reversed(list(after['verses'].items())))
        with self.assertRaisesRegex(ValueError, 'Unchanged canonical row order'):
            publication.validate_content(path, before, encoded(changed_order), 15)
        after['unreviewedField'] = True
        with self.assertRaisesRegex(ValueError, 'Runtime envelope changed'):
            publication.validate_content(path, before, encoded(after), 15)


if __name__ == '__main__':
    unittest.main()
