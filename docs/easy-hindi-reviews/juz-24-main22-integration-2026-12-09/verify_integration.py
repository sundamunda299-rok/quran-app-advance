#!/usr/bin/env python3
"""Preserve accepted Para22 and the four published Para24 card/note fixes.

Both publication gates remain immutable and replay on exact authenticated
snapshots. Current scoped checks reuse their original compilers and semantic
oracles. The accepted two historical matrix jobs retain their original full
parent scripts; no additional complete historical-chain job is introduced.
This program performs no linguistic reading or physical-device testing.
"""
from __future__ import annotations

import argparse
import ast
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
MAIN = 'c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e'
MAIN_TREE = 'd921d26b4db2054fe70476e4f8f290fd31e11c5b'
PUBLICATION = '4a6bf6c776c2e9d5536ab5fd9c765523fd14cbb0'
PUBLICATION_TREE = '8213598b1a409ca8b4ab9e0bea6cfb16a92d5cbb'
VERSION = '1.3.78'
CONTRACT_SHA256 = '2376b2ae608645fc3401b1df6efc773a1ace330dfdfbabf5ef0307eac48a9cf2'
ACCEPTED = 'docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09'
PRIOR = 'docs/easy-hindi-reviews/juz-24-main26-integration-2026-12-09'
SELF = DIRECTORY + '/verify_integration.py'


