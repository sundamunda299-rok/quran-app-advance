#!/usr/bin/env python3
"""Authenticate exact Para 27 publication before replaying immutable prior gates.

The fixed baseline inventory reconstructs the complete accepted Git tree.
Only the enumerated 28 existing-file transitions are authorized. All previous
review code, archives, reports and unmodified fixtures remain byte-identical.
The current application is tested by the new scope gate, all Hindi/core checks
and every native reader method; old frozen review gates run on their exact tree.
"""
from __future__ import annotations
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = '34142914ab2f95f38af8b7becf1dd761d3ae3e87'
BASELINE_TREE = 'dbc0cbda316712e82eaa99a47599ab878c47e3e7'
ARCHIVE_SHA256 = '734e32caaa0ddb1b98628d16242d3f378c0be0d75a04322d82ed393caf58e4a4'
IDENTITY_SHA256 = 'c68702189e2dc8b98808b1315fdc4c5bf3e618eb32291c5071703528d596bd43'
TRANSITIONS_SHA256 = 'cf272c19e3bc891397226e8f0a733adca8148a787cc6d3c399c72a266cd7ee57'
LEGACY_RECEIPT_SHA256 = 'bcbbfa769f003cdc73f10e21ffd81bdadcb92070d4c3c9b1bd80185f515b7270'
BASELINE_FILE_COUNT = 2560
REVIEW_DIRECTORY = 'docs/easy-hindi-reviews/juz-27-deep-review-2026-12-08'
LEGACY_DIRECTORY = 'docs/easy-hindi-reviews/juz-27-28-focused-audit-2026-12-06'
NATIVE_PATH = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
REFS = ({f'51:{n}' for n in range(31, 61)} |
        {f'{s}:{n}' for s, end in ((52, 49), (53, 62), (54, 55),
                                   (55, 78), (56, 96), (57, 29)) for n in range(1, end + 1)})
CONTENT_FILES = {f'{directory}/{prefix}{surah:03}.json'
                 for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                            ('data/easy-hindi', ''),
                                            ('app/src/main/assets/easy-hindi', ''))
                 for surah in range(51, 58)}
EXPECTED_TRANSITIONS = CONTENT_FILES | {
    'app/src/main/assets/easy-hindi/manifest.json', 'data/easy-hindi/manifest.json',
    'tools/build_easy_hindi.py', '.github/workflows/verify-offline-content.yml', NATIVE_PATH,
    LEGACY_DIRECTORY + '/literal-cases.json', LEGACY_DIRECTORY + '/note-cases.json',
}
ADDED_METHODS = {
    'juzTwentySevenRereviewLiteralTargetsAtBothWidths',
    'juzTwentySevenRereviewReverseTargetsAtBothWidths',
    'juzTwentySevenRereviewWordMeaningsAtBothWidths',
    'juzTwentySevenRereviewClauseNotesAtBothWidths',
}
LEGACY_COUNTS = {'literal': (1784, 934), 'reverse': (1421, 835), 'note': (941, 530)}
GENERATED_FILES = {
    'app/src/main/assets/quran.sqlite', 'app/src/main/assets/hadith.sqlite',
    'app/src/main/assets/hadith-manifest.json', 'app/src/main/assets/translations.sqlite',
    'app/src/main/assets/translations-manifest.json',
}
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties'}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build', 'tmp',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}


def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

def tree_sha(files):
    """Compute the actual Git tree identity from modes and object identities."""
    tree = {}
    for relative, entry in files.items():
        path = PurePosixPath(relative)
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
                'Unsafe baseline path: ' + relative)
        require(entry['mode'] in ('100644', '100755'), 'Unsupported baseline mode: ' + relative)
        require(re.fullmatch(r'[0-9a-f]{40}', entry['gitBlob']), 'Invalid baseline Git blob: ' + relative)
        node = tree
        for component in path.parts[:-1]:
            node = node.setdefault(component, {})
        require(path.parts[-1] not in node, 'Duplicate baseline path: ' + relative)
        node[path.parts[-1]] = (entry['mode'], entry['gitBlob'])

    def digest(node):
        entries = []
        for name, child in node.items():
            if isinstance(child, dict):
                entries.append((name + '/', b'40000 ' + name.encode() + b'\0' + bytes.fromhex(digest(child))))
            else:
                mode, blob = child
                entries.append((name, mode.encode() + b' ' + name.encode() + b'\0' + bytes.fromhex(blob)))
        raw = b''.join(value for _, value in sorted(entries))
        return hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    return digest(tree)

