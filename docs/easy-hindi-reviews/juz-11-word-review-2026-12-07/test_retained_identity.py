#!/usr/bin/env python3
"""Adversarial controls for preservation of the earlier audit.

All corruptions live in temporary files or copied JSON. The real content,
historical evidence and publication transition are never modified.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = importlib.util.spec_from_file_location('para11_retained_identity', HERE / 'retained_identity.py')
IDENTITY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IDENTITY)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


class RetainedIdentityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.historical = IDENTITY.verified_baseline_inputs(ROOT)
        cls.transition = json.loads((HERE / 'retained-prior-audit-transition.json').read_text())

    def temporary_publication(self):
        temporary = tempfile.TemporaryDirectory(prefix='para11-retained-')
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for relative in IDENTITY.FILES:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / relative).read_bytes())
        directory = root / IDENTITY.DIRECTORY
        directory.mkdir(parents=True)
        for name in ('baseline-content.json.gz', 'retained-prior-audit-transition.json'):
            (directory / name).write_bytes((HERE / name).read_bytes())
        return root

    def test_original_para_two_pins_remain_exact(self):
        scope = json.loads((HERE.parent / 'juz-02-word-review-2026-12-07/scope.json').read_text())
        original = {**scope['finalFileSha256'], **scope['unchangedFileSha256']}
        self.assertEqual(set(self.historical), set(IDENTITY.FILES))
        for path, raw in self.historical.items():
            self.assertEqual(hashlib.sha256(raw).hexdigest(), original[path], path)

    def test_unrecorded_current_byte_is_rejected(self):
        path = 'source-vault/easy-hindi/surah-010.json'
        with self.assertRaisesRegex(ValueError, 'Exact Para 11 publication identity'):
            IDENTITY.validate_current_file(path, self.historical[path],
                                           (ROOT / path).read_bytes() + b' ', self.transition['files'][path])

    def reject_outside_row_even_with_new_outer_hash(self, surah, number):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        value = json.loads((ROOT / path).read_bytes())
        row = next(row for row in value if row['ref'] == f'{surah}:{number}')
        row['teacherSummary'] += ' अनुचित बदलाव'
        altered = encoded(value)
        receipt = copy.deepcopy(self.transition['files'][path])
        receipt['afterSha256'] = IDENTITY.sha(altered)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-11 row changed'):
            IDENTITY.validate_current_file(path, self.historical[path], altered, receipt)

    def test_preceding_para_ten_row_is_rejected(self):
        self.reject_outside_row_even_with_new_outer_hash(9, 92)

    def test_following_para_twelve_row_is_rejected(self):
        self.reject_outside_row_even_with_new_outer_hash(11, 6)

    def test_runtime_outside_row_is_rejected(self):
        path = 'app/src/main/assets/easy-hindi/011.json'
        value = json.loads((ROOT / path).read_bytes())
        value['verses']['6']['teacherSummary'] += ' अनुचित बदलाव'
        altered = encoded(value)
        receipt = copy.deepcopy(self.transition['files'][path])
        receipt['afterSha256'] = IDENTITY.sha(altered)
        with self.assertRaisesRegex(ValueError, 'Outside-Para-11 row changed'):
            IDENTITY.validate_current_file(path, self.historical[path], altered, receipt)

    def test_original_archive_is_pinned(self):
        root = self.temporary_publication()
        archive = root / IDENTITY.DIRECTORY / 'baseline-content.json.gz'
        archive.write_bytes(archive.read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'Pinned Para 11 baseline archive'):
            IDENTITY.verified_baseline_inputs(root)

    def test_transition_is_pinned(self):
        root = self.temporary_publication()
        transition = root / IDENTITY.DIRECTORY / 'retained-prior-audit-transition.json'
        transition.write_bytes(transition.read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'Pinned Para 11 publication transition'):
            IDENTITY.verified_baseline_inputs(root)

    def reject_changed_path_set(self, extra):
        root = self.temporary_publication()
        transition = copy.deepcopy(self.transition)
        if extra:
            transition['files']['source-vault/easy-hindi/surah-002.json'] = {'kind': 'audit_metadata'}
        else:
            del transition['files']['source-vault/easy-hindi/surah-009.json']
        raw = encoded(transition)
        (root / IDENTITY.DIRECTORY / 'retained-prior-audit-transition.json').write_bytes(raw)
        # Deliberately refresh only the outer identity to reach the path-set guard.
        with patch.object(IDENTITY, 'TRANSITION_SHA256', IDENTITY.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'Exact prior-audit transition ancestry and paths'):
                IDENTITY.verified_baseline_inputs(root)

    def test_extra_transition_path_is_rejected(self):
        self.reject_changed_path_set(True)

    def test_missing_transition_path_is_rejected(self):
        self.reject_changed_path_set(False)


if __name__ == '__main__':
    unittest.main()
