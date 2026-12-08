#!/usr/bin/env python3
"""Regression controls for the specific Para 22 meaning/selection failures."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('review22',HERE/'verify.py')
V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)

class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers=V.read_layers()
        cls.literal=json.loads((HERE/'literal-cases.json').read_text())
        cls.reverse=json.loads((HERE/'reverse-cases.json').read_text())

    def literal_for(self,ref,word):
        return next(c for c in self.literal if c['ref']==ref and c['word']==word)

    def test_reviewed_expectations_pass(self):
        result=V.verify_oracles(self.layers)
        self.assertEqual(result['bodyWords'],2638)
        self.assertEqual(result['neutralHindiTargets'],14)
        self.assertEqual(result['continuedHindiTargets'],2)

    def test_far_away_and_cannot_attach_to_dispersion_verb(self):
        row=copy.deepcopy(self.layers['source']['34:19'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[:2]==[19,'और '])
        part[0]=10
        with self.assertRaisesRegex(ValueError,'Literal selection'):
            V.verify_literal(row,self.literal_for('34:19',19))

    def test_auxiliary_cannot_spill_to_neighbouring_verb(self):
        row=copy.deepcopy(self.layers['source']['33:53'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==29)
        part.append([30])
        with self.assertRaisesRegex(ValueError,'Literal selection'):
            V.verify_literal(row,self.literal_for('33:53',30))

    def test_case_marker_cannot_move_to_quran_noun(self):
        row=copy.deepcopy(self.layers['source']['34:31'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[:2]==[6,'पर '])
        part[0]=7
        case=next(c for c in self.reverse if c['ref']=='34:31' and c['text']=='पर')
        with self.assertRaisesRegex(ValueError,'Reverse owner'):
            V.verify_reverse(row,case)

    def test_whose_suffix_is_not_owned_by_relative_pronoun(self):
        row=copy.deepcopy(self.layers['source']['33:32'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[:2]==[15,'के '])
        part[0]=13
        with self.assertRaisesRegex(ValueError,'Literal selection'):
            V.verify_literal(row,self.literal_for('33:32',13))

    def test_continuation_must_open_the_actual_previous_verb(self):
        layers=copy.deepcopy(self.layers)
        for c in layers['source']['35:20']['clauses']:
            for p in c['hindi']:
                if len(p)==3 and p[0]==0: p[2]='Q:35:19:W:1'
        with self.assertRaisesRegex(ValueError,'Only reviewed continuations'):
            V.verify_oracles(layers)

    def test_ellipsis_requires_visible_explanation(self):
        layers=copy.deepcopy(self.layers)
        for c in layers['source']['34:12']['clauses']: c['note']='हवा का वर्णन है।'
        with self.assertRaisesRegex(ValueError,'Visible ellipsis explanation'):
            V.verify_oracles(layers)

    def test_new_unlinked_words_cannot_use_ellipsis_allowlist(self):
        layers=copy.deepcopy(self.layers)
        row=layers['source']['36:24']
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==2)
        part[0]=0
        with self.assertRaisesRegex(ValueError,'Visible ellipsis explanation|Only reviewed ellipses'):
            V.verify_oracles(layers)

    def test_vocative_cannot_be_left_as_a_standalone_clause(self):
        layers=copy.deepcopy(self.layers)
        layers['expanded']['33:41']['clauses'][0]['endWord']=3
        with self.assertRaisesRegex(ValueError,'Clause ranges'):
            V.verify_oracles(layers)

    def test_speech_cannot_close_before_next_ayah_completes_it(self):
        layers=copy.deepcopy(self.layers)
        layers['expanded']['36:16']['fullAyahEasy']+='”'
        with self.assertRaisesRegex(ValueError,'Single continued quotation'):
            V.verify_oracles(layers)

    def test_wrong_gender_cannot_pass_by_changing_both_runtime_and_export(self):
        layers=copy.deepcopy(self.layers)
        for c in layers['expanded']['33:35']['clauses']:
            for w in c['arTokens']:
                if w['id']=='w13': w['baseMeaning']='विनम्र रहने वाले'
        for c in layers['runtime']['33:35']['clauses']:
            for l in c['links']:
                if l[0]==13: l[4]='विनम्र रहने वाले'
        with self.assertRaisesRegex(ValueError,'Card meanings'):
            V.verify_oracles(layers)

if __name__=='__main__': unittest.main()
