#!/usr/bin/env python3
"""Preserve accepted main while reviewing Para 28.

The existing Para 24 publication gate pins an entire historical checkout. Run
that unchanged gate and its controls on the authenticated original Git tree,
never on edited data and never by changing its pins. Live scope preservation,
Para 24 semantic checks, Para 28 checks and every reader/build gate are separate.
No archive or replacement copy of the inherited gate is committed here.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '34142914ab2f95f38af8b7becf1dd761d3ae3e87'
BASELINE_TREE = 'dbc0cbda316712e82eaa99a47599ab878c47e3e7'
REVIEW_DIRECTORY = HERE.relative_to(ROOT).as_posix()
OLD_REVIEW = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
LEGACY = 'docs/easy-hindi-reviews/juz-27-28-focused-audit-2026-12-06'
CONTENT = {f'{directory}/{prefix}{surah:03}.json'
           for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                     ('data/easy-hindi', ''),
                                     ('app/src/main/assets/easy-hindi', ''))
           for surah in range(58, 67)}
MANIFESTS = {'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'}
FIXTURES = {f'{LEGACY}/{kind}-cases.json' for kind in ('literal', 'reverse', 'note')}
# 64:13 now expresses the divine name and the pronominal referent with the same
# Hindi noun. Its reverse primary is the named Arabic word (w1), while w5 keeps
# its independently asserted shared forward highlight and individual word card.
REVERSE_MIGRATION = {
    'path': LEGACY + '/reverse-cases.json', 'index': 1214,
    'before': {'ref': '64:13', 'anchor': 'उसके सिवा कोई', 'text': 'उसके', 'word': 5},
    'after': {'ref': '64:13', 'anchor': 'अल्लाह के सिवा', 'text': 'अल्लाह', 'word': 1},
}
ALLOWED = CONTENT | MANIFESTS | FIXTURES | {
    NATIVE, 'tools/build_easy_hindi.py', 'tools/test_easy_hindi_validation.py',
    '.github/workflows/verify-offline-content.yml',
}
GENERATED = {
    'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
    'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
    'app/src/main/assets/translations-manifest.json',
}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties'}
HISTORICAL_COMMANDS = ('tools/build_easy_hindi.py',
                       *(f'{OLD_REVIEW}/{name}.py' for name in
                         ('verify_review', 'test_review_gate', 'publication',
                          'test_publication', 'prior_review')))


def require(value, message):
    if not value:
        raise ValueError(message)


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def git(repo, *arguments):
    return subprocess.check_output(['git', '-C', str(repo), *arguments])


def inventory(repo=ROOT):
    require(git(repo, 'rev-parse', BASELINE + '^{tree}').decode().strip() == BASELINE_TREE,
            'The accepted baseline must resolve to its fixed Git tree')
    result = {}
    for record in git(repo, 'ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, raw_path = record.split(b'\t', 1)
        mode, kind, blob = metadata.decode().split()
        relative = raw_path.decode()
        path = PurePosixPath(relative)
        require(kind == 'blob' and mode in ('100644', '100755') and not path.is_absolute()
                and '..' not in path.parts and path.as_posix() == relative,
                'Unsupported accepted Git entry: ' + relative)
        result[relative] = (mode, blob)
    require(len(result) == 2560, 'Incomplete accepted Git tree inventory')
    return result


def safe_bytes(root, relative, mode=None):
    root = Path(root)
    target = root / relative
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents),
            'Missing or redirected input: ' + relative)
    actual_mode = '100755' if target.stat().st_mode & 0o111 else '100644'
    require(mode is None or actual_mode == mode, 'Accepted file mode changed: ' + relative)
    return target.read_bytes()


def extra_inputs(root, entries, historical=False):
    extras = {}
    for parent, directories, files in os.walk(root, followlinks=False):
        prefix = Path(parent).relative_to(root).as_posix()
        for name in list(directories):
            relative = name if prefix == '.' else prefix + '/' + name
            require(not (Path(parent) / name).is_symlink(), 'Redirected directory: ' + relative)
            if not historical and relative in LOCAL_DIRECTORIES:
                directories.remove(name)
        for name in files:
            relative = name if prefix == '.' else prefix + '/' + name
            if relative in entries:
                continue
            path = Path(parent) / name
            require(not path.is_symlink(), 'Redirected extra input: ' + relative)
            bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
            if Path(parent).name == '__pycache__' and bytecode:
                source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(root).as_posix()
                if source in entries or (not historical and source.startswith(REVIEW_DIRECTORY + '/')):
                    continue
            if not historical and (relative in GENERATED or relative in LOCAL_FILES):
                continue
            require(not historical and relative.startswith(REVIEW_DIRECTORY + '/'),
                    'Unexpected input outside the Para 28 review: ' + relative)
            extras[relative] = git_blob(path.read_bytes())
    return extras


def authenticate_snapshot(snapshot, entries):
    for relative, (mode, blob) in entries.items():
        require(git_blob(safe_bytes(snapshot, relative, mode)) == blob,
                'Historical snapshot differs from its accepted Git object: ' + relative)
    extra_inputs(snapshot, entries, historical=True)


def native_bodies(raw):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    result = {}
    for match in re.finditer(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', code):
        start = code.find('{', match.end())
        require(start >= 0, 'Native method has no body')
        end, depth = start + 1, 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0 and match[1] not in result, 'Duplicate or incomplete native method')
        result[match[1]] = text[match.start():end]
    require(len(result) == len(re.findall(r'@Test\b', code)), 'Unrecognized native test annotation')
    return result


def verify_native(before, after):
    old, new = native_bodies(before), native_bodies(after)
    require(len(old) == 194, 'Accepted baseline must contain 194 native methods')
    require(set(old) <= set(new), 'An accepted native method was removed')
    require(all(new[name] == body for name, body in old.items()),
            'An accepted native method body changed')
    return len(new)


def verify_python_scope(before, after, relative):
    """Permit review metadata and the one necessary scoped owner-zero override."""
    original, current = ast.parse(before), ast.parse(after)
    if relative == 'tools/build_easy_hindi.py':
        for tree in (original, current):
            assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                           and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                           and node.targets[0].id == 'manifest']
            require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Dict),
                    'The Hindi builder must retain its single manifest literal')
            assignments[0].value = ast.Constant(value='REVIEW_METADATA')
    else:
        old_class = next(node for node in original.body if isinstance(node, ast.ClassDef)
                         and node.name == 'JuzTwentySevenAndEightGate')
        new_class = next(node for node in current.body if isinstance(node, ast.ClassDef)
                         and node.name == 'JuzTwentySevenAndEightGate')
        for node in old_class.body:
            require(sum(ast.dump(candidate) == ast.dump(node) for candidate in new_class.body) == 1,
                    'An existing Para 27–28 Python test or constant changed')
        old_class.body = new_class.body = [ast.Pass()]
    require(ast.dump(original) == ast.dump(current),
            'Python logic outside the narrowly reviewed Para 28 additions changed: ' + relative)


def verify_fixture(before, after, relative=None):
    old, new = json.loads(before), json.loads(after)
    require(len(old) == len(new), 'An inherited fixture was removed or appended')
    changed = 0
    for index, (original, current) in enumerate(zip(old, new)):
        migrated = (relative == REVERSE_MIGRATION['path'] and index == REVERSE_MIGRATION['index']
                    and original == REVERSE_MIGRATION['before'] and current == REVERSE_MIGRATION['after'])
        require((original['ref'], original['word']) == (current['ref'], current['word']) or migrated,
                'Inherited fixture identity/order changed')
        if original != current:
            require(58 <= int(original['ref'].split(':')[0]) <= 66,
                    'An inherited fixture outside Para 28 changed')
            changed += 1
    return changed


def verify_migrated_word_coverage(root):
    directory = Path(root) / REVIEW_DIRECTORY
    literal = json.loads((directory / 'literal-cases.json').read_text())
    notes = json.loads((directory / 'note-cases.json').read_text())
    require({'ref': '64:13', 'word': 5, 'pieces': [{'anchor': 'अल्लाह के सिवा', 'text': 'अल्लाह'}]} in literal,
            'The migrated reverse target must retain its independent w5 forward oracle')
    require({'ref': '64:13', 'word': 5, 'base': 'वह', 'context': 'अल्लाह',
             'noteContains': 'दोनों अरबी शब्द'} in notes,
            'The migrated reverse target must retain its independent w5 word-card oracle')


def verify_content(before, after, relative):
    old, new = json.loads(before), json.loads(after)
    if relative.startswith('app/src/main/assets/'):
        require({key: value for key, value in old.items() if key != 'verses'} ==
                {key: value for key, value in new.items() if key != 'verses'},
                'Para 28 runtime envelope changed: ' + relative)
        require(list(old['verses']) == list(new['verses']), 'Para 28 ayah inventory changed')
    else:
        require([row['ref'] for row in old] == [row['ref'] for row in new],
                'Para 28 source/export ayah inventory changed')


def verify_manifest(before, after):
    old, new = json.loads(before), json.loads(after)
    mutable = {'version', 'reviewStatus', 'surahs', 'latestAudit'}
    require(all(new.get(key) == value for key, value in old.items() if key not in mutable),
            'Accepted Hindi audit metadata changed')
    require(set(old['reviewStatus'].split('; ')) <= set(new['reviewStatus'].split('; ')),
            'An accepted review status was removed')
    require(len(old['surahs']) == len(new['surahs']), 'Manifest surah inventory changed')
    for original, current in zip(old['surahs'], new['surahs']):
        require(original['surah'] == current['surah'], 'Manifest surah order changed')
        require(original == current or 58 <= original['surah'] <= 66,
                'A manifest entry outside Para 28 changed')
    if old['latestAudit'] != new['latestAudit']:
        require(old['latestAudit'] in new.values(), 'The prior latest-audit receipt was not preserved')
    require(tuple(map(int, new['version'].split('.'))) >= tuple(map(int, old['version'].split('.'))),
            'The Hindi edition moved backwards')


def verify_generated_manifest(root, before, after):
    old, new = json.loads(before), json.loads(after)
    require(set(old) == set(new) and {key for key in old if old[key] != new[key]} == {'sqlite_sha256'},
            'Only the host-generated Quran SQLite digest may change')
    database = safe_bytes(root, 'app/src/main/assets/quran.sqlite')
    require(hashlib.sha256(database).hexdigest() == new['sqlite_sha256'],
            'The generated Quran SQLite digest is not authenticated')


def verify_live(root, snapshot, entries):
    actual, changes, fixture_updates = {}, [], {}
    for relative, (mode, blob) in entries.items():
        after = safe_bytes(root, relative, mode)
        actual[relative] = git_blob(after)
        if actual[relative] == blob:
            continue
        before = safe_bytes(snapshot, relative, mode)
        require(relative in ALLOWED or relative == CONTENT_MANIFEST,
                'Accepted input outside Para 28 changed: ' + relative)
        if relative in CONTENT:
            verify_content(before, after, relative)
        elif relative in MANIFESTS:
            verify_manifest(before, after)
        elif relative in FIXTURES:
            fixture_updates[relative] = verify_fixture(before, after, relative)
            if relative == REVERSE_MIGRATION['path']:
                cases = json.loads(after)
                if cases[REVERSE_MIGRATION['index']] == REVERSE_MIGRATION['after']:
                    verify_migrated_word_coverage(root)
        elif relative in ('tools/build_easy_hindi.py', 'tools/test_easy_hindi_validation.py'):
            verify_python_scope(before, after, relative)
        elif relative == CONTENT_MANIFEST:
            verify_generated_manifest(root, before, after)
        changes.append(relative)
    count = verify_native(safe_bytes(snapshot, NATIVE), safe_bytes(root, NATIVE))
    actual.update(extra_inputs(root, entries))
    return actual, {'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
                    'acceptedFileCount': len(entries), 'changedAcceptedPaths': changes,
                    'preservedNativeMethodBodies': 194, 'currentNativeMethods': count,
                    'updatedInheritedPara28Fixtures': fixture_updates}


def verify_historical_commands(snapshot):
    text = safe_bytes(snapshot, '.github/workflows/verify-offline-content.yml').decode()
    block = text.split("bash -euo pipefail <<'OFFLINE'\n", 1)[1].split('\n          OFFLINE', 1)[0]
    commands = re.findall(r'^\s*python3 (\S+)\s*$', block, flags=re.M)
    require(tuple(commands[:len(HISTORICAL_COMMANDS)]) == HISTORICAL_COMMANDS,
            'The original Hindi builder and all five Para 24 gates must run in order')


def run(root, snapshot, check_only=False, history_only=False):
    root, snapshot = Path(root).resolve(), Path(snapshot).resolve()
    require(root != snapshot and root not in snapshot.parents,
            'The historical snapshot must be outside the live checkout')
    entries = inventory(root)
    authenticate_snapshot(snapshot, entries)
    verify_historical_commands(snapshot)
    if history_only:
        report = {'acceptedCommit': BASELINE, 'acceptedTree': BASELINE_TREE,
                  'acceptedFileCount': len(entries)}
    else:
        before, report = verify_live(root, snapshot, entries)
    if not check_only:
        try:
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
            environment.pop('PYTHONPATH', None)
            for command in HISTORICAL_COMMANDS:
                print('HISTORICAL accepted main ' + BASELINE[:8] + ': ' + command, flush=True)
                subprocess.run([sys.executable, '-B', str(snapshot / command)], cwd=snapshot,
                               env=environment, check=True)
        finally:
            authenticate_snapshot(snapshot, entries)
            if not history_only:
                after, _ = verify_live(root, snapshot, entries)
                require(before == after, 'Live inputs changed during historical verification')
    report.update(status='PASS', historicalReplay=not check_only,
                  historicalCommands=list(HISTORICAL_COMMANDS) if not check_only else [],
                  historicalResultsAreLiveResults=False)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check-only', action='store_true',
                      help='Check the Para 28 candidate against its original main checkout')
    mode.add_argument('--history-only', action='store_true',
                      help='Replay the accepted Para 24 checks on their archived Git tree')
    args = parser.parse_args()
    run(ROOT, args.snapshot, check_only=args.check_only, history_only=args.history_only)
