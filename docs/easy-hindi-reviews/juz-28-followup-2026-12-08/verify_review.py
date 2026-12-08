#!/usr/bin/env python3
"""Check the fresh Para 28 corrections against independently authored cases.

These coordinate/card checks complement the recorded semantic readings. They do
not claim to prove a translation correct or replace the native gesture suite.
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / 'juz-28-deep-review-2026-12-08'
spec = importlib.util.spec_from_file_location('para28_prior_gate', PRIOR / 'verify_review.py')
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)

COUNTS = {'literal': 27, 'reverse': 28, 'note': 20}


def verify_cases(layers, cards):
    for kind, count in COUNTS.items():
        cases = V.load_json(HERE / f'{kind}-cases.json')
        V.require(len(cases) == count, f'Expected {count} follow-up {kind} cases')
        V.require(all(case['ref'] in V.REFS for case in cases),
                  f'Follow-up {kind} case outside Para 28')
    result = V.verify_cases(layers, cards, HERE, inherited=True)
    V.require(result == COUNTS, 'Every follow-up case must be exercised')
    return result


def main():
    layers = V.read_layers()
    report, cards = V.verify_layers(layers, V.canonical_words(ROOT))
    report['followupCases'] = verify_cases(layers, cards)
    manifest = V.load_json(ROOT / 'app/src/main/assets/easy-hindi/manifest.json')
    V.require(manifest == V.load_json(ROOT / 'data/easy-hindi/manifest.json'),
              'Runtime and exported manifests differ')
    review = manifest['paraTwentyEightFollowupReview']
    V.require((review['edition'], review['firstRef'], review['lastRef'],
               review['ayahCount'], review['wordCount'], review['openingWordCount'],
               review['previousAyahContinuationFragments']) ==
              ('1.3.67', '58:1', '66:12', 137, 2618, 36, 5),
              'Expected fresh Para 28 review metadata')
    V.require(manifest['paraTwentyEightWordReview']['edition'] == '1.3.66',
              'The preceding Para 28 review receipt must remain intact')
    report['previousAyahContinuationFragments'] = len(V.CONTINUATIONS)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print('PASS: fresh Para 28 shared meanings, reverse owners and word cards')


if __name__ == '__main__':
    main()
