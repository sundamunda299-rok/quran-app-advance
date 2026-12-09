#!/usr/bin/env python3
"""Retain accepted Para26/main and the four published Para24 card/note fixes.

All inherited evidence and gates remain immutable. Current scoped semantics
run on the exact content union. The two accepted historical matrix legs retain
their complete original parent scripts; the published Para24 bounded replay
supplies its additional parent controls without duplicating the same4174 chain.
This program performs no linguistic reading or physical-device testing.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
MAIN = 'ff57365da24d0e55777268a089fd5726fb685173'
MAIN_TREE = '940cca31adc4d0746741e3b5038dd8afad8dbdd2'
PUBLICATION = '32f3ff446cf5f4c4e7118303d308146e11a93a7f'
PUBLICATION_TREE = '126099b6acd6bacae270bf1c3f4d17359b02e800'
VERSION = '1.3.77'
CONTRACT_SHA256 = 'd793b46cddde8e15ef50608147204fd3d43de79faf0c86044a0f91c4bf775b9f'
ACCEPTED = 'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09'
PRIOR = 'docs/easy-hindi-reviews/juz-24-main21-integration-2026-12-09'
NOTE = 'docs/easy-hindi-reviews/juz-24-note-followup-2026-12-09'
SELF = DIRECTORY + '/verify_integration.py'


def bootstrap():
    """Authenticate the published fixed utilities before importing them."""
    for commit, tree in ((MAIN, MAIN_TREE), (PUBLICATION, PUBLICATION_TREE)):
        actual = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', commit + '^{tree}']).decode().strip()
        if actual != tree:
            raise ValueError('Integration parent tree differs: ' + commit)
    path = ROOT / PRIOR / 'verify_integration.py'
    original = subprocess.check_output(['git', '-C', str(ROOT), 'show', PUBLICATION + ':' + PRIOR + '/verify_integration.py'])
    if (not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents)
            or path.read_bytes() != original):
        raise ValueError('Published snapshot authentication utilities changed')
    spec = importlib.util.spec_from_file_location('immutable_para24_main21_utilities', path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if value.ROOT != ROOT:
        raise ValueError('Published utilities are not rooted in the current checkout')
    return value


V = bootstrap()
require, sha, blob, read_json = V.require, V.sha, V.blob, V.read_json
safe_bytes, module, bytes_at, entries = V.safe_bytes, V.module, V.bytes_at, V.entries
BUILDER, WORKFLOW, NATIVE, PYTHON = V.BUILDER, V.WORKFLOW, V.NATIVE, V.PYTHON
MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST = V.MANIFEST, V.RUNTIME_MANIFEST, V.CONTENT_MANIFEST
SHARED, FOLLOWUP_CONTENT, METHOD = V.SHARED, V.FOLLOWUP_CONTENT, V.METHOD
INTEGRATION = {
    'edition': VERSION, 'date': '2026-12-09', 'acceptedMain': MAIN,
    'paraTwentyFourPublication': PUBLICATION, 'changedAyahs': ['39:42', '39:48', '41:21', '41:42'],
    'changedFullHindiParagraphs': 0, 'wordOwnershipChanged': False, 'report': DIRECTORY + '/README.md',
}
PARENT_PINS = (
    (MAIN, MAIN_TREE, 'accepted-main26-publication'),
    (PUBLICATION, PUBLICATION_TREE, 'published-para24-main21'),
    (V.FOLLOWUP, V.FOLLOWUP_TREE, 'published-para24-note-followup'),
)


def preserve_files(root=ROOT):
    accepted, published = entries(MAIN, MAIN_TREE), entries(PUBLICATION, PUBLICATION_TREE)
    additional = set(published) - set(accepted)
    require(additional and all(any(path.startswith(prefix + '/') for prefix in (NOTE, PRIOR))
                               for path in additional), 'Unexpected published Para24 evidence scope')
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            V.content_manifest(raw, root, MAIN)
        elif path in FOLLOWUP_CONTENT:
            require(published[path][0] == mode and blob(raw) == published[path][1],
                    'Published Para24 source/export/runtime successor differs: ' + path)
        elif path not in SHARED:
            require(blob(raw) == digest, 'Accepted Para26/main file changed: ' + path)
    for path in sorted(additional):
        mode, digest = published[path]
        require(blob(safe_bytes(root, path, mode)) == digest, 'Published Para24 evidence changed: ' + path)
    added = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected integration evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            added.add(relative)
    helper = module('current_authenticated_publication_helper', Path(root) / V.HELPER)
    helper.verify_extra_paths(Path(root), set(accepted) | additional | added)
    return helper, {'preservedMainFiles': len(accepted) - len(SHARED | FOLLOWUP_CONTENT),
                    'preservedPublishedPara24EvidenceFiles': len(additional),
                    'exactPara24ContentSuccessors': len(FOLLOWUP_CONTENT)}


def accepted_gate(root=ROOT):
    return module('immutable_accepted_para26_union', Path(root) / ACCEPTED / 'verify_integration.py')


def historical_coverage(gate):
    # This is the same4174 offline body, with the same nested identities and
    # complete dd3e/seven-snapshot command, already replayed by the accepted leg.
    require(gate.MAIN == V.MAIN and gate.MAIN_TREE == V.MAIN_TREE,
            'Accepted historical main differs from the published Para24 replay parent')
    body = gate.parent_offline_script('main')
    historical = module('unchanged_para21_historical_wrapper', ROOT / V.PARA21 / 'para24_integration.py')
    require(tuple(historical.HISTORICAL_SNAPSHOTS) == tuple(item for item in V.PUBLICATIONS[3:]),
            'The seven nested historical identities differ')
    expected = [f'python3 {V.PARA21}/para24_integration.py']
    expected.extend(f'  {flag} "$RUNNER_TEMP/{name}"' for flag, _, _, name in V.PUBLICATIONS[2:])
    require(body.count(' \\\n'.join(expected) + '\n') == 1,
            'Complete accepted4174 dd3e/seven-snapshot command is missing or changed')
    return {
        'acceptedHistoricalParents': ['main', 'para26'],
        'completeNestedChainJob': 'Historical offline (main)',
        'completeNestedChainCommit': gate.MAIN, 'completeNestedChainTree': gate.MAIN_TREE,
        'completeHistoricalMainOfflineScriptSha256': sha(body.encode()),
        'completeNestedChainArguments': [item[0] for item in V.PUBLICATIONS[2:]],
        'publishedPara24ReplayMode': 'parent-publications-only',
        'publishedPara24ReplayCommit': PUBLICATION,
        'publishedPara24ReplayParents': [{'commit': item[1], 'tree': item[2]} for item in V.PUBLICATIONS[:3]],
        'separateFullTenSnapshotPara24Invocation': False,
        'coverageReason': 'The identical complete4174 historical offline script runs in the accepted main matrix leg; the unchanged32f bounded replay supplies its4174/f35/dd3e gates, controls and authentication.',
    }


def contract(gate, root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(sha(raw) == CONTRACT_SHA256, 'Reviewed integration contract changed')
    value = read_json(raw)
    require((value['acceptedMain'], value['acceptedMainTree'], value['publishedPara24'],
             value['publishedPara24Tree'], value['edition']) ==
            (MAIN, MAIN_TREE, PUBLICATION, PUBLICATION_TREE, VERSION), 'Integration identities differ')
    require(set(value['files']) == {BUILDER, WORKFLOW, NATIVE}, 'Sealed shared inventory differs')
    for path, digest in value['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed integration input changed: ' + path)
    require(value['historicalCoverage'] == historical_coverage(gate), 'Historical command coverage differs')
    return value


def verify_metadata(helper, root=ROOT):
    previous = read_json(bytes_at(PUBLICATION, MANIFEST))
    updates = {'version': VERSION,
               'paraTwentyFourCardNoteFollowup': previous['paraTwentyFourCardNoteFollowup'],
               'paraTwentyFourMainTwentyOneIntegration': previous['paraTwentyFourMainTwentyOneIntegration'],
               'paraTwentyFourMainTwentySixIntegration': INTEGRATION}
    expected = read_json(bytes_at(MAIN, MANIFEST))
    expected.update(copy.deepcopy(updates))
    previous_surahs = {item['surah']: item for item in previous['surahs']}
    for item in expected['surahs']:
        if item['surah'] in (39, 41):
            for key in ('sha256', 'sourceSha256'):
                item[key] = previous_surahs[item['surah']][key]
    require(read_json(safe_bytes(root, MANIFEST)) == expected and
            safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Exact manifest/audit union differs')
    old_logic, old_values = helper.python_manifest(bytes_at(MAIN, BUILDER))
    current_logic, current_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(current_logic == old_logic, 'Accepted builder executable logic changed')
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in current_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()}, 'Builder publication metadata differs')


def verify_native(helper, root=ROOT):
    before, before_helpers = helper.native_methods(bytes_at(MAIN, NATIVE))
    previous, _ = helper.native_methods(bytes_at(PUBLICATION, NATIVE))
    current, current_helpers = helper.native_methods(safe_bytes(root, NATIVE))
    require(len(before) == 243 and METHOD not in before and METHOD in previous
            and current == {**before, METHOD: previous[METHOD]} and before_helpers == current_helpers,
            'All243 accepted native methods/helpers and the published Para24 method must remain')
    require(safe_bytes(root, PYTHON) == bytes_at(MAIN, PYTHON)
            and len(helper.python_test_cases(bytes_at(MAIN, PYTHON))) == 111,
            'Accepted111 Python cases changed')
    return {'nativeMethods': len(current), 'preservedAcceptedNativeMethods': len(before),
            'preservedPublishedPara24NativeMethods': 1, 'preservedPythonTests': 111}


def verify_para24(note, root=ROOT):
    """Retain the published compiler/oracles; Para25's predecessor is handled below."""
    published = module('current_published_para24_helpers', Path(root) / note.PARA24 / 'verify.py')
    old, layers, counts = published.verify_compilation(root)
    overlays, transitions = published.transitioned_fixtures(published.load_seals(root), root)

    def cases(path):
        return overlays[path] if path in overlays else read_json(safe_bytes(root, path))

    retained = {kind: cases(published.PREVIOUS + '/' + kind + '-cases.json')
                for kind in old.KINDS + old.EXTRA_KINDS}
    old.verify_oracles(layers, retained)
    old.verify_clauses_and_continuity(layers, retained)
    combined = [row for row in cases('docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json')
                if row['ref'] in published.REFS]
    require(len(combined) == 284, 'An inherited combined literal case disappeared')
    old.verify_oracles(layers, {'literal': combined, 'reverse': retained['reverse'], 'note': retained['note']})
    fixture_count = 0
    for prefix in ('native', 'additional'):
        current = {kind: cases(note.PARA24 + '/' + prefix + '-' + file_kind + '-cases.json')
                   for kind, file_kind in (('literal', 'literal'), ('reverse', 'reverse'), ('note', 'card'))}
        published.verify_fresh_anchors(layers, current)
        old.verify_oracles(layers, current)
        fixture_count += sum(map(len, current.values()))
    require(counts == read_json(bytes_at(MAIN, note.PARA24 + '/integration-seals.json'))['coverageCounts'],
            'Accepted Para24 ownership/coverage changed')
    cards = old.word_map(layers)
    fresh = read_json(safe_bytes(root, NOTE + '/native-card-cases.json'))
    require(len(fresh) == 3 and {(case['ref'], case['word']) for case in fresh} == note.CARD_KEYS,
            'Exactly three published follow-up card expectations required')
    for case in fresh:
        card = cards[case['ref'], case['word']]
        require((card['baseMeaning'], card['contextMeaning']) == (case['base'], case['context'])
                and case['noteContains'] and case['noteContains'] in card['teacherNote'],
                'Published follow-up card expectation differs')
        forbidden = case.get('noteNotContains', [])
        forbidden = [forbidden] if isinstance(forbidden, str) else forbidden
        require(all(text and text not in card['teacherNote'] for text in forbidden),
                'Superseded skin-speaker wording remains')
    return {**counts, 'retainedDeepCases': sum(map(len, retained.values())),
            'retainedCombinedLiteralCases': len(combined), 'retainedFreshCases': fixture_count,
            'existingFixtureTransitions': transitions, 'publishedFollowupCardCases': len(fresh)}


