#!/usr/bin/env python3
"""Protect the original Para 2 review layer after authenticating the later merge."""
import copy
from pathlib import Path
import tempfile
import unittest

import retained_identity as identity

ROOT = Path(__file__).resolve().parents[3]
SOURCE, EXPORT, RUNTIME = identity.FILES


def mutate_row(raw, path, ref):
    value = identity.rows_by_ref(raw, path)[ref]
    before = identity.compact(value)
    value['fullAyahEasy'] += ' अनधिकृत परीक्षण बदलाव।'
    assert raw.count(before) == 1
    return raw.replace(before, identity.compact(value), 1)


class ParaTwoIdentityChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.overlay = identity.load_overlay(ROOT)
        # The separate composition suite attacks the live combined inputs. These
        # unchanged nine controls protect the authenticated original review layer.
        cls.current = identity.reviewed_inputs(ROOT, cls.overlay)

    def restore(self, raw, path=SOURCE, overlay=None):
        return identity.restore_file(raw, path, self.overlay if overlay is None else overlay)

    def test_all_three_layers_restore_the_exact_reviewed_baseline(self):
        for path, raw in self.current.items():
            with self.subTest(path=path):
                restored = self.restore(raw, path)
                self.assertNotEqual(restored, raw)
                self.assertEqual(identity.sha(restored), self.overlay['files'][path]['beforeFileSha256'])

    def test_changed_row_requires_whole_file_and_individual_after_hash(self):
        ref = self.overlay['files'][SOURCE]['changedRows'][0]['ref']
        altered = mutate_row(self.current[SOURCE], SOURCE, ref)
        with self.assertRaisesRegex(ValueError, 'Current Para 2 whole-file identity'):
            self.restore(altered)
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['afterFileSha256'] = identity.sha(altered)
        with self.assertRaisesRegex(ValueError, 'Current Para 2 row identity'):
            self.restore(altered, overlay=overlay)

    def test_outside_para_two_remains_protected_by_the_original_file_hash(self):
        for ref in ('2:1', '2:141', '2:253', '2:286'):
            altered = mutate_row(self.current[SOURCE], SOURCE, ref)
            overlay = copy.deepcopy(self.overlay)
            overlay['files'][SOURCE]['afterFileSha256'] = identity.sha(altered)
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, 'Only recorded Para 2 rows changed'):
                self.restore(altered, overlay=overlay)

    def test_omitting_a_recorded_change_cannot_hide_a_live_edit(self):
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['changedRows'].pop(0)
        with self.assertRaises(ValueError):
            self.restore(self.current[SOURCE], overlay=overlay)

    def test_duplicate_and_outside_scope_entries_are_rejected(self):
        for corruption in ('duplicate', 'outside-scope'):
            overlay = copy.deepcopy(self.overlay)
            changes = overlay['files'][SOURCE]['changedRows']
            if corruption == 'duplicate':
                changes.append(copy.deepcopy(changes[0]))
            else:
                changes[0]['ref'] = '2:141'
            with self.subTest(corruption=corruption), self.assertRaisesRegex(ValueError, 'Ordered unique in-scope Para 2 delta'):
                self.restore(self.current[SOURCE], overlay=overlay)

    def test_historical_row_cannot_be_replaced_even_with_a_changed_row_digest(self):
        overlay = copy.deepcopy(self.overlay)
        row = overlay['files'][SOURCE]['changedRows'][0]
        row['before']['fullAyahEasy'] += ' गलत ऐतिहासिक पाठ।'
        with self.assertRaisesRegex(ValueError, 'Historical Para 2 row identity'):
            self.restore(self.current[SOURCE], overlay=overlay)
        row['beforeSha256'] = identity.sha(identity.compact(row['before']))
        with self.assertRaisesRegex(ValueError, 'Only recorded Para 2 rows changed'):
            self.restore(self.current[SOURCE], overlay=overlay)

    def test_runtime_envelope_and_whitespace_remain_authenticated(self):
        current = self.current[RUNTIME]
        for altered in (current + b' ', current.replace(b'{"', b'{"unexpected":true,"', 1)):
            overlay = copy.deepcopy(self.overlay)
            overlay['files'][RUNTIME]['afterFileSha256'] = identity.sha(altered)
            with self.subTest(sha=identity.sha(altered)), self.assertRaisesRegex(ValueError, 'Only recorded Para 2 rows changed'):
                self.restore(altered, RUNTIME, overlay)

    def test_changed_archive_is_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory(prefix='para2-archive-check-') as temporary:
            repo = Path(temporary)
            archive = repo / identity.ARCHIVE
            archive.parent.mkdir(parents=True)
            archive.write_bytes((ROOT / identity.ARCHIVE).read_bytes() + b'changed')
            with self.assertRaisesRegex(ValueError, 'Pinned Para 2 reverse archive'):
                identity.load_overlay(repo)

    def test_earlier_review_receipts_cannot_be_rewritten(self):
        with tempfile.TemporaryDirectory(prefix='para2-receipt-check-') as temporary:
            repo = Path(temporary)
            for relative in {identity.ARCHIVE, *map(Path, identity.RECEIPTS)}:
                path = repo / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((ROOT / relative).read_bytes())
            victim = repo / sorted(identity.RECEIPTS)[0]
            victim.write_bytes(victim.read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'Unchanged earlier receipt'):
                identity.load_overlay(repo)


if __name__ == '__main__':
    unittest.main()
