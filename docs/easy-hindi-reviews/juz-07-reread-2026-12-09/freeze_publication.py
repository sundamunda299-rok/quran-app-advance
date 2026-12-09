#!/usr/bin/env python3
"""Seal the reviewed Para 7 publication after all current checks pass.

This is an authoring command, never a CI repair path. It refuses an unknown
tracked change or evidence outside this review directory. Historical snapshots
and their receipts are read without alteration. A later edit requires a new
explicit invocation and another full publication verification.
"""
from pathlib import Path
import json
import re

import integration as review


def reason(path):
    if path in review.SOURCES:
        return 'Only reviewed Para 7 source rows 5:82–120 and 6:1–110 change.'
    if path in review.GENERATED:
        return 'Reproducible Para 7 export/runtime successors; other rows remain exact.'
    return {
        review.BUILDER: 'Metadata only: edition 1.3.93 and the new Para 7 review record.',
        review.NATIVE: 'Four new Para 7 methods and explicitly recorded stronger shared helpers.',
        review.NATIVE_RUNNER: 'Capture the one new historical-fixture transition dependency.',
        review.PARALLEL_TESTS: 'Prepare the same one transition dependency in runner controls.',
        review.HISTORICAL_VERIFIER: 'Read-only authenticated reversal before existing historical gates.',
        review.WORKFLOW: 'Preserve all accepted checks; add Para 7 validation/snapshot and the inherited 60-minute verify budget.',
        review.MANIFEST: 'Mirror reviewed metadata and exact Surah 5/6 generated hashes.',
        review.ASSET_MANIFEST: 'Mirror reviewed metadata and exact Surah 5/6 generated hashes.',
    }[path]


def freeze():
    root = review.ROOT
    baseline = review.entries()
    helper = review.module('para7_freeze_helpers', root / review.HELPER)
    review.verify_scope(root)
    review.verify_metadata(helper, root)
    review.verify_native(helper, root)
    review.verify_runner_scope(root)
    review.verify_preservation(root)
    review.verify_workflow(root)
    review.verify_live_para8(root)
    audit = review.module('para7_freeze_semantics', root / review.DIRECTORY / 'verify.py').verify(root=root)
    review.require(audit.get('status') in ('passed', 'PASS') and not audit.get('errors'),
                   'Current semantic checks must pass before publication sealing')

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
    sealed = review.module('para7_frozen_publication', root / review.SELF)
    result = sealed.verify(root)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    freeze()
