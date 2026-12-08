#!/usr/bin/env python3
"""Independent, isolated negative controls for the Para 2 audit verifier.

Production data and reading receipts stay unchanged. Altered JSON and its outer
file digest are served from memory so each control reaches the specific guard.
The only output file is the verification report selected by --report. The
pre-existing whole-Quran runtime-pack sweep runs separately from these controls.
"""
import argparse
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from unittest.mock import patch

def main():
    HERE = Path(__file__).resolve().parent
    ROOT = HERE.parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=HERE / 'tests/content/verifier-independent-review.json')
    args = parser.parse_args()
    SPEC = importlib.util.spec_from_file_location('reviewed_para2_verifier', HERE / 'verify.py')
    V = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(V)
    V.check_runtime_pack = lambda root: None
    # Authenticate the complete real publication before private test overlays.
    import para15_rereview_publication as current_publication
    REAL_PUBLICATION = current_publication.verified_publication
    AUTHENTICATED_PUBLICATION = REAL_PUBLICATION(ROOT)
    ORIGINAL_BYTES = Path.read_bytes
    ORIGINAL_TEXT = Path.read_text
    SOURCE_PATH = 'source-vault/easy-hindi/surah-002.json'
    RUNTIME_PATH = 'app/src/main/assets/easy-hindi/002.json'
    EXPORT_PATH = 'data/easy-hindi/002.json'
    SCOPE = json.loads(ORIGINAL_TEXT(HERE / 'scope.json'))
    SOURCE = json.loads(ORIGINAL_TEXT(ROOT / SOURCE_PATH))
    RUNTIME = json.loads(ORIGINAL_TEXT(ROOT / RUNTIME_PATH))
    EXPORT = json.loads(ORIGINAL_TEXT(ROOT / EXPORT_PATH))
    LEDGER = json.loads(ORIGINAL_TEXT(HERE / 'reading-ledger.json'))
    RESULTS = []


    def payload(obj):
        return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


    def run_main(name, changes=None, expected=None):
        scope = copy.deepcopy(SCOPE)
        overrides = {}
        for relative, obj in (changes or {}).items():
            raw = payload(obj)
            overrides[(ROOT / relative).resolve()] = raw
            scope['finalFileSha256'][relative] = hashlib.sha256(raw).hexdigest()

        def read_bytes(path):
            resolved = path.resolve()
            return overrides[resolved] if resolved in overrides else ORIGINAL_BYTES(path)

        def read_text(path, *args, **kwargs):
            if path.resolve() in overrides:
                return overrides[path.resolve()].decode(kwargs.get('encoding') or 'utf-8')
            return ORIGINAL_TEXT(path, *args, **kwargs)

        # Exercise live integrity with only the altered data file. The actual
        # scope remains untouched so its hash cannot mask the intended path.
        if changes:
            assert len(changes) == 1
            relative = next(iter(changes))
            with patch.object(Path, 'read_bytes', read_bytes), patch.object(Path, 'read_text', read_text):
                rejected(name + ' - live publication identity',
                         lambda: REAL_PUBLICATION(ROOT),
                         'Preserved upstream/review input changed: ' + relative)
        # Then reach the original semantic guard using the original private
        # scope refresh and only a previously authenticated successor view.
        overrides[(HERE / 'scope.json').resolve()] = payload(scope)
        output = io.StringIO()
        with patch.object(current_publication, 'verified_publication', return_value=AUTHENTICATED_PUBLICATION), \
                patch.object(Path, 'read_bytes', read_bytes), patch.object(Path, 'read_text', read_text):
            try:
                with contextlib.redirect_stdout(output):
                    V.main()
            except ValueError as error:
                if expected is None or expected not in str(error):
                    raise AssertionError((name, expected, str(error))) from error
                RESULTS.append({'case': name, 'result': 'REJECTED_AS_EXPECTED', 'message': str(error)})
            else:
                if expected is not None:
                    raise AssertionError(f'{name}: corrupted input passed')
                RESULTS.append({'case': name, 'result': 'PASSED', 'summary': json.loads(output.getvalue())})


    def rejected(name, action, expected):
        try:
            action()
        except ValueError as error:
            assert expected in str(error), (name, str(error))
            RESULTS.append({'case': name, 'result': 'REJECTED_AS_EXPECTED', 'message': str(error)})
        else:
            raise AssertionError(f'{name}: corrupted input passed')


    run_main('frozen verifier positive control without duplicate whole-Quran sweep')

    # A generated-only genitive ownership error must fail even with authored source
    # still correct and with the outer changed-file digest deliberately refreshed.
    bad_runtime = copy.deepcopy(RUNTIME)
    parts = bad_runtime['verses']['190']['clauses'][0]['hindi']
    possessor = next(p for p in parts if p[0] == 4 and p[1] == ' अल्लाह की')
    head = next(p for p in parts if p[0] == 3 and p[1] == ' राह')
    possessor[1] = ' अल्लाह'
    head[1] = ' की राह'
    run_main('generated-only wrong genitive owner', {RUNTIME_PATH: bad_runtime},
             'Wrong shipped full literal selection: 2:190 w4')

    bad_source = copy.deepcopy(SOURCE)
    row = next(r for r in bad_source if r['ref'] == '2:188')
    parts = row['clauses'][0]['hindi']
    indices = [i for i, p in enumerate(parts) if p[0] == 1 and p[1] == ' मत']
    assert len(indices) == 2
    parts[indices[1]][0] = 6
    run_main('authored second prohibition assigned to the positive verb', {SOURCE_PATH: bad_source},
             'Wrong authored full literal selection: 2:188 w1')

    bad_export = copy.deepcopy(EXPORT)
    row = next(r for r in bad_export if r['ref'] == '2:213')
    word = next(w for c in row['clauses'] for w in c['arTokens'] if w['id'] == 'w21')
    word['contextMeaning'] = 'उलझे थे'
    run_main('stale disagreement card', {EXPORT_PATH: bad_export}, 'Wrong context: 2:213 w21')

    bad_source = copy.deepcopy(SOURCE)
    next(r for r in bad_source if r['ref'] == '2:141')['teacherSummary'] += ' '
    run_main('out-of-range authored drift', {SOURCE_PATH: bad_source}, 'Out-of-scope Baqarah source changed')

    bad_runtime = copy.deepcopy(RUNTIME)
    bad_runtime['verses']['141']['teacherSummary'] += ' '
    run_main('out-of-range shipped drift', {RUNTIME_PATH: bad_runtime}, 'Out-of-scope Baqarah runtime changed')

    bad_export = copy.deepcopy(EXPORT)
    next(r for r in bad_export if r['ref'] == '2:141')['teacherSummary'] += ' '
    run_main('out-of-range expanded drift', {EXPORT_PATH: bad_export}, 'Out-of-scope Baqarah export changed')

    rejected('ambiguous particle inside another word',
             lambda: V.locate('सेना से लड़ने की', 'सेना से लड़ने की', 'से'),
             'Missing/ambiguous independent fragment')
    start, end = V.locate('सेना से लड़ने की', 'सेना से लड़ने की', ' से ')
    assert start == 4 and 'सेना से लड़ने की'[start:end] == ' से '
    RESULTS.append({'case': 'padded particle resolves the intended separate postposition', 'result': 'PASSED'})

    entry = copy.deepcopy(next(e for e in LEDGER if e['ref'] == '2:181'))
    row = next(r for r in SOURCE if r['ref'] == '2:181')
    entry['independentReading'] = copy.deepcopy(entry['firstReading'])
    rejected('same receipt disguised with a different reader label',
             lambda: V.check_reading_identity(entry, row, 'independentReading'),
             'Reader label differs from original receipt')

    entry = next(e for e in LEDGER if e['ref'] == '2:181')
    changed_row = copy.deepcopy(row)
    changed_row['teacherSummary'] += ' '
    rejected('stale final row against original reader digest',
             lambda: V.check_reading_identity(entry, changed_row, 'firstReading'),
             'Final row differs from actually read identity')

    report = {'verifierSha256': hashlib.sha256(ORIGINAL_BYTES(HERE / 'verify.py')).hexdigest(),
              'scopeSha256': hashlib.sha256(ORIGINAL_BYTES(HERE / 'scope.json')).hexdigest(),
              'method': 'Independent code review and isolated in-memory negative controls. Production files remained unchanged; the existing whole-Quran check_runtime_pack call was stubbed only in this test process to avoid duplicating root-owned broad checks. Outer file digests were refreshed only in the in-memory scope so semantic and preservation guards were directly exercised.',
              'results': RESULTS,
              'publicationIsolation': {'realPublicationAuthenticatedBeforeOverlays': True,
                                       'liveDataOnlyRejections': 6,
                                       'cachedSuccessorUsedOnlyForPrivateSemanticControls': True},
              'productionFilesMutated': False}
    OUT = args.report
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'report': str(OUT), 'checks': len(RESULTS),
                      'rejectedCorruptions': sum(r['result'] == 'REJECTED_AS_EXPECTED' for r in RESULTS)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
