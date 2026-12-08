#!/usr/bin/env python3
"""Adversarial controls for the live review and authenticated historical replay.

Mutations affect only in-memory copies or intercepted reads, never Quran files.
The unchanged PR151 controls run separately through historical_review.py.
"""
import contextlib
import copy
import base64
import gzip
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import verify as V
import historical_review as H


def payload(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


@contextlib.contextmanager
def override_bytes(overrides):
    original = Path.read_bytes

    def read_bytes(path):
        return overrides[path] if path in overrides else original(path)

    with patch.object(Path, 'read_bytes', read_bytes):
        yield


class LiveSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = V.read_layers()
        cls.cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text()) for kind in H.KINDS}

    def test_current_semantics_cards_and_all_independent_cases_pass(self):
        V.verify_cards_and_targets(self.layers)
        V.verify_oracles(self.layers)
        V.verify_clauses(self.layers)

    def test_arabic_neighbours_cannot_be_regrouped(self):
        layers = copy.deepcopy(self.layers)
        for row in layers['runtime'].values():
            for clause in row['clauses']:
                if len(clause['links']) > 1:
                    clause['links'][0][1] = clause['links'][1][0]
                    with self.assertRaisesRegex(ValueError, 'Neighbouring Arabic words still grouped'):
                        V.verify_cards_and_targets(layers)
                    return
        self.fail('Missing multiword clause for negative control')

    def test_a_hindi_case_marker_cannot_lose_its_primary_owner(self):
        layers = copy.deepcopy(self.layers)
        for row in layers['runtime'].values():
            for clause in row['clauses']:
                part = next((p for p in clause['hindi'] if p[0] and p[1].strip() in ('के', 'में', 'को', 'से', 'कि')), None)
                if part is not None:
                    part[:] = [0, part[1]]
                    with self.assertRaisesRegex(ValueError, 'Unlinked lexical Hindi'):
                        V.verify_cards_and_targets(layers)
                    return
        self.fail('Missing Hindi particle for negative control')

    def test_runtime_cannot_drop_an_individual_meaning(self):
        layers = copy.deepcopy(self.layers)
        row = layers['runtime']['18:75']
        link = row['clauses'][0]['links'][0]
        row['clauses'][0].get('wordMeanings', {}).pop(str(link[0]), None)
        link[2] = ''
        with self.assertRaisesRegex(ValueError, 'Runtime card differs'):
            V.verify_cards_and_targets(layers)

    def test_matching_runtime_and_export_still_need_reviewed_meaning(self):
        layers = copy.deepcopy(self.layers)
        case = self.cases['note'][0]
        ref, number = case['ref'], case['word']
        wrong = 'यह स्वतंत्र समीक्षा में स्वीकृत अर्थ नहीं है'
        word = next(word for clause in layers['expanded'][ref]['clauses'] for word in clause['arTokens']
                    if word['id'] == f'w{number}')
        word['contextMeaning'] = wrong
        for clause in layers['runtime'][ref]['clauses']:
            for link in clause['links']:
                if link[0] == number:
                    member = clause.get('wordMeanings', {}).get(str(number))
                    if member is not None:
                        member['contextMeaning'] = wrong
                    else:
                        link[2] = wrong
        with self.assertRaisesRegex(ValueError, 'Wrong context'):
            V.verify_oracles(layers)

    def test_complete_highlight_cannot_absorb_a_neighbour(self):
        for case in self.cases['literal']:
            layers = copy.deepcopy(self.layers)
            for clause in layers['runtime'][case['ref']]['clauses']:
                if not any(link[0] == case['word'] for link in clause['links']):
                    continue
                for part in clause['hindi']:
                    if not part[0] or part[0] == case['word'] or not any(map(V.lexical, part[1])):
                        continue
                    shared = part[2] if len(part) == 3 else []
                    if not isinstance(shared, list) or case['word'] in shared:
                        continue
                    if len(part) == 2:
                        part.append(shared)
                    shared.append(case['word'])
                    with self.assertRaisesRegex(ValueError, 'Wrong runtime literal'):
                        V.verify_oracles(layers)
                    return
        self.fail('No independent literal has a neighbouring local span')

    def test_reverse_primary_owner_cannot_hide_in_shared_membership(self):
        for case in self.cases['reverse']:
            layers = copy.deepcopy(self.layers)
            row = layers['runtime'][case['ref']]
            start, end = V.locate(row['fullAyahEasy'], case['anchor'], case['text'])
            for first, last, primary, _, part in V.ranges(row):
                if not primary or first >= end or start >= last:
                    continue
                if not any(map(V.lexical, row['fullAyahEasy'][max(first, start):min(last, end)])):
                    continue
                clause = next(c for c in row['clauses'] if any(p is part for p in c['hindi']))
                other = next((link[0] for link in clause['links'] if link[0] != part[0]), None)
                if other is None:
                    continue
                previous = part[0]
                part[0] = other
                if len(part) == 2:
                    part.append([])
                if previous not in part[2]:
                    part[2].append(previous)
                cases = copy.deepcopy(self.cases)
                cases['literal'] = [item for item in cases['literal'] if item['ref'] != case['ref']]
                self.assertTrue(cases['literal'])
                with self.assertRaisesRegex(ValueError, 'Wrong runtime reverse owner'):
                    V.verify_oracles(layers, cases)
                return
        self.fail('No reverse target with an alternative local owner')

    def test_previous_ayah_neighbour_is_not_the_reviewed_remote_word(self):
        layers = copy.deepcopy(self.layers)
        case = self.cases['continuation'][0]
        part = next(part for clause in layers['runtime'][case['ref']]['clauses'] for part in clause['hindi']
                    if not part[0] and len(part) == 3 and part[2] == case['continuedFrom'])
        prefix, number = part[2].rsplit(':', 1)
        part[2] = prefix + ':' + str(int(number) + 1)
        with self.assertRaisesRegex(ValueError, 'Wrong runtime continuation'):
            V.verify_oracles(layers)

    def test_local_word_cannot_own_a_continued_previous_ayah_verb(self):
        layers = copy.deepcopy(self.layers)
        case = self.cases['continuation'][0]
        row = layers['runtime'][case['ref']]
        for clause in row['clauses']:
            part = next((p for p in clause['hindi'] if not p[0] and len(p) == 3 and p[2] == case['continuedFrom']), None)
            if part is not None:
                part[:] = [clause['links'][0][0], part[1]]
                break
        with self.assertRaisesRegex(ValueError, 'Wrong runtime continuation|Wrong runtime literal'):
            V.verify_oracles(layers)

    def test_short_particle_cannot_match_inside_another_word(self):
        with self.assertRaisesRegex(ValueError, 'Missing or ambiguous fragment'):
            V.locate('सेना से लड़ने की', 'सेना से लड़ने की', 'से')
        self.assertEqual(V.locate('सेना से लड़ने की', ' से ', 'से'), (5, 7))

    def test_deleting_a_continuation_case_cannot_hide_an_untested_word(self):
        cases = copy.deepcopy(self.cases)
        cases['continuation'].pop()
        with self.assertRaisesRegex(ValueError, 'continued lexical target needs an independent expectation'):
            V.verify_oracles(self.layers, cases)


class ReadingsAndLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = V.read_layers()['source']
        cls.scope = json.loads((HERE / 'scope.json').read_text())
        cls.current = {kind: json.loads((HERE / f'{kind}-cases.json').read_text()) for kind in H.KINDS}
        cls.lineage = json.loads((HERE / 'case-lineage.json').read_text())

    def test_current_readings_and_both_original_fixture_generations_pass(self):
        H.verify_readings(self.source, self.scope)
        self.assertEqual(H.verify_lineage(self.current, self.lineage), 1168)

    def test_changed_row_cannot_inherit_an_old_reading(self):
        source = copy.deepcopy(self.source)
        source['18:75']['teacherSummary'] += ' UNREAD CHANGE'
        with self.assertRaisesRegex(ValueError, 'Final row differs from accepted reading'):
            H.verify_readings(source, self.scope)

    def test_rehashing_changed_row_does_not_create_actual_reading(self):
        source, scope = copy.deepcopy(self.source), copy.deepcopy(self.scope)
        source['18:75']['teacherSummary'] += ' UNREAD CHANGE'
        scope['acceptedSourceRows']['18:75'] = H.canonical_sha(source['18:75'])
        scope.get('reconciledReadingRows', {}).pop('18:75', None)
        with self.assertRaisesRegex(ValueError, 'lacks a new actual reading'):
            H.verify_readings(source, scope)

    def test_reconciliation_requires_independent_reader(self):
        scope = copy.deepcopy(self.scope)
        scope.setdefault('reconciledReadingRows', {})['18:75'] = {
            'finalSourceRowSha256': H.canonical_sha(self.source['18:75']),
            'reader': 'same-reader', 'independentReader': 'same-reader', 'notes': 'copied review'}
        with self.assertRaisesRegex(ValueError, 'Independent reconciliation reader required'):
            H.verify_readings(self.source, scope)

    def test_original_fixture_cannot_be_silently_removed(self):
        for source in ('main', 'precision'):
            with self.subTest(source=source):
                lineage = copy.deepcopy(self.lineage)
                entry = next(item for item in lineage['entries'] if item['source'] == source)
                lineage['entries'].remove(entry)
                with self.assertRaisesRegex(ValueError, 'dropped without lineage'):
                    H.verify_lineage(self.current, lineage)

    def test_original_fixture_cannot_point_to_a_nonexistent_live_case(self):
        lineage = copy.deepcopy(self.lineage)
        lineage['entries'][0]['replacements'] = ['0' * 64]
        with self.assertRaisesRegex(ValueError, 'not a live fixture'):
            H.verify_lineage(self.current, lineage)

    def test_same_ayah_cannot_replace_an_unrelated_arabic_word_fixture(self):
        lineage = copy.deepcopy(self.lineage)
        for entry in lineage['entries']:
            if entry['kind'] not in ('literal', 'note'):
                continue
            before = next(case for case in H.original_fixtures()[entry['source']][entry['kind']]
                          if H.canonical_sha(case) == entry['originalCaseSha256'])
            wrong = next((case for case in self.current[entry['kind']]
                          if case['ref'] == before['ref'] and case['word'] != before['word']), None)
            if wrong is not None:
                entry['replacements'] = [H.canonical_sha(wrong)]
                with self.assertRaisesRegex(ValueError, 'silently changes Arabic word'):
                    H.verify_lineage(self.current, lineage)
                return
        self.fail('No same-ayah distinct-word lineage target')


