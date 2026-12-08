#!/usr/bin/env python3
"""Negative controls for the independent Para 25 expectations."""
import copy
import json
import unittest
from unittest.mock import patch
import verify as gate
from para25_publication import published_digest,published_identity,read_archive

class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers=gate.read_layers()
        cls.literal=json.loads((gate.HERE/'literal-cases.json').read_text())
        cls.reverse=json.loads((gate.HERE/'reverse-cases.json').read_text())
        cls.continued=json.loads((gate.HERE/'continuation-cases.json').read_text())

    def literal_case(self,ref,word):
        return next(c for c in self.literal if c['ref']==ref and c['word']==word)

    def test_exact_selection_rejects_neighbor_highlight(self):
        row=copy.deepcopy(self.layers['source']['43:57'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==5)
        part.append([2])
        with self.assertRaises(ValueError):gate.verify_literal(row,self.literal_case('43:57',2))

    def test_short_postposition_rejects_neighbor_primary(self):
        row=copy.deepcopy(self.layers['source']['44:5'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==2)
        part[0]=3
        case=dict(ref='44:5',word=2,anchor='हमारी ओर से',text='से')
        with self.assertRaises(ValueError):gate.verify_reverse(row,case)

    def test_shared_membership_cannot_replace_primary_owner(self):
        row=copy.deepcopy(self.layers['source']['45:23'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==12 and len(p)==3)
        part[0],part[2]=13,[12]
        case=dict(ref='45:23',word=12,anchor='उसके कान',text='उसके')
        with self.assertRaises(ValueError):gate.verify_reverse(row,case)

    def test_continuation_rejects_plausible_wrong_ayah_word(self):
        row=copy.deepcopy(self.layers['source']['42:53'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[0]==0 and len(p)==3)
        part[2]='Q:42:52:W:26'
        case=next(c for c in self.continued if c['ref']=='42:53')
        with self.assertRaises(ValueError):gate.verify_reverse(row,case)

    def test_past_auxiliary_does_not_rejoin_action(self):
        row=copy.deepcopy(self.layers['source']['43:7'])
        part=next(p for c in row['clauses'] for p in c['hindi'] if p[1]=='थे।')
        part.append([8])
        with self.assertRaises(ValueError):gate.verify_literal(row,self.literal_case('43:7',8))

    def test_every_word_must_remain_singleton(self):
        layers=copy.deepcopy(self.layers)
        layers['runtime']['41:47']['clauses'][0]['links'][0][1]=2
        with self.assertRaises(ValueError):gate.verify_oracles(layers)

    def test_stale_runtime_card_cannot_match_only_the_source(self):
        layers=copy.deepcopy(self.layers)
        layers['runtime']['41:47']['clauses'][0]['links'][0][4]='गलत अर्थ'
        with self.assertRaises(ValueError):gate.verify_oracles(layers)

    def test_missing_continuation_cannot_become_unlinked_hindi(self):
        layers=copy.deepcopy(self.layers)
        part=next(p for c in layers['runtime']['45:5']['clauses'] for p in c['hindi'] if p[0]==0)
        part.pop()
        with self.assertRaises(ValueError):gate.verify_oracles(layers)

    def test_clause_lesson_must_survive_packaging(self):
        layers=copy.deepcopy(self.layers)
        layers['runtime']['43:88']['clauses'][0]['note']='संदर्भ छूट गया।'
        with self.assertRaises(ValueError):gate.verify_oracles(layers)

    def test_exact_publication_predecessor_only(self):
        entries=read_archive()['transitions']
        for path,(before,after) in entries.items():
            self.assertEqual(after[0],published_digest(path,before[0]))
            self.assertEqual(tuple(after),published_identity(path,*before))
            self.assertEqual('0'*64,published_digest(path,'0'*64))
            self.assertEqual((before[0],'0'*40),published_identity(path,before[0],'0'*40))

    def test_two_complete_readings_and_all_oracles_pass(self):
        result=gate.verify_oracles(self.layers)
        self.assertEqual(2668,result['bodyWords'])
        self.assertEqual(5,result['continuedHindiTargets'])
        self.assertEqual(0,result['neutralHindiTargets'])
        gate.verify_lineage()
        gate.verify_inline_lineage(self.layers)
        gate.verify_retained_expectations(self.layers)
        gate.verify_publication(self.layers)

    def test_stale_inline_oracle_cannot_recombine_example_and_verb(self):
        lineage=json.loads((gate.HERE/'inline-fixture-lineage.json').read_text())['changes'][0]
        native=(gate.ROOT/gate.NATIVE).read_text().replace(lineage['after'],lineage['before'])
        with self.assertRaisesRegex(ValueError,'Inherited native method changed'):
            gate.verify_inline_lineage(self.layers,native=native)

    def test_retained_literal_base_metadata_must_match_reviewed_card(self):
        cases=gate.retained_cases()
        case=next(c for c in cases['literal'] if c['ref']=='42:7' and c['word']==7)
        case['base']='माँ या केंद्र'
        with self.assertRaisesRegex(ValueError,'Retained fixture base metadata changed'):
            gate.verify_retained_expectations(self.layers,cases=cases)

    def test_review_only_changes_trigger_both_ci_events(self):
        workflow=(gate.ROOT/'.github/workflows/verify-offline-content.yml').read_text()
        self.assertEqual(2,workflow.count("- 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/**'"))
        import prior_review
        import gzip
        identity=json.loads(gzip.decompress((gate.HERE/'accepted-main.json.gz').read_bytes()))
        prior_review.verify_command_inventory(identity,gate.read_archive())
        self.assertEqual(25,len(prior_review.COMMANDS))
        self.assertIn('python3 docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/prior_review.py',workflow)

    def test_inherited_review_command_cannot_be_dropped(self):
        import gzip
        import prior_review
        identity=json.loads(gzip.decompress((gate.HERE/'accepted-main.json.gz').read_bytes()))
        with patch.object(prior_review,'COMMANDS',prior_review.COMMANDS[:-1]):
            with self.assertRaisesRegex(ValueError,'Every inherited command retained'):
                prior_review.verify_command_inventory(identity,gate.read_archive())

    def test_inherited_review_command_flags_cannot_change(self):
        import gzip
        import prior_review
        identity=json.loads(gzip.decompress((gate.HERE/'accepted-main.json.gz').read_bytes()))
        commands=list(prior_review.COMMANDS)
        index=next(i for i,c in enumerate(commands) if '--report' in c)
        commands[index]=(commands[index][0],)
        with patch.object(prior_review,'COMMANDS',tuple(commands)):
            with self.assertRaisesRegex(ValueError,'Every inherited command retained'):
                prior_review.verify_command_inventory(identity,gate.read_archive())

    def test_accepted_pack_build_cannot_move_before_identity_gates(self):
        import gzip
        import prior_review
        identity=json.loads(gzip.decompress((gate.HERE/'accepted-main.json.gz').read_bytes()))
        steps=list(prior_review.REPLAY_STEPS)
        steps.insert(1,steps.pop(9))
        with patch.object(prior_review,'REPLAY_STEPS',tuple(steps)):
            with self.assertRaisesRegex(ValueError,'Accepted setup and review ordering'):
                prior_review.verify_command_inventory(identity,gate.read_archive())

    def test_generated_pack_allows_only_verified_serialization_hash(self):
        import tempfile
        from pathlib import Path
        import prior_review
        with tempfile.TemporaryDirectory() as temporary:
            snapshot=Path(temporary);assets=snapshot/'app/src/main/assets';assets.mkdir(parents=True)
            pack=b'host-specific SQLite test bytes';(assets/'quran.sqlite').write_bytes(pack)
            accepted=json.dumps(dict(sqlite_sha256='0'*64,ayahs=6236)).encode()
            current=dict(sqlite_sha256=gate.sha(pack),ayahs=6236)
            manifest=assets/'content-manifest.json';manifest.write_text(json.dumps(current))
            prior_review.validate_generated_pack(snapshot,accepted)
            current['ayahs']=6235;manifest.write_text(json.dumps(current))
            with self.assertRaisesRegex(ValueError,'Only host SQLite serialization'):
                prior_review.validate_generated_pack(snapshot,accepted)
            current['ayahs']=6236;manifest.write_text(json.dumps(current))
            (assets/'quran.sqlite').write_bytes(pack+b'changed')
            with self.assertRaisesRegex(ValueError,'Generated manifest must bind'):
                prior_review.validate_generated_pack(snapshot,accepted)

if __name__=='__main__':unittest.main()