def verify_para25_and27(accepted, root=ROOT):
    """Keep all Para25 rows and accepted fixture overlays, including mixed-file provenance."""
    gate = module('current_scoped_para25', Path(root) / accepted.PARA25 / 'verify_integration.py')
    ledger = read_json(safe_bytes(root, accepted.PARA25 + '/changes.json'))
    require((ledger['baselineCommit'], ledger['baselineTree']) == (gate.BASELINE, gate.BASELINE_TREE)
            and ledger['scope'] == {'firstRef': '41:47', 'lastRef': '45:37'}, 'Para25 receipt baseline differs')
    changes = {item['ref']: item for item in ledger['changes']}
    require(len(changes) == len(ledger['changes']) == 22 and set(changes) == set(gate.REVIEWED_ROWS),
            'Exact22 independently reviewed Para25 successors required')
    changed, paragraphs = set(), set()
    for path in sorted(gate.SOURCE_PATHS):
        before = [row for row in read_json(gate.original(path)) if row['ref'] in gate.REFS]
        after = [row for row in read_json(safe_bytes(root, path)) if row['ref'] in gate.REFS]
        expected = [row for row in read_json(bytes_at(MAIN, path)) if row['ref'] in gate.REFS]
        require(after == expected, 'Accepted in-scope Para25 source row changed: ' + path)
        changed |= gate.check_source_transition(before, after, changes)
        paragraphs.update(a['ref'] for a, b in zip(before, after) if a['fullAyahEasy'] != b['fullAyahEasy'])
    for path in sorted(gate.GENERATED_PATHS):
        before, after = read_json(bytes_at(MAIN, path)), read_json(safe_bytes(root, path))
        def scoped(value):
            if isinstance(value, list):
                return [row for row in value if row['ref'] in gate.REFS]
            return {ref: row for number, row in value['verses'].items()
                    if (ref := f'{value["surah"]}:{number}') in gate.REFS}
        require(scoped(before) == scoped(after), 'Accepted in-scope Para25 generated row changed: ' + path)
    require(changed == set(gate.REVIEWED_ROWS) and paragraphs == gate.MAIN_HINDI_REFS,
            'Accepted Para25 transition inventory differs')
    layers, counts = gate.verify_compilation(root)
    readings = gate.verify_reading_receipts(layers, root)
    transition = read_json(safe_bytes(root, accepted.PARA25 + '/native-fixture-transitions.json'))
    rows = {path: read_json(accepted.original(accepted.MAIN, path)) for path in transition['files']}
    for directory in (accepted.PARA27_SECOND, accepted.PARA27_FRESH):
        previous = read_json(safe_bytes(root, directory + '/native-fixture-transition-cases.json'))
        for item in previous['transitions']:
            path = 'docs/easy-hindi-reviews/' + item['directory'] + '/' + item['file']
            if path in rows:
                require(rows[path][item['index']] == item['before'], 'Inherited fixture layer ordering differs')
                rows[path][item['index']] = copy.deepcopy(item['after'])
    overlays = gate.apply_transitions(transition, rows, set(gate.REVIEWED_ROWS))
    cases = gate.verify_para25_fixtures(layers, overlays, root)
    para27 = gate.verify_retained_para27(root)
    require(len(changed) == 22 and len(paragraphs) == 4 and counts['localHindiLexicalTargets'] == 5685,
            'Accepted Para25 content or lexical inventory differs')
    require(len(re.findall(r'if \(twentyFifthJuzOnly\) assertEquals\("5,685 local body runs and four openings in Para 25",\s*5733, hindiTouches\);',
                           safe_bytes(root, NATIVE).decode())) == 1, 'Accepted Para25 native aggregate differs')
    return {**counts, **readings, **cases, **para27, 'unchangedScopedSourceRows': len(gate.REFS),
            'acceptedPara25FixtureTransitions': len(transition['transitions'])}


