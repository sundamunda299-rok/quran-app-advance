#!/usr/bin/env python3
"""Reject changes outside the exact, independently authenticated Para 3 merge."""
import copy
from pathlib import Path
import tempfile
import unittest

import retained_identity as retained
import upstream_para3_identity as upstream

ROOT = Path(__file__).resolve().parents[3]
SOURCE, EXPORT, RUNTIME = upstream.FILES


def mutate_row(raw, path, ref):
    row = upstream.rows_by_ref(raw, path)[ref]
    before = upstream.compact(row)
    row['fullAyahEasy'] += ' अनधिकृत परीक्षण बदलाव।'
    assert raw.count(before) == 1
    return raw.replace(before, upstream.compact(row), 1)


class IncomingParaThreeIdentityChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retained = retained.load_overlay(ROOT)
        cls.overlay = upstream.load_overlay(ROOT, cls.retained)
        cls.current = {path: (ROOT / path).read_bytes() for path in upstream.FILES}

    def restore(self, raw, path=SOURCE, overlay=None):
        return upstream.restore_file(raw, path, self.overlay if overlay is None else overlay, self.retained)

    def test_live_three_layer_composition_reaches_the_exact_original_baseline(self):
        actual = retained.verify_overlay(ROOT)
        for path, current in self.current.items():
            with self.subTest(path=path):
                reviewed = self.restore(current, path)
                self.assertNotEqual(reviewed, current)
                self.assertEqual(upstream.sha(reviewed), self.retained['files'][path]['afterFileSha256'])
                self.assertEqual(upstream.sha(actual[path]), self.retained['files'][path]['beforeFileSha256'])

    def test_live_incoming_row_requires_both_file_and_authoritative_scope_hashes(self):
        ref = self.overlay['files'][SOURCE]['changedRows'][0]['ref']
        altered = mutate_row(self.current[SOURCE], SOURCE, ref)
        with self.assertRaisesRegex(ValueError, 'Combined Surah 2 whole-file identity'):
            self.restore(altered)
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['afterFileSha256'] = upstream.sha(altered)
        overlay['files'][SOURCE]['changedRows'][0]['afterSha256'] = upstream.sha(
            upstream.compact(upstream.rows_by_ref(altered, SOURCE)[ref]))
        with self.assertRaisesRegex(ValueError, 'All 34 incoming rows match'):
            self.restore(altered, overlay=overlay)

    def test_unchanged_incoming_scope_rows_are_also_authenticated(self):
        changed = {entry['ref'] for entry in self.overlay['files'][SOURCE]['changedRows']}
        ref = next(ref for ref in upstream.SCOPE_REFS if ref not in changed)
        altered = mutate_row(self.current[SOURCE], SOURCE, ref)
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['afterFileSha256'] = upstream.sha(altered)
        with self.assertRaisesRegex(ValueError, 'All 34 incoming rows match'):
            self.restore(altered, overlay=overlay)

    def test_para_two_and_all_other_rows_remain_protected_by_the_reviewed_file(self):
        for ref in ('2:1', '2:141', '2:142', '2:252'):
            altered = mutate_row(self.current[SOURCE], SOURCE, ref)
            overlay = copy.deepcopy(self.overlay)
            overlay['files'][SOURCE]['afterFileSha256'] = upstream.sha(altered)
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, 'Only recorded incoming Para 3 rows changed'):
                self.restore(altered, overlay=overlay)

    def test_delta_cannot_expand_into_para_two_or_repeat_a_coordinate(self):
        for corruption in ('duplicate', 'para-two', 'past-surah'):
            overlay = copy.deepcopy(self.overlay)
            changes = overlay['files'][SOURCE]['changedRows']
            if corruption == 'duplicate':
                changes.append(copy.deepcopy(changes[0]))
            else:
                changes[0]['ref'] = '2:252' if corruption == 'para-two' else '2:287'
            with self.subTest(corruption=corruption), self.assertRaisesRegex(ValueError, 'Ordered unique in-scope incoming Para 3 delta'):
                self.restore(self.current[SOURCE], overlay=overlay)

    def test_missing_delta_cannot_omit_a_live_change(self):
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['changedRows'].pop(0)
        with self.assertRaisesRegex(ValueError, 'Only recorded incoming Para 3 rows changed'):
            self.restore(self.current[SOURCE], overlay=overlay)

    def test_preintegration_row_cannot_change_even_with_a_forged_row_digest(self):
        overlay = copy.deepcopy(self.overlay)
        entry = overlay['files'][SOURCE]['changedRows'][0]
        entry['before']['fullAyahEasy'] += ' गलत ऐतिहासिक पाठ।'
        with self.assertRaisesRegex(ValueError, 'Pre-integration row identity'):
            self.restore(self.current[SOURCE], overlay=overlay)
        entry['beforeSha256'] = upstream.sha(upstream.compact(entry['before']))
        with self.assertRaisesRegex(ValueError, 'Only recorded incoming Para 3 rows changed'):
            self.restore(self.current[SOURCE], overlay=overlay)

    def test_reconstructed_file_must_chain_to_the_unchanged_para_two_archive(self):
        overlay = copy.deepcopy(self.overlay)
        overlay['files'][SOURCE]['beforeFileSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Exact chain to original reviewed Para 2 file'):
            self.restore(self.current[SOURCE], overlay=overlay)

    def test_commits_scope_archive_identity_and_file_set_are_fixed(self):
        for corruption in ('upstream', 'reviewed', 'scope', 'archive', 'files'):
            overlay = copy.deepcopy(self.overlay)
            if corruption == 'upstream':
                overlay['upstreamCommit'] = '0' * 40
            elif corruption == 'reviewed':
                overlay['reviewedCommit'] = '0' * 40
            elif corruption == 'scope':
                overlay['scope']['firstRef'] = '2:252'
            elif corruption == 'archive':
                overlay['retainedArchiveSha256'] = '0' * 64
            else:
                del overlay['files'][EXPORT]
            with self.subTest(corruption=corruption), self.assertRaises(ValueError):
                upstream.validate_overlay(overlay, self.retained)

    def test_runtime_envelope_and_whitespace_are_still_exact(self):
        current = self.current[RUNTIME]
        for altered in (current + b' ', current.replace(b'{"', b'{"unexpected":true,"', 1)):
            overlay = copy.deepcopy(self.overlay)
            overlay['files'][RUNTIME]['afterFileSha256'] = upstream.sha(altered)
            with self.subTest(sha=upstream.sha(altered)), self.assertRaisesRegex(ValueError, 'Only recorded incoming Para 3 rows changed'):
                self.restore(altered, RUNTIME, overlay)

    def test_changed_archive_is_rejected_before_deserialization(self):
        with tempfile.TemporaryDirectory(prefix='para3-composition-archive-check-') as temporary:
            repo = Path(temporary)
            archive = repo / upstream.ARCHIVE
            archive.parent.mkdir(parents=True)
            archive.write_bytes((ROOT / upstream.ARCHIVE).read_bytes() + b'changed')
            with self.assertRaisesRegex(ValueError, 'Pinned upstream Para 3 reverse archive'):
                upstream.load_overlay(repo, self.retained)


if __name__ == '__main__':
    unittest.main()