def bootstrap():
    """Authenticate the immutable published helpers before importing them."""
    for commit, tree in ((MAIN, MAIN_TREE), (PUBLICATION, PUBLICATION_TREE)):
        actual = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', commit + '^{tree}']).decode().strip()
        if actual != tree:
            raise ValueError('Integration parent tree differs: ' + commit)
    path = ROOT / PRIOR / 'verify_integration.py'
    original = subprocess.check_output(['git', '-C', str(ROOT), 'show', PUBLICATION + ':' + PRIOR + '/verify_integration.py'])
    if (not path.is_file() or path.is_symlink() or any(p.is_symlink() for p in path.parents)
            or path.read_bytes() != original):
        raise ValueError('Published Para24 integration helpers changed')
    spec = importlib.util.spec_from_file_location('immutable_para24_main26_utilities', path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if value.ROOT != ROOT:
        raise ValueError('Published utilities are not rooted in the current checkout')
    return value


P = bootstrap()
V = P.V
require, sha, blob, read_json = P.require, P.sha, P.blob, P.read_json
safe_bytes, module, bytes_at, entries = P.safe_bytes, P.module, P.bytes_at, P.entries
BUILDER, WORKFLOW, NATIVE, PYTHON = P.BUILDER, P.WORKFLOW, P.NATIVE, P.PYTHON
MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST = P.MANIFEST, P.RUNTIME_MANIFEST, P.CONTENT_MANIFEST
SHARED, FOLLOWUP_CONTENT, METHOD, NOTE = P.SHARED, P.FOLLOWUP_CONTENT, P.METHOD, P.NOTE
INTEGRATION = {
    'edition': VERSION, 'date': '2026-12-09', 'acceptedMain': MAIN,
    'paraTwentyFourPublication': PUBLICATION, 'changedAyahs': ['39:42', '39:48', '41:21', '41:42'],
    'changedFullHindiParagraphs': 0, 'wordOwnershipChanged': False, 'report': DIRECTORY + '/README.md',
}
PARENT_PINS = (
    (MAIN, MAIN_TREE, 'accepted-main22-publication'),
    (PUBLICATION, PUBLICATION_TREE, 'published-para24-main26'),
    (P.PUBLICATION, P.PUBLICATION_TREE, 'published-para24-main21'),
    (V.FOLLOWUP, V.FOLLOWUP_TREE, 'published-para24-note-followup'),
)


def preserve_files(root=ROOT):
    accepted, published = entries(MAIN, MAIN_TREE), entries(PUBLICATION, PUBLICATION_TREE)
    additional = set(published) - set(accepted)
    require(additional and all(any(path.startswith(prefix + '/') for prefix in (NOTE, P.PRIOR, PRIOR))
                               for path in additional), 'Unexpected published Para24 evidence scope')
    for path, (mode, digest) in accepted.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            V.content_manifest(raw, root, MAIN)
        elif path in FOLLOWUP_CONTENT:
            require(published[path][0] == mode and blob(raw) == published[path][1],
                    'Published Para24 source/export/runtime successor differs: ' + path)
        elif path not in SHARED:
            require(blob(raw) == digest, 'Accepted Para22/main file changed: ' + path)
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
    return module('immutable_accepted_para22_publication', Path(root) / ACCEPTED / 'verify.py')


def historical_coverage(incoming, accepted):
    require((incoming.BASELINE, incoming.BASELINE_TREE) == (P.MAIN, P.MAIN_TREE),
            'Accepted Para22 historical publication differs')
    require(incoming.expected_workflow() == bytes_at(MAIN, WORKFLOW),
            'Accepted Para22 workflow no longer matches its publication adapter')
    return {
        'acceptedPublication': {'commit': MAIN, 'tree': MAIN_TREE},
        'publishedPara24': {'commit': PUBLICATION, 'tree': PUBLICATION_TREE},
        'acceptedHistoricalParents': ['main', 'para26'],
        'historicalEntryGate': ACCEPTED + '/verify.py',
        'historicalEntryPublication': MAIN,
        'historicalPara26Publication': P.MAIN,
        'acceptedPara26PublicationCommands': [
            'tools/build_easy_hindi.py', P.ACCEPTED + '/verify_integration.py',
            P.ACCEPTED + '/test_integration.py', 'tools/build_content.py',
            P.ACCEPTED + '/verify_integration.py',
        ],
        'publishedPara24BoundedReplayGate': PRIOR + '/verify_integration.py',
        'publishedPara24BoundedReplayMode': '--publication-checks',
        'unchangedNestedHistoricalCoverage': P.historical_coverage(accepted),
        'duplicateCompleteHistoricalChainJob': False,
    }


def contract(incoming, accepted, root=ROOT):
    raw = safe_bytes(root, DIRECTORY + '/reviewed-inputs.json')
    require(sha(raw) == CONTRACT_SHA256, 'Reviewed integration contract changed')
    value = read_json(raw)
    require((value['acceptedMain'], value['acceptedMainTree'], value['publishedPara24'],
             value['publishedPara24Tree'], value['edition']) ==
            (MAIN, MAIN_TREE, PUBLICATION, PUBLICATION_TREE, VERSION), 'Integration identities differ')
    require(set(value['files']) == {BUILDER, WORKFLOW, NATIVE}, 'Sealed shared inventory differs')
    for path, digest in value['files'].items():
        require(sha(safe_bytes(root, path)) == digest, 'Reviewed integration input changed: ' + path)
    require(value['historicalCoverage'] == historical_coverage(incoming, accepted),
            'Historical command coverage differs')
    return value


def verify_metadata(helper, root=ROOT):
    previous = read_json(bytes_at(PUBLICATION, MANIFEST))
    updates = {'version': VERSION,
               **{key: previous[key] for key in (
                   'paraTwentyFourCardNoteFollowup', 'paraTwentyFourMainTwentyOneIntegration',
                   'paraTwentyFourMainTwentySixIntegration')},
               'paraTwentyFourMainTwentyTwoIntegration': INTEGRATION}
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
    require(len(before) == 247 and METHOD not in before and METHOD in previous
            and current == {**before, METHOD: previous[METHOD]} and before_helpers == current_helpers,
            'All247 accepted native methods/helpers and the published Para24 method must remain')
    require(safe_bytes(root, PYTHON) == bytes_at(MAIN, PYTHON)
            and len(helper.python_test_cases(bytes_at(MAIN, PYTHON))) == 111,
            'Accepted111 Python cases changed')
    return {'nativeMethods': len(current), 'preservedAcceptedNativeMethods': len(before),
            'preservedPublishedPara24NativeMethods': 1, 'preservedPythonTests': 111}


def verify_para22(incoming, root=ROOT):
    receipt = incoming.reviewed_inputs(root)
    changed, paragraphs = incoming.verify_changes(receipt, root)
    layers, counts = incoming.compile_scope(root)
    semantics = incoming.verify_semantics(layers, receipt, root)
    readings = incoming.verify_readings(receipt, root)
    coverage = {**counts, 'changedSourceAyahs': len(changed), 'changedMainParagraphs': len(paragraphs),
                'changedEffectiveWordCards': semantics['changedEffectiveWordCards'],
                'changedStandaloneBaseMeanings': semantics['changedStandaloneBaseMeanings']}
    require(coverage == receipt['coverage'] ==
            read_json(safe_bytes(root, ACCEPTED + '/coverage-counts.json')),
            'Accepted Para22 coverage differs')
    return {**coverage, **semantics, **readings, **incoming.verify_native_counts(layers, counts, root)}


def expected_workflow():
    text = bytes_at(MAIN, WORKFLOW).decode()
    anchor = f"      - '{ACCEPTED}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow filters differ')
    text = text.replace(anchor, anchor + ''.join(f"      - '{p}/**'\n" for p in (NOTE, P.PRIOR, PRIOR, DIRECTORY)))

    def preparation(current):
        result = '      - name: Prepare exact accepted Para22 and published Para24 inputs\n        run: |\n          set -euo pipefail\n'
        for commit, tree, name in PARENT_PINS[:4 if current else 3]:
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
    old = f'          python3 {ACCEPTED}/verify.py\n'
    require(text.count(old) == 3, 'Accepted live pre/post-build gate route differs')
    text = text.replace(old, f'          python3 {SELF}\n')
    old = f'          python3 {ACCEPTED}/test_review.py\n'
    require(text.count(old) == 1, 'Accepted Para22 controls route differs')
    text = text.replace(old, '', 1)
    old = (f'          python3 {ACCEPTED}/verify.py'
           ' --para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication"\n')
    new = (f'          python3 {SELF} --publication-checks'
           ' --accepted-main-snapshot "$RUNNER_TEMP/accepted-main22-publication"'
           ' --para24-snapshot "$RUNNER_TEMP/published-para24-main26"'
           ' --para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication"'
           ' --previous-para24-snapshot "$RUNNER_TEMP/published-para24-main21"'
           ' --main-snapshot "$RUNNER_TEMP/accepted-main-before-para26"'
           ' --followup-snapshot "$RUNNER_TEMP/published-para24-note-followup"'
           ' --accepted-snapshot "$RUNNER_TEMP/accepted-para24-main20-publication"\n')
    require(text.count(old) == 1, 'Accepted current publication route differs')
    text = text.replace(old, new, 1)
    matrix = '$' + '{{ matrix.parent }}'
    old = (f'python3 {ACCEPTED}/verify.py'
           ' --para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication"'
           f' --replay-parent "{matrix}"')
    new = (f'python3 {SELF}'
           ' --accepted-main-snapshot "$RUNNER_TEMP/accepted-main22-publication"'
           ' --para26-publication-snapshot "$RUNNER_TEMP/accepted-para26-main-publication"'
           f' --replay-parent "{matrix}"')
    require(text.count(old) == 1, 'Accepted historical matrix entry differs')
    return text.replace(old, new, 1).encode()


def verify(root=ROOT):
    helper, preserved = preserve_files(root)
    incoming, accepted = accepted_gate(root), P.accepted_gate(root)
    receipt = contract(incoming, accepted, root)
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
            'livePara20': accepted.live_para20(root), 'livePara21': incoming.verify_retained_para21(root),
            'livePara22': verify_para22(incoming, root), 'livePara24': P.verify_para24(note, root),
            'livePara25And27': P.verify_para25_and27(accepted, root), 'livePara26': para26,
            'acceptedPara26FixtureMigrations': 85, 'livePara29': para29,
            'historicalRouting': receipt['historicalCoverage'], 'historicalWorkflowsExecutedByThisInvocation': False,
            'semanticReadingPerformedByThisScript': False, 'physicalDeviceTestPerformed': False}


