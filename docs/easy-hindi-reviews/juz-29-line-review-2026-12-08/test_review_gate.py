#!/usr/bin/env python3
"""Negative controls use copied data; they never edit Quran sources or fixtures."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import tempfile
import unittest

import preserve_main as P
import verify_review as V


def payload(value):
    return json.dumps(value,ensure_ascii=False).encode()


class LiveReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers=V.read_layers()
        cls.canonical=V.canonical_words(V.ROOT)
        _,cls.cards=V.verify_layers(cls.layers,cls.canonical)

    def fixture(self,kind,ref,word=None):
        return copy.deepcopy(next(case for case in V.load(V.HERE/f'{kind}-cases.json')
                                  if case['ref']==ref and (word is None or case.get('word')==word)))

    def test_all_independent_oracles_pass(self):
        self.assertEqual(V.verify_oracles(self.layers,self.cards),V.CASE_COUNTS)

    def test_forward_relative_cannot_highlight_neighbor(self):
        layers=copy.deepcopy(self.layers)
        row=layers['runtime']['67:1']
        fragment=next(part for c in row['clauses'] for part in c['hindi'] if part[1]=='जिस')
        fragment.append([3])
        with self.assertRaisesRegex(ValueError,'Exact literal characters'):
            V.verify_case('literal',self.fixture('literal','67:1',3),layers,self.cards)

    def test_reverse_suffix_cannot_select_the_verb(self):
        for ref,suffix,verb in [('71:1',11,12),('74:37',4,5),('75:4',4,5),('75:40',5,6)]:
            case=self.fixture('reverse',ref,suffix);case['word']=verb
            with self.subTest(ref=ref),self.assertRaisesRegex(ValueError,'Exact reverse owner'):
                V.verify_case('reverse',case,self.layers,self.cards)

    def test_intrinsic_negative_cannot_select_a_neighbor(self):
        case=next(copy.deepcopy(c) for c in V.load(V.HERE/'reverse-cases.json')
                  if c['ref']=='72:23' and c['text']=='न')
        case['word']=8
        with self.assertRaisesRegex(ValueError,'Exact reverse owner'):
            V.verify_case('reverse',case,self.layers,self.cards)

    def test_wrong_card_or_note_is_rejected(self):
        for field,value in [('contextMeaning','गलत'),('baseMeaning','गलत'),('teacherNote','')]:
            cards=copy.deepcopy(self.cards);cards[('75:4',4)][field]=value
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'Independent card'):
                V.verify_case('note',self.fixture('note','75:4',4),self.layers,cards)

    def test_source_export_and_runtime_drift_is_rejected(self):
        for layer,field in [('source','fullAyahEasy'),('runtime','fullAyahEasy'),('export','fullAyahEasy')]:
            layers=copy.deepcopy(self.layers);layers[layer]['67:1'][field]+=' बदला'
            with self.subTest(layer=layer),self.assertRaises((ValueError,AssertionError)):
                V.verify_layers(layers,self.canonical)

    def test_arabic_text_and_position_are_checked(self):
        for field,value in [('text','غلط'),('id','w999')]:
            layers=copy.deepcopy(self.layers)
            layers['export']['67:1']['clauses'][0]['arTokens'][0][field]=value
            with self.subTest(field=field),self.assertRaises((ValueError,AssertionError)):
                V.verify_layers(layers,self.canonical)

    def test_ownership_and_shared_neighbor_mutations_are_rejected(self):
        for shared in (False,True):
            layers=copy.deepcopy(self.layers)
            part=next(p for c in layers['runtime']['74:31']['clauses'] for p in c['hindi'] if p[1]=='जिन')
            if shared:part.append([31])
            else:part[0]=31
            with self.subTest(shared=shared),self.assertRaisesRegex(ValueError,'Runtime differs'):
                V.verify_layers(layers,self.canonical)

    def test_nonlocal_continuation_cannot_name_another_word(self):
        layers=copy.deepcopy(self.layers)
        part=next(p for c in layers['runtime']['69:34']['clauses'] for p in c['hindi'] if p[0]==0)
        part[2]='Q:69:33:W:3'
        with self.assertRaisesRegex(ValueError,'Runtime differs'):
            V.verify_layers(layers,self.canonical)

    def test_explained_neutral_fragment_cannot_be_claimed_by_local_word(self):
        layers=copy.deepcopy(self.layers)
        part=next(p for c in layers['runtime']['72:23']['clauses'] for p in c['hindi'] if p[0]==0)
        part[0]=2
        with self.assertRaisesRegex(ValueError,'Runtime differs'):
            V.verify_layers(layers,self.canonical)

    def test_clause_boundary_and_visible_note_must_match(self):
        for wrong in ('range','note'):
            case=self.fixture('native-clause','68:51')
            if wrong=='range':case['ranges']=[[1,12]]
            else:case['noteCases'][0]['contains']='असत्य नोट'
            with self.subTest(wrong=wrong),self.assertRaisesRegex(ValueError,'Independent clause'):
                V.verify_case('native-clause',case,self.layers,self.cards)

    def test_full_translation_and_summary_must_match(self):
        for field in ('text','summary'):
            case=self.fixture('full-text','75:11');case[field]='गलत वाक्य'
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'Independent'):
                V.verify_case('full-text',case,self.layers,self.cards)

    def test_empty_or_deleted_authored_cases_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para29-oracle-control-') as temporary:
            directory=Path(temporary)
            for kind in V.CASE_COUNTS:
                (directory/f'{kind}-cases.json').write_bytes((V.HERE/f'{kind}-cases.json').read_bytes())
            cases=V.load(directory/'reverse-cases.json');cases.pop()
            (directory/'reverse-cases.json').write_bytes(payload(cases))
            with self.assertRaisesRegex(ValueError,'inventory changed'):
                V.verify_oracles(self.layers,self.cards,directory)


class PreservationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native_before=P.git('show',P.BASE+':'+P.NATIVE)
        cls.native_after=(P.ROOT/P.NATIVE).read_bytes()
        cls.inline=V.load(P.HERE/'native-inline-reconciliation.json')
        cls.ledger=V.load(P.HERE/'legacy-reconciliation.json')
        cls.path='docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json'
        cls.fixtures_before=P.git('show',P.BASE+':'+cls.path)
        cls.fixtures_after=(P.ROOT/cls.path).read_bytes()
        cls.manifest=P.git('show',P.BASE+':data/easy-hindi/manifest.json')

    def test_native_inventory_and_exact_reconciliation_pass(self):
        self.assertEqual(P.verify_native(self.native_before,self.native_after,self.inline),208)

    def test_native_method_deletion_and_body_change_are_rejected(self):
        method=next(iter(P.native_methods(self.native_before)[0].values())).encode()
        for replacement in (b'',method.replace(b'{',b'{ /* changed assertion */',1)):
            changed=self.native_after.replace(method,replacement,1)
            self.assertNotEqual(changed,self.native_after)
            with self.assertRaisesRegex(ValueError,'Native inventory|Accepted native method'):
                P.verify_native(self.native_before,changed,self.inline)

    def test_inline_reconciliation_cannot_hide_another_change(self):
        ledger=copy.deepcopy(self.inline);ledger[0]['after']=ledger[0]['after'].replace('74,45,2','74,45,3')
        with self.assertRaisesRegex(ValueError,'Only the four independently authored'):
            P.verify_native(self.native_before,self.native_after,ledger)

    def test_shared_helpers_are_frozen_after_review(self):
        with self.assertRaisesRegex(ValueError,'Shared native helper'):
            P.verify_native(self.native_before,self.native_after+b'\n// changed helper\n',self.inline)

    def test_exact_legacy_changes_pass_and_other_rows_stay_identical(self):
        count=0
        for path in P.LEGACY:
            count+=P.verify_legacy(P.git('show',P.BASE+':'+path),(P.ROOT/path).read_bytes(),path,self.ledger)
        self.assertEqual(count,124)

    def test_legacy_case_deletion_or_identity_change_is_rejected(self):
        rows=json.loads(self.fixtures_after)
        removed=rows[:-1];renamed=copy.deepcopy(rows);renamed[0]['word']+=1
        for changed in (removed,renamed):
            with self.assertRaisesRegex(ValueError,'inventory changed|Unrecorded'):
                P.verify_legacy(self.fixtures_before,payload(changed),self.path,self.ledger)

    def test_para30_change_cannot_enter_the_reconciliation_ledger(self):
        rows=json.loads(self.fixtures_after);index=next(i for i,c in enumerate(rows) if c['ref'].startswith('78:'))
        before=copy.deepcopy(rows[index]);rows[index]['pieces'][0]['text']='गलत'
        ledger=self.ledger+[{'path':self.path,'index':index,'before':before,'after':rows[index],'reason':'unsupported'}]
        with self.assertRaisesRegex(ValueError,'outside Para 29'):
            P.verify_legacy(self.fixtures_before,payload(rows),self.path,ledger)

    def test_legacy_word_identity_cannot_change_even_with_a_ledger(self):
        ledger=copy.deepcopy(self.ledger);row=next(r for r in ledger if r['path']==self.path)
        row['after']['word']+=1;rows=json.loads(self.fixtures_after);rows[row['index']]=row['after']
        with self.assertRaisesRegex(ValueError,'word identity'):
            P.verify_legacy(self.fixtures_before,payload(rows),self.path,ledger)

    def test_prior_metadata_and_outside_surah_entries_are_preserved(self):
        for target in ('prior','surah'):
            changed=json.loads(self.manifest)
            if target=='prior':changed['paraTwentyEightWordReview']['wordCount']=0
            else:changed['surahs'][0]['wordCount']=0
            with self.subTest(target=target),self.assertRaisesRegex(ValueError,'audit metadata|outside Para 29'):
                P.verify_manifest(self.manifest,payload(changed))

    def test_latest_audit_receipt_must_be_retained(self):
        changed=json.loads(self.manifest);changed['latestAudit']={'ref':'replacement'}
        with self.assertRaisesRegex(ValueError,'Previous latest-audit'):
            P.verify_manifest(self.manifest,payload(changed))

    def test_builder_logic_cannot_change_with_metadata(self):
        before=P.git('show',P.BASE+':'+P.BUILDER);after=(P.ROOT/P.BUILDER).read_bytes()
        P.verify_builder(before,after)
        with self.assertRaisesRegex(ValueError,'builder logic'):
            P.verify_builder(before,after+b'\nraise RuntimeError("mutated")\n')

    def test_historical_workflow_checks_cannot_be_removed(self):
        before=P.git('show',P.BASE+':'+P.WORKFLOW);after=(P.ROOT/P.WORKFLOW).read_bytes()
        P.verify_workflow(before,after)
        changed=after.replace(b'python3 tools/test_easy_hindi_validation.py',b'true # disabled Hindi tests',1)
        self.assertNotEqual(changed,after)
        with self.assertRaisesRegex(ValueError,'workflow steps'):
            P.verify_workflow(before,changed)


if __name__=='__main__':
    unittest.main(verbosity=2)