class PreservationAndReplay(unittest.TestCase):
    def test_exact_live_publication_and_accepted_history_pass(self):
        H.validate_live()

    def test_previous_para_cannot_change_even_after_outer_rehash(self):
        identity, _, restored = H.authenticated_baseline()
        for path in ('source-vault/easy-hindi/surah-018.json', 'data/easy-hindi/018.json',
                     'app/src/main/assets/easy-hindi/018.json'):
            with self.subTest(path=path):
                wrong = json.loads((ROOT / path).read_bytes())
                row = wrong['verses']['74'] if isinstance(wrong, dict) else next(r for r in wrong if r['ref'] == '18:74')
                row['teacherSummary'] += ' OUTSIDE PARA16'
                with self.assertRaisesRegex(ValueError, 'Outside-Para-16 content changed'):
                    H.validate_scope(path, restored[path], payload(wrong))

    def test_accepted_archive_cannot_be_replaced(self):
        variants = [(H.ARCHIVE_NAME, 'Immutable accepted-main archive changed')]
        variants += [(entry['archiveName'], f'Immutable {entry["label"]} archive changed')
                     for entry in H.RETAINED_BASELINES]
        for name, error in variants:
            with self.subTest(name=name):
                path = HERE / name
                with override_bytes({path: path.read_bytes() + b' '}):
                    with self.assertRaisesRegex(ValueError, error):
                        H.authenticated_baseline()

    def test_accepted_file_preservation_inventory_cannot_be_dropped(self):
        variants = [(H.IDENTITY_NAME, 'Immutable accepted-main identity changed')]
        variants += [(entry['identityName'], f'Immutable {entry["label"]} identity changed')
                     for entry in H.RETAINED_BASELINES]
        for name, error in variants:
            with self.subTest(name=name):
                path = HERE / name
                wrong = json.loads(path.read_text())
                wrong['files'].pop('source-vault/easy-hindi/surah-021.json')
                with override_bytes({path: payload(wrong)}):
                    with self.assertRaisesRegex(ValueError, error):
                        H.authenticated_baseline()

    def test_refreshing_identity_hash_cannot_change_the_accepted_git_tree(self):
        path = HERE / H.IDENTITY_NAME
        wrong = json.loads(path.read_text())
        wrong['files'].pop('source-vault/easy-hindi/surah-021.json')
        raw = payload(wrong)
        with override_bytes({path: raw}), patch.object(H, 'IDENTITY_SHA256', H.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'Baseline tree does not match accepted Git tree'):
                H.authenticated_baseline()
        with self.subTest(change='preserved bytes and their SHA256, leaving the accepted Git blob intact'):
            wrong = json.loads(path.read_text())
            relative = 'tools/para17_publication.py'
            changed = (ROOT / relative).read_bytes() + b'\nUNREVIEWED PRESERVED CHANGE\n'
            wrong['files'][relative]['sha256'] = H.sha(changed)
            raw = payload(wrong)
            with override_bytes({path: raw}), patch.object(H, 'IDENTITY_SHA256', H.sha(raw)):
                accepted, _, _ = H.authenticated_baseline()
                # Both the live gate and finalizer use this exact shared guard.
                with self.assertRaisesRegex(ValueError, 'Preserved accepted-main file changed'):
                    H.verify_preserved_file(relative, changed, accepted['files'][relative])
        with self.subTest(change='native inventory after repinning the identity'):
            wrong = json.loads(path.read_text())
            wrong['nativeMethods'].pop()
            raw = payload(wrong)
            with override_bytes({path: raw}), patch.object(H, 'IDENTITY_SHA256', H.sha(raw)):
                with self.assertRaisesRegex(ValueError, 'Accepted native method inventory differs'):
                    H.authenticated_baseline()

    def test_refreshing_archive_hash_cannot_change_an_accepted_blob(self):
        path = HERE / H.ARCHIVE_NAME
        wrong = json.loads(gzip.decompress(path.read_bytes()))
        relative = 'source-vault/easy-hindi/surah-018.json'
        original = base64.b64decode(wrong['files'][relative])
        wrong['files'][relative] = base64.b64encode(original + b'\n').decode()
        raw = gzip.compress(payload(wrong), mtime=0)
        with override_bytes({path: raw}), patch.object(H, 'ARCHIVE_SHA256', H.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'Archived predecessor differs from accepted Git object'):
                H.authenticated_baseline()

    def test_new_successor_path_cannot_be_added(self):
        path = HERE / 'publication-transition.json'
        wrong = json.loads(path.read_text())
        wrong['files']['source-vault/easy-hindi/surah-021.json'] = next(iter(wrong['files'].values()))
        with override_bytes({path: payload(wrong)}):
            with self.assertRaisesRegex(ValueError, 'Pinned successor transition changed'):
                H.transition()

    def test_refreshing_outer_hash_does_not_authorize_a_new_exception(self):
        path = HERE / 'publication-transition.json'
        wrong = json.loads(path.read_text())
        wrong['files']['source-vault/easy-hindi/surah-021.json'] = next(iter(wrong['files'].values()))
        raw = payload(wrong)
        with override_bytes({path: raw}), patch.object(H, 'TRANSITION_SHA256', H.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'Unexpected successor path exception'):
                H.transition()

    def test_successor_entry_requires_accepted_main_predecessor(self):
        wrong = copy.deepcopy(H.transition())
        wrong['files']['source-vault/easy-hindi/surah-018.json']['beforeSha256'] = '0' * 64
        with patch.object(H, 'transition', return_value=wrong):
            with self.assertRaisesRegex(ValueError, 'Exact accepted predecessor required'):
                H.validate_live()

    def test_historical_replay_cannot_hide_a_live_input_edit(self):
        path = ROOT / 'source-vault/easy-hindi/surah-018.json'
        with override_bytes({path: path.read_bytes() + b'\n'}), patch.object(H.subprocess, 'run') as child:
            with self.assertRaisesRegex(ValueError, 'Live successor changed|Live reviewed input changed'):
                H.replay()
            child.assert_not_called()

    def test_wrong_predecessor_cannot_receive_publication_credit(self):
        self.assertEqual(H.published_digest('source-vault/easy-hindi/surah-018.json', '0' * 64), '0' * 64)

    def test_original_reading_receipt_remains_immutable(self):
        path = ROOT / H.ORIGINAL_DIRECTORY / 'reading-ledger.json'
        with override_bytes({path: path.read_bytes() + b' '}):
            with self.assertRaisesRegex(ValueError, 'Original accepted-main reading ledger changed'):
                H.verify_readings(V.read_layers()['source'], json.loads((HERE / 'scope.json').read_text()))

    def test_a_native_method_cannot_be_removed_or_hidden_in_a_comment(self):
        identity, _, _ = H.authenticated_baseline()
        source = (ROOT / H.NATIVE).read_text()
        name = identity['nativeMethods'][0]
        marker = '@Test public void ' + name
        self.assertIn(marker, source)
        wrong = source.replace(marker, '// @Test public void ' + name, 1)
        with self.assertRaisesRegex(ValueError, str(len(identity['nativeMethods'])) + ' accepted native methods'):
            H.verify_native_methods(wrong, identity['nativeMethods'])


