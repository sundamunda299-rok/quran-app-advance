#!/usr/bin/env python3
"""Preserve the accepted main publication around the reviewed Para 19 successor.

The independent semantic reading is recorded and checked by verify.py. This
adapter authenticates publication boundaries and replays unchanged older gates
on their accepted inputs; it never rewrites their tests or expected receipts.
"""
from __future__ import annotations

import argparse
import ast
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '384725bbde52980b8785809624c01bf1b8d84fba'
BASELINE_TREE = '31228efd5c06c08610c2ba0f6885bf13d9b3f000'
PREVIOUS = 'docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09'
PREVIOUS_GATE = PREVIOUS + '/verify.py'
ACCEPTED24 = 'docs/easy-hindi-reviews/juz-24-main22-integration-2026-12-09'
PARA22 = 'docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
MAIN26 = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09'
BUILDER = 'tools/build_easy_hindi.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/integration-inputs.json'
SURAHS = (25, 26, 27)
REFS = ({f'25:{verse}' for verse in range(21, 78)}
        | {f'26:{verse}' for verse in range(1, 228)}
        | {f'27:{verse}' for verse in range(1, 56)})
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{surah:03}.json' for surah in SURAHS}
GENERATED_PATHS = {f'{directory}/{surah:03}.json' for surah in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
REQUIRED_SUCCESSORS = SOURCE_PATHS | GENERATED_PATHS | {BUILDER, WORKFLOW, MANIFEST, RUNTIME_MANIFEST, NATIVE}
ALLOWED_SUCCESSORS = REQUIRED_SUCCESSORS | {PYTHON_TESTS}
REQUIRED_ADDITIONS = {SELF, CONTRACT, DIRECTORY + '/verify.py', DIRECTORY + '/test_integration.py',
                      DIRECTORY + '/test_verification.py'}
# The final reviewer fills this only after accepting the exact successor bytes.
# The receipt includes this file with this single declaration normalized to zero.
INTEGRATION_INPUTS_SHA256 = 'd1305cb156a318db1da9b61a71656fb44a3a85b57682430f9da8810e90ec5986'


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def safe_relative(path):
    require(isinstance(path, str) and path, 'Empty publication path')
    parsed = PurePosixPath(path)
    require(not parsed.is_absolute() and '..' not in parsed.parts and parsed.as_posix() == path,
            'Unsafe publication path: ' + path)


def safe_bytes(root, relative, mode=None):
    safe_relative(relative)
    target = Path(root) / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'File mode changed: ' + relative)
    return target.read_bytes()


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path):
    safe_relative(path)
    return git('show', BASELINE + ':' + path)


@lru_cache(maxsize=None)
def baseline_entries():
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'Accepted main Git tree differs from its fixed pin')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755') and path not in entries,
                'Unsupported or duplicate accepted Git entry: ' + path)
        entries[path] = (mode, digest)
    require(entries and ALLOWED_SUCCESSORS <= set(entries), 'Accepted publication inventory differs')
    return entries


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def retained_module(name, path, root=ROOT):
    require(safe_bytes(root, path) == original(path), 'Accepted regression control changed: ' + path)
    return module(name, Path(root) / path)


def normalized_control(raw):
    pattern = rb"INTEGRATION_INPUTS_SHA256 = '[0-9a-f]{64}'"
    require(len(re.findall(pattern, raw)) == 1, 'Integration seal declaration differs')
    return re.sub(pattern, b"INTEGRATION_INPUTS_SHA256 = '" + b'0' * 64 + b"'", raw)


