#!/usr/bin/env python3
"""Focused controls for the exact Para 10 / accepted Para 12 publication union."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import integration as review


class Main12Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('combined_test_helpers',review.ROOT/review.HELPER)
        temporary = Path(os.environ.get('RUNNER_TEMP','/tmp'))
        cls.snapshots = {'para10':(temporary/'accepted-para10').resolve(),
                         'para12':(temporary/'accepted-main12').resolve()}

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root,path,mode=None):
            raw = original(root,path,mode)
            return transform(raw) if path == relative else raw

        return patch.object(review,'safe_bytes',side_effect=read)

    def test_complete_current_union_and_live_semantics(self):
        result = review.verify()
        self.assertEqual((result['status'],result['authenticatedUnionFiles'],result['exactPara10Imports'],
                          result['mergedFiles']),('PASS',3416,59,5))
        self.assertEqual(result['nativeUnion'],{'sharedMethods':280,'para10Additions':4,
                                               'para12Additions':1,'combinedMethods':285})
        self.assertEqual(result['liveSemantics']['para10'],{'status':'PASS','tests':6})
        self.assertEqual((result['liveSemantics']['para12']['status'],result['liveSemantics']['para12']['ayahs']),
                         ('PASS',170))

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT,lambda raw:raw+b' '):
            with self.assertRaisesRegex(ValueError,'combined publication receipt'):
                review.load_contract()

    def test_exact_para10_content_controls_and_evidence_cannot_change(self):
        receipt = review.load_contract()
        cases = [('source-vault/easy-hindi/surah-008.json','Exact Para 10 import changed'),
                 (review.PYTHON_TESTS,'Exact Para 10 import changed'),
                 (review.P10+'/publication.json','Original Para 10 evidence changed')]
        for path,message in cases:
            with self.subTest(path=path), self.altered_bytes(path,lambda raw:raw+b'\n'):
                with self.assertRaisesRegex(ValueError,message):
                    review.verify_files(receipt)

    def test_accepted_para12_content_and_sealed_history_cannot_change(self):
        receipt = review.load_contract()
        for path in ('source-vault/easy-hindi/surah-011.json',review.P12+'/corrections.json'):
            with self.subTest(path=path), self.altered_bytes(path,lambda raw:raw+b'\n'):
                with self.assertRaisesRegex(ValueError,'Accepted Para 12 main input changed'):
                    review.verify_files(receipt)

    def test_five_merge_files_and_new_evidence_are_sealed(self):
        receipt = review.load_contract()
        cases = [(review.NATIVE,'Reviewed merge changed'),
                 (review.DIRECTORY+'/README.md','Combined review evidence changed')]
        for path,message in cases:
            with self.subTest(path=path), self.altered_bytes(path,lambda raw:raw+b'\n'):
                with self.assertRaisesRegex(ValueError,message):
                    review.verify_files(receipt)

    def test_both_historical_metadata_objects_are_retained(self):
        for key in ('paraTenFreshReview','paraTwelveFreshReview'):
            def change(raw):
                data = json.loads(raw)
                data[key]['edition'] = review.EDITION
                return json.dumps(data,ensure_ascii=False).encode()
            with self.subTest(key=key), self.altered_bytes(review.MANIFEST,change):
                with self.assertRaisesRegex(ValueError,'exact accepted metadata union'):
                    review.verify_metadata(self.helper)

    def test_builder_logic_cannot_change_during_metadata_union(self):
        with self.altered_bytes(review.BUILDER,lambda raw:raw+b'\npass\n'):
            with self.assertRaisesRegex(ValueError,'Builder algorithm changed'):
                review.verify_metadata(self.helper)

    def test_every_native_lineage_and_para10_helpers_are_retained(self):
        ten,_ = self.helper.native_methods(review.original('para10',review.NATIVE))
        twelve,_ = self.helper.native_methods(review.original('para12',review.NATIVE))
        cases = [('common',sorted(set(ten)&set(twelve))[0]),
                 ('para10',sorted(set(ten)-set(twelve))[0]),
                 ('para12',sorted(set(twelve)-set(ten))[0])]
        for lineage,name in cases:
            body = (ten if name in ten else twelve)[name].encode()
            with self.subTest(lineage=lineage), self.altered_bytes(review.NATIVE,lambda raw:raw.replace(body,b'',1)):
                with self.assertRaisesRegex(ValueError,'exact 280 \\+ 4 \\+ 1 union'):
                    review.verify_native(self.helper)
        with self.altered_bytes(review.NATIVE,lambda raw:raw+b'\n// Unreviewed helper change.\n'):
            with self.assertRaisesRegex(ValueError,'exact 280 \\+ 4 \\+ 1 union'):
                review.verify_native(self.helper)

    def test_all_historical_workflow_arguments_are_preserved(self):
        ten = review.historical_routes('para10',review.P10,'--accepted-para15-test')
        twelve = review.historical_routes('para12',review.P12,'--previous-script')
        self.assertEqual(ten,twelve)
        self.assertEqual(sum(ten.values()),14)
        marker = b' --prior-accepted-snapshot "$RUNNER_TEMP/accepted-para23-publication"'
        self.assertIn(marker,review.safe_bytes(review.ROOT,review.WORKFLOW))
        with self.altered_bytes(review.WORKFLOW,lambda raw:raw.replace(marker,b'',1)):
            with self.assertRaisesRegex(ValueError,'Workflow differs beyond accepted lineage routing'):
                review.verify_workflow()

    def test_both_exact_accepted_snapshots_are_authenticated(self):
        for lineage,snapshot in self.snapshots.items():
            with self.subTest(lineage=lineage):
                review.authenticate_snapshot(lineage,snapshot)

    def test_dirty_snapshot_from_either_lineage_is_rejected(self):
        original = review.safe_bytes
        for lineage,snapshot in self.snapshots.items():
            def read(root,path,mode=None):
                raw = original(root,path,mode)
                return raw+b'\n' if Path(root).resolve()==snapshot and path==review.BUILDER else raw
            with self.subTest(lineage=lineage), patch.object(review,'safe_bytes',side_effect=read):
                with self.assertRaisesRegex(ValueError,'Accepted lineage replay input changed'):
                    review.authenticate_snapshot(lineage,snapshot)

    def test_one_lineage_cannot_substitute_for_the_other(self):
        with self.assertRaisesRegex(ValueError,'Wrong accepted lineage commit or tree'):
            review.authenticate_snapshot('para10',self.snapshots['para12'])

    def test_parent_flags_remain_unchanged_and_relative_snapshot_is_canonicalized(self):
        forwarded = ['--accepted-test','test_review.py','--baseline-snapshot','/tmp/old-parent',
                     '--parent-test','test_integration.py','--replay-parent','para26',
                     '--prior-accepted-snapshot','/tmp/prior-publication','--previous-script','verify.py']
        snapshot = self.snapshots['para12']
        args = ['integration.py','--lineage-snapshot',os.path.relpath(snapshot,Path.cwd()),*forwarded]
        with patch.object(sys,'argv',args), patch.object(review,'verify',return_value={'status':'PASS'}) as verify, \
                patch.object(review,'authenticate_snapshot') as authenticate, \
                patch.object(subprocess,'run') as run, contextlib.redirect_stdout(io.StringIO()):
            review.main()
        self.assertEqual(run.call_args.args[0],[sys.executable,'-B',str(snapshot/review.P12/'integration.py'),*forwarded])
        self.assertEqual(run.call_args.kwargs['cwd'],snapshot)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual((verify.call_count,authenticate.call_count),(2,2))
        self.assertEqual(authenticate.call_args.args,('para12',snapshot))

    def test_lineage_scripts_and_current_gate_use_their_own_authenticated_checkout(self):
        cases = [('para10','test_integration.py'),('para12','test_review.py'),('para12','verify.py'),
                 ('para10',None),('para12',None)]
        for lineage,script in cases:
            snapshot = self.snapshots[lineage]
            flags = ['--lineage-script',script] if script else ['--lineage-current-only']
            args = ['integration.py','--accepted-lineage',lineage,'--lineage-snapshot',str(snapshot),*flags]
            with self.subTest(lineage=lineage,script=script), patch.object(sys,'argv',args), \
                    patch.object(review,'verify',return_value={'status':'PASS'}), \
                    patch.object(review,'authenticate_snapshot') as authenticate, \
                    patch.object(subprocess,'run') as run, contextlib.redirect_stdout(io.StringIO()):
                review.main()
            directory = review.P10 if lineage=='para10' else review.P12
            expected = [sys.executable,'-B',str(snapshot/directory/(script or 'integration.py'))]
            self.assertEqual(run.call_args.args[0],expected+([] if script else ['--current-only']))
            self.assertEqual(run.call_args.kwargs['cwd'],snapshot)
            self.assertEqual(authenticate.call_count,2)
            self.assertEqual(authenticate.call_args.args,(lineage,snapshot))

    def test_failed_replay_still_reauthenticates_both_trees(self):
        args = ['integration.py','--accepted-lineage','para10','--lineage-current-only']
        with patch.object(sys,'argv',args), patch.object(review,'verify',return_value={'status':'PASS'}) as verify, \
                patch.object(review,'authenticate_snapshot') as authenticate, \
                patch.object(subprocess,'run',side_effect=subprocess.CalledProcessError(1,'accepted')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual((verify.call_count,authenticate.call_count),(2,2))

    def test_incompatible_flags_cannot_drop_a_requested_history_gate(self):
        cases = [(['--combined-current-only','--accepted-test','test_review.py'],'Combined-only cannot skip'),
                 (['--lineage-current-only','--previous-script','verify.py'],'Lineage current-only cannot drop'),
                 (['--lineage-script','test_review.py','--accepted-test','test_review.py'],'direct lineage script cannot replace'),
                 (['--accepted-lineage','para10','--lineage-script','test_review.py'],'Script does not belong')]
        for flags,message in cases:
            with self.subTest(flags=flags), patch.object(sys,'argv',['integration.py',*flags]), \
                    patch.object(review,'verify') as verify:
                with self.assertRaisesRegex(ValueError,message):
                    review.main()
            verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