def expected_workflow():
    text = bytes_at(MAIN, WORKFLOW).decode()
    anchor = f"      - '{ACCEPTED}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow filters differ')
    text = text.replace(anchor, anchor + ''.join(f"      - '{p}/**'\n" for p in (NOTE, PRIOR, DIRECTORY)))

    def preparation(current):
        result = '      - name: Prepare exact accepted main26 and published Para24 inputs\n        run: |\n          set -euo pipefail\n'
        for commit, tree, name in PARENT_PINS[:3 if current else 2]:
            result += (f'          accepted={commit}\n'
                       '          git fetch --no-tags --depth=1 origin "$accepted"\n'
                       f'          test "$(git rev-parse "$accepted^{{tree}}")" = {tree}\n')
            if current or commit == MAIN:
                result += (f'          snapshot="$RUNNER_TEMP/{name}"\n'
                           '          git worktree add --detach "$snapshot" "$accepted"\n'
                           '          git -C "$snapshot" diff --exit-code "$accepted" --\n')
        return result

    for marker, current in (('Rebuild and verify all evidence with networking disabled', True),
                             ('Replay the exact historical offline workflow', False)):
        anchor = '      - name: ' + marker + '\n'
        require(text.count(anchor) == 1, 'Accepted offline job boundary differs')
        text = text.replace(anchor, preparation(current) + anchor, 1)
    old = f'          python3 {ACCEPTED}/verify_integration.py\n          python3 {ACCEPTED}/test_integration.py\n'
    require(text.count(old) == 1, 'Accepted current gate/control route differs')
    publication_call = (f'          python3 {SELF} --publication-checks'
                        ' --accepted-main-snapshot "$RUNNER_TEMP/accepted-main26-publication"'
                        ' --para24-snapshot "$RUNNER_TEMP/published-para24-main21"'
                        ' --main-snapshot "$RUNNER_TEMP/accepted-main-before-para26"'
                        ' --followup-snapshot "$RUNNER_TEMP/published-para24-note-followup"'
                        ' --accepted-snapshot "$RUNNER_TEMP/accepted-para24-main20-publication"\n')
    text = text.replace(old, f'          python3 {SELF}\n' + publication_call, 1)
    old = f'          python3 {ACCEPTED}/verify_integration.py\n'
    require(text.count(old) == 1, 'Accepted post-build gate route differs')
    text = text.replace(old, f'          python3 {SELF}\n', 1)
    old = f'python3 {ACCEPTED}/verify_integration.py --replay-parent "${{{{ matrix.parent }}}}" '
    new = (f'python3 {SELF} --replay-parent "${{{{ matrix.parent }}}}" '
           '--accepted-main-snapshot "$RUNNER_TEMP/accepted-main26-publication" ')
    require(text.count(old) == 1, 'Accepted historical matrix entry differs')
    return text.replace(old, new, 1).encode()


