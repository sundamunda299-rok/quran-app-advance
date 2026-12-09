#!/usr/bin/env python3
"""Authenticate the published Para 10/main12 and accepted Para 13 union."""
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
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
P10 = 'docs/easy-hindi-reviews/juz-10-deep-review-2026-12-09'
P12 = 'docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09'
PREVIOUS = 'docs/easy-hindi-reviews/juz-10-main12-integration-2026-12-09'
P13 = 'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09'
BASELINES = {
    'common': {'commit':'68ccc016017975b207af586010ec9fc87b3f62fd',
               'tree':'38813b9ba60e93e1fee6de7eeccc376a1f65ee73', 'fileCount':3367},
    'combined': {'commit':'87037541f6fe75d7583743e5d4252addf452d92d',
                 'tree':'34ded29aa2d3962b7db703dafa3a4e700684937e', 'fileCount':3446},
    'para13': {'commit':'2982bc64c4e4096e349ae7ce9f8e612af0803485',
               'tree':'fed4273c53c50809319f0068f707b3a8bda0b388', 'fileCount':3405},
}
EDITION = '1.3.87'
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
CONTRACT_SHA256 = 'c3a7e5beb48d85d5c0b394b985f9809cee8faef23905661e8a2283979e63be90'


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
require((ROOT / P10 / 'integration.py').read_bytes() == original('combined', P10 + '/integration.py'),
        'Original Para 10 publication control changed')
legacy = module('main13_para10_primitives', ROOT / P10 / 'integration.py')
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
    evidence = {path for path in entries('combined') if path.startswith((P10 + '/',PREVIOUS + '/'))}
    require(sum(path.startswith(P10 + '/') for path in evidence) == 49
            and sum(path.startswith(PREVIOUS + '/') for path in evidence) == 30,
            'Published Para 10/main12 evidence inventory changed')
    imported = PARA10_EXISTING_IMPORTS | evidence
    common, accepted = entries('common'), entries('combined')
    changed = {path for path in set(common) | set(accepted) if common.get(path) != accepted.get(path)}
    require(changed == imported | MERGED, 'Published Para 10/main12 predecessor scope changed')
    return imported


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(CONTRACT_SHA256 != '0' * 64 and sha(raw) == CONTRACT_SHA256,
            'Unapproved or changed combined publication receipt')
    receipt = read_json(raw)
    require(set(receipt) == {'schema','baselines','importedFiles','mergedFiles','addedFiles'}
            and receipt['schema'] == 1 and receipt['baselines'] == BASELINES,
            'Combined publication identity changed')
    require(set(receipt['importedFiles']) == imported_paths(), 'Unreviewed published import scope')
    for path, expected in receipt['importedFiles'].items():
        require(expected == sha(original('combined', path)), 'Published import identity changed: ' + path)
    require(set(receipt['mergedFiles']) == MERGED, 'Unreviewed merge-file scope')
    for path, item in receipt['mergedFiles'].items():
        require(set(item) == {'combinedBefore','para13Before','after','reason'} and item['reason'].strip()
                and item['combinedBefore'] == sha(original('combined',path))
                and item['para13Before'] == sha(original('para13',path))
                and re.fullmatch('[0-9a-f]{64}',item['after'])
                and item['after'] not in (item['combinedBefore'],item['para13Before']),
                'Merge lacks exact accepted predecessors: ' + path)
    require(SELF in receipt['addedFiles'] and CONTRACT not in receipt['addedFiles']
            and all(path.startswith(DIRECTORY + '/') and re.fullmatch('[0-9a-f]{64}',digest)
                    for path,digest in receipt['addedFiles'].items()), 'Combined evidence scope changed')
    require(receipt['addedFiles'][SELF] == sha(normalized_control(safe_bytes(root,SELF))),
            'Combined publication control changed')
    return receipt


def verify_content_manifest(raw, root, lineage='para13'):
    before, after = read_json(original(lineage, CONTENT_MANIFEST)), read_json(raw)
    require(set(before) == set(after) and {k for k in before if before[k] != after[k]} <= {'sqlite_sha256'},
            'Unrelated content manifest changed')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(lineage, CONTENT_MANIFEST) or database.exists():
        require(after['sqlite_sha256'] == sha(safe_bytes(root,'app/src/main/assets/quran.sqlite')),
                'Generated SQLite checksum differs')


