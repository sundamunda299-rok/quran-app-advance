#!/usr/bin/env python3
"""Regression controls for the actual Para17 defects and publication boundary."""
import copy
import json
import unittest
from unittest.mock import patch

import integration as review


class Para17Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {row['ref']: row for number in (21, 22)
                    for row in json.loads((review.ROOT / f'data/easy-hindi/{number:03}.json').read_text())}

    def test_final_publication_and_all_card_owner_invariants(self):
        result = review.verify()
        self.assertEqual((result['ayahs'], result['bodyWords'], result['hindiTargets']), (190, 2443, 5155))

    def test_missing_possessive_share_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        for clause in rows['21:1']['clauses']:
            for token in clause['hiTokens']:
                if 'w3' in token.get('sharedLinkIds', []):
                    token.pop('sharedLinkIds')
                    token.pop('sharedWordIds')
        with self.assertRaisesRegex(ValueError, '21:1 word 3'):
            review.verify_targets(rows)

    def test_compound_word_returning_to_the_wrong_verb_is_rejected(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['21:102']['clauses'] for t in c['hiTokens'] if t['text'] == 'मन')
        token['linkId'] = 'w7'
        with self.assertRaisesRegex(ValueError, '21:102 word 7'):
            review.verify_targets(rows)

    def test_pronoun_free_help_verb_cannot_own_his(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['22:40']['clauses'] for t in c['hiTokens'] if t['text'] == 'उसकी')
        token['linkId'] = 'w28'
        with self.assertRaisesRegex(ValueError, '22:40 word 28'):
            review.verify_targets(rows)

    def test_fall_verb_cannot_own_prevention_negation(self):
        rows = copy.deepcopy(self.rows)
        token = next(t for c in rows['22:65']['clauses'] for t in c['hiTokens'] if t['text'] == 'न ')
        token['linkId'] = 'w18'
        with self.assertRaisesRegex(ValueError, '22:65 word 15'):
            review.verify_targets(rows)

    def test_unrelated_accepted_source_change_is_rejected(self):
        original = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original(root, relative, mode)
            return raw + b'\n' if relative == 'source-vault/easy-hindi/surah-023.json' else raw
        receipt = review.load_contract()
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'Unrelated accepted file changed'):
                review.verify_files(receipt)

    def test_changed_review_receipt_is_rejected(self):
        original = review.safe_bytes
        def altered(root, relative, mode=None):
            raw = original(root, relative, mode)
            return raw + b' ' if relative == review.CONTRACT else raw
        with patch.object(review, 'safe_bytes', side_effect=altered):
            with self.assertRaisesRegex(ValueError, 'publication receipt'):
                review.load_contract()


if __name__ == '__main__':
    unittest.main()