def validate_contract(raw, control_raw, expected_seal):
    require(expected_seal != '0' * 64 and re.fullmatch('[0-9a-f]{64}', expected_seal)
            and sha(raw) == expected_seal, 'Integration receipt is unsealed or changed')
    receipt = read_json(raw)
    require(set(receipt) == {'schemaVersion', 'baselineCommit', 'baselineTree', 'successors', 'addedFiles'}
            and receipt['schemaVersion'] == 1
            and (receipt['baselineCommit'], receipt['baselineTree']) == (BASELINE, BASELINE_TREE),
            'Integration receipt schema or accepted predecessor differs')
    successors, additions = receipt['successors'], receipt['addedFiles']
    require(isinstance(successors, dict) and REQUIRED_SUCCESSORS <= set(successors) <= ALLOWED_SUCCESSORS,
            'Exact reviewed successor inventory differs')
    require(isinstance(additions, dict) and REQUIRED_ADDITIONS <= set(additions),
            'Complete new review inventory is required')
    for path, item in successors.items():
        safe_relative(path)
        require(set(item) == {'beforeSha256', 'afterSha256', 'reason'}
                and isinstance(item['reason'], str) and item['reason'].strip()
                and all(isinstance(item[field], str) and re.fullmatch('[0-9a-f]{64}', item[field])
                        for field in ('beforeSha256', 'afterSha256'))
                and item['beforeSha256'] != item['afterSha256'],
                'Invalid exact successor receipt: ' + path)
        require(item['beforeSha256'] == sha(original(path)), 'Exact accepted predecessor differs: ' + path)
    for path, digest in additions.items():
        safe_relative(path)
        require(path.startswith(DIRECTORY + '/') and path not in baseline_entries(),
                'New review evidence overwrites or escapes its directory: ' + path)
        require(digest is None if path == CONTRACT else
                isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest),
                'Missing exact new review file digest: ' + path)
    require(additions[SELF] == sha(normalized_control(control_raw)),
            'Integration control changed outside its seal')
    return receipt


def load_contract(root=ROOT):
    return validate_contract(safe_bytes(root, CONTRACT), safe_bytes(root, SELF), INTEGRATION_INPUTS_SHA256)


