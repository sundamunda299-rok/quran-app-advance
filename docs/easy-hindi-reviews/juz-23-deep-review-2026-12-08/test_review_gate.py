#!/usr/bin/env python3
"""Negative controls for the independent Para 23 review gate."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify


class ReviewGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers, cls.source = verify.read_layers()
        cls.cases = {k: json.loads((verify.HERE / f'{k}-cases.json').read_text()) for k in verify.KINDS}
        cls.scope = json.loads((verify.HERE / 'scope.json').read_text())

    def test_reviewed_live_oracles_pass(self):
        verify.verify_oracles(self.layers, self.cases)

    def test_neighboring_hindi_is_not_accepted_as_literal(self):
        cases = copy.deepcopy(self.cases)
        case = next(c for c in cases['literal'] if (c['ref'], c['word']) == ('39:3', 22))
        case['pieces'].append({'anchor': 'जिन पर वे', 'text': 'पर'})
        with self.assertRaisesRegex(ValueError, 'Exact source literal'):
            verify.verify_oracles(self.layers, cases)

    def test_short_postposition_cannot_select_neighbor(self):
        cases = copy.deepcopy(self.cases)
        case = next(c for c in cases['reverse'] if (c['ref'], c['word']) == ('39:3', 24))
        case['word'] = 22
        with self.assertRaisesRegex(ValueError, 'Exact source reverse'):
            verify.verify_oracles(self.layers, cases)

    def test_multiword_arabic_group_is_rejected(self):
        row = copy.deepcopy(self.layers['runtime']['38:23'])
        link = next(l for c in row['clauses'] for l in c['links'] if l[0] == 5)
        link[1] = 6
        with self.assertRaisesRegex(ValueError, 'singleton'):
            list(verify.ranges(row))

    def test_unlinked_hindi_letters_are_rejected(self):
        row = copy.deepcopy(self.layers['source']['39:28'])
        row['clauses'][0]['hindi'][0][0] = 0
        with self.assertRaisesRegex(ValueError, 'unlinked Hindi'):
            list(verify.ranges(row))

    def test_a_shared_target_cannot_cross_a_clause(self):
        row = copy.deepcopy(self.layers['runtime']['38:35'])
        row['clauses'][0]['hindi'][0].append([15])
        with self.assertRaisesRegex(ValueError, 'inside the clause'):
            list(verify.ranges(row))

    def test_missing_possessive_in_word_card_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        link = next(l for c in layers['runtime']['39:22']['clauses'] for l in c['links'] if l[0] == 4)
        link[4] = 'सीना'
        with self.assertRaisesRegex(ValueError, 'Exact base'):
            verify.verify_oracles(layers, self.cases)

    def test_detached_vocative_is_rejected(self):
        cases = copy.deepcopy(self.cases)
        case = next(c for c in cases['clause'] if c['ref'] == '38:79')
        case['ranges'] = [[1, 2], [3, 6]]
        with self.assertRaisesRegex(ValueError, 'Complete clause boundaries'):
            verify.verify_oracles(self.layers, cases)

    def test_missing_continuation_note_is_rejected(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['39:28']['clauses'][0]['note'] = 'सिर्फ़ शब्द का अर्थ।'
        with self.assertRaisesRegex(ValueError, 'Continuation note exists'):
            verify.verify_oracles(layers, self.cases)

    def test_changed_neighboring_ayah_is_rejected(self):
        source = copy.deepcopy(self.source)
        source['36:27']['teacherSummary'] = 'बदला गया।'
        with self.assertRaisesRegex(ValueError, 'Outside-Para-23'):
            verify.verify_scope(source, self.scope)

    def test_concurrent_main_cannot_exempt_another_file(self):
        scope = copy.deepcopy(self.scope)
        scope['concurrentMain']['files']['source-vault/easy-hindi/surah-024.json'] = {
            'beforeSha256': '0' * 64, 'acceptedMainSha256': '0' * 64}
        with self.assertRaisesRegex(ValueError, 'integration inventory'):
            verify.verify_scope(self.source, scope)

    def test_concurrent_main_cannot_replace_the_original_predecessor(self):
        scope = copy.deepcopy(self.scope)
        scope['concurrentMain']['files']['source-vault/easy-hindi/surah-025.json']['beforeSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'original predecessor'):
            verify.verify_scope(self.source, scope)

    def test_accepted_concurrent_content_cannot_drift(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if path.name == 'surah-025.json' else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'Another surah changed'):
            verify.verify_scope(self.source, self.scope)

    def test_changed_reviewed_row_requires_another_reading(self):
        source = copy.deepcopy(self.source)
        source['39:31']['teacherSummary'] = 'बदला गया।'
        with self.assertRaisesRegex(ValueError, 'after both readings'):
            verify.verify_scope(source, self.scope)

    def test_canonical_arabic_mutation_is_rejected(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if path.name == 'quran-uthmani.txt' else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'Canonical Arabic'):
            verify.verify_scope(self.source, self.scope)

    def test_an_old_fixture_cannot_be_dropped(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            old = repo / 'docs/easy-hindi-reviews/juz-23-24-review'
            old.mkdir(parents=True)
            for kind in ('literal', 'reverse', 'note'):
                data = json.loads((verify.ROOT / old.relative_to(repo) / f'{kind}-cases.json').read_text())
                if kind == 'literal':
                    data.pop()
                (old / f'{kind}-cases.json').write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'No prior oracle was removed'):
                verify.verify_lineage(repo)

    def test_publication_does_not_accept_an_unknown_digest_or_blob(self):
        import para23_publication as publication
        for path, (before, after) in publication.TRANSITIONS.items():
            self.assertEqual(publication.published_digest(path, before[0]), after[0])
            self.assertEqual(publication.published_digest(path, '0' * 64), '0' * 64)
            self.assertEqual(publication.published_identity(path, *before), after)
            self.assertEqual(publication.published_identity(path, before[0], '0' * 40), (before[0], '0' * 40))

    def test_publication_predecessor_archive_is_authenticated(self):
        import para23_publication as publication
        publication.archived_predecessors(verify.ROOT)
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if path.name == 'para23-predecessors.json.gz' else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaises(ValueError):
            publication.archived_predecessors(verify.ROOT)

    def test_combined_publication_authenticates_both_exact_parent_pairs(self):
        # Keep every original Para 22/23 parent case and also test both new
        # Para 30 integration parents. Each publication edge remains exact.
        layers = []
        layer = verify.integration
        while layer is not None:
            layers.append(layer)
            layer = getattr(layer, 'predecessor', None)
        for integration in reversed(layers):
            # Full historical publication functions and their original controls
            # run unchanged in the exact e2ca replay. Here keep each frozen edge
            # exact even when a later helper advances an unchanged parent pair;
            # the newest combined function is exercised against both live parents.
            identity_function = (integration.published_identity if integration is verify.integration
                                 else integration.advance_identity)
            for path, entry in integration.record()['files'].items():
                for before in entry['before']:
                    if integration is verify.integration:
                        self.assertEqual(integration.published_digest(path, before[0]), entry['after'][0])
                    else:
                        self.assertEqual(integration.advance_identity(path, *before)[0], entry['after'][0])
                    self.assertEqual(identity_function(path, *before), tuple(entry['after']))
                    self.assertEqual(identity_function(path, before[0], '0' * 40),
                                     (before[0], '0' * 40))
                    self.assertEqual(integration.published_digest(path, '0' * 64), '0' * 64)

    def test_combined_publication_record_cannot_be_replaced(self):
        layers = []
        layer = verify.integration
        while layer is not None:
            layers.append(layer)
            layer = getattr(layer, 'predecessor', None)
        for record_path in (layer.RECORD for layer in layers):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                return raw + b' ' if str(path).endswith(record_path) else raw
            with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'integration record changed'):
                verify.integration.verify_integration()

    def test_combined_publication_keeps_original_reading_receipts(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if path.name == 'reading-ledger.json' else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'reading ledger changed'):
            verify.integration.verify_integration()

    def test_both_surah36_parent_ranges_are_authenticated(self):
        for ref in ('36:27', '36:28'):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                if path.name == 'surah-036.json':
                    values = json.loads(raw)
                    next(row for row in values if row['ref'] == ref)['teacherSummary'] = 'बदला गया।'
                    return json.dumps(values, ensure_ascii=False).encode()
                return raw
            with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'Integrated publication input changed'):
                verify.integration.verify_integration()

    def test_neighbor_integration_never_accepts_an_unknown_predecessor(self):
        integration = verify.integration
        for ref in ('36:1', '36:27'):
            self.assertEqual(integration.para23_neighbor_digest(ref, '0' * 64), '0' * 64)
        self.assertFalse(integration.para22_neighbor_matches('source-vault/easy-hindi/surah-036.json',
                                                            '36:28', {}, self.source['36:28']))

    def test_overlapping_archives_must_have_identical_authenticated_bytes(self):
        import para23_publication as publication
        predecessors = publication.para20_predecessors(verify.ROOT)
        predecessors['source-vault/easy-hindi/surah-036.json'] += b' '
        with patch.object(publication, 'para20_predecessors', return_value=predecessors), self.assertRaisesRegex(ValueError, 'archives disagree'):
            publication.archived_predecessors(verify.ROOT)

    def test_accepted_para30_data_and_oracles_cannot_drift(self):
        for target in ('source-vault/easy-hindi/surah-078.json',
                       'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json'):
            original = Path.read_bytes
            def read(path):
                raw = original(path)
                return raw + b' ' if str(path).endswith(target) else raw
            with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'publication input changed|Para 30 input changed'):
                verify.integration.verify_integration()

    def test_accepted_para30_archive_is_authenticated(self):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' ' if path.name == 'para30_predecessors.json.gz' else raw
        with patch.object(Path, 'read_bytes', read), self.assertRaisesRegex(ValueError, 'Para 30 publication archive changed'):
            verify.integration.archived_predecessors(verify.ROOT)


if __name__ == '__main__':
    unittest.main(verbosity=2)
