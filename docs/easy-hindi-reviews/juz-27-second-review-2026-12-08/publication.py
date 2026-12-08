#!/usr/bin/env python3
"""Authenticate the exact second Para 27 review without changing earlier gates.

The accepted Git tree supplies every predecessor. The separately reviewed and
pinned publication contract supplies only the permitted successors. No expected
content is calculated from the candidate during verification.
"""
from __future__ import annotations

import ast
import copy
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = '0e39094e8b8f3c1006e3576400538d4b74d915b2'
BASELINE_TREE = '45e1149da22c172c2cb18152144a42c2a1c4cb4e'
EDITION = '1.3.69'
CONTRACT = DIRECTORY + '/publication-contract.json'
# Filled only after the lead has reviewed the complete publication contract.
CONTRACT_SHA256 = 'f251f33be73c2ce61a404e0b6970d1a0eb20a3a89578beb4b6bfbcf85a587904'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
BUILDER = 'tools/build_easy_hindi.py'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
MANIFESTS = {MANIFEST, 'app/src/main/assets/easy-hindi/manifest.json'}
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = range(51, 58)
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{surah:03}.json' for surah in SURAHS}
GENERATED_PATHS = {f'{directory}/{surah:03}.json' for surah in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
TRANSITIONS = SOURCE_PATHS | GENERATED_PATHS | MANIFESTS | {NATIVE, WORKFLOW, BUILDER, PYTHON_TESTS}
SELF_FILES = {CONTRACT, DIRECTORY + '/publication.py'}
METADATA_KEYS = {'version', 'reviewStatus', 'latestAudit', 'paraTwentySevenSecondReview',
                 'priorJuzTwentyEightFollowupAudit'}
SUBSTANTIVE_REFS = set('''51:38 51:39 51:41 51:43 51:45 51:46 51:47 51:48 51:56 51:57 51:59 51:60
52:18 52:19 52:24 52:26 52:28 52:34 52:47 52:49 53:8 53:10 53:21 53:27 53:37 53:52 53:53
54:9 54:24 54:29 54:42 54:43 54:48 54:50 54:52 55:7 55:33 55:35 55:46
56:29 56:30 56:43 56:67 57:7 57:8 57:10 57:13 57:24 57:26 57:29'''.split())
EDITORIAL_REFS = {'55:37', '55:44', '55:62', '56:61', '56:83', '57:27'}
PARAGRAPH_REFS = {'54:29', '57:7', '57:8', '57:10'}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties',
               'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
               'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
               'app/src/main/assets/translations-manifest.json'}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


def git(*arguments, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *arguments])


@lru_cache(maxsize=None)
def original(path):
    return git('show', BASELINE + ':' + path)


def safe_relative(path):
    parsed = PurePosixPath(path)
    require(not parsed.is_absolute() and '..' not in parsed.parts and parsed.as_posix() == path,
            'Unsafe publication path: ' + path)


def safe_bytes(root, path, mode=None):
    safe_relative(path)
    target = Path(root) / path
    require(target.is_file() and not target.is_symlink()
            and all(not parent.is_symlink() for parent in target.parents), 'Missing or redirected input: ' + path)
    require(mode is None or ('100755' if target.stat().st_mode & 0o111 else '100644') == mode,
            'Accepted file mode changed: ' + path)
    return target.read_bytes()


def authenticate_baseline(expected_tree=BASELINE_TREE):
    require(git('rev-parse', BASELINE + '^{tree}').decode().strip() == expected_tree == BASELINE_TREE,
            'Authenticated baseline Git tree differs')
    entries = {}
    for record in git('ls-tree', '-r', '-z', BASELINE).split(b'\0'):
        if not record:
            continue
        metadata, name = record.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        path = name.decode()
        safe_relative(path)
        require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted Git entry: ' + path)
        entries[path] = (mode, digest)
    require(len(entries) == 2662, 'Accepted baseline inventory differs')
    return entries