def authenticate_all(locations):
    require(len({Path(path).resolve() for path, _, _ in locations} | {ROOT}) == len(locations) + 1,
            'Publication snapshots must be distinct from each other and the current checkout')
    for path, commit, tree in locations:
        # The immutable main21 utility imports the authenticated CURRENT helper.
        # Old trees may predate that helper; their tracked blobs/modes stay exact.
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


def publication_checks(main22, para24, main26, previous_para24, main21, followup, accepted):
    locations = [(main22, MAIN, MAIN_TREE), (para24, PUBLICATION, PUBLICATION_TREE),
                 (main26, P.MAIN, P.MAIN_TREE), (previous_para24, P.PUBLICATION, P.PUBLICATION_TREE)]
    locations.extend((path, item[1], item[2]) for path, item in zip((main21, followup, accepted), V.PUBLICATIONS[:3]))
    commands = [
        (main22, ['tools/build_easy_hindi.py']),
        (main22, [ACCEPTED + '/verify.py']),
        (main22, [ACCEPTED + '/test_review.py']),
        (main22, [ACCEPTED + '/verify.py', '--para26-publication-snapshot', str(main26)]),
        (main22, ['tools/build_content.py']),
        (main22, [ACCEPTED + '/verify.py']),
        (para24, ['tools/build_easy_hindi.py']),
        (para24, [PRIOR + '/verify_integration.py', '--publication-checks',
                  '--accepted-main-snapshot', str(main26), '--para24-snapshot', str(previous_para24),
                  '--main-snapshot', str(main21), '--followup-snapshot', str(followup),
                  '--accepted-snapshot', str(accepted)]),
        (para24, ['tools/build_content.py']),
        (para24, [PRIOR + '/verify_integration.py']),
    ]
    return {**execute_publications(locations, commands), 'replayScope': 'STRICT_PARA22_AND_PUBLISHED_PARA24_UNION',
            'acceptedPara26FiveCommandPublicationReplayPreserved': True,
            'publishedPara24BoundedPublicationReplayPreserved': True,
            'nestedHistoricalChainExecutedHere': False,
            'completeNestedHistoricalChainOwner': 'Historical offline (main)'}