def native_methods(raw):
    text = re.sub(r'/\*.*?\*/|//[^\n]*', '', raw.decode(), flags=re.S)
    methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', text)
    require(len(methods) == len(set(methods)) == len(re.findall(r'@Test\b', text)),
            'Invalid, duplicated or hidden native test inventory')
    return methods

def native_test_bodies(raw):
    """Extract complete test methods while ignoring braces in Java literals."""
    text = raw.decode()
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda match: ' ' * len(match.group()), text, flags=re.S)
    result = {}
    for match in re.finditer(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', code):
        start = code.find('{', match.end())
        require(start >= 0, 'Native test has no body: ' + match[1])
        depth = 1
        end = start + 1
        while end < len(code) and depth:
            depth += (code[end] == '{') - (code[end] == '}')
            end += 1
        require(depth == 0 and match[1] not in result, 'Invalid native test body: ' + match[1])
        result[match[1]] = text[match.start():end]
    return result

def verify_new_file_inventory(repo, baseline_files):
    """Reject new code/data outside this review; enumerate without Git or imports.

    Exemptions name actual generated artifacts and local build/cache directories.
    A new .py/.java file beside authenticated sources is never blanket ignored.
    """
    repo = Path(repo)
    for parent, directories, files in os.walk(repo, followlinks=False):
        relative_parent = Path(parent).relative_to(repo).as_posix()
        for name in list(directories):
            relative = name if relative_parent == '.' else relative_parent + '/' + name
            if relative in LOCAL_DIRECTORIES or relative == REVIEW_DIRECTORY:
                directories.remove(name)
            else:
                require(not (Path(parent) / name).is_symlink(), 'Unexpected directory redirect: ' + relative)
        for name in files:
            relative = name if relative_parent == '.' else relative_parent + '/' + name
            require(not (Path(parent) / name).is_symlink(), 'Unexpected file redirect: ' + relative)
            if relative in baseline_files or relative in GENERATED_FILES or relative in LOCAL_FILES:
                continue
            if Path(parent).name == '__pycache__':
                bytecode = re.fullmatch(r'(.+)\.(?:cpython|pypy)-\d+(?:\.opt-[12])?\.pyc', name)
                if bytecode:
                    source = (Path(parent).parent / (bytecode[1] + '.py')).relative_to(repo).as_posix()
                    if source in baseline_files:
                        continue
            # Source compilers write these exact transient siblings atomically.
            if relative.endswith('.tmp') and relative[:-4] in set(baseline_files) | GENERATED_FILES:
                continue
            # SQLite's rollback journal/WAL siblings can exist while the offline
            # builders atomically construct one of these named generated packs.
            sqlite_sidecars = {base + temporary + suffix for base in GENERATED_FILES if base.endswith('.sqlite')
                               for temporary in ('', '.tmp') for suffix in ('-journal', '-wal', '-shm')}
            if relative in sqlite_sidecars:
                continue
            require(False, 'Unexpected new input outside Para 27 review: ' + relative)


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in range(51, 58), 'Unexpected runtime envelope: ' + path)
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Expected source/export list: ' + path)
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Duplicate ayah: ' + path)
    return rows


def verify_scope(before, after, path):
    original, current = rows_by_ref(before, path), rows_by_ref(after, path)
    require(list(original) == list(current), 'Changed ayah identity/order: ' + path)
    changed = [ref for ref in original if original[ref] != current[ref]]
    require(all(ref in REFS for ref in changed), 'Outside-Para-27 row changed: ' + path)
    if path.startswith('app/src/main/assets/'):
        old, new = json.loads(before), json.loads(after)
        old.pop('verses'); new.pop('verses')
        require(old == new, 'Runtime envelope changed: ' + path)
    return changed


