#!/usr/bin/env python3
"""Reject independent mutations of reviewed identities, cards and word routing."""
import copy
import json
from pathlib import Path
import unittest

import verify as review

HERE = Path(__file__).resolve().parent


class ParaSixteenReviewGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.read_layers()
        cls.scope = json.loads((HERE / 'scope.json').read_text())

    def test_published_semantics_and_routing_match_independent_expectations(self):
        review.verify_oracles(self.layers)
        review.verify_cards_and_targets(self.layers)

    def test_unreviewed_source_change_cannot_inherit_reading_credit(self):
        source = copy.deepcopy(self.layers['source'])
        source['18:75']['teacherSummary'] += ' अनजाँचा बदलाव'
        with self.assertRaisesRegex(ValueError, 'accepted readings'):
            review.verify_preservation(self.scope, source)

    def test_previous_para_rows_remain_pinned_separately(self):
        scope = copy.deepcopy(self.scope)
        scope['preservedKahfRows']['source']['18:74'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Para 15 rows changed'):
            review.verify_preservation(scope, self.layers['source'])

    def test_runtime_cannot_silently_drop_the_reviewed_context(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['18:75']['clauses'][0]['links'][0][2] += ' गलत अर्थ'
        with self.assertRaisesRegex(ValueError, 'Runtime card differs'):
            review.verify_cards_and_targets(layers)

    def test_arabic_neighbours_cannot_rejoin_a_group(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['18:75']['clauses'][0]['links'][0][1] += 1
        with self.assertRaisesRegex(ValueError, 'Neighbouring Arabic words still grouped'):
            review.verify_cards_and_targets(layers)

    def test_lexical_hindi_cannot_lose_its_arabic_link(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['runtime']['18:75']['clauses'] for part in clause['hindi']
                    if part[0] and any(map(review.lexical, part[1])))
        part[:] = [0, part[1]]
        with self.assertRaisesRegex(ValueError, 'Unlinked lexical Hindi'):
            review.verify_cards_and_targets(layers)

    def test_continuation_cannot_be_reassigned_to_a_local_neighbour(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['source']['19:13']['clauses'] for part in clause['hindi']
                    if not part[0] and len(part) == 3)
        part[0] = 1
        part.pop()
        with self.assertRaisesRegex(ValueError, 'Wrong source (literal|continuation)'):
            review.verify_oracles(layers)

    def test_wrong_remote_word_is_rejected_even_when_the_hindi_is_unchanged(self):
        layers = copy.deepcopy(self.layers)
        part = next(part for clause in layers['source']['19:13']['clauses'] for part in clause['hindi']
                    if not part[0] and len(part) == 3)
        part[2] = 'Q:19:12:W:1'
        with self.assertRaisesRegex(ValueError, 'Wrong source continuation'):
            review.verify_oracles(layers)


if __name__ == '__main__':
    unittest.main()
