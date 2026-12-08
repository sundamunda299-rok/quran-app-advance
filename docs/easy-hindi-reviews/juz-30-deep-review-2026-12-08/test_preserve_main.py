#!/usr/bin/env python3
"""Negative preservation controls use bytes/copies and temporary files only."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import preserve_main as P


def payload(value):
    return json.dumps(value, ensure_ascii=False).encode()


def case_lines(value):
    return ('[\n' + ',\n'.join(json.dumps(row, ensure_ascii=False, separators=(',', ':'))
                               for row in value) + '\n]\n').encode()


def index_entry(path, digest, mode='100644', stage='0'):
    return f'{mode} {digest} {stage}\t{path}\0'.encode()


class PreservationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = P.accepted_entries()
        cls.adjustment_bytes = (P.HERE / 'fixture-adjustments.json').read_bytes()
        cls.ledger = P.read_adjustments(cls.adjustment_bytes)
        cls.inline_bytes = (P.HERE / 'inline-fixture-adjustment.json').read_bytes()
        cls.inline = P.read_inline(cls.inline_bytes)
        cls.content_receipt = (P.HERE / 'upstream-integration-cross-review.json').read_bytes()
        cls.reviewed_content = P.read_reviewed_content(cls.content_receipt)
        cls.native_before = P.git('show', P.BASE + ':' + P.NATIVE)
        cls.native_after = (P.ROOT / P.NATIVE).read_bytes()
        cls.old_methods = P.native_methods(cls.native_before)[0]
        cls.new_methods = P.native_methods(cls.native_after)[0]
        cls.builder_before = P.git('show', P.BASE + ':' + P.BUILDER)
        cls.builder_after = (P.ROOT / P.BUILDER).read_bytes()
        cls.manifest_before = P.git('show', P.BASE + ':data/easy-hindi/manifest.json')
        cls.manifest_after = (P.ROOT / 'data/easy-hindi/manifest.json').read_bytes()
        cls.workflow_before = P.git('show', P.BASE + ':' + P.WORKFLOW)
        cls.workflow_after = (P.ROOT / P.WORKFLOW).read_bytes()
        cls.legacy_before = {path: P.git('show', P.BASE + ':' + path) for path in P.LEGACY}
        cls.legacy_after = {path: (P.ROOT / path).read_bytes() for path in P.LEGACY}

    def test_current_successor_preserves_every_accepted_file(self):
        result = P.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['acceptedFiles'], 2645)
        self.assertEqual(result['nativeMethods'], 211)
        self.assertEqual(result['unchangedAcceptedMethodBodies'], 207)
        self.assertEqual(result['unchangedPara29LegacyCases'], 3832)
        self.assertEqual(result['exactReviewedPara30ContentFiles'], 111)
        self.assertEqual(sum(result['legacyReconciliations'].values()), 70)

    def test_git_base_tree_and_inventory_are_authenticated(self):
        with patch.object(P, 'git', return_value=b'0' * 40 + b'\n'):
            with self.assertRaisesRegex(ValueError, 'base/tree'):
                P.accepted_entries()
        with patch.object(P, 'git', side_effect=[P.TREE.encode() + b'\n', b'']):
            with self.assertRaisesRegex(ValueError, 'inventory incomplete'):
                P.accepted_entries()

    def test_accepted_index_deletion_conflict_mode_and_staged_changes_fail(self):
        path = 'source-vault/easy-hindi/surah-067.json'
        mode, digest = self.entries[path]
        entries = {path: (mode, digest)}
        P.verify_index(entries, index_entry(path, digest, mode), b'')
        mutations = [
            (b'', 'removed from the Git index'),
            (index_entry(path, digest, mode, '2'), 'Unresolved'),
            (index_entry(path, digest, '100755'), 'mode changed'),
            (index_entry(path, '0' * 40, mode), 'staged content outside Para 30'),
        ]
        for staged, message in mutations:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_index(entries, staged, b'')

    def test_new_tracked_and_untracked_inputs_cannot_escape_review_folder(self):
        digest = P.blob(b'new')
        approved = P.DIRECTORY + '/temporary-review-proof.json'
        self.assertEqual(P.verify_index({}, index_entry(approved, digest), b''), 1)
        for path in ('tools/new_gate.py', 'app/src/main/assets/easy-hindi/115.json',
                     'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/new-proof.json'):
            for staged, untracked in ((index_entry(path, digest), b''), (b'', path.encode() + b'\0')):
                with self.subTest(path=path, staged=bool(staged)), self.assertRaisesRegex(ValueError, 'New input outside'):
                    P.verify_index({}, staged, untracked)

    def test_all_accepted_paths_are_protected_not_only_quran_json(self):
        paths = [
            'source-vault/easy-hindi/surah-067.json',
            'data/easy-hindi/077.json',
            'app/src/main/assets/fatiha-hindi.json',
            'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/preserve_main.py',
            'docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/local-verification.json',
            'tools/validate_easy_hindi.py',
        ]
        with tempfile.TemporaryDirectory(prefix='para30-preserve-files-') as temporary:
            root = Path(temporary)
            for path in paths:
                original = P.git('show', P.BASE + ':' + path)
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(original)
                mode, digest = self.entries[path]
                target.chmod(0o755 if mode == '100755' else 0o644)
                self.assertFalse(P.verify_accepted_file(root, path, (mode, digest), lambda _: original, self.ledger, self.reviewed_content))
                target.write_bytes(original + b'\nchanged\n')
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'outside Para 30'):
                    P.verify_accepted_file(root, path, (mode, digest), lambda _: original, self.ledger, self.reviewed_content)

    def test_missing_symlink_parent_symlink_and_mode_changes_are_rejected(self):
        path = 'accepted/file.txt'
        raw = b'accepted bytes\n'
        entry = ('100644', P.blob(raw))
        with tempfile.TemporaryDirectory(prefix='para30-preserve-paths-') as temporary:
            root = Path(temporary)
            target = root / path
            target.parent.mkdir()
            with self.assertRaisesRegex(ValueError, 'missing or redirected'):
                P.verify_accepted_file(root, path, entry, lambda _: raw, self.ledger, self.reviewed_content)
            actual = root / 'actual.txt'
            actual.write_bytes(raw)
            target.symlink_to(actual)
            with self.assertRaisesRegex(ValueError, 'missing or redirected'):
                P.verify_accepted_file(root, path, entry, lambda _: raw, self.ledger, self.reviewed_content)
            target.unlink()
            target.write_bytes(raw)
            target.chmod(0o755)
            with self.assertRaisesRegex(ValueError, 'mode changed'):
                P.verify_accepted_file(root, path, entry, lambda _: raw, self.ledger, self.reviewed_content)
            redirected = root / 'redirected'
            redirected.symlink_to(target.parent, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'parent redirected'):
                P.regular_file(root, 'redirected/file.txt')

    def test_reviewed_receipts_cannot_be_reauthored_to_allow_more_changes(self):
        changed = json.loads(self.adjustment_bytes)
        changed['adjustments'][0]['after']['pieces'][0]['text'] = 'गलत'
        with self.assertRaisesRegex(ValueError, 'fixture-adjustment receipt changed'):
            P.read_adjustments(payload(changed))
        changed = json.loads(self.inline_bytes)
        changed['after'] = changed['after'].replace('98,1,1', '98,1,2')
        with self.assertRaisesRegex(ValueError, 'inline receipt changed'):
            P.read_inline(payload(changed))
        changed = json.loads(self.content_receipt)
        changed['finalReviewedPara30ProductionPreserved']['files'][0]['currentSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'content-integration receipt changed'):
            P.read_reviewed_content(payload(changed))

    def test_exact_seventy_legacy_reconciliations_pass(self):
        counts = {P.LEGACY[path]: P.verify_legacy(self.legacy_before[path], self.legacy_after[path], path, self.ledger)
                  for path in P.LEGACY}
        self.assertEqual(counts, {'literal': 24, 'reverse': 19, 'note': 27})

    def test_legacy_inventory_reordering_and_unrecorded_para30_changes_fail(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'literal')
        rows = json.loads(self.legacy_after[path])
        changed = copy.deepcopy(rows)
        changed[0], changed[1] = changed[1], changed[0]
        unsupported = copy.deepcopy(rows)
        index = next(i for i, case in enumerate(unsupported) if case['ref'] == '78:1')
        unsupported[index]['pieces'][0]['text'] = 'गलत'
        for altered, message in [(rows[:-1], 'inventory changed'), (changed, 'Unrecorded'), (unsupported, 'Unrecorded')]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_legacy(self.legacy_before[path], case_lines(altered), path, self.ledger)

    def test_para29_case_cannot_change_even_with_a_proposed_ledger_entry(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'literal')
        old, rows = json.loads(self.legacy_before[path]), json.loads(self.legacy_after[path])
        index = next(i for i, case in enumerate(old) if case['ref'] == '67:1')
        rows[index]['pieces'][0]['text'] = 'गलत'
        ledger = copy.deepcopy(self.ledger)
        ledger.append({'kind': 'literal', 'index': index, 'ref': old[index]['ref'],
                       'before': old[index], 'after': rows[index], 'reason': 'unsupported'})
        with self.assertRaisesRegex(ValueError, 'outside Para 30'):
            P.verify_legacy(self.legacy_before[path], case_lines(rows), path, ledger)

    def test_legacy_word_identity_exception_is_limited_to_106_2_genitive(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'reverse')
        rows = json.loads(self.legacy_after[path])
        self.assertEqual((rows[3061]['ref'], rows[3061]['text'], rows[3061]['word']), ('106:2', 'के', 4))
        ledger = copy.deepcopy(self.ledger)
        changed = next(r for r in ledger if r['kind'] == 'reverse' and r['index'] == 1562)
        changed['after']['word'] = 2
        rows[1562] = changed['after']
        with self.assertRaisesRegex(ValueError, 'word identity change'):
            P.verify_legacy(self.legacy_before[path], case_lines(rows), path, ledger)

    def test_duplicate_or_missing_legacy_adjustment_is_rejected(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'literal')
        entry = next(row for row in self.ledger if row['kind'] == 'literal')
        for ledger, message in [(self.ledger + [entry], 'Duplicate/outside'),
                                ([row for row in self.ledger if row is not entry], 'adjustment count')]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_legacy(self.legacy_before[path], self.legacy_after[path], path, ledger)

    def test_para29_and_unchanged_para30_lines_are_byte_preserved(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'literal')
        rows = json.loads(self.legacy_after[path])
        indices = [(0, 'Para 29 fixture or original line'),
                   (next(i for i, row in enumerate(rows) if row['ref'] == '78:1'), 'case line rewritten')]
        for index, message in indices:
            lines = self.legacy_after[path].splitlines(keepends=True)
            lines[index + 1] = b' ' + lines[index + 1]
            self.assertEqual(json.loads(b''.join(lines)), rows)
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, message):
                P.verify_legacy(self.legacy_before[path], b''.join(lines), path, self.ledger)

    def test_old_joined_pronoun_and_travel_expectations_cannot_return(self):
        path = next(p for p, kind in P.LEGACY.items() if kind == 'reverse')
        old = json.loads(self.legacy_before[path])
        for index in (1562, 1963, 2985, 3001, 3061):
            rows = json.loads(self.legacy_after[path])
            rows[index] = old[index]
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, 'Unrecorded'):
                P.verify_legacy(self.legacy_before[path], case_lines(rows), path, self.ledger)

    def test_native_accepted_methods_and_exact_inline_reconciliation_pass(self):
        self.assertEqual(P.verify_native(self.native_before, self.native_after, self.inline), 211)
        self.assertEqual(len(self.old_methods), 208)
        self.assertEqual(set(self.new_methods) - set(self.old_methods), P.ADDED_METHODS)

    def test_native_old_or_new_method_deletion_is_rejected(self):
        names = [next(iter(self.old_methods)), next(iter(P.ADDED_METHODS))]
        for name in names:
            body = self.new_methods[name].encode()
            altered = self.native_after.replace(body, b'', 1)
            self.assertNotEqual(altered, self.native_after)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'method inventory'):
                P.verify_native(self.native_before, altered, self.inline)

    def test_old_native_assertions_cannot_change_outside_98_1(self):
        name = 'paraTwentyNineLineReviewLiteralTargetsAtBothWidths'
        body = self.new_methods[name].encode()
        altered = self.native_after.replace(body, body.replace(b'29, 29', b'30, 30'), 1)
        self.assertNotEqual(altered, self.native_after)
        with self.assertRaisesRegex(ValueError, 'Accepted native method/assertions'):
            P.verify_native(self.native_before, altered, self.inline)

    def test_native_inline_exception_cannot_change_or_be_reverted(self):
        altered = self.native_after.replace(P.INLINE_AFTER.encode(), P.INLINE_BEFORE.encode(), 1)
        with self.assertRaisesRegex(ValueError, 'Accepted native method/assertions'):
            P.verify_native(self.native_before, altered, self.inline)
        ledger = copy.deepcopy(self.inline)
        ledger['after'] = ledger['after'].replace('98,1,1', '98,1,2')
        with self.assertRaisesRegex(ValueError, 'Only the exact'):
            P.verify_native(self.native_before, self.native_after, ledger)

    def test_shared_native_helpers_are_frozen(self):
        expression = b'paraTwentyFour || paraTwentyEight || paraTwentyNine || paraThirty'
        altered = self.native_after.replace(expression, b'paraTwentyFour || paraThirty', 1)
        self.assertNotEqual(altered, self.native_after)
        with self.assertRaisesRegex(ValueError, 'Shared native helpers'):
            P.verify_native(self.native_before, altered, self.inline)

    def test_new_native_methods_are_frozen_after_review(self):
        name = 'juzThirtyDeepReviewLiteralTargetsAtBothWidths'
        body = self.new_methods[name].encode()
        altered = self.native_after.replace(body, body.replace(b'30, 30', b'29, 29'), 1)
        self.assertNotEqual(altered, self.native_after)
        with self.assertRaisesRegex(ValueError, 'Reviewed native additions'):
            P.verify_native(self.native_before, altered, self.inline)

    def test_content_ayah_inventory_cannot_change_inside_target_surahs(self):
        for path in ('source-vault/easy-hindi/surah-078.json', 'data/easy-hindi/078.json'):
            before = P.git('show', P.BASE + ':' + path)
            current = json.loads((P.ROOT / path).read_bytes())
            for kind in ('delete', 'reorder'):
                changed = copy.deepcopy(current)
                if kind == 'delete':
                    changed.pop()
                else:
                    changed[0], changed[1] = changed[1], changed[0]
                with self.subTest(path=path, kind=kind), self.assertRaisesRegex(ValueError, 'ayah inventory'):
                    P.verify_content(before, payload(changed), path, self.reviewed_content)
        path = 'app/src/main/assets/easy-hindi/078.json'
        before = P.git('show', P.BASE + ':' + path)
        current = json.loads((P.ROOT / path).read_bytes())
        for kind in ('delete', 'header'):
            changed = copy.deepcopy(current)
            if kind == 'delete':
                del changed['verses']['1']
            else:
                changed['surah'] = 79
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'inventory or header'):
                P.verify_content(before, payload(changed), path, self.reviewed_content)

    def test_reviewed_content_rejects_same_ref_mutation_and_complete_reversion(self):
        path = 'source-vault/easy-hindi/surah-078.json'
        before = P.git('show', P.BASE + ':' + path)
        after = (P.ROOT / path).read_bytes()
        self.assertNotEqual(before, after)
        changed = json.loads(after)
        changed[0]['fullAyahEasy'] += ' गलत'
        with self.assertRaisesRegex(ValueError, 'Independently reviewed Para 30 content'):
            P.verify_content(before, payload(changed), path, self.reviewed_content)
        with tempfile.TemporaryDirectory(prefix='para30-content-reversion-') as temporary:
            root = Path(temporary)
            target = root / path
            target.parent.mkdir(parents=True)
            target.write_bytes(before)
            mode, digest = self.entries[path]
            target.chmod(0o755 if mode == '100755' else 0o644)
            self.assertEqual(P.blob(target.read_bytes()), digest)
            with self.assertRaisesRegex(ValueError, 'Independently reviewed Para 30 content'):
                P.verify_accepted_file(root, path, (mode, digest), lambda _: before,
                                       self.ledger, self.reviewed_content)

    def test_manifest_retains_all_old_metadata_and_both_prior_para29_records(self):
        P.verify_manifest(self.manifest_before, self.manifest_after)
        for field in ('paraTwentyNineLineReview', 'paraTwentyNineWordReview', 'priorJuzTwentyEightWordReviewAudit'):
            changed = json.loads(self.manifest_after)
            changed[field]['wordCount'] = 0
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'Accepted audit metadata'):
                P.verify_manifest(self.manifest_before, payload(changed))
        changed = json.loads(self.manifest_after)
        changed['priorJuzTwentyNineLineReviewAudit']['wordCount'] = 0
        with self.assertRaisesRegex(ValueError, 'latest-audit receipt not retained'):
            P.verify_manifest(self.manifest_before, payload(changed))

    def test_manifest_scope_order_and_metadata_inventory_cannot_expand(self):
        mutations = []
        changed = json.loads(self.manifest_after)
        next(row for row in changed['surahs'] if row['surah'] == 77)['wordCount'] = 0
        mutations.append((changed, 'outside Para 30'))
        changed = json.loads(self.manifest_after)
        changed['surahs'][0], changed['surahs'][1] = changed['surahs'][1], changed['surahs'][0]
        mutations.append((changed, 'reordered'))
        changed = json.loads(self.manifest_after)
        changed['unreviewedAudit'] = {'status': 'pass'}
        mutations.append((changed, 'key inventory'))
        changed = json.loads(self.manifest_after)
        del changed['priorJuzTwentyNineLineReviewAudit']
        mutations.append((changed, 'key inventory'))
        for altered, message in mutations:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                P.verify_manifest(self.manifest_before, payload(altered))

    def test_manifest_review_status_version_and_new_review_are_exact(self):
        for field, value, message in [
            ('version', '1.3.67', 'edition differs'),
            ('reviewStatus', P.STATUS, 'Accepted review status'),
            ('latestAudit', {'juzRange': [30, 30]}, 'audit metadata differs'),
            ('paraThirtyDeepReview', {}, 'audit metadata differs'),
        ]:
            changed = json.loads(self.manifest_after)
            changed[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                P.verify_manifest(self.manifest_before, payload(changed))

    def test_builder_cannot_change_logic_or_old_metadata(self):
        P.verify_builder(self.builder_before, self.builder_after)
        with self.assertRaisesRegex(ValueError, 'builder logic changed outside'):
            P.verify_builder(self.builder_before, self.builder_after + b'\nraise RuntimeError("changed logic")\n')
        altered = self.builder_after.replace(b"'editionId': 'aaris_easy_hindi'", b"'editionId': 'changed'", 1)
        self.assertNotEqual(altered, self.builder_after)
        with self.assertRaisesRegex(ValueError, 'Accepted builder metadata'):
            P.verify_builder(self.builder_before, altered)

    def test_builder_cannot_execute_extra_code_inside_new_manifest_metadata(self):
        altered = self.builder_after.replace(b"'edition': '1.3.68'", b"'edition': changed_metadata()", 1)
        self.assertNotEqual(altered, self.builder_after)
        with self.assertRaises((ValueError, TypeError)):
            P.verify_builder(self.builder_before, altered)

    def test_reviewed_workflow_cannot_drop_old_or_new_live_and_historical_checks(self):
        P.verify_workflow(self.workflow_before, self.workflow_after)
        checks = [
            b'python3 tools/test_easy_hindi_validation.py',
            b'python3 docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/test_review_gate.py LiveReviewControls',
            b'python3 -B docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/preserve_main.py',
            b'python3 docs/easy-hindi-reviews/juz-30-deep-review-2026-12-08/preserve_main.py',
        ]
        for command in checks:
            altered = self.workflow_after.replace(command, b'true # disabled', 1)
            self.assertNotEqual(altered, self.workflow_after)
            with self.subTest(command=command), self.assertRaisesRegex(ValueError, 'workflow steps/arguments'):
                P.verify_workflow(self.workflow_before, altered)

    def test_generated_manifest_allows_only_the_actual_sqlite_digest(self):
        before = P.git('show', P.BASE + ':' + P.GENERATED)
        sqlite_raw = b'independent temporary sqlite serialization for hash-binding control'
        good = json.loads(before)
        good['sqlite_sha256'] = P.sha256(sqlite_raw)
        P.verify_generated(before, payload(good), sqlite_raw)
        for kind in ('hash', 'metadata', 'extra'):
            altered = copy.deepcopy(good)
            if kind == 'hash':
                altered['sqlite_sha256'] = '0' * 64
            elif kind == 'metadata':
                altered['ayahs'] = 0
            else:
                altered['unreviewed'] = True
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'Unauthenticated generated'):
                P.verify_generated(before, payload(altered), sqlite_raw)


if __name__ == '__main__':
    unittest.main(verbosity=2)