def verify_manifest(before, after):
    original, current = json.loads(before), json.loads(after)
    changed = {key for key in set(original) | set(current) if original.get(key) != current.get(key)}
    require(changed == {'version', 'reviewStatus', 'surahs', 'latestAudit',
                        'paraTwentySevenWordReview', 'priorJuzTwentyFourWordReviewAudit'},
            'Unexpected manifest metadata change')
    require(current['priorJuzTwentyFourWordReviewAudit'] == original['latestAudit'],
            'Prior Para 24 audit metadata changed')
    require(set(original['reviewStatus'].split('; ')) <= set(current['reviewStatus'].split('; ')),
            'Prior review status dropped')
    require(original['version'] == '1.3.64' and current['version'] == '1.3.65', 'Unexpected edition transition')
    require(len(original['surahs']) == len(current['surahs']), 'Manifest surah count changed')
    for old, new in zip(original['surahs'], current['surahs']):
        require(old['surah'] == new['surah'], 'Manifest surah order changed')
        require(old == new or old['surah'] in range(51, 58), 'Manifest changed another surah')
    review = current['paraTwentySevenWordReview']
    require(review['firstRef'] == '51:31' and review['lastRef'] == '57:29'
            and review['ayahCount'] == 399 and review['wordCount'] == 2528
            and review['openingWordCount'] == 24, 'Para 27 manifest scope differs')


def load_baseline(repo=ROOT):
    directory = Path(repo) / REVIEW_DIRECTORY
    archive_raw = (directory / 'baseline-34142914.json.gz').read_bytes()
    identity_raw = (directory / 'baseline-34142914-identity.json').read_bytes()
    transitions_raw = (directory / 'publication-transitions.json').read_bytes()
    require(sha(archive_raw) == ARCHIVE_SHA256, 'Pinned baseline archive changed')
    require(sha(identity_raw) == IDENTITY_SHA256, 'Pinned baseline identity changed')
    require(sha(transitions_raw) == TRANSITIONS_SHA256, 'Pinned publication transitions changed')
    archive = json.loads(gzip.decompress(archive_raw))
    identity, transitions = json.loads(identity_raw), json.loads(transitions_raw)
    require(archive['baseCommit'] == identity['baseCommit'] == BASELINE
            and archive['baseTree'] == identity['baseTree'] == BASELINE_TREE,
            'Wrong accepted-main commit/tree')
    require(identity['baselineArchiveSha256'] == ARCHIVE_SHA256, 'Wrong baseline archive binding')
    require(len(identity['files']) == BASELINE_FILE_COUNT and tree_sha(identity['files']) == BASELINE_TREE,
            'Baseline inventory differs from fixed accepted Git tree')
    require(set(archive['files']) == set(transitions) == EXPECTED_TRANSITIONS
            and len(transitions) == 28, 'Unexpected existing-file transition inventory')
    return identity, archive, transitions


def verify_legacy_cases(repo, restored):
    directory = Path(repo) / REVIEW_DIRECTORY
    raw = (directory / 'legacy-fixture-transitions.json').read_bytes()
    require(sha(raw) == LEGACY_RECEIPT_SHA256, 'Reviewed legacy case receipt changed')
    receipt = json.loads(raw)
    require(receipt['baseCommit'] == BASELINE and receipt['changedCases'] == 8
            and len(receipt['transitions']) == 8, 'Wrong legacy correction inventory')
    expected = {(row['file'], row['index']): row for row in receipt['transitions']}
    require(len(expected) == 8, 'Duplicated legacy case transition')
    actual = set()
    for kind, (count, other_para_count) in LEGACY_COUNTS.items():
        relative = LEGACY_DIRECTORY + '/' + kind + '-cases.json'
        after_raw = (Path(repo) / relative).read_bytes()
        before_raw = restored.get(relative, after_raw)
        original, current = json.loads(before_raw), json.loads(after_raw)
        require(len(original) == len(current) == count, 'Legacy fixture count changed: ' + kind)
        require(sum(case['ref'] not in REFS for case in original) == other_para_count,
                'Legacy Para 28 fixture inventory differs: ' + kind)
        file_receipt = receipt['files'][kind + '-cases.json']
        require(sha(before_raw) == file_receipt['beforeSha256']
                and sha(after_raw) == file_receipt['afterSha256'], 'Legacy file receipt differs: ' + kind)
        for index, (old, new) in enumerate(zip(original, current)):
            require((old['ref'], old['word']) == (new['ref'], new['word']), 'Legacy case identity/order changed')
            if old == new:
                continue
            key = (relative, index)
            require(old['ref'] in REFS and key in expected, 'Unreviewed legacy case changed')
            transition = expected[key]
            require(old == transition['before'] and new == transition['after']
                    and transition['reason'].strip(), 'Wrong exact reviewed legacy transition')
            actual.add(key)
    require(actual == set(expected), 'Missing or extra reviewed legacy transition')


