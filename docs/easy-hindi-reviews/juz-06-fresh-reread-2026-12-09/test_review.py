#!/usr/bin/env python3
"""Negative controls for the reviewed Para 6 semantic expectations."""
import copy
import unittest
import verify as review


class ParaSixReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts, _, cls.views = review.verify_data()
        cls.fixtures = review.load_fixtures()

    def check_failure(self, views, kind, ref, word):
        fixtures = {kind: [case for case in self.fixtures[kind]
                           if case['ref'] == ref and case['word'] == word]}
        self.assertTrue(fixtures[kind], 'Negative control lost its independent oracle')
        result = review.fixture_checks(views, fixtures)
        self.assertTrue(result['failures'], 'Corrupted meaning/owner was accepted')

    def test_all_ayahs_and_independent_expectations_pass(self):
        self.assertEqual((110, 2503), (self.counts['ayahs'], self.counts['cardsCompared']))
        self.assertFalse(review.fixture_checks(self.views, self.fixtures)['failures'])

    def test_forward_neighbor_bleed_fails(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views['5:32']['spans'] if 'इसराईल' in s['text'])
        span['owners'].add(6)  # بني must not select the separate proper name.
        self.check_failure(views, 'literal', '5:32', 6)

    def test_missing_shared_case_fails(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views['5:33']['spans'] if s['text'].strip() == 'से' and 5 in s['owners'])
        span['owners'].remove(5)
        self.check_failure(views, 'literal', '5:33', 5)

    def test_shared_owner_must_not_replace_reverse_primary(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views['5:33']['spans'] if s['text'].strip() == 'से' and 5 in s['owners'])
        span['primary'] = [5]
        self.check_failure(views, 'reverse', '5:33', 6)

    def test_completion_particle_must_not_own_the_subject(self):
        views = copy.deepcopy(self.views)
        span = next(s for s in views['5:61']['spans'] if s['text'].strip() == 'वे' and 10 in s['owners'])
        span['owners'].add(9)
        self.check_failure(views, 'literal', '5:61', 9)

    def test_lafi_must_not_teach_next_words_doubt(self):
        views = copy.deepcopy(self.views)
        views['4:157']['cards'][21]['context'] = 'ज़रूर शक में हैं'
        self.check_failure(views, 'note', '4:157', 21)

    def test_oath_ba_must_not_revert_to_generic_direction(self):
        views = copy.deepcopy(self.views)
        views['5:53']['cards'][7]['base'] = 'अल्लाह पर या अल्लाह से'
        self.check_failure(views, 'note', '5:53', 7)

    def test_independent_case_removal_is_rejected(self):
        fixtures = copy.deepcopy(self.fixtures)
        fixtures['literal'].pop()
        with self.assertRaises(ValueError):
            review.fixture_inventory(fixtures)

    def test_duplicate_independent_case_is_rejected(self):
        fixtures = copy.deepcopy(self.fixtures)
        fixtures['literal'][-1] = copy.deepcopy(fixtures['literal'][0])
        with self.assertRaises(ValueError):
            review.fixture_inventory(fixtures)


if __name__ == '__main__':
    unittest.main()
