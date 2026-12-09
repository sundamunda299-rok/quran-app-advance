#!/usr/bin/env python3
"""Authenticate the exact Para 10/accepted-main Para 12 union and both replays."""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import copy
from functools import lru_cache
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
P10 = 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09'
P12 = 'docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09'
BASELINES = {
    'common': {'commit':'3494c42760bf614c649965ddd54f609eb302202b',
               'tree':'70483e2ab008bffa55d3a263612f9bbc5e501463', 'fileCount':3339},
    'para10': {'commit':'6f484c7991933ea3cb5976114646db009c11eb20',
               'tree':'f8eb8e361ac8d43ab5c3853acc8e5f069c2ad6e1', 'fileCount':3388},
    'para12': {'commit':'68ccc016017975b207af586010ec9fc87b3f62fd',
               'tree':'38813b9ba60e93e1fee6de7eeccc376a1f65ee73', 'fileCount':3367},
}
EDITION = '1.3.86'
BUILDER = 'tools/build_easy_hindi.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
MANIFEST = 'data/easy-hindi/manifest.json'
ASSET_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
MERGED = {BUILDER, NATIVE, WORKFLOW, MANIFEST, ASSET_MANIFEST}
PARA10_EXISTING_IMPORTS = {
    PYTHON_TESTS, 'docs/easy-hindi-reviews/native-reader/run_all.py',
    'docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09/test_parallel_reader.py', 'docs/easy-hindi.md',
} | {f'{directory}/{prefix}{surah:03}.json' for surah in (8,9) for directory,prefix in (
    ('source-vault/easy-hindi','surah-'), ('data/easy-hindi',''), ('app/src/main/assets/easy-hindi',''))}
SELF = DIRECTORY + '/integration.py'
CONTRACT = DIRECTORY + '/publication.json'
CONTRACT_SHA256 = 'dd171f3b3f4e8b3bb91efc98fd7b4a330826c59e5a4c9dab1ca64ea271f12627'


def require(value, message):
    if not value:
        raise ValueError(message)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(lineage, path):
    return git('show', BASELINES[lineage]['commit'] + ':' + path)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


# Reuse immutable path/hash/JSON primitives only after checking their exact code.
require((ROOT / P10 / 'integration.py').read_bytes() == original('para10', P10 + '/integration.py'),
        'Original Para 10 publication control changed')
legacy = module('main12_para10_primitives', ROOT / P10 / 'integration.py')
safe_bytes, sha, blob, read_json = legacy.safe_bytes, legacy.sha, legacy.blob, legacy.read_json
normalized_control, clean_environment = legacy.normalized_control, legacy.clean_environment


@lru_cache(maxsize=None)
def entries(lineage):
    identity = BASELINES[lineage]
    require(git('rev-parse', identity['commit'] + '^{tree}').decode().strip() == identity['tree'],
            'Accepted tree changed: ' + lineage)
    result = {}
    for record in git('ls-tree', '-r', '-z', identity['commit']).split(b'\0'):
        if record:
            meta, path = record.split(b'\t',1)
            mode, kind, digest = meta.decode().split()
            require(kind == 'blob' and mode in ('100644','100755'), 'Unexpected accepted file kind')
            result[path.decode()] = (mode,digest)
    require(len(result) == identity['fileCount'], 'Accepted file inventory changed: ' + lineage)
    return result