def load_contract(root=ROOT):
    raw = safe_bytes(root, CONTRACT, '100644')
    require(sha(raw) == CONTRACT_SHA256, 'Pinned publication contract changed or is not sealed')
    contract = load_json(raw)
    require(set(contract) == {'schema', 'baselineCommit', 'baselineTree', 'edition', 'transitions',
                              'addedFiles', 'metadataUpdates', 'native', 'pythonTests'}, 'Publication contract schema differs')
    require((contract['schema'], contract['baselineCommit'], contract['baselineTree'], contract['edition']) ==
            (1, BASELINE, BASELINE_TREE, EDITION), 'Publication contract baseline or edition differs')
    require(set(contract['transitions']) == TRANSITIONS, 'Exact changed-file scope differs')
    for path, entry in contract['transitions'].items():
        require(set(entry) == {'beforeGitBlob', 'sha256'} and re.fullmatch('[0-9a-f]{40}', entry['beforeGitBlob'])
                and re.fullmatch('[0-9a-f]{64}', entry['sha256']), 'Invalid publication transition: ' + path)
    require(SELF_FILES <= set(contract['addedFiles']), 'Publication controls are absent from the inventory')
    for path, entry in contract['addedFiles'].items():
        safe_relative(path)
        require(path.startswith(DIRECTORY + '/') and set(entry) == {'mode', 'sha256'}
                and entry['mode'] == '100644', 'Unexpected new publication input: ' + path)
        require((entry['sha256'] is None if path in SELF_FILES else
                 isinstance(entry['sha256'], str) and re.fullmatch('[0-9a-f]{64}', entry['sha256'])),
                'New review file needs an exact digest: ' + path)
    require(set(contract['metadataUpdates']) == METADATA_KEYS, 'Review metadata update scope differs')
    return contract


def verify_changes(root=ROOT):
    record = load_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require((record['schema'], record['baselineCommit'], record['baselineTree']) ==
            (1, BASELINE, BASELINE_TREE), 'Changed-row evidence baseline differs')
    require(record['scope'] == {'firstRef': '51:31', 'lastRef': '57:29'}, 'Changed-row evidence scope differs')
    for key, refs in (('substantiveRefs', SUBSTANTIVE_REFS), ('editorialOnlyRefs', EDITORIAL_REFS),
                      ('mainHindiChangedRefs', PARAGRAPH_REFS)):
        require(set(record[key]) == refs and len(record[key]) == len(refs), 'Changed-row summary differs: ' + key)
    expected = {}
    for change in record['changes']:
        ref = change['ref']
        require(ref not in expected and ref in SUBSTANTIVE_REFS | EDITORIAL_REFS, 'Changed-row scope differs: ' + ref)
        require(change['classification'] == ('substantive' if ref in SUBSTANTIVE_REFS else 'editorial-only'),
                'Changed-row classification differs: ' + ref)
        require(row_hash(change['before']) == change['sourceBeforeSha256']
                and row_hash(change['after']) == change['sourceAfterSha256']
                and change['before'] != change['after'], 'Changed-row evidence digest differs: ' + ref)
        changed_fields = {key for key in set(change['before']) | set(change['after'])
                          if change['before'].get(key) != change['after'].get(key)}
        require(set(change['changedFields']) == changed_fields, 'Changed-row field inventory differs: ' + ref)
        expected[ref] = change
    require(set(expected) == SUBSTANTIVE_REFS | EDITORIAL_REFS, 'All 56 reviewed row transitions are required')
    actual, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, current = load_json(original(path)), load_json(safe_bytes(root, path))
        require([row['ref'] for row in before] == [row['ref'] for row in current], 'Source ayah inventory differs: ' + path)
        for old, new in zip(before, current):
            ref = old['ref']
            if old != new:
                require(ref in expected and old == expected[ref]['before'] and new == expected[ref]['after'],
                        'Source row differs from its reviewed transition: ' + ref)
                actual.add(ref)
                if old['fullAyahEasy'] != new['fullAyahEasy']:
                    paragraphs.add(ref)
    require(actual == set(expected) and paragraphs == PARAGRAPH_REFS, 'Exact changed rows or paragraphs differ')
    return len(actual)


