#!/usr/bin/env python3
"""Fresh Para 23 alignment contracts and independently authored regressions.

These checks prove coordinates, complete span ownership and the explicit review
oracles. They do not replace an Arabic/Hindi semantic reading or Android events.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import sys
import unicodedata
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_easy_hindi import canonical_words

REFS = ([f'36:{n}' for n in range(28, 84)]
        + [f'37:{n}' for n in range(1, 183)]
        + [f'38:{n}' for n in range(1, 89)]
        + [f'39:{n}' for n in range(1, 32)])
NEUTRAL = {case['ref']: case for case in json.loads((HERE / 'neutral-cases.json').read_text())}


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def load_layers():
    result = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in (36, 37, 38, 39):
        for name, path in (
            ('source', f'source-vault/easy-hindi/surah-{surah:03}.json'),
            ('runtime', f'app/src/main/assets/easy-hindi/{surah:03}.json'),
            ('expanded', f'data/easy-hindi/{surah:03}.json'),
        ):
            data = json.loads((ROOT / path).read_text())
            rows = ({f'{surah}:{number}': row for number, row in data['verses'].items()}
                    if name == 'runtime' else {row['ref']: row for row in data})
            result[name].update((ref, row) for ref, row in rows.items() if ref in REFS)
    return result


def span_index(row, ref):
    """Expose every character's primary reverse target and all forward owners."""
    text = row['fullAyahEasy']
    offset = 0
    spans = []
    next_word = 1
    for clause in row['clauses']:
        links = clause['links']
        owners = {}
        for first, last, *_ in links:
            require(first == next_word and first == last,
                    'Para 23 links must retain one consecutive canonical word')
            owners[first] = frozenset((first,))
            next_word += 1
        covered = set()
        for part in clause['hindi']:
            require(len(part) in (2, 3), 'Exact Hindi span shape')
            primary, fragment = part[:2]
            shared = part[2] if len(part) == 3 else []
            require(isinstance(fragment, str) and fragment, 'Nonempty Hindi fragment')
            require(isinstance(shared, list), 'No unreviewed continuation target')
            supplied = (ref in NEUTRAL and primary == 0 and not shared
                        and fragment.strip() == NEUTRAL[ref]['sourceFragment']
                        and NEUTRAL[ref]['noteContains'] in clause['note'])
            require(primary in owners or not any(map(lexical, fragment)) or supplied,
                    'A Hindi lexical fragment must retain its reviewed Arabic owner')
            require(len(shared) == len(set(shared)) and primary not in shared,
                    'No duplicate primary/shared owner')
            require(all(owner in owners for owner in shared), 'Shared owner crosses a clause')
            all_owners = set(shared) | ({primary} if primary else set())
            if any(map(lexical, fragment)):
                covered.update(all_owners)
            require(text[offset:offset + len(fragment)] == fragment,
                    'Hindi character offsets do not reconstruct the paragraph')
            spans.append((offset, offset + len(fragment), primary, frozenset(all_owners)))
            offset += len(fragment)
        require(covered == set(owners), 'An Arabic word lacks a lexical Hindi realization')
        if offset < len(text):
            require(text[offset] == ' ', 'Clause separators must be exact paragraph spaces')
        offset += 1
    require(offset - 1 == len(text), 'Paragraph reconstruction omits text')
    return spans


def lexical_owners(row, ref):
    """Ignore only spacing moved from a span to a refined clause separator."""
    return {position: (primary, owners)
            for first, last, primary, owners in span_index(row, ref)
            for position in range(first, last)
            if lexical(row['fullAyahEasy'][position])}


def literal_positions(text, piece):
    anchor, fragment = piece['anchor'], piece['text']
    require(text.count(anchor) == 1, 'Independent anchor is missing or repeated: ' + anchor)
    require(anchor.count(fragment) == 1, 'Independent fragment is ambiguous: ' + fragment)
    start = text.index(anchor) + anchor.index(fragment)
    return {i for i in range(start, start + len(fragment)) if lexical(text[i])}


