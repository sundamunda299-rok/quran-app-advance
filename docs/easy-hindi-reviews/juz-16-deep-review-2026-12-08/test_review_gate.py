#!/usr/bin/env python3
"""Reject independent mutations of reviewed identities, cards and word routing."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import verify as review

HERE = Path(__file__).resolve().parent


class ParaSixteenReviewGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = review.read_layers()
        cls.scope = json.loads((HERE / 'scope.json').read_text())
        cls.upstream = review.upstream_integration
        cls.record, cls.archive = cls.upstream.read_records(review.ROOT)
        spec = importlib.util.spec_from_file_location('para16_gate_digests',
                                                    review.ROOT / 'tools/para16_publication.py')
        digests = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(digests)
        cls.transitions = digests.UPSTREAM_TRANSITIONS
        cls.original_transitions = digests.TRANSITIONS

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
        with self.assertRaisesRegex(ValueError, 'Original Para 16 receipt changed: preservedKahfRows'):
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

    def changed_bytes(self, relative):
        original = Path.read_bytes
        target = review.ROOT / relative
        return patch.object(Path, 'read_bytes', lambda path: original(path) + b'\n'
                            if path == target else original(path))

    def test_original_df9_preservation_pins_cannot_be_dropped(self):
        scope = copy.deepcopy(self.scope)
        scope['preservedFileSha256'].pop('source-vault/easy-hindi/surah-013.json')
        with self.assertRaisesRegex(ValueError, 'Original Para 16 receipt changed: preservedFileSha256'):
            review.verify_preservation(scope, self.layers['source'])

    def test_original_authored_fixture_pins_cannot_be_refreshed(self):
        scope = copy.deepcopy(self.scope)
        path = str(self.upstream.DIRECTORY / 'literal-cases.json')
        scope['finalInputSha256'][path] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Original authored fixture pin changed'):
            review.verify_preservation(scope, self.layers['source'])

    def test_final_identity_checks_cannot_be_dropped_or_replaced(self):
        for add_unknown in (False, True):
            with self.subTest(add_unknown=add_unknown):
                scope = copy.deepcopy(self.scope)
                scope['finalInputSha256'].pop(str(self.upstream.DIRECTORY / 'verify.py'))
                if add_unknown:
                    scope['finalInputSha256']['unrelated.py'] = '0' * 64
                with self.assertRaisesRegex(ValueError, 'Exactly 28 retained and seven explicit additional'):
                    review.verify_preservation(scope, self.layers['source'])

    def test_accepted_upstream_reading_receipt_cannot_change(self):
        path = self.upstream.PARA13 + 'readings/yusuf-primary.json'
        with self.changed_bytes(path):
            with self.assertRaisesRegex(ValueError, 'Accepted upstream content or evidence changed'):
                self.upstream.publication_inputs(review.ROOT)

    def test_unrecorded_path_cannot_gain_a_successor_exception(self):
        transitions = dict(self.transitions)
        transitions['unrelated.json'] = ('0' * 64, '0' * 64)
        with self.assertRaisesRegex(ValueError, 'Exactly nineteen current successor paths'):
            self.upstream.verify_publication_files(review.ROOT, self.record, self.archive, transitions)

    def test_successor_requires_the_exact_accepted_upstream_predecessor(self):
        transitions = dict(self.transitions)
        path = self.upstream.REPLAY_FILES[0]
        transitions[path] = ('0' * 64, transitions[path][1])
        with self.assertRaisesRegex(ValueError, 'Exact accepted upstream predecessor'):
            self.upstream.verify_publication_files(review.ROOT, self.record, self.archive, transitions)

    def test_upstream_merge_cannot_replace_an_original_df9_predecessor(self):
        transitions = dict(self.original_transitions)
        path = self.upstream.NATIVE
        transitions[path] = (self.transitions[path][0], transitions[path][1])
        with self.assertRaisesRegex(ValueError, 'Exact original df9 digest predecessor'):
            self.upstream.verify_prior_digest_chain(self.record, transitions, self.transitions)

    def test_identity_replay_cannot_hide_a_live_source_mutation(self):
        with self.changed_bytes('source-vault/easy-hindi/surah-018.json'):
            with self.assertRaisesRegex(ValueError, 'Exact integrated successor identity'):
                self.upstream.publication_inputs(review.ROOT)

    def test_upstream_record_remains_immutable(self):
        with self.changed_bytes(str(self.upstream.DIRECTORY / 'upstream-integration.json')):
            with self.assertRaisesRegex(ValueError, 'Pinned Para 13 integration record'):
                self.upstream.read_records(review.ROOT)

    def test_original_preservation_archive_remains_immutable(self):
        with self.changed_bytes(str(self.upstream.DIRECTORY / 'upstream-before-para16.json.gz')):
            with self.assertRaisesRegex(ValueError, 'Pinned accepted upstream archive'):
                self.upstream.read_records(review.ROOT)

    def test_neither_native_test_generation_can_be_dropped(self):
        original = self.scope['baselineNativeMethods'][0]
        added = next(name for name in self.record['nativeMethods']
                     if name not in self.scope['baselineNativeMethods'])
        for removed in (original, added):
            with self.subTest(removed=removed):
                methods = [name for name in self.record['nativeMethods'] if name != removed]
                with self.assertRaisesRegex(ValueError, 'All 161 original and four accepted upstream'):
                    self.upstream.verify_native_methods(self.scope, methods, self.record)

    def test_para_fifteen_boundary_is_checked_after_outer_rehash(self):
        for path in (p for p in self.upstream.PARA16_CONTENT if '018.json' in p):
            with self.subTest(path=path):
                before = self.archive['files'][path].encode()
                changed = json.loads(before)
                row = changed['verses']['74'] if isinstance(changed, dict) else changed[73]
                row['fullAyahEasy'] += ' अनुचित बदलाव'
                current = json.dumps(changed, ensure_ascii=False).encode()
                with self.assertRaisesRegex(ValueError, 'Outside-Para-16 row changed'):
                    self.upstream.validate_para16_boundary(path, before, current)


if __name__ == '__main__':
    unittest.main()