def verify(root=ROOT):
    helper, preserved = preserve_files(root)
    accepted = accepted_gate(root)
    receipt = contract(accepted, root)
    verify_metadata(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond finite publication routing')
    require(accepted.workflow_jobs(safe_bytes(root, WORKFLOW))['reader-taps'] ==
            accepted.workflow_jobs(bytes_at(MAIN, WORKFLOW))['reader-taps'], 'Accepted parallel reader job changed')
    tests = verify_native(helper, root)
    note = module('immutable_para24_note_successors', Path(root) / NOTE / 'verify_integration.py')
    source = note.verify_sources(root)
    semantics = module('accepted_para26_semantics', Path(root) / accepted.PARA26 / 'verify_semantics.py')
    para26 = semantics.verify(semantics.load_data(Path(root)), semantics.load_cases(Path(root) / accepted.PARA26))
    publication = module('accepted_para26_source_fixtures', Path(root) / accepted.PARA26 / 'publication.py')
    require(len(publication.verify_source_scope(root)) == 100 and publication.verify_prior_fixtures(root) == 85,
            'Accepted Para26 source or fixture migrations changed')
    para29_gate = module('retained_para29_semantics', Path(root) / accepted.PARA29 / 'verify_review.py')
    para29_layers = para29_gate.read_layers(Path(root))
    para29, cards = para29_gate.verify_layers(para29_layers, para29_gate.canonical_words(Path(root)))
    para29['independentCases'] = para29_gate.verify_oracles(para29_layers, cards, Path(root) / accepted.PARA29)
    return {'status': 'PASS', 'edition': VERSION, 'acceptedMain': MAIN, 'acceptedMainTree': MAIN_TREE,
            'publishedPara24': PUBLICATION, 'publishedPara24Tree': PUBLICATION_TREE, **preserved, **tests, **source,
            'livePara20': accepted.live_para20(root), 'livePara21': accepted.live_para21(root),
            'livePara24': verify_para24(note, root), 'livePara25And27': verify_para25_and27(accepted, root),
            'livePara26': para26, 'acceptedPara26FixtureMigrations': 85, 'livePara29': para29,
            'historicalRouting': receipt['historicalCoverage'], 'historicalWorkflowsExecutedByThisInvocation': False,
            'semanticReadingPerformedByThisScript': False, 'physicalDeviceTestPerformed': False}


def authenticate_all(locations):
    require(len({Path(path).resolve() for path, _, _ in locations} | {ROOT}) == len(locations) + 1,
            'Publication snapshots must be distinct from each other and the current checkout')
    for path, commit, tree in locations:
        # Reuse the published missing-helper fix: the current authenticated
        # helper checks the supplied root, even when that old tree predates it.
        V.authenticate_snapshot(path, commit, tree)


def execute_publications(locations, commands):
    before = verify()
    authenticate_all(locations)
    environment = dict(os.environ)
    for key in ('PYTHONPATH', 'PYTHONHOME', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        environment.pop(key, None)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    try:
        for path, arguments in commands:
            print('Exact publication ' + str(path) + ': ' + ' '.join(arguments), flush=True)
            subprocess.run([sys.executable, '-B', str(Path(path) / arguments[0]), *arguments[1:]],
                           cwd=path, env=environment, check=True)
    finally:
        try:
            authenticate_all(locations)
        finally:
            after = verify()
    require(before == after, 'Current integration changed during publication verification')
    return {'status': 'PASS', 'commands': [{'snapshot': str(path), 'arguments': arguments}
                                        for path, arguments in commands],
            'publicationIdentities': [{'commit': commit, 'tree': tree} for _, commit, tree in locations],
            'liveAndPublicationInputsAuthenticatedBeforeAndAfter': True}


def publication_checks(main26, para24, main21, followup, accepted):
    locations = [(main26, MAIN, MAIN_TREE), (para24, PUBLICATION, PUBLICATION_TREE)]
    locations.extend((path, item[1], item[2]) for path, item in zip((main21, followup, accepted), V.PUBLICATIONS[:3]))
    commands = [(main26, ['tools/build_easy_hindi.py']),
                (main26, [ACCEPTED + '/verify_integration.py']),
                (main26, [ACCEPTED + '/test_integration.py']),
                (para24, ['tools/build_easy_hindi.py']),
                (para24, [PRIOR + '/verify_integration.py', '--parent-publications-only',
                          '--accepted-main-snapshot', str(main21), '--followup-snapshot', str(followup),
                          '--accepted-para24-main20-snapshot', str(accepted)])]
    return {**execute_publications(locations, commands), 'replayScope': 'STRICT_PUBLICATIONS_AND_BOUNDED_PARA24_PARENTS',
            'nestedHistoricalChainExecutedHere': False,
            'completeNestedHistoricalChainOwner': 'Historical offline (main)'}


def replay_parent(parent, main26, main21, para26):
    gate = accepted_gate()
    require(parent in gate.PARENTS, 'Unknown accepted historical matrix parent')
    locations = [(main26, MAIN, MAIN_TREE), (main21, gate.MAIN, gate.MAIN_TREE),
                 (para26, gate.REVIEWED, gate.REVIEWED_TREE)]
    commands = [(main26, [ACCEPTED + '/verify_integration.py', '--replay-parent', parent,
                         '--main-snapshot', str(main21), '--para26-snapshot', str(para26)])]
    return {**execute_publications(locations, commands), 'acceptedHistoricalParentExecuted': parent,
            'completeOriginalOfflineScriptSha256': sha(gate.parent_offline_script(parent).encode()),
            'complete4174OfflineWorkflowExecuted': parent == 'main'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--publication-checks', action='store_true')
    selection.add_argument('--replay-parent', choices=('main', 'para26'))
    for name in ('accepted-main-snapshot', 'para24-snapshot', 'main-snapshot', 'followup-snapshot',
                 'accepted-snapshot', 'para26-snapshot'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    if args.publication_checks:
        paths = (args.accepted_main_snapshot, args.para24_snapshot, args.main_snapshot,
                 args.followup_snapshot, args.accepted_snapshot)
        require(all(paths) and args.para26_snapshot is None, 'Publication checks need exactly five parent snapshots')
        result = publication_checks(*paths)
    elif args.replay_parent:
        paths = (args.accepted_main_snapshot, args.main_snapshot, args.para26_snapshot)
        require(all(paths) and not any((args.para24_snapshot, args.followup_snapshot, args.accepted_snapshot)),
                'Historical matrix replay needs the accepted union and both original parents')
        result = replay_parent(args.replay_parent, *paths)
    else:
        require(not any((args.accepted_main_snapshot, args.para24_snapshot, args.main_snapshot,
                         args.followup_snapshot, args.accepted_snapshot, args.para26_snapshot)),
                'Snapshot arguments require an explicit verification mode')
        result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
