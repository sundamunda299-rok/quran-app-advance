#!/usr/bin/env python3
"""Seal the reviewed Para 6 successor after final data/native checks.

This authoring command is deliberately absent from CI. It permits only the
declared Para 6 successor files, authenticates every other accepted file, and
records exact native method/helper successors. Archived evidence is never
rewritten. Any subsequent edit requires another deliberate authoring run.
"""
import argparse
import json
import re

import integration as review


def reason(path):
    if path in review.SOURCES:
        return 'Reviewed Para 6 source rows 4:148–176 and 5:1–81 only; other authored lines stay exact.'
    if path in review.GENERATED:
        return 'Reproducible Para 6 export/runtime successor; every adjacent row remains exact.'
    return {
        review.BUILDER: 'Metadata only: edition 1.3.94 and the fresh Para 6 reading record.',
        review.NATIVE: 'Four Para 6 tests, stronger Para 6 touch states and authenticated old-fixture successors.',
        review.NATIVE_RUNNER: 'Capture the new fixture transition and four source/export dependencies.',
        review.PARALLEL_TESTS: 'Prepare the same five dependencies in the existing runner controls.',
        review.WORKFLOW: 'Keep every accepted command and argument; add live Para 6 checks and exact parent replay.',
        review.MANIFEST: 'Mirror the review metadata and exact Surah 4/5 generated hashes.',
        review.ASSET_MANIFEST: 'Mirror the review metadata and exact Surah 4/5 generated hashes.',
    }[path]


def native_reason(kind, name):
    reasons = {
        'productionTapsForEveryJuzSixWord': 'Retain complete Para 6 traversal with reviewed final target totals.',
        'reviewedJuzSixLiteralTargetsKeepCompleteContext': 'Load every historical focused fixture through the sealed successor chain.',
        'juzSixReviewedBaseMeaningsAndNotesStayVisible': 'Preserve focused card checks through the sealed successor chain.',
        'juzFiveToTenRereadSuppliedWordsRemainNeutral': 'Retain every historical neutral case with the exact reviewed successor anchor.',
        'reviewedCases': 'Append the exact authenticated Para 6 fixture transitions after the accepted transition chain.',
        'verifyTraversal': 'Check the complete final Para 6 target inventory and fresh Arabic tap/hold selection state.',
        'verifyHindiTouches': 'Exercise every Para 6 lexical target from cleared and preselected state for tap and hold.',
        'verifyExplicitReverseTouches': 'Apply both fresh states and gestures to the reviewed Para 6 reverse cases.',
        'verifyReviewedReverseTargets': 'Enable precise Para 6 reverse-target assertions without changing prior review branches.',
        'verifyReviewedWordMeanings': 'Require each new Para 6 card note in its own word card and in the visible sheet.',
    }
    return reasons[name]


def record_native():
    helper = review.module('para6_freeze_native_helpers', review.ROOT / review.HELPER)
    before_raw = review.original(review.NATIVE)
    after_raw = review.safe_bytes(review.ROOT, review.NATIVE)
    old, _ = helper.native_methods(before_raw)
    new, _ = helper.native_methods(after_raw)
    review.require(len(old) == review.NATIVE_ACCEPTED_COUNT and set(new) == set(old) | review.NATIVE_ADDITIONS,
                   'Native test inventory must preserve all accepted tests plus the four Para 6 additions')
    replacements = []
    for name in sorted(old):
        if old[name] == new[name]:
            continue
        review.require(name in review.NATIVE_ALLOWED_TEST_SUCCESSORS, 'Unreviewed native test successor: ' + name)
        replacements.append({'kind': 'test', 'name': name, 'before': old[name], 'after': new[name],
                             'reason': native_reason('test', name)})
    for name in sorted(review.NATIVE_ALLOWED_HELPER_SUCCESSORS):
        before = review.java_helper_body(before_raw, name)
        after = review.java_helper_body(after_raw, name)
        if before != after:
            replacements.append({'kind': 'helper', 'name': name, 'before': before, 'after': after,
                                 'reason': native_reason('helper', name)})
    record = {'schema': 1, 'baseline': review.BASELINE, 'path': review.NATIVE,
              'beforeSha256': review.sha(before_raw), 'afterSha256': review.sha(after_raw),
              'replacements': replacements, 'addedTests': sorted(review.NATIVE_ADDITIONS),
              'addedHelpers': {name: review.java_helper_body(after_raw, name)
                               for name in sorted(review.NATIVE_NEW_HELPERS)}}
    (review.ROOT / review.NATIVE_SUCCESSORS).write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    return review.verify_native(helper)


def freeze():
    root = review.ROOT
    baseline = review.entries()
    record_native()
    current = review.verify_current(root)
    helper = review.module('para6_freeze_helpers', root / review.HELPER)
    successors = {}
    for path, (mode, accepted) in baseline.items():
        raw = review.safe_bytes(root, path, mode)
        if path == review.CONTENT_MANIFEST:
            review.verify_content_manifest(raw, root)
        elif path in review.SUCCESSORS:
            review.require(review.blob(raw) != accepted, 'Declared successor is unchanged: ' + path)
            successors[path] = {'before': review.sha(review.original(path)),
                                'after': review.sha(raw), 'reason': reason(path)}
        else:
            review.require(review.blob(raw) == accepted, 'Unrelated accepted file changed: ' + path)
    added = {}
    for candidate in sorted((root / review.DIRECTORY).rglob('*')):
        if not candidate.is_file() or '__pycache__' in candidate.parts:
            continue
        path = candidate.relative_to(root).as_posix()
        if path == review.CONTRACT:
            continue
        review.require(path not in baseline, 'New evidence overwrites accepted history: ' + path)
        raw = review.safe_bytes(root, path, '100644')
        added[path] = review.sha(review.normalized_control(raw) if path == review.SELF else raw)
    helper.verify_extra_paths(root, set(baseline) | set(added) | {review.CONTRACT})
    review.require(set(successors) == review.SUCCESSORS, 'Publication successor inventory is incomplete')
    receipt = {'schema': 1, 'baseline': review.BASELINE, 'tree': review.BASELINE_TREE,
               'successors': dict(sorted(successors.items())), 'addedFiles': added}
    raw = (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode()
    control = review.safe_bytes(root, review.SELF)
    control = re.sub(rb"CONTRACT_SHA256 = '[0-9a-f]{64}'",
                     b"CONTRACT_SHA256 = '" + review.sha(raw).encode() + b"'", control)
    (root / review.CONTRACT).write_bytes(raw)
    (root / review.SELF).write_bytes(control)
    sealed = review.module('para6_frozen_publication', root / review.SELF)
    result = sealed.verify(root)
    review.require(result['scope'] == current['scope'], 'Scope changed while sealing')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-only', action='store_true', help='Record native bodies without sealing publication')
    args = parser.parse_args()
    print(json.dumps(record_native() if args.native_only else freeze(), ensure_ascii=False, indent=2))