def verify_files(receipt, root=ROOT):
    accepted = entries('para13')
    imported = imported_paths()
    for path, (mode, expected) in accepted.items():
        raw = safe_bytes(root,path,mode)
        if path == CONTENT_MANIFEST:
            verify_content_manifest(raw,root)
        elif path in MERGED:
            require(sha(raw) == receipt['mergedFiles'][path]['after'], 'Reviewed merge changed: ' + path)
        elif path in imported:
            require(raw == original('combined',path), 'Exact published import changed: ' + path)
        else:
            require(blob(raw) == expected, 'Accepted Para 13 main input changed: ' + path)
    for path in imported - set(accepted):
        require(safe_bytes(root,path,entries('combined')[path][0]) == original('combined',path),
                'Published Para 10/main12 evidence changed: ' + path)
    union = set(accepted) | imported
    for path, expected in receipt['addedFiles'].items():
        require(path not in union, 'Combined evidence replaces accepted history: ' + path)
        raw = safe_bytes(root,path,'100644')
        if path != SELF:
            require(sha(raw) == expected, 'Combined review evidence changed: ' + path)
    helper = module('main13_union_helpers',Path(root)/HELPER)
    helper.verify_extra_paths(Path(root),union | set(receipt['addedFiles']) | {CONTRACT})
    return helper,len(union)


def verify_metadata(helper, root=ROOT):
    ten, thirteen = read_json(original('combined',MANIFEST)), read_json(original('para13',MANIFEST))
    common_status = read_json(original('common',MANIFEST))['reviewStatus'].split('; ')
    thirteen_status = thirteen['reviewStatus'].split('; ')
    added = [token for token in thirteen_status if token not in common_status]
    require(len(added) == 1 and thirteen_status == common_status[:-1] + added + common_status[-1:],
            'Accepted Para 13 review-status transition changed')
    status = ten['reviewStatus'].split('; ')
    status[-1:-1] = added
    expected = copy.deepcopy(thirteen)
    expected.update(version=EDITION, paraTenFreshReview=ten['paraTenFreshReview'], reviewStatus='; '.join(status))
    ten_surahs = {row['surah']:row for row in ten['surahs']}
    expected['surahs'] = [ten_surahs[row['surah']] if row['surah'] in (8,9) else row for row in thirteen['surahs']]
    raw = safe_bytes(root,MANIFEST)
    require(read_json(raw) == expected, 'Combined manifest differs from exact accepted metadata union')
    require(raw == safe_bytes(root,ASSET_MANIFEST), 'Combined manifest mirrors differ')
    logic10, values10 = helper.python_manifest(original('combined',BUILDER))
    logic13, values13 = helper.python_manifest(original('para13',BUILDER))
    current_logic, current_values = helper.python_manifest(safe_bytes(root,BUILDER))
    expected_values = {**values13, 'version':ast.Constant(value=EDITION),
                       'paraTenFreshReview':values10['paraTenFreshReview'],
                       'reviewStatus':ast.Constant(value=expected['reviewStatus'])}
    require(current_logic == logic10 == logic13, 'Builder algorithm changed during integration')
    require({k:ast.dump(v) for k,v in current_values.items()} == {k:ast.dump(v) for k,v in expected_values.items()},
            'Builder metadata differs from the exact accepted union')


@lru_cache(maxsize=None)
def expected_native():
    # Execute no repository code: merge only the three authenticated Java texts.
    with tempfile.TemporaryDirectory(prefix='para10-main13-native-') as directory:
        paths = {}
        for lineage in ('combined','common','para13'):
            paths[lineage] = Path(directory)/lineage
            paths[lineage].write_bytes(original(lineage,NATIVE))
        result = subprocess.run(['git','merge-file','-p',*[str(paths[name]) for name in ('combined','common','para13')]],
                                cwd=directory,env=clean_environment(),capture_output=True)
    require(result.returncode == 0,'Accepted native texts no longer have an unambiguous automatic merge')
    return result.stdout


def verify_native(helper, root=ROOT):
    before, _ = helper.native_methods(original('combined',NATIVE))
    common, _ = helper.native_methods(original('common',NATIVE))
    incoming, _ = helper.native_methods(original('para13',NATIVE))
    current, _ = helper.native_methods(safe_bytes(root,NATIVE))
    require(len(before) == 285 and len(common) == 281 and incoming == common
            and all(before[name] == body for name,body in common.items()), 'Accepted native union identity changed')
    require(current == before and safe_bytes(root,NATIVE) == expected_native(),
            'Native implementation differs from the exact accepted three-way merge')
    return {'publishedMethods':285,'incomingRetainedMethods':281,'combinedMethods':len(current),
            'allMethodBodiesRetained':True,'exactThreeWayMerge':True}