class QuotationContinuity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = V.read_layers()
        cls.cases = json.loads((HERE / 'quotation-cases.json').read_text())

    def test_all_inherited_and_nested_quote_ranges_pass(self):
        self.assertEqual(V.verify_quotation_continuity(self.layers, self.cases), 7)

    def test_mountain_reply_cannot_close_before_its_final_ayah(self):
        for kind in self.layers:
            with self.subTest(kind=kind):
                layers = copy.deepcopy(self.layers)
                layers[kind]['20:105']['fullAyahEasy'] += '”'
                with self.assertRaisesRegex(ValueError, f'Interrupted {kind} continuing quotation: 20:105'):
                    V.verify_quotation_continuity(layers, self.cases)

    def test_musas_prayer_requires_its_final_closing_quote(self):
        for kind in self.layers:
            with self.subTest(kind=kind):
                layers = copy.deepcopy(self.layers)
                text = layers[kind]['20:35']['fullAyahEasy']
                self.assertTrue(text.endswith('”'))
                layers[kind]['20:35']['fullAyahEasy'] = text[:-1]
                with self.assertRaisesRegex(ValueError, f'Missing {kind} quotation boundary: 20:25'):
                    V.verify_quotation_continuity(layers, self.cases)

    def test_nested_message_cannot_close_in_its_first_ayah(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['20:47']['fullAyahEasy'] += '’'
        with self.assertRaisesRegex(ValueError, 'Interrupted runtime continuing quotation: 20:47'):
            V.verify_quotation_continuity(layers, self.cases)

    def test_enclosing_reply_cannot_close_before_the_nested_message(self):
        layers = copy.deepcopy(self.layers)
        layers['runtime']['20:46']['fullAyahEasy'] += '”'
        with self.assertRaisesRegex(ValueError, 'Interrupted runtime continuing quotation: 20:46'):
            V.verify_quotation_continuity(layers, self.cases)


if __name__ == '__main__':
    unittest.main()