def imported_paths():
    evidence = {path for path in entries('para10') if path.startswith(P10 + '/')}
    require(len(evidence) == 49, 'Original Para 10 evidence inventory changed')
    imported = PARA10_EXISTING_IMPORTS | evidence
    common, accepted = entries('common'), entries('para10')
    changed = {path for path in set(common) | set(accepted) if common.get(path) != accepted.get(path)}
    require(changed == imported | MERGED, 'Para 10 predecessor scope changed')
    return imported


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Unapproved or changed combined publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema','baselines','importedFiles','mergedFiles','addedFiles'}
            and receipt['schema'] == 1 and receipt['baselines'] == BASELINES,
            'Combined publication identity changed')
    require(set(receipt['importedFiles']) == imported_paths(), 'Unreviewed Para 10 import scope')
    for path, expected in receipt['importedFiles'].items():
        require(expected == sha(original('para10', path)), 'Para 10 import identity changed: ' + path)
    require(set(receipt['mergedFiles']) == MERGED, 'Unreviewed merge-file scope')
    for path, item in receipt['mergedFiles'].items():
        require(set(item) == {'para10Before','para12Before','after','reason'} and item['reason'].strip()
                and item['para10Before'] == sha(original('para10',path))
                and item['para12Before'] == sha(original('para12',path))
                and re.fullmatch('[0-9a-f]{64}',item['after'])
                and item['after'] not in (item['para10Before'],item['para12Before']),
                'Merge lacks exact accepted predecessors: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles']
            and all(path.startswith(DIRECTORY + '/') and re.fullmatch('[0-9a-f]{64}',digest)
                    for path,digest in receipt['addedFiles'].items()), 'Combined evidence scope changed')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root,SELF))),
            'Combined publication control changed')
    return receipt