def replay_parent(parent, main22, main26, main21, para26):
    accepted = P.accepted_gate()
    require(parent in accepted.PARENTS, 'Unknown accepted historical matrix parent')
    locations = [(main22, MAIN, MAIN_TREE), (main26, P.MAIN, P.MAIN_TREE),
                 (main21, accepted.MAIN, accepted.MAIN_TREE), (para26, accepted.REVIEWED, accepted.REVIEWED_TREE)]
    commands = [(main22, [ACCEPTED + '/verify.py', '--para26-publication-snapshot', str(main26),
                         '--replay-parent', parent, '--main-snapshot', str(main21), '--para26-snapshot', str(para26)])]
    return {**execute_publications(locations, commands), 'acceptedHistoricalParentExecuted': parent,
            'acceptedPara22HistoricalWrapperExecuted': True,
            'completeOriginalOfflineScriptSha256': sha(accepted.parent_offline_script(parent).encode()),
            'complete4174OfflineWorkflowExecuted': parent == 'main'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--publication-checks', action='store_true')
    selection.add_argument('--replay-parent', choices=('main', 'para26'))
    names = ('accepted-main-snapshot', 'para24-snapshot', 'para26-publication-snapshot',
             'previous-para24-snapshot', 'main-snapshot', 'followup-snapshot', 'accepted-snapshot', 'para26-snapshot')
    for name in names:
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    if args.publication_checks:
        paths = (args.accepted_main_snapshot, args.para24_snapshot, args.para26_publication_snapshot,
                 args.previous_para24_snapshot, args.main_snapshot, args.followup_snapshot, args.accepted_snapshot)
        require(all(paths) and args.para26_snapshot is None, 'Publication checks need exactly seven parent snapshots')
        result = publication_checks(*paths)
    elif args.replay_parent:
        paths = (args.accepted_main_snapshot, args.para26_publication_snapshot, args.main_snapshot, args.para26_snapshot)
        require(all(paths) and not any((args.para24_snapshot, args.previous_para24_snapshot,
                                       args.followup_snapshot, args.accepted_snapshot)),
                'Historical matrix replay needs both accepted publications and the two original parents')
        result = replay_parent(args.replay_parent, *paths)
    else:
        require(not any(getattr(args, name.replace('-', '_')) for name in names),
                'Snapshot arguments require an explicit verification mode')
        result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
