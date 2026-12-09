#!/usr/bin/env python3
"""Negative controls for exact Para 6 scope and unchanged inherited replay."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import integration as review


class ParaSixIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('para6_test_helpers', review.ROOT / review.HELPER)
        cls.snapshot = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'accepted-para6-main5-baseline'

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root, path, mode=None):
            raw = original(root, path, mode)
            return transform(raw) if path == relative else raw

        return patch.object(review, 'safe_bytes', side_effect=read)

    def test_complete_current_publication(self):
        result = review.verify()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual((result['authenticatedBaselineFiles'], result['reviewedSuccessors'],
                          result['preservedNativeMethodIdentities'], result['unchangedNativeMethodBodies'],
                          result['currentNativeMethods']), (3730, 13, 313, 311, 317))
        self.assertEqual(result['scope'], {'reviewedLayerRows': 330, 'preservedNeighbourLayerRows': 558})
        self.assertEqual(result['semanticAudit']['status'], 'PASS')
        self.assertEqual(result['retainedLivePara8']['status'], 'passed')
        self.assertEqual(result['retainedLivePara8']['totals']['bodyWords'], 2566)
        self.assertEqual(result['retainedLivePara5']['status'], 'PASS')
        self.assertEqual(result['retainedLivePara5']['wordCardCount'], 2579)

    def test_changed_or_unsealed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT, lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()
        with patch.object(review, 'CONTRACT_SHA256', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()

    def test_canonical_arabic_and_runtime_code_remain_immutable(self):
        receipt = review.load_contract()
        for path in ('source-vault/tanzil/quran-uthmani.txt',
                     'app/src/main/java/com/aaris/quran/EasyHindiStore.java',
                     'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
                     review.HELPER, review.PREVIOUS + '/integration.py'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_other_paras_and_old_fixtures_remain_immutable(self):
        receipt = review.load_contract()
        for path in ('source-vault/easy-hindi/surah-010.json',
                     'data/easy-hindi/007.json',
                     'docs/easy-hindi-reviews/juz-06-complete-audit-2026-12-07/literal-cases.json'):
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                    review.verify_files(receipt)

    def test_reviewed_runtime_and_new_evidence_need_exact_successors(self):
        receipt = review.load_contract()
        for path, message in [('app/src/main/assets/easy-hindi/004.json', 'Reviewed successor changed'),
                              (review.DIRECTORY + '/literal-cases.json', 'Review evidence changed')]:
            with self.subTest(path=path), self.altered_bytes(path, lambda raw: raw + b'\n'):
                with self.assertRaisesRegex(ValueError, message):
                    review.verify_files(receipt)

    def test_precise_para_boundaries(self):
        self.assertTrue(all(map(review.in_scope, ['4:148', '4:176', '5:1', '5:81'])))
        self.assertFalse(any(map(review.in_scope, ['4:147', '4:177', '5:0', '5:82', '6:1'])))

    def test_source_and_export_neighbors_cannot_change(self):
        for path, ref in [('source-vault/easy-hindi/surah-004.json', '4:147'),
                          ('source-vault/easy-hindi/surah-005.json', '5:82'),
                          ('data/easy-hindi/004.json', '4:147'), ('data/easy-hindi/005.json', '5:82')]:
            def mutate(raw):
                rows = json.loads(raw)
                next(row for row in rows if row['ref'] == ref)['fullAyahEasy'] += ' बदला'
                return json.dumps(rows, ensure_ascii=False).encode()
            with self.subTest(path=path), self.altered_bytes(path, mutate):
                with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                    review.verify_scope()

    def test_compact_neighbor_cannot_change(self):
        def mutate(raw):
            data = json.loads(raw)
            data['verses']['82']['teacherSummary'] += ' बदला'
            return json.dumps(data, ensure_ascii=False).encode()
        with self.altered_bytes('app/src/main/assets/easy-hindi/005.json', mutate):
            with self.assertRaisesRegex(ValueError, 'Out-of-scope ayah changed'):
                review.verify_scope()

    def test_verse_cannot_be_omitted_or_duplicated(self):
        for duplicate in (False, True):
            def mutate(raw):
                rows = json.loads(raw)
                if duplicate:
                    rows[148] = rows[147]
                else:
                    rows.pop(147)
                return json.dumps(rows, ensure_ascii=False).encode()
            with self.subTest(duplicate=duplicate), self.altered_bytes('source-vault/easy-hindi/surah-004.json', mutate):
                with self.assertRaisesRegex(ValueError, 'Verse inventory changed'):
                    review.verify_scope()

    def test_duplicate_json_and_redirected_path_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            review.read_json(b'{"ref":"4:148","ref":"5:81"}')
        for path in ('../outside.json', '/tmp/outside.json', 'dir/../outside.json'):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Unsafe review path'):
                review.safe_bytes(review.ROOT, path)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'real').write_text('data')
            (root / 'redirected').symlink_to(root / 'real')
            with self.assertRaisesRegex(ValueError, 'redirected'):
                review.safe_bytes(root, 'redirected')

    def test_unlisted_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'unreviewed.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'Unexpected publication input'):
                self.helper.verify_extra_paths(root, set())

    def test_old_metadata_and_review_history_are_preserved(self):
        original = review.safe_bytes
        for change in ('remove-prior', 'reversion-prior', 'remove-status'):
            def read(root, path, mode=None):
                raw = original(root, path, mode)
                if path in (review.MANIFEST, review.ASSET_MANIFEST):
                    data = json.loads(raw)
                    if change == 'remove-prior':
                        del data['paraNineFreshReview']
                    elif change == 'reversion-prior':
                        data['paraEightFreshReview']['edition'] = review.EDITION
                    else:
                        data['reviewStatus'] = '; '.join(data['reviewStatus'].split('; ')[1:])
                    return json.dumps(data, ensure_ascii=False).encode()
                return raw
            with self.subTest(change=change), patch.object(review, 'safe_bytes', side_effect=read):
                with self.assertRaisesRegex(ValueError, 'Unrelated (manifest fields|metadata changed)|Accepted review history changed'):
                    review.verify_metadata(self.helper)

    def test_builder_logic_cannot_change_with_metadata(self):
        with self.altered_bytes(review.BUILDER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Builder logic changed outside metadata'):
                review.verify_metadata(self.helper)

    def test_old_native_method_cannot_change_or_disappear(self):
        receipt = review.load_contract()
        methods, _ = self.helper.native_methods(review.original(review.NATIVE))
        body = methods['juzEightToTenReviewedLiteralTargetsAtBothWidths'].encode()
        for replacement, message in [(body.replace(b'{', b'{\n // changed assertion\n', 1), 'accepted native test body changed'),
                                     (b'', 'Native test inventory changed')]:
            with self.subTest(message=message), self.altered_bytes(review.NATIVE, lambda raw: raw.replace(body, replacement, 1)):
                with self.assertRaisesRegex(ValueError, message):
                    review.verify_native(self.helper, receipt)

    def test_explicit_native_loader_transition_cannot_be_reverted(self):
        receipt = review.load_contract()
        old, _ = self.helper.native_methods(review.original(review.NATIVE))
        current, _ = self.helper.native_methods(review.safe_bytes(review.ROOT, review.NATIVE))
        for name in review.NATIVE_TRANSITIONS:
            with self.subTest(name=name), self.altered_bytes(review.NATIVE,
                    lambda raw: raw.replace(current[name].encode(), old[name].encode(), 1)):
                with self.assertRaisesRegex(ValueError, 'Reviewed native method transition differs'):
                    review.verify_native(self.helper, receipt)

    def test_new_native_case_and_helper_cannot_be_silently_removed(self):
        receipt = review.load_contract()
        methods, _ = self.helper.native_methods(review.safe_bytes(review.ROOT, review.NATIVE))
        for name in review.NATIVE_ADDITIONS:
            with self.subTest(name=name), self.altered_bytes(review.NATIVE,
                    lambda raw: raw.replace(methods[name].encode(), b'', 1)):
                with self.assertRaisesRegex(ValueError, 'Native test inventory changed'):
                    review.verify_native(self.helper, receipt)
        with self.altered_bytes(review.NATIVE, lambda raw: raw.replace(b'private static JSONArray reviewedCases(',
                                                                       b'private static JSONArray changedCases(', 1)):
            with self.assertRaisesRegex(ValueError, 'Native helpers changed'):
                review.verify_native(self.helper, receipt)

    def test_all_five_new_reader_inputs_are_mandatory(self):
        for path in review.NATIVE_INPUT_ADDITIONS:
            marker = f"        Path('{path}'),\n".encode()
            self.assertIn(marker, review.safe_bytes(review.ROOT, review.NATIVE_RUNNER))
            with self.subTest(path=path), self.altered_bytes(review.NATIVE_RUNNER,
                                                            lambda raw: raw.replace(marker, b'', 1)):
                with self.assertRaisesRegex(ValueError, 'runner omitted'):
                    review.verify_runner_scope()

    def test_runner_and_parallel_assertions_are_not_weakened(self):
        with self.altered_bytes(review.NATIVE_RUNNER, lambda raw: raw + b'\npass\n'):
            with self.assertRaisesRegex(ValueError, 'Native runner changed beyond'):
                review.verify_runner_scope()
        marker = b'self.assertEqual(code, 0, result)'
        self.assertIn(marker, review.safe_bytes(review.ROOT, review.PARALLEL_TESTS))
        with self.altered_bytes(review.PARALLEL_TESTS, lambda raw: raw.replace(marker, b'self.assertEqual(code, 1, result)', 1)):
            with self.assertRaisesRegex(ValueError, 'Parallel reader test changed beyond'):
                review.verify_parallel_reader_scope()

    def test_full_live_native_and_current_python_suites_are_mandatory(self):
        for marker in (b'python3 docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/run_parallel_reader.py',
                       b'python3 tools/test_easy_hindi_validation.py',
                       f'python3 {review.DIRECTORY}/test_review.py'.encode()):
            with self.subTest(marker=marker), self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(marker, b'true', 1)):
                with self.assertRaisesRegex(ValueError, 'Workflow differs'):
                    review.verify_workflow()

    def test_historical_command_body_remains_exact(self):
        old = review.original(review.WORKFLOW)
        new = review.safe_bytes(review.ROOT, review.WORKFLOW)
        for name in ('Rebuild and verify all evidence with networking disabled', 'Replay the exact historical offline workflow'):
            anchor = ('      - name: ' + name + '\n').encode()
            start = old.index(b"          bash -euo pipefail <<'OFFLINE'\n", old.index(anchor))
            start += len(b"          bash -euo pipefail <<'OFFLINE'\n")
            end = old.index(b'          OFFLINE\n', start)
            self.assertIn(old[start:end], new)
        with self.altered_bytes(review.WORKFLOW, lambda raw: raw.replace(
                b'cd "$RUNNER_TEMP/accepted-para6-main5-baseline"', b'cd "$current_repo"', 1)):
            with self.assertRaisesRegex(ValueError, 'Workflow differs'):
                review.verify_workflow()

    def test_retained_para8_card_corruption_is_rejected_live(self):
        accepted = review.module('para6_para8_card_mutation', review.ROOT / review.PARA8 / 'verify_taps.py')
        original_read = accepted.read

        def read(path):
            data = original_read(path)
            if Path(path) == review.ROOT / 'app/src/main/assets/easy-hindi/006.json':
                data['verses']['111']['clauses'][0]['links'][0][4] = 'गलत शब्द'
            return data

        with patch.object(accepted, 'read', side_effect=read), patch.object(review, 'module', return_value=accepted):
            with self.assertRaisesRegex(AssertionError, 'Published runtime differs from current authored row'):
                review.verify_retained_para8()

    def test_retained_para8_wrong_earlier_source_is_rejected_live(self):
        accepted = review.module('para6_para8_continuation_mutation', review.ROOT / review.PARA8 / 'verify_taps.py')
        original_read = accepted.read

        def read(path):
            data = original_read(path)
            relative = Path(path).relative_to(review.ROOT).as_posix()
            if relative == 'source-vault/easy-hindi/surah-007.json':
                row = next(r for r in data if r['ref'] == '7:65')
                for clause in row['clauses']:
                    for part in clause['hindi']:
                        if not part[0] and len(part) == 3:
                            part[2] = 'Q:7:58:W:2'
            elif relative == 'data/easy-hindi/007.json':
                row = next(r for r in data if r['ref'] == '7:65')
                for clause in row['clauses']:
                    for part in clause['hiTokens']:
                        if part.get('continuedFrom'):
                            part['continuedFrom'] = 'Q:7:58:W:2'
            elif relative == 'app/src/main/assets/easy-hindi/007.json':
                for clause in data['verses']['65']['clauses']:
                    for part in clause['hindi']:
                        if not part[0] and len(part) == 3:
                            part[2] = 'Q:7:58:W:2'
            return data

        with patch.object(accepted, 'read', side_effect=read), patch.object(review, 'module', return_value=accepted):
            with self.assertRaisesRegex(AssertionError, 'Missing, extra or wrong-source continued Hindi text'):
                review.verify_retained_para8()

    def test_retained_para5_card_mutation_is_rejected_after_coherent_rebuild(self):
        accepted = review.module('para6_para5_card_mutation', review.ROOT / review.PREVIOUS / 'verify_content.py')
        layers = accepted.load_layers(review.ROOT)
        build, validator = accepted.helpers(review.ROOT)
        canonical = validator.canonical_words(review.ROOT)
        row = layers['source']['4:127']
        row['wordMeanings']['34'].update(baseMeaning='भलाई', contextMeaning='भलाई')
        validator.check_row(row, canonical)
        _, layers['runtime']['4:127'], layers['export']['4:127'] = accepted.compile_row(row, canonical, build)
        with patch.object(accepted, 'load_layers', return_value=layers), patch.object(review, 'module', return_value=accepted):
            with self.assertRaisesRegex(ValueError, '4:127: literal word-card fixture differs at word 34'):
                review.verify_retained_para5()

    def test_retained_para5_outside_scope_preservation_remains_mandatory(self):
        accepted = review.module('para6_para5_preservation_mutation', review.ROOT / review.PREVIOUS / 'verify_content.py')
        layers = accepted.load_layers(review.ROOT)
        layers['source']['4:148']['teacherSummary'] += ' गलत'
        with patch.object(accepted, 'load_layers', return_value=layers), patch.object(review, 'module', return_value=accepted):
            with self.assertRaisesRegex(ValueError, '4:148: outside-scope source row changed'):
                review.verify_retained_para5()

    def test_checkpoint_tree_and_parent_lineage_are_pinned(self):
        original = review.git
        for mutation, message in [('tree', 'content checkpoint tree changed'),
                                  ('published-tree', 'Published Para 6 parent tree changed'),
                                  ('parents', 'Content checkpoint parent lineage changed')]:
            def git(*args, root=review.ROOT):
                if mutation == 'tree' and args == ('rev-parse', review.CONTENT_CHECKPOINT + '^{tree}'):
                    return b'0' * 40 + b'\n'
                if mutation == 'published-tree' and args == ('rev-parse', review.PUBLISHED_PARA6 + '^{tree}'):
                    return b'0' * 40 + b'\n'
                raw = original(*args, root=root)
                if mutation == 'parents' and args == ('cat-file', '-p', review.CONTENT_CHECKPOINT):
                    return raw.replace(('parent ' + review.PUBLISHED_PARA6).encode(), ('parent ' + review.INITIAL_PARA6).encode(), 1)
                return raw
            with self.subTest(mutation=mutation), patch.object(review, 'git', side_effect=git):
                with self.assertRaisesRegex(ValueError, message):
                    review.authenticate_content_checkpoint()

    def test_checkpoint_cannot_change_a_seventh_file(self):
        original = review.git

        def git(*args, root=review.ROOT):
            raw = original(*args, root=root)
            if args == ('ls-tree', '-r', '-z', review.CONTENT_CHECKPOINT):
                before = review.entries()[review.BUILDER][1].encode() + b'\t' + review.BUILDER.encode()
                after = b'0' * 40 + b'\t' + review.BUILDER.encode()
                self.assertIn(before, raw)
                raw = raw.replace(before, after, 1)
            return raw

        with patch.object(review, 'git', side_effect=git):
            with self.assertRaisesRegex(ValueError, 'outside its six reviewed data files'):
                review.authenticate_content_checkpoint()

    def test_checkpoint_rows_must_come_from_the_correct_immutable_parent(self):
        original = review.git
        path = 'data/easy-hindi/004.json'
        for ref in ('4:24', '4:148'):
            def git(*args, root=review.ROOT):
                raw = original(*args, root=root)
                if args == ('show', review.CONTENT_CHECKPOINT + ':' + path):
                    rows = json.loads(raw)
                    next(row for row in rows if row['ref'] == ref)['teacherSummary'] += ' गलत'
                    raw = json.dumps(rows, ensure_ascii=False).encode()
                return raw
            with self.subTest(ref=ref), patch.object(review, 'git', side_effect=git):
                with self.assertRaisesRegex(ValueError, 'Content checkpoint row differs from its reviewed parent'):
                    review.authenticate_content_checkpoint()

    def test_initial_para6_lineage_is_pinned(self):
        original = review.git

        def git(*args, root=review.ROOT):
            if args == ('rev-parse', review.INITIAL_PARA6 + '^{tree}'):
                return b'0' * 40 + b'\n'
            return original(*args, root=root)

        with patch.object(review, 'git', side_effect=git):
            with self.assertRaisesRegex(ValueError, 'Initial Para 6 publication tree changed'):
                review.verify_retained_para5()

    def test_exact_baseline_snapshot_and_wrong_head(self):
        review.authenticate_snapshot(self.snapshot)
        original = review.git

        def git(*args, root=review.ROOT):
            return b'0' * 40 + b'\n' if args == ('rev-parse', 'HEAD') else original(*args, root=root)

        with patch.object(review, 'git', side_effect=git):
            with self.assertRaisesRegex(ValueError, 'Wrong accepted replay commit'):
                review.authenticate_snapshot(self.snapshot)

    def test_current_checkout_cannot_masquerade_as_history(self):
        with self.assertRaisesRegex(ValueError, 'separate checkout'):
            review.authenticate_snapshot(review.ROOT)

    def test_mutated_baseline_input_is_rejected(self):
        with self.altered_bytes('source-vault/easy-hindi/surah-004.json', lambda raw: raw + b' '):
            with self.assertRaisesRegex(ValueError, 'Accepted replay input changed'):
                review.authenticate_snapshot(self.snapshot)


if __name__ == '__main__':
    unittest.main()