def authenticate_publication(repo=ROOT):
    repo = Path(repo)
    identity, archive, transitions = load_baseline(repo)
    verify_new_file_inventory(repo, identity['files'])
    restored = {}
    changed_source_rows = set()
    for path, (before_hash, after_hash) in transitions.items():
        require(path in identity['files'], 'Transition absent from accepted main: ' + path)
        before, after = archive['files'][path].encode(), (repo / path).read_bytes()
        entry = identity['files'][path]
        require(sha(before) == before_hash == entry['sha256'] and git_blob(before) == entry['gitBlob']
                and sha(after) == after_hash, 'Wrong exact publication transition: ' + path)
        restored[path] = before
        if path in CONTENT_FILES:
            changed = verify_scope(before, after, path)
            if path.startswith('source-vault/'):
                changed_source_rows.update(changed)
        if path.endswith('/easy-hindi/manifest.json'):
            verify_manifest(before, after)
    require(len(changed_source_rows) == 122, 'The individually reviewed source-row inventory differs')
    for path, entry in identity['files'].items():
        target = repo / path
        require(target.is_file() and not target.is_symlink(), 'Missing or redirected accepted input: ' + path)
        mode = '100755' if target.stat().st_mode & 0o111 else '100644'
        require(mode == entry['mode'], 'Accepted file mode changed: ' + path)
        if path not in transitions:
            raw = target.read_bytes()
            require(sha(raw) == entry['sha256'] and git_blob(raw) == entry['gitBlob'],
                    'Preserved input changed: ' + path)
    verify_legacy_cases(repo, restored)
    baseline_native, current_native = restored[NATIVE_PATH], (repo / NATIVE_PATH).read_bytes()
    baseline_methods, current_methods = native_methods(baseline_native), native_methods(current_native)
    require(len(baseline_methods) == 194 and identity['baselineNativeMethods'] == baseline_methods,
            'Accepted native inventory differs from Git object')
    require(len(current_methods) == 198 and set(current_methods) == set(baseline_methods) | ADDED_METHODS,
            'All 194 accepted native methods and four Para 27 additions must remain')
    baseline_bodies, current_bodies = native_test_bodies(baseline_native), native_test_bodies(current_native)
    require(set(baseline_bodies) == set(baseline_methods) and set(current_bodies) == set(current_methods),
            'Native body inventory differs')
    require(all(current_bodies[name] == body for name, body in baseline_bodies.items()),
            'Accepted native test method body changed')
    return identity, archive, restored


def main():
    identity, archive, restored = authenticate_publication()
    print(json.dumps({'check': 'EXACT_PARA_27_PUBLICATION', 'status': 'PASS',
                      'acceptedMainCommit': BASELINE, 'acceptedMainTree': BASELINE_TREE,
                      'authenticatedAcceptedMainFiles': len(identity['files']),
                      'reviewedExistingFileTransitions': len(restored),
                      'changedSourceRows': 122, 'allOtherAcceptedFilesPreserved': True,
                      'nativeMethods': 198, 'preservedNativeMethodsAndBodies': 194,
                      'legacyCasesRetained': 4146, 'exactReviewedLegacyTransitions': 8,
                      'unchangedPara28Cases': 2299}, indent=2))


if __name__ == '__main__':
    main()
