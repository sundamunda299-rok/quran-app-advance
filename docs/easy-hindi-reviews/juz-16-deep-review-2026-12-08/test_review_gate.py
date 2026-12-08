#!/usr/bin/env python3
"""Isolated negative controls for the Para 16 review gate.

Tests alter copies in memory or a temporary reading-receipt directory. Real
Quran data, independent expectations and original reading receipts are never
rewritten. Full-corpus validation and native Android execution are separate.
"""
import contextlib
import copy
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = importlib.util.spec_from_file_location('para16_review_under_test', HERE / 'verify.py')
V = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V)


def payload(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def read_selected(directory, prefix='', runtime=False):
    selected = {}
    for surah in (18, 19, 20):
        data = json.loads((ROOT / directory / f'{prefix}{surah:03}.json').read_text())
        rows = ({f'{surah}:{number}': row for number, row in data['verses'].items()}
                if runtime else {row['ref']: row for row in data})
        selected.update((ref, row) for ref, row in rows.items() if ref in V.REFS)
    return selected


@contextlib.contextmanager
def override_bytes(overrides):
    original = Path.read_bytes

    def read_bytes(path):
        return overrides[path] if path in overrides else original(path)

    with patch.object(Path, 'read_bytes', read_bytes):
        yield


class ScopeControls(unittest.TestCase):
    def test_unchanged_three_layers_pass(self):
        for path in ('source-vault/easy-hindi/surah-018.json',
                     'app/src/main/assets/easy-hindi/018.json', 'data/easy-hindi/018.json'):
            with self.subTest(path=path):
                raw = (ROOT / path).read_bytes()
                self.assertEqual(V.verify_scope(raw, raw, path), [])

    def test_preceding_para_cannot_be_changed_in_any_layer(self):
        for path in ('source-vault/easy-hindi/surah-018.json',
                     'app/src/main/assets/easy-hindi/018.json', 'data/easy-hindi/018.json'):
            with self.subTest(path=path):
                raw = (ROOT / path).read_bytes()
                bad = json.loads(raw)
                row = (bad['verses']['74'] if isinstance(bad, dict)
                       else next(row for row in bad if row['ref'] == '18:74'))
                row['teacherSummary'] += ' OUTSIDE SCOPE'
                with self.assertRaisesRegex(ValueError, 'Outside-Para-16 row changed'):
                    V.verify_scope(raw, payload(bad), path)

    def test_short_particle_cannot_match_inside_another_word(self):
        text = 'सेना से लड़ने की'
        with self.assertRaisesRegex(ValueError, 'Missing/ambiguous fragment'):
            V.locate(text, text, 'से')
        start, end = V.locate(text, ' से ', 'से')
        self.assertEqual((start, end), (5, 7))
        self.assertEqual(text[start:end], 'से')


class PublicationControls(unittest.TestCase):
    def run_with_preserved_drift(self, rewrite_identity):
        # Explicitly refresh only the allowlisted publication transition hashes
        # in this isolated process. The guard must still reject a preserved file.
        # This avoids depending on publication generation while work is ongoing.
        archive = json.loads(gzip.decompress((HERE / 'baseline.json.gz').read_bytes()))
        transitions = {path: (hashlib.sha256(before.encode()).hexdigest(),
                              hashlib.sha256((ROOT / path).read_bytes()).hexdigest())
                       for path, before in archive['files'].items()}
        module = types.ModuleType('para16_publication')
        module.TRANSITIONS = transitions
        identity_path = HERE / 'baseline-identity.json'
        identity = json.loads(identity_path.read_text())
        relative = 'source-vault/easy-hindi/surah-021.json'
        self.assertIn(relative, identity['fileSha256'])
        self.assertNotIn(relative, transitions)
        changed = (ROOT / relative).read_bytes() + b'\n'
        overrides = {ROOT / relative: changed}
        if rewrite_identity:
            identity['fileSha256'][relative] = hashlib.sha256(changed).hexdigest()
            overrides[identity_path] = payload(identity)
        with patch.dict(sys.modules, {'para16_publication': module}), \
                patch.object(V, 'check_runtime_pack'), override_bytes(overrides), \
                contextlib.redirect_stdout(io.StringIO()):
            V.main()

    def test_preserved_input_drift_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Preserved input changed: source-vault/easy-hindi/surah-021.json'):
            self.run_with_preserved_drift(False)

    def test_rehashing_the_preservation_list_does_not_authorize_drift(self):
        with self.assertRaisesRegex(ValueError, 'Pinned baseline identity changed'):
            self.run_with_preserved_drift(True)


class OracleControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_selected('source-vault/easy-hindi', 'surah-')
        cls.shipped = read_selected('app/src/main/assets/easy-hindi', runtime=True)
        cls.expanded = read_selected('data/easy-hindi')
        cls.cases = {kind: json.loads((HERE / f'{kind}-cases.json').read_text())
                     for kind in ('literal', 'reverse', 'note', 'clause')}

    def test_actual_independent_expectations_pass(self):
        V.verify_oracles(self.source, self.shipped, self.expanded, self.cases)

    def test_forward_highlight_cannot_absorb_a_neighbor(self):
        shipped = copy.deepcopy(self.shipped)
        for case in self.cases['literal']:
            for clause in shipped[case['ref']]['clauses']:
                own = next((link for link in clause['links']
                            if link[0] == link[1] == case['word']), None)
                if own is None:
                    continue
                foreign = next((part for part in clause['hindi']
                                if part[0] and part[0] != case['word']
                                and (len(part) == 2 or isinstance(part[2], list))
                                and case['word'] not in (part[2] if len(part) == 3 else [])
                                and any(map(V.lexical, part[1]))), None)
                if foreign is None:
                    continue
                if len(foreign) == 2:
                    foreign.append([])
                foreign[2].append(case['word'])
                with self.assertRaisesRegex(ValueError, 'Wrong runtime complete highlight'):
                    V.verify_oracles(self.source, shipped, self.expanded, self.cases)
                return
        self.fail('No independent singleton fixture with a neighboring Hindi span')

    def test_reverse_primary_owner_cannot_hide_behind_shared_membership(self):
        for case in self.cases['reverse']:
            shipped = copy.deepcopy(self.shipped)
            row = shipped[case['ref']]
            start = row['fullAyahEasy'].index(case['anchor']) + case['anchor'].index(case['text'])
            end = start + len(case['text'])
            offset = 0
            for clause in row['clauses']:
                for part in clause['hindi']:
                    left, right = offset, offset + len(part[1])
                    offset = right
                    if not (left < end and start < right and part[0]
                            and any(map(V.lexical, row['fullAyahEasy'][max(left, start):min(right, end)]))):
                        continue
                    other = next((link[0] for link in clause['links'] if link[0] != part[0]), None)
                    if other is None:
                        continue
                    previous = part[0]
                    part[0] = other
                    shared = part[2] if len(part) == 3 else []
                    if len(part) == 2:
                        part.append(shared)
                    if previous not in shared:
                        shared.append(previous)
                    # Keep independent literals for other ayahs: this control is
                    # specifically about reverse primary identity, not a second
                    # rejection by the already-tested forward highlight guard.
                    cases = copy.deepcopy(self.cases)
                    cases['literal'] = [item for item in cases['literal'] if item['ref'] != case['ref']]
                    self.assertTrue(cases['literal'])
                    with self.assertRaisesRegex(ValueError, 'Wrong runtime Hindi primary owner'):
                        V.verify_oracles(self.source, shipped, self.expanded, cases)
                    return
                offset += 1
        self.fail('No independently specified reverse span with an alternative local word')

    def test_matching_runtime_and_export_cannot_replace_reviewed_context(self):
        shipped, expanded = copy.deepcopy(self.shipped), copy.deepcopy(self.expanded)
        case = self.cases['note'][0]
        ref, number = case['ref'], case['word']
        wrong = 'यह स्वतंत्र समीक्षा में स्वीकृत अर्थ नहीं है'
        token = next(word for clause in expanded[ref]['clauses'] for word in clause['arTokens']
                     if word['id'] == f'w{number}')
        token['contextMeaning'] = wrong
        for clause in shipped[ref]['clauses']:
            for link in clause['links']:
                if link[0] <= number <= link[1]:
                    member = clause.get('wordMeanings', {}).get(str(number))
                    if member is not None:
                        member['contextMeaning'] = wrong
                    else:
                        self.assertEqual(link[0], link[1], 'Group member must have an individual card')
                        link[2] = wrong
        with self.assertRaisesRegex(ValueError, 'Wrong context:'):
            V.verify_oracles(self.source, shipped, expanded, self.cases)


class ReadingControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_selected('source-vault/easy-hindi', 'surah-')
        cls.scope = json.loads((HERE / 'scope.json').read_text())
        cls.ledger = json.loads((HERE / 'reading-ledger.json').read_text())

    def invoke(self, ledger=None, source=None, receipt_change=None):
        scope = copy.deepcopy(self.scope)
        with tempfile.TemporaryDirectory(prefix='para16-reading-control-') as temporary:
            directory = Path(temporary)
            (directory / 'reading-ledger.json').write_bytes(payload(self.ledger if ledger is None else ledger))
            for relative in scope['readingReceiptSha256']:
                raw = (HERE / relative).read_bytes()
                if receipt_change is not None and relative == receipt_change[0]:
                    raw = payload(receipt_change[1])
                    # Reach the semantic receipt guard even if an attacker has
                    # refreshed the outer receipt hash in the copied scope.
                    scope['readingReceiptSha256'][relative] = hashlib.sha256(raw).hexdigest()
                target = directory / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)
            V.verify_readings(self.source if source is None else source,
                              set(scope['changedSourceRefs']), scope, directory)

    def changed_entry(self, ledger):
        return next(entry for entry in ledger if entry['ref'] in self.scope['changedSourceRefs'])

    def test_actual_reading_records_pass(self):
        self.invoke()

    def test_source_edit_after_reading_is_rejected(self):
        source = copy.deepcopy(self.source)
        source[V.REFS[0]]['teacherSummary'] += ' UNREAD EDIT'
        with self.assertRaisesRegex(ValueError, 'Row changed after reading:'):
            self.invoke(source=source)

    def test_rehashed_stale_reading_receipt_is_rejected(self):
        entry = self.changed_entry(self.ledger)
        relative = entry['firstReading']['receipt']
        receipt = json.loads((HERE / relative).read_text())
        row = next(row for row in receipt['rows'] if row['ref'] == entry['ref'])
        row['finalSourceRowSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'Stale reading receipt:'):
            self.invoke(receipt_change=(relative, receipt))

    def test_same_reader_cannot_supply_the_independent_correction_review(self):
        ledger = copy.deepcopy(self.ledger)
        entry = self.changed_entry(ledger)
        entry['independentCorrectionReview'] = copy.deepcopy(entry['firstReading'])
        with self.assertRaisesRegex(ValueError, 'Self-review labeled independent:'):
            self.invoke(ledger=ledger)

    def test_changed_row_requires_a_second_actual_review(self):
        ledger = copy.deepcopy(self.ledger)
        self.changed_entry(ledger).pop('independentCorrectionReview')
        with self.assertRaisesRegex(ValueError, 'Changed row lacks independent correction review:'):
            self.invoke(ledger=ledger)


class ContinuationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_selected('source-vault/easy-hindi', 'surah-')
        cls.shipped = read_selected('app/src/main/assets/easy-hindi', runtime=True)
        cls.cases = json.loads((HERE / 'continuation-cases.json').read_text())

    def test_actual_cross_ayah_expectations_cover_all_continued_text(self):
        self.assertGreater(V.verify_continuations(self.source, self.shipped, self.cases), 0)

    def test_previous_ayah_neighbor_is_not_an_equivalent_continuation(self):
        for layer in ('source', 'runtime'):
            with self.subTest(layer=layer):
                source, shipped = copy.deepcopy(self.source), copy.deepcopy(self.shipped)
                rows = source if layer == 'source' else shipped
                case = self.cases[0]
                part = next(part for clause in rows[case['ref']]['clauses']
                            for part in clause['hindi']
                            if not part[0] and len(part) == 3
                            and part[2] == case['continuedFrom']
                            and any(map(V.lexical, part[1])))
                prefix, number = part[2].rsplit(':', 1)
                part[2] = prefix + ':' + str(int(number) + 1)
                with self.assertRaisesRegex(ValueError, f'Wrong or unrecorded {layer} continued-verb owner'):
                    V.verify_continuations(source, shipped, self.cases)

    def test_deleting_an_expectation_cannot_hide_untested_continued_text(self):
        self.assertGreater(len(self.cases), 1)
        with self.assertRaisesRegex(ValueError, 'Wrong or unrecorded source continued-verb owner'):
            V.verify_continuations(self.source, self.shipped, self.cases[1:])


class QuotationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = {
            'source': read_selected('source-vault/easy-hindi', 'surah-'),
            'runtime': read_selected('app/src/main/assets/easy-hindi', runtime=True),
            'expanded': read_selected('data/easy-hindi'),
        }
        cls.cases = json.loads((HERE / 'quotation-cases.json').read_text())

    def test_six_reviewed_speeches_remain_continuous_in_all_layers(self):
        self.assertEqual(V.verify_quotation_continuity(self.layers, self.cases), 6)

    def test_mountain_reply_cannot_close_before_its_final_ayah(self):
        for layer in self.layers:
            with self.subTest(layer=layer):
                layers = copy.deepcopy(self.layers)
                # Reproduce the independently found defect: 20:105 closes the
                # answer while 20:106-107 are still part of the same speech.
                layers[layer]['20:105']['fullAyahEasy'] += '”'
                with self.assertRaisesRegex(ValueError,
                                            f'Interrupted {layer} continuing quotation: 20:105'):
                    V.verify_quotation_continuity(layers, self.cases)

    def test_musas_prayer_requires_its_final_closing_quote(self):
        for layer in self.layers:
            with self.subTest(layer=layer):
                layers = copy.deepcopy(self.layers)
                text = layers[layer]['20:35']['fullAyahEasy']
                self.assertTrue(text.endswith('”'))
                layers[layer]['20:35']['fullAyahEasy'] = text[:-1]
                with self.assertRaisesRegex(ValueError,
                                            f'Missing {layer} quotation boundary: 20:25'):
                    V.verify_quotation_continuity(layers, self.cases)


if __name__ == '__main__':
    unittest.main()