def python_manifest(raw):
    tree = ast.parse(raw)
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
            require(len(keys) == len(set(keys)), 'Duplicate Python metadata key')
    assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == 'manifest']
    require(len(assignments) == 1 and isinstance(assignments[0].value, ast.Dict), 'Builder manifest shape changed')
    node = assignments[0]
    require(all(isinstance(key, ast.Constant) and isinstance(key.value, str) for key in node.value.keys),
            'Builder metadata keys must be explicit')
    values = {key.value: value for key, value in zip(node.value.keys, node.value.values)}
    node.value = ast.Constant(value='REVIEW_METADATA')
    return ast.dump(tree), values


def verify_builder(raw, updates):
    accepted_logic, accepted = python_manifest(original(BUILDER))
    current_logic, current = python_manifest(raw)
    require(current_logic == accepted_logic, 'Builder logic changed outside review metadata')
    expected = {**accepted, **{key: ast.parse(repr(value), mode='eval').body for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in current.items()} ==
            {key: ast.dump(value) for key, value in expected.items()}, 'Builder metadata differs from reviewed values')


def verify_manifest(raw, updates, root=ROOT):
    before, current = load_json(original(MANIFEST)), load_json(raw)
    expected = copy.deepcopy(before)
    expected.update(copy.deepcopy(updates))
    require(updates['version'] == EDITION and updates['priorJuzTwentyEightFollowupAudit'] == before['latestAudit'],
            'Edition or retained latest-audit receipt differs')
    old_status, new_status = before['reviewStatus'].split('; '), updates['reviewStatus'].split('; ')
    addition = 'JUZ_27_FRESH_SECOND_REVIEW_WITH_EXACT_CONTINUATIONS_AND_CHANGED_NOTE_RECHECK_COMPLETED'
    require(new_status == old_status[:-1] + [addition, old_status[-1]], 'Accepted review-status history changed')
    receipt = updates['paraTwentySevenSecondReview']
    require(tuple(receipt[key] for key in ('edition', 'firstRef', 'lastRef', 'ayahCount', 'wordCount', 'openingWordCount')) ==
            (EDITION, '51:31', '57:29', 399, 2528, 24), 'New Para 27 review receipt differs')
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest lost accepted metadata or changed outside Para 27')
    require(current['fatihaSha256'] == sha(safe_bytes(root, 'app/src/main/assets/fatiha-hindi.json'))
            and current['fatihaExportSha256'] == sha(safe_bytes(root, 'data/easy-hindi/001.json')),
            'Fatiha asset/export metadata differs')


def native_methods(raw):
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    methods, ranges = {}, []
    for match in re.finditer(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', code):
        start = code.find('{', match.end())
        require(start >= 0, 'Missing native method body')
        end, depth = start + 1, 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0 and match[1] not in methods, 'Duplicate or incomplete native method')
        methods[match[1]] = text[match.start():end]
        ranges.append((match.start(), end))
    require(len(methods) == len(re.findall(r'@Test\b', code)), 'Unrecognized native annotation')
    for start, end in reversed(ranges):
        text = text[:start] + text[end:]
    helpers = '\n'.join(line.strip() for line in text.splitlines() if line.strip())
    return methods, sha(helpers.encode())


def verify_test_inventory(before, current, helper_hash, contract, accepted_count, kind):
    require(set(contract) == {'baselineMethodCount', 'methodCount', 'additions', 'replacements', 'helpersSha256'},
            kind.capitalize() + ' transition schema differs')
    require(len(before) == contract['baselineMethodCount'] == accepted_count,
            'Accepted ' + kind + ' inventory differs')
    expected = dict(before)
    for replacement in contract['replacements']:
        require(set(replacement) == {'method', 'before', 'after', 'reason'} and replacement['reason'].strip(),
                kind.capitalize() + ' expectation transition must be explicitly documented')
        name, old, new = replacement['method'], replacement['before'], replacement['after']
        require(name in expected and old != new and expected[name].count(old) == 1,
                kind.capitalize() + ' expectation predecessor differs: ' + name)
        expected[name] = expected[name].replace(old, new, 1)
    require(not set(before) & set(contract['additions']), 'A new ' + kind + ' test replaced an accepted method')
    require(set(current) == set(expected) | set(contract['additions'])
            and len(current) == contract['methodCount'], kind.capitalize() + ' method inventory differs')
    for name, body in expected.items():
        require(current[name] == body, 'Accepted ' + kind + ' method changed: ' + name)
    for name, digest in contract['additions'].items():
        require(sha(current[name].encode()) == digest, 'Reviewed new ' + kind + ' method changed: ' + name)
    require(helper_hash == contract['helpersSha256'], 'Reviewed ' + kind + ' helpers changed')
    return len(current)