def verify_retained_para12(root=ROOT):
    refs = {f'11:{n}' for n in range(6,124)} | {f'12:{n}' for n in range(1,53)}
    checked = 0
    for surah in (11,12):
        for directory,prefix,runtime in (('source-vault/easy-hindi','surah-',False),
                                         ('data/easy-hindi','',False),('app/src/main/assets/easy-hindi','',True)):
            path = f'{directory}/{prefix}{surah:03}.json'
            def rows(raw):
                data = read_json(raw)
                return {f'{surah}:{key}':value for key,value in data['verses'].items()} if runtime else {row['ref']:row for row in data}
            before, after = rows(original('combined',path)), rows(safe_bytes(root,path))
            require(set(before) == set(after),'Retained Para 12 ayah inventory changed')
            for ref in refs & set(before):
                require(before[ref] == after[ref],'Retained Para 12 source/runtime/export row changed: ' + ref)
                checked += 1
    require(checked == 510,'Retained Para 12 layer coverage changed')
    return {'ayahs':170,'exactLayerRows':checked}


def historical_routes(lineage, directory):
    prefix = 'python3 ' + directory + '/integration.py'
    return [line.split(prefix,1)[1] for line in original(lineage,WORKFLOW).decode().splitlines() if prefix in line]


def previous_extra_routes():
    shared = historical_routes('common',P12)
    extras = [' --lineage-script test_review.py',
              ' --accepted-lineage para10 --lineage-current-only',
              ' --accepted-lineage para10 --lineage-script test_integration.py']
    require(len(shared) == 14
            and Counter(historical_routes('combined',PREVIOUS)) == Counter(shared + extras)
            and Counter(historical_routes('para13',P13)) == Counter(shared + [' --accepted-check test_review.py']),
            'Accepted historical route inventories differ')
    return extras


def previous_preparation():
    text = original('combined',WORKFLOW).decode()
    marker = '      - name: Prepare exact Para 10 and Para 12 accepted publications\n'
    starts = [match.start() for match in re.finditer(re.escape(marker),text)]
    require(len(starts) == 2,'Previous accepted preparation inventory changed')
    blocks = [text[start:text.index('      - name:',start+len(marker))] for start in starts]
    require(blocks[0] == blocks[1],'Previous accepted preparation blocks differ')
    return blocks[0]


