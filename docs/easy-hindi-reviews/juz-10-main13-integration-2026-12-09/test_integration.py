#!/usr/bin/env python3
"""Focused controls for the published Para 10/main12 / accepted Para 13 union."""
import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import unittest
from unittest.mock import patch

import integration as review


class Main13Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = review.module('combined_test_helpers',review.ROOT/review.HELPER)
        temporary = Path(os.environ.get('RUNNER_TEMP','/tmp'))
        cls.snapshots = {'combined':(temporary/'accepted-para10-main12').resolve(),
                         'para13':(temporary/'accepted-main13').resolve()}

    def altered_bytes(self, relative, transform):
        original = review.safe_bytes

        def read(root,path,mode=None):
            raw = original(root,path,mode)
            return transform(raw) if path == relative else raw

        return patch.object(review,'safe_bytes',side_effect=read)

    def test_complete_current_union_and_live_semantics(self):
        result = review.verify()
        self.assertEqual((result['status'],result['authenticatedUnionFiles'],result['exactPublishedImports'],
                          result['mergedFiles']),('PASS',3484,89,5))
        self.assertEqual(result['nativeUnion'],{'publishedMethods':285,'incomingRetainedMethods':281,
                                               'combinedMethods':285,'allMethodBodiesRetained':True,'exactThreeWayMerge':True})
        self.assertEqual(result['liveSemantics']['para10'],{'status':'PASS','tests':6})
        self.assertEqual((result['liveSemantics']['para13']['status'],result['liveSemantics']['para13']['ayahs']),
                         ('PASS',154))
        self.assertEqual(result['retainedPara12'],{'ayahs':170,'exactLayerRows':510})

    def test_changed_receipt_is_rejected(self):
        with self.altered_bytes(review.CONTRACT,lambda raw:raw+b' '):
            with self.assertRaisesRegex(ValueError,'combined publication receipt'):
                review.load_contract()

    def test_exact_para10_content_controls_and_evidence_cannot_change(self):
        receipt = review.load_contract()
        cases = [('source-vault/easy-hindi/surah-008.json','Exact published import changed'),
                 (review.PYTHON_TESTS,'Exact published import changed'),
                 (review.P10+'/publication.json','Published Para 10/main12 evidence changed'),
                 (review.PREVIOUS+'/publication.json','Published Para 10/main12 evidence changed')]
        for path,message in cases:
            with self.subTest(path=path), self.altered_bytes(path,lambda raw:raw+b'\n'):
                with self.assertRaisesRegex(ValueError,message):
                    review.verify_files(receipt)

    def test_accepted_para13_content_and_sealed_history_cannot_change(self):
        receipt = review.load_contract()
        for path in ('source-vault/easy-hindi/surah-012.json',review.P13+'/changes.json'):
            with self.subTest(path=path), self.altered_bytes(path,lambda raw:raw+b'\n'):
                with self.assertRaisesRegex(ValueError,'Accepted Para 13 main input changed'):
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
        for key in ('paraTenFreshReview','paraTwelveFreshReview','paraThirteenFreshReview'):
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

    def test_every_native_lineage_and_both_helper_changes_are_retained(self):
        before,_ = self.helper.native_methods(review.original('combined',review.NATIVE))
        common,_ = self.helper.native_methods(review.original('common',review.NATIVE))
        cases = [('common',sorted(common)[0]),
                 ('para10',sorted(set(before)-set(common))[0]),
                 ('para12','juzTwelveFreshVerbCardKeepsExactIndependentHindiOwners')]
        for lineage,name in cases:
            body = before[name].encode()
            with self.subTest(lineage=lineage), self.altered_bytes(review.NATIVE,lambda raw:raw.replace(body,b'',1)):
                with self.assertRaisesRegex(ValueError,'exact accepted three-way merge'):
                    review.verify_native(self.helper)
        with self.altered_bytes(review.NATIVE,lambda raw:raw+b'\n// Unreviewed helper change.\n'):
            with self.assertRaisesRegex(ValueError,'exact accepted three-way merge'):
                review.verify_native(self.helper)

    def test_shared_surah_cannot_change_a_retained_para12_row(self):
        def change(raw):
            rows = json.loads(raw)
            next(row for row in rows if row['ref']=='12:52')['teacherSummary'] += ' बदला।'
            return json.dumps(rows,ensure_ascii=False).encode()
        with self.altered_bytes('source-vault/easy-hindi/surah-012.json',change):
            with self.assertRaisesRegex(ValueError,'Retained Para 12 source/runtime/export row changed: 12:52'):
                review.verify_retained_para12()

    def test_all_historical_workflow_arguments_are_preserved(self):
        self.assertEqual(len(review.historical_routes('common',review.P12)),14)
        self.assertEqual(len(review.historical_routes('combined',review.PREVIOUS)),17)
        self.assertEqual(len(review.historical_routes('para13',review.P13)),15)
        self.assertEqual(len(review.previous_extra_routes()),3)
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
            review.authenticate_snapshot('combined',self.snapshots['para13'])

    def test_parent_flags_remain_unchanged_and_relative_snapshot_is_canonicalized(self):
        cases = [('para13',shlex.split(tail)) for tail in review.historical_routes('para13',review.P13)]
        cases += [('combined',shlex.split(tail)) for tail in review.previous_extra_routes()]
        cases += [('combined',['--lineage-snapshot','../older','--lineage-script','test_review.py']),
                  ('para13',['--snapshot','../older13','--accepted-check','test_review.py'])]
        for lineage,forwarded in cases:
            snapshot = self.snapshots[lineage]
            args = ['integration.py','--main13-lineage',lineage,'--main13-snapshot',
                    os.path.relpath(snapshot,Path.cwd()),*forwarded]
            with self.subTest(lineage=lineage,forwarded=forwarded), patch.object(sys,'argv',args), \
                    patch.object(review,'verify',return_value={'status':'PASS'}) as verify, \
                    patch.object(review,'authenticate_snapshot') as authenticate, \
                    patch.object(subprocess,'run') as run, contextlib.redirect_stdout(io.StringIO()):
                review.main()
            directory = review.PREVIOUS if lineage=='combined' else review.P13
            self.assertEqual(run.call_args.args[0],[sys.executable,'-B',str(snapshot/directory/'integration.py'),*forwarded])
            self.assertEqual(run.call_args.kwargs['cwd'],snapshot)
            self.assertTrue(run.call_args.kwargs['check'])
            self.assertEqual((verify.call_count,authenticate.call_count),(2,2))
            self.assertEqual(authenticate.call_args.args,(lineage,snapshot))

    def test_lineage_scripts_and_current_gate_use_their_own_authenticated_checkout(self):
        cases = [('combined','test_integration.py'),('para13','test_review.py'),('para13','verify.py'),
                 ('combined',None),('para13',None)]
        for lineage,script in cases:
            snapshot = self.snapshots[lineage]
            flags = ['--main13-script',script] if script else ['--main13-lineage-current-only']
            args = ['integration.py','--main13-lineage',lineage,'--main13-snapshot',str(snapshot),*flags]
            with self.subTest(lineage=lineage,script=script), patch.object(sys,'argv',args), \
                    patch.object(review,'verify',return_value={'status':'PASS'}), \
                    patch.object(review,'authenticate_snapshot') as authenticate, \
                    patch.object(subprocess,'run') as run, contextlib.redirect_stdout(io.StringIO()):
                review.main()
            directory = review.PREVIOUS if lineage=='combined' else review.P13
            expected = [sys.executable,'-B',str(snapshot/directory/(script or 'integration.py'))]
            current = '--combined-current-only' if lineage=='combined' else '--current-only'
            self.assertEqual(run.call_args.args[0],expected+([] if script else [current]))
            self.assertEqual(run.call_args.kwargs['cwd'],snapshot)
            self.assertEqual(authenticate.call_count,2)
            self.assertEqual(authenticate.call_args.args,(lineage,snapshot))

    def test_failed_replay_still_reauthenticates_both_trees(self):
        args = ['integration.py','--main13-lineage','combined','--main13-lineage-current-only']
        with patch.object(sys,'argv',args), patch.object(review,'verify',return_value={'status':'PASS'}) as verify, \
                patch.object(review,'authenticate_snapshot') as authenticate, \
                patch.object(subprocess,'run',side_effect=subprocess.CalledProcessError(1,'accepted')):
            with self.assertRaises(subprocess.CalledProcessError):
                review.main()
        self.assertEqual((verify.call_count,authenticate.call_count),(2,2))

    def test_incompatible_flags_cannot_drop_a_requested_history_gate(self):
        cases = [(['--main13-current-only','--accepted-test','test_review.py'],'Combined-only cannot skip'),
                 (['--main13-lineage-current-only','--previous-script','verify.py'],'Lineage current-only cannot drop'),
                 (['--main13-script','test_review.py','--accepted-test','test_review.py'],'direct lineage script cannot replace'),
                 (['--main13-lineage','combined','--main13-script','test_review.py'],'Script does not belong')]
        for flags,message in cases:
            with self.subTest(flags=flags), patch.object(sys,'argv',['integration.py',*flags]), \
                    patch.object(review,'verify') as verify:
                with self.assertRaisesRegex(ValueError,message):
                    review.main()
            verify.assert_not_called()


if __name__ == '__main__':
    unittest.main()