def verify_native(raw, contract):
    before, _ = native_methods(original(NATIVE))
    current, helper_hash = native_methods(raw)
    return verify_test_inventory(before, current, helper_hash, contract, 211, 'native')


def python_tests(raw):
    text = raw.decode()
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    methods, ranges = {}, []
    for cls in (node for node in tree.body if isinstance(node, ast.ClassDef)):
        for node in cls.body:
            if not isinstance(node, ast.FunctionDef) or not node.name.startswith('test_'):
                continue
            name = cls.name + '.' + node.name
            require(name not in methods, 'Duplicate Python test method: ' + name)
            start = min([node.lineno, *[item.lineno for item in node.decorator_list]]) - 1
            methods[name] = ''.join(lines[start:node.end_lineno])
            ranges.append((start, node.end_lineno))
    require(len(methods) == sum(isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
                               for node in ast.walk(tree)), 'Unrecognized Python test method')
    for start, end in sorted(ranges, reverse=True):
        del lines[start:end]
    helpers = '\n'.join(line.strip() for line in ''.join(lines).splitlines() if line.strip())
    return methods, sha(helpers.encode())


def verify_python_tests(raw, contract):
    before, _ = python_tests(original(PYTHON_TESTS))
    current, helper_hash = python_tests(raw)
    verify_test_inventory(before, current, helper_hash, contract, 87, 'Python test')
    accepted_cases, current_cases = python_test_cases(original(PYTHON_TESTS)), python_test_cases(raw)
    require(current_cases == accepted_cases and len(current_cases) == 110,
            'Accepted Python inherited test-case inventory changed')
    return len(current_cases)


def python_test_cases(raw):
    """Count concrete unittest class/method pairs, including inherited cases."""
    classes = {node.name: node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef)}

    def inherited(name, seen=()):
        require(name not in seen, 'Cyclic Python test inheritance')
        node = classes[name]
        names = {item.name for item in node.body if isinstance(item, ast.FunctionDef) and item.name.startswith('test_')}
        is_case = False
        for base in node.bases:
            if (isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name)
                    and base.value.id == 'unittest' and base.attr == 'TestCase'):
                is_case = True
            elif isinstance(base, ast.Name) and base.id in classes:
                parent_names, parent_case = inherited(base.id, seen + (name,))
                names.update(parent_names)
                is_case |= parent_case
            else:
                raise ValueError('Unrecognized Python test inheritance')
        return names, is_case

    result = set()
    for name in classes:
        names, is_case = inherited(name)
        if is_case:
            result.update(name + '.' + method for method in names)
    return result