def check_literal(row, case):
    expected = set().union(*(literal_positions(row['fullAyahEasy'], p) for p in case['pieces']))
    actual = {i for start, end, _, owners in span_index(row, case['ref']) if case['word'] in owners
              for i in range(start, end) if lexical(row['fullAyahEasy'][i])}
    require(expected and expected == actual, f'Exact forward selection {case["ref"]} w{case["word"]}')


def check_reverse(row, case):
    expected = literal_positions(row['fullAyahEasy'], case)
    actual = {i for start, end, primary, _ in span_index(row, case['ref']) if primary == case['word']
              for i in range(start, end) if lexical(row['fullAyahEasy'][i])}
    require(expected and expected <= actual, f'Exact reverse owner {case["ref"]} {case["text"]}')


class FreshPara23Mapping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers = load_layers()
        cls.canonical = canonical_words(ROOT)

    def test_complete_canonical_range_and_three_matching_layers(self):
        self.assertEqual(357, len(REFS))
        self.assertEqual(2628, sum(len(self.canonical[ref]) for ref in REFS))
        for name, rows in self.layers.items():
            self.assertEqual(REFS, list(rows), name)
        for ref in REFS:
            source, runtime, expanded = (self.layers[k][ref] for k in ('source', 'runtime', 'expanded'))
            self.assertEqual(source['fullAyahEasy'], runtime['fullAyahEasy'], ref)
            self.assertEqual(source['fullAyahEasy'], expanded['fullAyahEasy'], ref)
            # Refinement may put a trailing span space between clauses instead.
            # Every lexical code point must still retain the same primary and
            # complete shared ownership at the same paragraph coordinate.
            self.assertEqual(lexical_owners(source, ref), lexical_owners(runtime, ref), ref)
            words = [word for clause in expanded['clauses'] for word in clause['arTokens']]
            self.assertEqual(self.canonical[ref], [word['text'] for word in words], ref)
            self.assertEqual([f'w{i}' for i in range(1, len(words) + 1)],
                             [word['id'] for word in words], ref)
            self.assertEqual(len(words), runtime['wordCount'], ref)
            for word in words:
                for field in ('baseMeaning', 'contextMeaning', 'teacherNote'):
                    self.assertTrue(word[field].strip(), (ref, word['id'], field))

    def test_only_six_documented_supplied_phrases_are_neutral(self):
        self.assertEqual({'38:55', '39:3', '39:9', '39:19', '39:22', '39:24'}, set(NEUTRAL))
        for layer in ('source', 'runtime'):
            seen = {}
            for ref, row in self.layers[layer].items():
                for clause in row['clauses']:
                    for part in clause['hindi']:
                        if part[0] != 0 or not any(map(lexical, part[1])):
                            continue
                        self.assertIn(ref, NEUTRAL, ref)
                        self.assertEqual(2, len(part), ref)
                        self.assertEqual(NEUTRAL[ref]['sourceFragment'], part[1].strip(), ref)
                        self.assertIn(NEUTRAL[ref]['noteContains'], clause['note'], ref)
                        seen[ref] = seen.get(ref, 0) + 1
            self.assertEqual({ref: 1 for ref in NEUTRAL}, seen, layer)

    def test_independent_complete_forward_selections(self):
        cases = json.loads((HERE / 'literal-cases.json').read_text())
        self.assertTrue(cases)
        for case in cases:
            self.assertIn(case['ref'], REFS)
            for layer in ('source', 'runtime'):
                check_literal(self.layers[layer][case['ref']], case)

    def test_independent_reverse_targets(self):
        cases = json.loads((HERE / 'reverse-cases.json').read_text())
        self.assertTrue(cases)
        for case in cases:
            self.assertIn(case['ref'], REFS)
            for layer in ('source', 'runtime'):
                check_reverse(self.layers[layer][case['ref']], case)

    def test_independent_word_cards(self):
        cases = json.loads((HERE / 'note-cases.json').read_text())
        self.assertTrue(cases)
        for case in cases:
            row = self.layers['runtime'][case['ref']]
            link = next(link for clause in row['clauses'] for link in clause['links']
                        if link[0] == case['word'])
            word = next(word for clause in self.layers['expanded'][case['ref']]['clauses']
                        for word in clause['arTokens'] if word['id'] == f'w{case["word"]}')
            self.assertEqual(case['base'], link[4], case)
            self.assertEqual(case['base'], word['baseMeaning'], case)
            self.assertEqual(case['context'], link[2], case)
            self.assertEqual(case['context'], word['contextMeaning'], case)
            self.assertIn(case['noteContains'], link[3], case)
            self.assertIn(case['noteContains'], word['teacherNote'], case)

    def test_preserved_fixtures_keep_exact_explained_successors(self):
        overlay = json.loads((HERE / 'inherited-fixture-transitions.json').read_text())
        transitions = {}
        for path, digest in overlay['files'].items():
            self.assertEqual(digest, hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), path)
        for change in overlay['transitions']:
            path = f'docs/easy-hindi-reviews/{change["directory"]}/{change["file"]}'
            key = (path, change['index'])
            self.assertNotIn(key, transitions)
            self.assertIn(path, overlay['files'])
            self.assertIn(change['identity']['ref'], REFS)
            self.assertEqual(change['identity']['ref'], change['before']['ref'])
            self.assertEqual(change['identity']['word'], change['before']['word'])
            self.assertEqual(change['before']['ref'], change['after']['ref'])
            self.assertTrue(change['reason'].strip())
            self.assertNotEqual(change['before'], change['after'])
            transitions[key] = change
        consumed = set()
        for directory in ('juz-23-24-review', 'juz-23-deep-review-2026-12-08'):
            for kind in ('literal', 'reverse', 'note'):
                path = f'docs/easy-hindi-reviews/{directory}/{kind}-cases.json'
                for index, original in enumerate(json.loads((ROOT / path).read_text())):
                    if original['ref'] not in REFS:
                        continue
                    change = transitions.get((path, index))
                    case = original
                    if change:
                        self.assertEqual(original, change['before'])
                        case = change['after']
                        consumed.add((path, index))
                    if kind == 'literal':
                        for layer in ('source', 'runtime'):
                            check_literal(self.layers[layer][case['ref']], case)
                    elif kind == 'reverse':
                        if case.get('kind') == 'neutral':
                            self.assertEqual(NEUTRAL[case['ref']]['sourceFragment'], case['sourceFragment'])
                        else:
                            for layer in ('source', 'runtime'):
                                check_reverse(self.layers[layer][case['ref']], case)
                    else:
                        row = self.layers['runtime'][case['ref']]
                        link = next(link for clause in row['clauses'] for link in clause['links']
                                    if link[0] == case['word'])
                        self.assertEqual(case['base'], link[4], case)
                        self.assertEqual(case['context'], link[2], case)
                        self.assertIn(case['noteContains'], link[3], case)
        self.assertEqual(set(transitions), consumed)

    def test_oracles_reject_missing_shared_meaning_and_neighbor_shift(self):
        literal = next(case for case in json.loads((HERE / 'literal-cases.json').read_text())
                       if case['ref'] == '36:32' and case['word'] == 1)
        row = copy.deepcopy(self.layers['runtime']['36:32'])
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 3 and len(part) == 3 and 1 in part[2]:
                    part[2].remove(1)
                    if not part[2]:
                        del part[2]
        with self.assertRaises(AssertionError):
            check_literal(row, literal)
        reverse = next(case for case in json.loads((HERE / 'reverse-cases.json').read_text())
                       if case['ref'] == '36:38' and case['text'] == 'का')
        row = copy.deepcopy(self.layers['runtime']['36:38'])
        for clause in row['clauses']:
            for part in clause['hindi']:
                if part[0] == 8 and part[1].strip() == 'का':
                    part[0] = 7
                    if len(part) == 3:
                        part[2] = [8]
        with self.assertRaises(AssertionError):
            check_reverse(row, reverse)


if __name__ == '__main__':
    unittest.main()
