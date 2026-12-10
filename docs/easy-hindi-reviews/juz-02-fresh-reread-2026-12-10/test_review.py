#!/usr/bin/env python3
"""Regression controls for actual Para 2 ownership and meaning defects."""
import copy
import json
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import verify as audit

class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers=audit.load();cls.before=audit.load(baseline=True);cls.helper=audit.helpers()
        validator=audit.module('para2_control_validator',audit.ROOT/'tools/validate_easy_hindi.py')
        cls.canonical=validator.canonical_words(audit.ROOT)
        cls.views,cls.counts=audit.content_checks(cls.layers,cls.canonical,cls.helper)
        cls.fixtures={kind:json.loads((HERE/name).read_text()) for kind,name in audit.FIXTURE_FILES.items()}
    def failures(self,views):return self.helper.fixture_checks(views,self.fixtures)['failures']
    def test_current_complete_review_passes(self):self.assertEqual(audit.verify()['status'],'PASS')
    def test_previous_data_exposes_real_corrected_defects(self):
        views={r:self.helper.verse_view(self.before[2]['verses'][r.split(':')[1]]) for r in audit.refs()}
        failed={x['ref'] for x in self.failures(views)}
        self.assertTrue({'2:153','2:154','2:165','2:169','2:177','2:185','2:197','2:237','2:247','2:248'}<=failed)
    def test_primary_case_cannot_move_to_shared_neighbor(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:153']['spans'] if s['text'].strip()=='से')
        self.assertEqual(span['primary'],[5]);self.assertIn(6,span['owners']);span['primary']=[6]
        self.assertTrue(any(x['ref']=='2:153' and x['kind']=='reverse' for x in self.failures(views)))
    def test_possessive_cannot_leak_to_path_noun(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:154']['spans'] if s['text'].strip()=='अल्लाह की');span['owners'].add(6)
        self.assertTrue(any(x['ref']=='2:154' and x['kind']=='literal' for x in self.failures(views)))
    def test_shared_purpose_does_not_add_an_extra_subject(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:185']['spans'] if s['text']==' तुम');self.assertNotIn(43,span['owners']);span['owners'].add(43)
        self.assertTrue(any(x['ref']=='2:185' and x['word']==43 for x in self.failures(views)))
    def test_giving_recipients_cannot_select_slave_emancipation(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:177']['spans'] if 'ग़ुलामों' in s['text']);span['owners'].add(23)
        self.assertTrue(any(x['ref']=='2:177' and x['word']==23 for x in self.failures(views)))
    def test_second_prohibition_keeps_first_negative_owner(self):
        views=copy.deepcopy(self.views);spans=[s for s in views['2:197']['spans'] if s['text'].strip()=='न'];self.assertEqual(spans[1]['primary'],[8]);spans[1]['primary']=[10]
        self.assertTrue(any(x['ref']=='2:197' and x['kind']=='reverse' for x in self.failures(views)))
    def test_conjunction_does_not_select_waiver_verb(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:237']['spans'] if s['text']=='और');span['owners'].add(24)
        self.assertTrue(any(x['ref']=='2:237' and x['word']==24 for x in self.failures(views)))
    def test_both_households_keep_shared_ergative(self):
        views=copy.deepcopy(self.views);span=next(s for s in views['2:248']['spans'] if s['text'].strip()=='ने' and 17 in s['owners']);span['owners'].remove(17)
        self.assertTrue(any(x['ref']=='2:248' and x['word']==17 for x in self.failures(views)))
    def test_runtime_card_drift_is_not_hidden_by_export(self):
        layers=copy.deepcopy(self.layers);link=next(l for c in layers[2]['verses']['247']['clauses'] for l in c['links'] if l[0]==42);link[2]='सबको घेरे हुए है'
        with self.assertRaisesRegex(ValueError,'Runtime/export word card differs'):audit.content_checks(layers,self.canonical,self.helper)
    def test_arabic_source_letters_remain_exact(self):
        layers=copy.deepcopy(self.layers);layers[1][141]['clauses'][0]['arTokens'][0]['text']+='ا'
        with self.assertRaisesRegex(ValueError,'Canonical Arabic altered'):audit.content_checks(layers,self.canonical,self.helper)
    def test_neighboring_paras_remain_unchanged(self):
        for n in (141,253):
            layers=copy.deepcopy(self.layers);layers[0][n-1]['teacherSummary']+=' बदलाव'
            with self.assertRaisesRegex(ValueError,'Out-of-scope ayah changed'):audit.scope_checks(self.before,layers)
    def test_unreviewed_later_wording_invalidates_reading(self):
        layers=copy.deepcopy(self.layers);layers[0][176]['teacherSummary']+=' बदलाव'
        with self.assertRaisesRegex(ValueError,'Data changed after final reading'):audit.reading_checks(audit.ROOT,layers,self.before)

if __name__=='__main__':unittest.main()