def expected_workflow():
    extras = previous_extra_routes()
    text = original('para13',WORKFLOW).decode()
    anchor = f"      - '{P13}/**'\n"
    require(text.count(anchor) == 2, 'Accepted Para 13 workflow filters changed')
    text = text.replace(anchor,anchor + f"      - '{P10}/**'\n      - '{PREVIOUS}/**'\n      - '{DIRECTORY}/**'\n")
    published, incoming = BASELINES['combined'], BASELINES['para13']
    preparation = previous_preparation() + f'''      - name: Prepare exact Para 10 main12 and Para 13 accepted publications
        run: |
          set -euo pipefail
          accepted_combined={published['commit']}
          accepted_main13={incoming['commit']}
          git fetch --no-tags --depth=1 origin "$accepted_combined" "$accepted_main13"
          test "$(git rev-parse "$accepted_combined^{{tree}}")" = {published['tree']}
          test "$(git rev-parse "$accepted_main13^{{tree}}")" = {incoming['tree']}
          git worktree add --detach "$RUNNER_TEMP/accepted-para10-main12" "$accepted_combined"
          git worktree add --detach "$RUNNER_TEMP/accepted-main13" "$accepted_main13"
          git -C "$RUNNER_TEMP/accepted-para10-main12" diff --exit-code "$accepted_combined" --
          git -C "$RUNNER_TEMP/accepted-main13" diff --exit-code "$accepted_main13" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled','Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        require(text.count(anchor) == 1, 'Accepted offline workflow entry changed')
        text = text.replace(anchor,preparation + anchor,1)
    old_gate = f'python3 {P13}/integration.py'
    require(text.count(old_gate) == 15, 'Accepted Para 13 replay routes changed')
    text = text.replace(old_gate,f'python3 {DIRECTORY}/integration.py')
    old = f'          python3 {P13}/test_review.py\n'
    require(text.count(old) == 1, 'Accepted Para 13 controls route changed')
    replacement = f'          python3 {DIRECTORY}/integration.py --main13-script test_review.py\n'
    replacement += ''.join(f'          python3 {DIRECTORY}/integration.py --main13-lineage combined{tail}\n' for tail in extras)
    replacement += (f'          python3 {DIRECTORY}/integration.py --main13-lineage combined --main13-lineage-current-only\n'
                    f'          python3 {DIRECTORY}/integration.py --main13-lineage combined --main13-script test_integration.py\n'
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
    thirteen = subprocess.run([sys.executable,'-B',str(Path(root)/P13/'verify.py')],
                            cwd=root,env=clean_environment(),text=True,capture_output=True)
    require(thirteen.returncode == 0,'Live Para 13 semantics failed:\n' + thirteen.stdout + thirteen.stderr)
    result = read_json(thirteen.stdout)
    require(result['status'] == 'PASS' and result['ayahs'] == 154,'Live Para 13 semantic result differs')
    return {'para10':{'status':'PASS','tests':6},'para13':result}


def verify(root=ROOT):
    root = Path(root).resolve()
    receipt = load_contract(root)
    helper,count = verify_files(receipt,root)
    verify_metadata(helper,root)
    native = verify_native(helper,root)
    retained = verify_retained_para12(root)
    verify_workflow(root)
    semantics = verify_semantics(root)
    return {'status':'PASS','acceptedMain':BASELINES['para13']['commit'],
            'acceptedPara10Main12':BASELINES['combined']['commit'],'authenticatedUnionFiles':count,
            'exactPublishedImports':len(receipt['importedFiles']),'mergedFiles':len(receipt['mergedFiles']),
            'sealedIntegrationFiles':len(receipt['addedFiles']),'nativeUnion':native,
            'retainedPara12':retained,'liveSemantics':semantics}


def authenticate_snapshot(lineage,snapshot):
    snapshot = Path(snapshot).resolve()
    require(lineage in ('combined','para13'), 'Unknown accepted lineage')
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
    helper = module('main13_snapshot_helpers_' + lineage,snapshot/HELPER)
    helper.verify_extra_paths(snapshot,set(accepted))


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--main13-current-only',action='store_true')
    parser.add_argument('--main13-lineage',choices=('combined','para13'),default='para13')
    parser.add_argument('--main13-snapshot',type=Path)
    parser.add_argument('--main13-script',choices=('test_integration.py','test_review.py','verify.py'))
    parser.add_argument('--main13-lineage-current-only',action='store_true')
    args,forwarded = parser.parse_known_args()
    require(not args.main13_current_only or not (forwarded or args.main13_script or args.main13_lineage_current_only),
            'Combined-only cannot skip a requested historical replay')
    require(not args.main13_script or not (forwarded or args.main13_lineage_current_only),
            'A direct lineage script cannot replace a historical replay')
    require(not args.main13_lineage_current_only or not forwarded,'Lineage current-only cannot drop historical flags')
    allowed = {'combined':{'test_integration.py'},'para13':{'test_review.py','verify.py'}}
    require(not args.main13_script or args.main13_script in allowed[args.main13_lineage],
            'Script does not belong to the selected accepted lineage')
    result = verify()
    if not args.main13_current_only:
        name = 'accepted-para10-main12' if args.main13_lineage == 'combined' else 'accepted-main13'
        snapshot = (args.main13_snapshot or Path(os.environ.get('RUNNER_TEMP','/tmp'))/name).resolve()
        directory = PREVIOUS if args.main13_lineage == 'combined' else P13
        current_flag = '--combined-current-only' if args.main13_lineage == 'combined' else '--current-only'
        authenticate_snapshot(args.main13_lineage,snapshot)
        command = [sys.executable,'-B',str(snapshot/directory/(args.main13_script or 'integration.py')),
                   *([current_flag] if args.main13_lineage_current_only else forwarded)]
        try:
            subprocess.run(command,cwd=snapshot,env=clean_environment(),check=True)
        finally:
            try:
                authenticate_snapshot(args.main13_lineage,snapshot)
            finally:
                verify()
        result['acceptedLineageReplay'] = args.main13_lineage
        result['acceptedLineageReplayStatus'] = 'PASS'
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