def content_manifest(raw, root):
    before, after = read_json(original(CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {key for key in before if before[key] != after[key]} <= {'sqlite_sha256'},
            'Content manifest changed outside the generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Generated Quran SQLite digest is not authenticated')


def check_publication_file(path, raw, accepted_blob, successors):
    if path in successors:
        require(sha(raw) == successors[path]['afterSha256'], 'Exact reviewed successor changed: ' + path)
    else:
        require(blob(raw) == accepted_blob, 'Preserved accepted input changed: ' + path)


def verify_files(receipt, root=ROOT):
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        else:
            check_publication_file(path, raw, digest, receipt['successors'])
    for path, digest in receipt['addedFiles'].items():
        raw = safe_bytes(root, path, '100644')
        require(raw.strip(), 'Empty new review evidence: ' + path)
        if path not in (CONTRACT, SELF):
            require(sha(raw) == digest, 'New review evidence changed: ' + path)
    helper = retained_module('para19_publication_helper', HELPER, root)
    helper.verify_extra_paths(Path(root), set(entries) | set(receipt['addedFiles']))
    return helper, len(entries)


def check_scoped_rows(before, after, path):
    if path.startswith('app/'):
        require(set(before) == set(after) and before['format'] == after['format']
                and before['surah'] == after['surah'], 'Runtime pack shape changed: ' + path)
        prefix = str(before['surah']) + ':'
        old = {prefix + number: row for number, row in before['verses'].items()}
        new = {prefix + number: row for number, row in after['verses'].items()}
    else:
        old, new = ({row['ref']: row for row in rows} for rows in (before, after))
        require(len(old) == len(before) and len(new) == len(after), 'Duplicate ayah: ' + path)
    require(list(old) == list(new), 'Ayah inventory changed: ' + path)
    changed = {ref for ref in old if old[ref] != new[ref]}
    require(changed <= REFS, 'A row outside Para 19 changed: ' + path)
    return changed


def verify_scope(root=ROOT):
    changed = {}
    for path in sorted(SOURCE_PATHS | GENERATED_PATHS):
        changed[path] = check_scoped_rows(read_json(original(path)), read_json(safe_bytes(root, path)), path)
    for surah in SURAHS:
        expected = changed[f'source-vault/easy-hindi/surah-{surah:03}.json']
        require(expected
                and changed[f'app/src/main/assets/easy-hindi/{surah:03}.json'] == expected
                and changed[f'data/easy-hindi/{surah:03}.json'] == expected,
                'Authored/runtime/export successor ayah sets differ')
    return sorted(set().union(*(changed[path] for path in SOURCE_PATHS)),
                  key=lambda ref: tuple(map(int, ref.split(':'))))


def verify_metadata(helper, root=ROOT):
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    archive = 'paraTwentyTwoFreshReread'
    mutable = {'version', 'reviewStatus', 'latestAudit'}
    require(old_logic == new_logic, 'Executable Hindi builder logic changed')
    require(archive not in old_values and set(new_values) == set(old_values) | {archive},
            'Builder metadata inventory changed')
    require(ast.dump(new_values[archive]) == ast.dump(old_values['latestAudit'])
            and all(ast.dump(new_values[key]) == ast.dump(value)
                    for key, value in old_values.items() if key not in mutable),
            'An accepted builder metadata entry changed')
    before, after = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Runtime and exported manifests differ')
    require(set(after) == set(before) | {archive} and after[archive] == before['latestAudit']
            and after['version'] == '1.3.80', 'Current edition or archived Para 22 audit differs')
    tags = after['reviewStatus'].split('; ')
    prior_tags = before['reviewStatus'].split('; ')
    new_tags = [tag for tag in tags if tag not in prior_tags]
    require(len(new_tags) == 1 and new_tags[0].startswith('JUZ_19_')
            and [tag for tag in tags if tag != new_tags[0]] == prior_tags,
            'Review status must preserve every accepted tag and add only the Para 19 review')
    require(all(after[key] == value for key, value in before.items() if key not in mutable | {'surahs'}),
            'Unrelated accepted manifest metadata changed')
    require(len(before['surahs']) == len(after['surahs']), 'Manifest surah inventory changed')
    for old, new in zip(before['surahs'], after['surahs']):
        expected = dict(old)
        if old['surah'] in SURAHS:
            number = old['surah']
            expected.update(sha256=sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{number:03}.json')),
                            sourceSha256=sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{number:03}.json')))
        require(new == expected, 'Manifest changed beyond exact scoped pack digests')


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    preparation = f'''      - name: Prepare accepted Para 23 main publication
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para23-publication"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled',
                 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job differs: ' + name)
        text = text.replace(anchor, preparation + anchor, 1)
    plain = f'          python3 {PREVIOUS_GATE}\n'
    require(text.count(plain) == 3, 'Accepted live publication gate routing differs')
    text = text.replace(plain, f'          python3 {DIRECTORY}/integration.py\n')
    after_build = ('          python3 tools/build_easy_hindi.py\n'
                   f'          python3 {DIRECTORY}/integration.py\n'
                   f'          python3 {PREVIOUS}/test_review.py\n')
    require(text.count(after_build) == 1, 'Accepted build and current gate route differs')
    replay = f'python3 {DIRECTORY}/integration.py --replay-accepted "$RUNNER_TEMP/accepted-para23-publication"'
    # The inherited Para23 mutation suite authenticates its complete publication,
    # including its old native-file hash and workflow. Replay it unchanged in384;
    # its semantic mapping suite also runs against the live union below.
    current_build = ('          python3 tools/build_easy_hindi.py\n'
                     f'          python3 {DIRECTORY}/integration.py\n')
    text = text.replace(after_build, current_build
                        + f'          python3 {DIRECTORY}/test_integration.py\n'
                        + f'          python3 {DIRECTORY}/test_verification.py\n'
                        + f'          {replay}\n', 1)
    prior_replays = f'python3 {PREVIOUS_GATE} '
    require(text.count(prior_replays) == 2, 'Accepted historical publication routes differ')
    text = text.replace(prior_replays, replay + ' ')
    adapter = retained_module('para19_workflow_inventory', MAIN26 + '/verify_integration.py')
    require(adapter.workflow_jobs(text.encode())['reader-taps']
            == adapter.workflow_jobs(original(WORKFLOW))['reader-taps'],
            'The complete accepted native reader CI job changed')
    return text.encode()


def verify_test_inventory(helper, root=ROOT):
    old_native, _ = helper.native_methods(original(NATIVE))
    new_native, _ = helper.native_methods(safe_bytes(root, NATIVE))
    require(set(old_native) <= set(new_native), 'An accepted native reader test was removed')
    # The sole accepted test-body successor is the exactly sealed Para17–20
    # historical overlay. All other incoming bodies, including Para23's four
    # new procedures, retain their accepted text.
    permitted = {'juzSeventeenToTwentyIndependentMeaningsAndHindiHolds'}
    require(all(new_native[name] == body for name, body in old_native.items() if name not in permitted),
            'An unrelated accepted native test body changed')
    old_python = helper.python_test_cases(original(PYTHON_TESTS))
    new_python = helper.python_test_cases(safe_bytes(root, PYTHON_TESTS))
    require(old_python <= new_python, 'An accepted validation test was removed')
    return {'preservedNativeTestMethods': len(old_native), 'currentNativeTestMethods': len(new_native),
            'preservedValidationTestCases': len(old_python), 'currentValidationTestCases': len(new_python)}


def verify_workflow(raw):
    require(raw == expected_workflow(),
            'Workflow differs beyond the exact accepted-publication replay route')


def historical_reverse_count(inherited, contract):
    """Preserve every inherited reverse assertion with one exact lexical split."""
    splits = [item for item in contract['transitions'] if item['index'] == 597]
    require(len(splits) == 1, 'The reviewed 25:45 reverse split is missing or duplicated')
    item, before = splits[0], inherited[597]
    old_reverse = [{'anchor': 'ग़ौर किया कि', 'text': 'ग़ौर किया', 'word': 2}]
    new_reverse = [{'anchor': 'ग़ौर नहीं किया कि', 'text': word, 'word': 2}
                   for word in ('ग़ौर', 'किया')]
    require((before['ref'], before['word'], before['reverse']) == ('25:45', 2, old_reverse)
            and item['before'] == before and item['after'] == {**before, 'reverse': new_reverse},
            'The reviewed 25:45 reverse split differs from its exact lexical targets')
    require(all(len(item['before'].get('reverse', [])) == len(item['after'].get('reverse', []))
                for item in contract['transitions'] if item['index'] != 597),
            'An unrelated inherited reverse assertion was added or removed')
    return sum(len(case.get('reverse', [])) for case in inherited) + 1


def verify_retained_para20(previous, current, root=ROOT):
    """Keep every scoped Para 20 control and migrate only shared Para 19 cases.

    The accepted Para 20 adapter also checks a combined Para 17–20 fixture file.
    Its exact Para 19 successors now belong to the new semantic verifier. The
    complete original adapter still runs unchanged during accepted-main replay.
    """
    adapter = retained_module('para19_retained_para20_adapter', previous.PARA21 + '/para20_integration.py', root)
    gate, _ = adapter.accepted_gate(root)
    gate.verify_evidence(root)
    layers, counts = gate.verify_compilation(root)
    preserved = adapter.verify_preserved_rows(layers, gate, root)
    semantics = gate.verify_semantic_fixtures(layers, root)
    neutral = gate.verify_neutral_fixtures(layers, root)
    readings = gate.verify_reading_coverage(layers, root)
    final_reread = gate.verify_final_reread(layers, root)
    historical = current.verify_historical_fixtures(root)
    inherited, transitions = gate.apply_historical_fixture_transitions(
        read_json(safe_bytes(root, gate.HISTORICAL_CASES)),
        read_json(safe_bytes(root, gate.DIRECTORY + '/native-fixture-transitions.json')))
    expected_reverse = historical_reverse_count(inherited,
        read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json')))
    require(historical['retainedPara17To20FixtureCases'] == len(inherited) == 1527
            and historical['retainedPara20FixtureCases'] == sum(case['ref'] in gate.REF_SET for case in inherited)
            and historical['retainedPara17To20ExplicitReverseCases'] == expected_reverse == 747
            and historical['explainedHistoricalFixtureTransitions'] == transitions,
            'A combined inherited semantic assertion was lost during exact Para 19 migration')
    require((final_reread, counts['ayahs'], counts['bodyWords'], counts['localHindiLexicalTargets'])
            == (63, 171, 2554, 5353)
            and preserved == {'source': 171, 'runtime': 171, 'expanded': 171},
            'Accepted Para 20 content or lexical inventory changed')
    require(len(re.findall(r'if \(twentiethJuzOnly\) assertEquals\("5,353 local body targets and two openings in Para 20",\s*5377, hindiTouches\);',
                           safe_bytes(root, NATIVE).decode())) == 1,
            'Accepted Para 20 native traversal aggregate changed')
    return {'status': 'PASS', 'acceptedPara20Commit': adapter.ACCEPTED, 'acceptedPara20Tree': adapter.ACCEPTED_TREE,
            'preservedAcceptedPara20Rows': preserved, **counts, **semantics, **historical,
            'neutralSemanticCases': neutral, 'individuallyDocumentedAyahReadings': readings,
            'finalCrossReviewedAyahs': final_reread}


def verify_retained_semantics(root=ROOT, current=None):
    previous = retained_module('para19_retained_para22', PARA22 + '/verify.py', root)
    receipt = previous.reviewed_inputs(root)
    # Accepted Para23 changed the later rows of shared036. As in its published
    # dispatcher, use the original scoped Para22 controls here; verify_files
    # authenticates every entire out-of-19 pack against the accepted384 union.
    # The old whole-file publication assertions still replay unchanged below.
    layers, counts = previous.compile_scope(root)
    semantics = previous.verify_semantics(layers, receipt, root)
    readings = previous.verify_readings(receipt, root)
    native = previous.verify_native_counts(layers, counts, root)
    # Preserve the original dispatcher one operation at a time. Only Para 20's
    # combined historical fixture view needs the exact Para 19 successor layer.
    current = current or module('para19_retained_current_semantics', Path(root) / DIRECTORY / 'verify.py')
    # The concurrent accepted Para 24 publication supplies four exact card/note
    # successors and a scoped Para 25 adapter for shared surah 41. Reuse those
    # published controls, preserving their complete original replay below.
    accepted24 = retained_module('para19_retained_main24', ACCEPTED24 + '/verify_integration.py', root)
    incoming = accepted24.P.accepted_gate(root)
    para20 = verify_retained_para20(previous, current, root)
    para21 = previous.verify_retained_para21(root)
    note = retained_module('para19_retained_para24_note', accepted24.NOTE + '/verify_integration.py', root)
    # Shared039 also contains accepted Para23 successors. Keep the original
    # Para24 compiler and every scoped oracle, as the accepted23 dispatcher does.
    para24 = accepted24.P.verify_para24(note, root)
    para25 = accepted24.P.verify_para25_and27(incoming, root)
    para26_gate = retained_module('para19_retained_para26_semantics', previous.PARA26 + '/verify_semantics.py', root)
    para26 = para26_gate.verify(para26_gate.load_data(Path(root)), para26_gate.load_cases(Path(root) / previous.PARA26))
    publication = retained_module('para19_retained_para26_publication', previous.PARA26 + '/publication.py', root)
    require(len(publication.verify_source_scope(root)) == 100 and publication.verify_prior_fixtures(root) == 85,
            'Accepted Para 26 source or fixture migrations differ')
    para29_gate = retained_module('para19_retained_para29_semantics', incoming.PARA29 + '/verify_review.py', root)
    para29_layers = para29_gate.read_layers(Path(root))
    para29, cards = para29_gate.verify_layers(para29_layers, para29_gate.canonical_words(Path(root)))
    para29['independentCases'] = para29_gate.verify_oracles(para29_layers, cards, Path(root) / incoming.PARA29)
    other_paras = {'para20': para20, 'para21': para21, 'para24': para24,
                   'para25And27': para25, 'para26': para26, 'para29': para29}
    return {'para22': {**counts, **semantics, **readings, **native}, 'otherParas': other_paras}


def verify_retained_para23(root=ROOT):
    """Run the accepted Para23 semantic controls on the exact live successor.

    Only global edition, workflow and native-file receipts have a new reviewed
    successor. The complete original gate and its mutation suite also replay
    unchanged on authenticated384, retaining those publication assertions.
    """
    gate = retained_module('para19_retained_para23', PREVIOUS_GATE, root)
    receipt = gate.reviewed_inputs(root)
    changed, paragraphs = gate.verify_changes(receipt, root)
    layers = gate.compile_scope(root)
    measurements = gate.measured_changes(layers, changed, paragraphs)
    metadata = read_json(safe_bytes(root, MANIFEST))['paraTwentyThreeFreshReview']
    require(gate.row_hash(metadata) == receipt['metadataSha256']
            and all(metadata[key] == value for key, value in {**gate.SCOPE, **measurements}.items()),
            'Accepted Para23 metadata or measured live scope differs')
    readings = gate.verify_reading_coverage(receipt, layers, changed, root)
    subprocess.run([sys.executable, '-B', str(Path(root) / PREVIOUS / 'test_mapping.py')],
                   cwd=root, check=True)
    return {'status': 'PASS', **gate.SCOPE, **measurements, **readings,
            'acceptedPublicationCommit': BASELINE, 'wholePublicationReplayRequired': True}


def verify(root=ROOT, run_semantics=True):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper, preserved = verify_files(receipt, root)
    changed = verify_scope(root)
    verify_metadata(helper, root)
    verify_workflow(safe_bytes(root, WORKFLOW))
    inventory = verify_test_inventory(helper, root)
    result = {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
              'preservedAcceptedFiles': preserved, 'changedPara19Refs': changed, **inventory}
    if run_semantics:
        semantic = module('para19_current_semantics', root / DIRECTORY / 'verify.py')
        result['para19'] = semantic.verify(root)
        result['para23'] = verify_retained_para23(root)
        result['retainedLiveSemantics'] = verify_retained_semantics(root, semantic)
    return result


def check_snapshot_identity(commit, tree):
    require((commit, tree) == (BASELINE, BASELINE_TREE),
            'Historical replay requires its exact accepted 384725bb Para 23 main publication')


def authenticate_snapshot(snapshot, root=ROOT):
    snapshot, root = Path(snapshot).resolve(), Path(root).resolve()
    require(snapshot != root
            and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical replay requires a separate accepted-main worktree')
    check_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                            git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    entries = baseline_entries()
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot)
        else:
            require(blob(raw) == digest, 'Accepted replay input changed: ' + path)
    helper = retained_module('para19_snapshot_helper', HELPER, snapshot)
    helper.verify_extra_paths(snapshot, set(entries))


SNAPSHOT_ARGUMENTS = ('accepted-publication-snapshot', 'accepted-main-snapshot', 'para24-snapshot', 'para26-publication-snapshot',
                      'previous-para24-snapshot', 'main-snapshot', 'followup-snapshot',
                      'accepted-snapshot', 'para26-snapshot')


def replay_commands(publication_checks=False, replay_parent=None, **snapshots):
    require(set(snapshots) <= set(SNAPSHOT_ARGUMENTS), 'Unrecognized historical snapshot argument')
    selected = {name for name, value in snapshots.items() if value is not None}
    require(not (publication_checks and replay_parent), 'Choose one accepted historical replay mode')
    command = [PREVIOUS_GATE]
    if publication_checks:
        require(selected == set(SNAPSHOT_ARGUMENTS) - {'para26-snapshot'},
                'Publication checks require the accepted31 publication and exactly seven parent snapshots')
        command.append('--publication-checks')
    elif replay_parent is not None:
        require(replay_parent in ('main', 'para26'), 'Unrecognized accepted parent replay')
        require(selected == {'accepted-publication-snapshot', 'accepted-main-snapshot', 'para26-publication-snapshot',
                             'main-snapshot', 'para26-snapshot'},
                'Historical matrix replay requires accepted31, both publications and both original parents')
        command.extend(['--replay-parent', replay_parent])
    else:
        require(not selected, 'Historical snapshot arguments require an explicit replay mode')
    for name in SNAPSHOT_ARGUMENTS:
        if name in selected:
            command.extend(['--' + name, str(Path(snapshots[name]).resolve())])
    return [command] if selected else [command, [PREVIOUS + '/test_review.py']]


def replay_accepted(snapshot, publication_checks=False, replay_parent=None, **snapshots):
    commands = replay_commands(publication_checks, replay_parent, **snapshots)
    snapshot = Path(snapshot).resolve()
    paths = [ROOT, snapshot, *(Path(path).resolve() for path in snapshots.values() if path is not None)]
    require(len(paths) == len(set(paths)), 'Current and historical publication worktrees must be distinct')
    verify()
    authenticate_snapshot(snapshot)
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    for name in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(name, None)
    try:
        for command in commands:
            print('Accepted ' + BASELINE[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay-accepted', type=Path,
                        help='Run the unchanged Para23 gate and controls, or its exact older historical routes')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--publication-checks', action='store_true')
    selection.add_argument('--replay-parent', choices=('main', 'para26'))
    for name in SNAPSHOT_ARGUMENTS:
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    snapshots = {name: getattr(args, name.replace('-', '_')) for name in SNAPSHOT_ARGUMENTS}
    require(args.replay_accepted or not (args.publication_checks or args.replay_parent or any(snapshots.values())),
            'Historical replay arguments require --replay-accepted')
    result = (replay_accepted(args.replay_accepted, args.publication_checks, args.replay_parent, **snapshots)
              if args.replay_accepted else verify())
    print(json.dumps(result, ensure_ascii=False, indent=2))