def verify_content_manifest(raw, root, lineage='para12'):
    before, after = read_json(original(lineage, CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(lineage, CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root,'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(receipt, root=ROOT):
    accepted = entries('para12')
    imported = imported_paths()
    for path, (mode, expected) in accepted.items():
        raw = safe_bytes(root,path,mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw,root)
        elif path in MERGED:
            require(sha(raw) == receipt['mergedFiles'][path]['after'], 'Reviewed merge changed: ' + path)
        elif path in imported:
            require(raw == original('para10',path), 'Exact Para 10 import changed: ' + path)
        else:
            require(blob(raw) == expected, 'Accepted Para 12 main input changed: ' + path)
    for path in imported - set(accepted):
        require(safe_bytes(root,path,entries('para10')[path][0]) == original('para10',path),
                'Original Para 10 evidence changed: ' + path)
    union = set(accepted) | imported
    for path, expected in receipt['addedFiles'].items():
        require(path not in union, 'Combined evidence replaces accepted history: ' + path)
        raw = safe_bytes(root,path,'100644')
        if path != SELF:
            require(sha(raw) == expected, 'Combined review evidence changed: ' + path)
    helper = module('main12_union_helpers',Path(root)/HELPER)
    helper.verify_extra_paths(Path(root),union | set(receipt['addedFiles']) | {CONTRACT})
    return helper,len(union)


def verify_metadata(helper, root=ROOT):
    ten, twelve = read_json(original('para10',MANIFEST)), read_json(original('para12',MANIFEST))
    expected = copy.deepcopy(twelve)
    expected.update(version=EDITION, paraTenFreshReview=ten['paraTenFreshReview'], reviewStatus=ten['reviewStatus'])
    ten_surahs = {row['surah']:row for row in ten['surahs']}
    expected['surahs'] = [ten_surahs[row['surah']] if row['surah'] in (8,9) else row for row in twelve['surahs']]
    raw = safe_bytes(root,MANIFEST)
    require(read_json(raw) == expected, 'Combined manifest differs from exact accepted metadata union')
    require(raw == safe_bytes(root,ASSET_MANIFEST), 'Combined manifest mirrors differ')
    logic10, values10 = helper.python_manifest(original('para10',BUILDER))
    logic12, values12 = helper.python_manifest(original('para12',BUILDER))
    current_logic, current_values = helper.python_manifest(safe_bytes(root,BUILDER))
    expected_values = {**values12, 'version':ast.Constant(value=EDITION),
                       'paraTenFreshReview':values10['paraTenFreshReview'], 'reviewStatus':values10['reviewStatus']}
    require(current_logic == logic10 == logic12, 'Builder algorithm changed during integration')
    require({k:ast.dump(v) for k,v in current_values.items()} == {k:ast.dump(v) for k,v in expected_values.items()},
            'Builder metadata differs from the exact accepted union')


def verify_native(helper, root=ROOT):
    ten, helpers10 = helper.native_methods(original('para10',NATIVE))
    twelve, _ = helper.native_methods(original('para12',NATIVE))
    current, helpers = helper.native_methods(safe_bytes(root,NATIVE))
    shared = set(ten) & set(twelve)
    require((len(ten),len(twelve),len(shared)) == (284,281,280)
            and all(ten[name] == twelve[name] for name in shared), 'Accepted native union identity changed')
    require(current == {**ten,**twelve} and helpers == helpers10,
            'Native implementation differs from the exact 280 + 4 + 1 union')
    return {'sharedMethods':280,'para10Additions':4,'para12Additions':1,'combinedMethods':len(current)}


def historical_routes(lineage, directory, direct_flag):
    prefix = 'python3 ' + directory + '/integration.py'
    tails = [line.split(prefix,1)[1].replace(direct_flag,'--accepted-para15-script')
             for line in original(lineage,WORKFLOW).decode().splitlines() if prefix in line]
    require(len(tails) == 14, 'Accepted lineage route inventory changed: ' + lineage)
    return Counter(tails)


def expected_workflow():
    require(historical_routes('para10',P10,'--accepted-para15-test') ==
            historical_routes('para12',P12,'--previous-script'),
            'The two accepted older-history command inventories differ')
    text = original('para12',WORKFLOW).decode()
    anchor = f"      - '{P12}/**'\n"
    require(text.count(anchor) == 2, 'Accepted Para 12 workflow filters changed')
    text = text.replace(anchor,anchor + f"      - '{P10}/**'\n      - '{DIRECTORY}/**'\n")
    ten, twelve, common = BASELINES['para10'], BASELINES['para12'], BASELINES['common']
    preparation = f'''      - name: Prepare exact Para 10 and Para 12 accepted publications
        run: |
          set -euo pipefail
          accepted_para10={ten['commit']}
          accepted_main12={twelve['commit']}
          common={common['commit']}
          git fetch --no-tags --depth=1 origin "$accepted_para10" "$accepted_main12" "$common"
          test "$(git rev-parse "$accepted_para10^{{tree}}")" = {ten['tree']}
          test "$(git rev-parse "$accepted_main12^{{tree}}")" = {twelve['tree']}
          test "$(git rev-parse "$common^{{tree}}")" = {common['tree']}
          git worktree add --detach "$RUNNER_TEMP/accepted-para10" "$accepted_para10"
          git worktree add --detach "$RUNNER_TEMP/accepted-main12" "$accepted_main12"
          git worktree add --detach "$RUNNER_TEMP/accepted-para10-baseline" "$common"
          git -C "$RUNNER_TEMP/accepted-para10" diff --exit-code "$accepted_para10" --
          git -C "$RUNNER_TEMP/accepted-main12" diff --exit-code "$accepted_main12" --
          git -C "$RUNNER_TEMP/accepted-para10-baseline" diff --exit-code "$common" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled','Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline workflow entry changed')
        text = text.replace(anchor,preparation + anchor,1)
    old_gate = f'python3 {P12}/integration.py'
    require(text.count(old_gate) == 14, 'Accepted Para 12 replay routes changed')
    text = text.replace(old_gate,f'python3 {DIRECTORY}/integration.py')
    old = f'          python3 {P12}/test_review.py\n'
    require(text.count(old) == 1, 'Accepted Para 12 controls route changed')
    replacement = (f'          python3 {DIRECTORY}/integration.py --lineage-script test_review.py\n'
                   f'          python3 {DIRECTORY}/integration.py --accepted-lineage para10 --lineage-current-only\n'
                   f'          python3 {DIRECTORY}/integration.py --accepted-lineage para10 --lineage-script test_integration.py\n'
                   f'          python3 {DIRECTORY}/test_integration.py\n')
    return text.replace(old,replacement,1).encode()


def verify_workflow(root=ROOT):
    require(safe_bytes(root,WORKFLOW) == expected_workflow(),
            'Workflow differs beyond accepted lineage routing and the combined gate')


def verify_semantics(root=ROOT):
    ten = subprocess.run([sys.executable,'-B',str(Path(root)/PYTHON_TESTS),'JuzTenDeepReviewGate'],
                         cwd=root,env=clean_environment(),text=True,capture_output=True)
    require(ten.returncode == 0,'Live Para 10 semantics failed:\n' + ten.stdout + ten.stderr)
    count = re.search(r'Ran (\d+) tests?',ten.stderr)
    require(count and int(count[1]) == 6,'Live Para 10 semantic test inventory changed')
    twelve = subprocess.run([sys.executable,'-B',str(Path(root)/P12/'verify.py')],
                            cwd=root,env=clean_environment(),text=True,capture_output=True)
    require(twelve.returncode == 0,'Live Para 12 semantics failed:\n' + twelve.stdout + twelve.stderr)
    result = read_json(twelve.stdout)
    require(result['status'] == 'PASS' and result['ayahs'] == 170,'Live Para 12 semantic result differs')
    return {'para10':{'status':'PASS','tests':6},'para12':result}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper,count = verify_files(receipt,root)
    verify_metadata(helper,root)
    native = verify_native(helper,root)
    verify_workflow(root)
    semantics = verify_semantics(root)
    return {'status':'PASS','acceptedMain':BASELINES['para12']['commit'],
            'acceptedPara10':BASELINES['para10']['commit'],'authenticatedUnionFiles':count,
            'exactPara10Imports':len(receipt['importedFiles']),'mergedFiles':len(receipt['mergedFiles']),
            'sealedIntegrationFiles':len(receipt['addedFiles']),'nativeUnion':native,'liveSemantics':semantics}


def authenticate_snapshot(lineage,snapshot):
    snapshot = Path(snapshot).resolve()
    require(lineage in ('para10','para12'), 'Unknown accepted lineage')
    identity = BASELINES[lineage]
    require(snapshot != ROOT
            and git('rev-parse','--show-toplevel',root=snapshot).decode().strip() == str(snapshot),
            'Accepted lineage needs a separate checkout')
    require(git('rev-parse','HEAD',root=snapshot).decode().strip() == identity['commit']
            and git('rev-parse','HEAD^{tree}',root=snapshot).decode().strip() == identity['tree'],
            'Wrong accepted lineage commit or tree')
    accepted = entries(lineage)
    for path,(mode,expected) in accepted.items():
        raw = safe_bytes(snapshot,path,mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw,snapshot,lineage)
        else:
            require(blob(raw) == expected,'Accepted lineage replay input changed: ' + path)
    helper = module('main12_snapshot_helpers_' + lineage,snapshot/HELPER)
    helper.verify_extra_paths(snapshot,set(accepted))


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--combined-current-only',action='store_true')
    parser.add_argument('--accepted-lineage',choices=('para10','para12'),default='para12')
    parser.add_argument('--lineage-snapshot',type=Path)
    parser.add_argument('--lineage-script',choices=('test_integration.py','test_review.py','verify.py'))
    parser.add_argument('--lineage-current-only',action='store_true')
    args,forwarded = parser.parse_known_args()
    require(not args.combined_current_only or not (forwarded or args.lineage_script or args.lineage_current_only),
            'Combined-only cannot skip a requested historical replay')
    require(not args.lineage_script or not (forwarded or args.lineage_current_only),
            'A direct lineage script cannot replace a historical replay')
    require(not args.lineage_current_only or not forwarded,'Lineage current-only cannot drop historical flags')
    allowed = {'para10':{'test_integration.py'},'para12':{'test_review.py','verify.py'}}
    require(not args.lineage_script or args.lineage_script in allowed[args.accepted_lineage],
            'Script does not belong to the selected accepted lineage')
    result = verify()
    if not args.combined_current_only:
        name = 'accepted-para10' if args.accepted_lineage == 'para10' else 'accepted-main12'
        snapshot = (args.lineage_snapshot or Path(os.environ.get('RUNNER_TEMP','/tmp'))/name).resolve()
        directory = P10 if args.accepted_lineage == 'para10' else P12
        authenticate_snapshot(args.accepted_lineage,snapshot)
        command = [sys.executable,'-B',str(snapshot/directory/(args.lineage_script or 'integration.py')),
                   *(['--current-only'] if args.lineage_current_only else forwarded)]
        try:
            subprocess.run(command,cwd=snapshot,env=clean_environment(),check=True)
        finally:
            try:
                authenticate_snapshot(args.accepted_lineage,snapshot)
            finally:
                verify()
        result['acceptedLineageReplay'] = args.accepted_lineage
        result['acceptedLineageReplayStatus'] = 'PASS'
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
