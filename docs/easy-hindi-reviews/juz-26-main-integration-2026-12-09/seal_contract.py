#!/usr/bin/env python3
"""Seal newly reviewed shared-file integration successors; never rewrite old seals.

This authoring utility is deliberately separate from verification. Its output
does not replace a review: all inherited bytes are first checked against fixed
parent Git trees, and all new shared-file changes need independent review before
the explicit --write operation. CI only verifies the resulting contract.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('new_para26_integration_gate', HERE / 'verify_integration.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def proposal():
    gate.verify_live_invariants()
    shared = {path: {'mode': '100644', 'sha256': gate.sha(gate.safe_bytes(gate.ROOT, path, '100644'))}
              for path in sorted(gate.SHARED_PATHS)}
    added = {path: {'mode': '100644', 'sha256': None if path in gate.SELF_FILES else
                   gate.sha(gate.safe_bytes(gate.ROOT, path, '100644'))}
             for path in sorted(gate.INTEGRATION_FILES)}
    return {'schema': 1,
            'parents': {name: {'commit': value[0], 'tree': value[1]} for name, value in gate.PARENTS.items()},
            'edition': gate.EDITION, 'sharedFiles': shared, 'integrationFiles': added,
            'parentOfflineSha256': {name: gate.sha(gate.parent_offline_script(name).encode()) for name in gate.PARENTS},
            'controlCodeSha256': gate.sha(gate.normalized_control((HERE / 'verify_integration.py').read_bytes()))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--replace-reviewed-seal', action='store_true',
                        help='Explicitly replace this new integration seal after reviewing further edits')
    args = parser.parse_args()
    contract = proposal()
    raw = (json.dumps(contract, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    digest = gate.sha(raw)
    if args.write:
        gate.require(gate.CONTRACT_SHA256 in ('0' * 64, digest) or args.replace_reviewed_seal,
                     'Review the new integration changes before explicitly replacing its existing seal')
        (HERE / 'integration-contract.json').write_bytes(raw)
        control = (HERE / 'verify_integration.py').read_text()
        control, count = re.subn(r"CONTRACT_SHA256 = '[0-9a-f]{64}'", "CONTRACT_SHA256 = '" + digest + "'", control)
        gate.require(count == 1, 'Integration seal declaration differs')
        (HERE / 'verify_integration.py').write_text(control)
    print(json.dumps({'written': args.write, 'contractSha256': digest,
                      'sharedFiles': len(contract['sharedFiles']),
                      'integrationFiles': len(contract['integrationFiles'])}, indent=2))