def expected_workflow(raw):
    """The only workflow changes are new review paths and exact gate routing."""
    text = raw.decode()
    anchor = "      - 'docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters differ')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline workflow step differs')
    preparation = f'''      - name: Prepare the accepted baseline for the second Para 27 review
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
          snapshot="$RUNNER_TEMP/accepted-para27-second-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    text = text.replace(anchor, preparation + anchor)
    replacements = {
        '          python3 docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08/verify.py --current\n':
            f'          python3 {DIRECTORY}/verify_semantics.py\n'
            f'          python3 {DIRECTORY}/test_semantics.py\n'
            f'          python3 {DIRECTORY}/prior_review.py --snapshot "$RUNNER_TEMP/accepted-para27-second-baseline"\n',
        '          python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/test_integration.py\n': '',
        '          python3 docs/easy-hindi-reviews/juz-28-followup-2026-12-08/verify_integration.py\n':
            f'          python3 {DIRECTORY}/publication.py\n'
            f'          python3 {DIRECTORY}/test_publication.py\n',
    }
    for old, new in replacements.items():
        require(text.count(old) == 1, 'Accepted inherited workflow command differs: ' + old.strip())
        text = text.replace(old, new, 1)
    return text.encode()


def verify_content_manifest(raw, root=ROOT):
    before, current = load_json(original(CONTENT_MANIFEST)), load_json(raw)
    require(set(before) == set(current) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran pack metadata changed outside its generated SQLite digest')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite digest does not match the actual generated pack')


def verify_workflow(raw):
    require(raw == expected_workflow(original(WORKFLOW)),
            'Workflow changed beyond exact new paths and inherited gate routing')


def verify_file(path, raw, entries, contract, root=ROOT):
    if path == CONTENT_MANIFEST:
        verify_content_manifest(raw, root)
    elif path in TRANSITIONS:
        transition = contract['transitions'][path]
        require(entries[path][1] == transition['beforeGitBlob'] and sha(raw) == transition['sha256']
                and blob(raw) != entries[path][1], 'Exact reviewed publication transition differs: ' + path)
    else:
        require(blob(raw) == entries[path][1], 'Preserved accepted input changed: ' + path)


def verify_extra_paths(root, accepted):
    for parent, directories, files in os.walk(root, followlinks=False):
        for name in list(directories):
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            require(not path.is_symlink(), 'Redirected directory: ' + relative)
            if relative in LOCAL_DIRECTORIES:
                directories.remove(name)
        for name in files:
            path = Path(parent) / name
            relative = path.relative_to(root).as_posix()
            if relative in accepted or relative in LOCAL_FILES:
                continue
            bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
            if Path(parent).name == '__pycache__' and bytecode:
                source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(root).as_posix()
                if source in accepted:
                    continue
            raise ValueError('Unexpected publication input: ' + relative)


def verify_generated(root=ROOT):
    """Reproduce all seven affected surahs, including preserved 51:1–30."""
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as B
    canonical = B.canonical_words(Path(root))
    for surah in SURAHS:
        rows = load_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            arabic = canonical[authored['ref']]
            row = B.enrich(B.refine(copy.deepcopy(authored)), arabic)
            B.check_row(row, canonical)
            runtime['verses'][row['ref'].split(':')[1]] = {
                'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                'wordCount': len(arabic),
                'clauses': [B.runtime_clause(clause, row.get('wordMeanings', {}), arabic) for clause in row['clauses']]}
            exported.append(B.expanded(row, arabic))
        for path, data in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                           (f'data/easy-hindi/{surah:03}.json', exported)):
            require(safe_bytes(root, path) == B.encode(data), 'Generated Hindi file is stale: ' + path)


def verify(root=ROOT):
    root = Path(root).resolve()
    entries, contract = authenticate_baseline(), load_contract(root)
    require(not set(entries) & set(contract['addedFiles']), 'New review inventory overwrites an accepted file')
    for path, (mode, _) in entries.items():
        verify_file(path, safe_bytes(root, path, mode), entries, contract, root)
    for path, entry in contract['addedFiles'].items():
        raw = safe_bytes(root, path, entry['mode'])
        require(raw.strip() and (path in SELF_FILES or sha(raw) == entry['sha256']),
                'Reviewed evidence or verification input changed: ' + path)
    verify_extra_paths(root, set(entries) | set(contract['addedFiles']))
    changed = verify_changes(root)
    verify_builder(safe_bytes(root, BUILDER), contract['metadataUpdates'])
    for path in MANIFESTS:
        verify_manifest(safe_bytes(root, path), contract['metadataUpdates'], root)
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, 'app/src/main/assets/easy-hindi/manifest.json'),
            'Exported and runtime manifests differ')
    native_count = verify_native(safe_bytes(root, NATIVE), contract['native'])
    python_count = verify_python_tests(safe_bytes(root, PYTHON_TESTS), contract['pythonTests'])
    verify_workflow(safe_bytes(root, WORKFLOW))
    verify_generated(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'preservedBaselineFiles': len(entries) - len(TRANSITIONS), 'exactTransitionFiles': len(TRANSITIONS),
            'newReviewFiles': len(contract['addedFiles']), 'changedSourceRows': changed,
            'substantiveRows': 50, 'editorialOnlyRows': 6, 'changedHindiParagraphs': 4,
            'baselineNativeMethods': 211, 'nativeMethods': native_count,
            'baselinePythonTests': 110, 'pythonTests': python_count, 'edition': EDITION}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
