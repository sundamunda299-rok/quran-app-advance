#!/usr/bin/env python3
"""Authenticate the Para 24 successor of accepted main without changing old gates.

The complete predecessor inventory reconstructs a fixed Git tree. Only the
sixteen reviewed existing-file transitions below may differ. In particular,
all prior Quran reviews, their archives and their verifier code remain exact.
The new Para 24 gate and complete native suite validate the live application.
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
BASELINE = 'ff72bb15fc462d1f83ea4fdd48703e4284871b50'
BASELINE_TREE = '411b4c66e4a801d13b989202a6bd2546f3325608'
ARCHIVE_SHA256 = '141d0e6134ed2f65e864d54d34cc1431b26a82969fa2ff02b45bc37884c9d0e5'
IDENTITY_SHA256 = 'eb238d28db752cfef9da20336860bf1c58420ad6302461b29c2c7197ee715f59'
REFS = ([f'39:{n}' for n in range(32, 76)] + [f'40:{n}' for n in range(1, 86)] +
        [f'41:{n}' for n in range(1, 47)])
CONTENT_FILES = {
    f'{directory}/{prefix}{surah:03}.json'
    for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                              ('data/easy-hindi', ''),
                              ('app/src/main/assets/easy-hindi', ''))
    for surah in (39, 40, 41)
}
NATIVE_PATH = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ADDED_METHODS = {
    'paraTwentyFourReviewedLiteralSelectionsAtBothWidths',
    'paraTwentyFourIndependentReverseTargetsAtBothWidthsAndLayouts',
    'paraTwentyFourIndividualMeaningsAndNotesAtBothWidths',
    'paraTwentyFourOpeningWordsKeepIndependentIdentities',
}
LEGACY_DIRECTORY = 'docs/easy-hindi-reviews/juz-23-24-review'
LEGACY_COUNTS = {'literal': (443, 284), 'reverse': (2, 1), 'note': (83, 49)}
REVIEW_DIRECTORY = 'docs/easy-hindi-reviews/juz-24-deep-review-2026-12-08'
GENERATED_FILES = {
    'app/src/main/assets/quran.sqlite',
    'app/src/main/assets/hadith.sqlite',
    'app/src/main/assets/hadith-manifest.json',
    'app/src/main/assets/translations.sqlite',
    'app/src/main/assets/translations-manifest.json',
}
LOCAL_FILES = {'local.properties', 'keystore.properties'}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build', 'tmp',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
TRANSITIONS = {
    ".github/workflows/verify-offline-content.yml": [
        "319b5ac11fb1421dac3673d78d91e777b75138b75101e420c2e629f4545b48a4",
        "444b0e613fe144be17dcef4c63fb34cc60ce3581e83e7e554ea764d99a2a6282"
    ],
    "app/src/main/assets/easy-hindi/039.json": [
        "c65e652f2fab965f37c633717f98859858c5ae143ee2c250dfce79383ada3086",
        "8c44385d42b93b42f9157b38dcead74776f6049e6a47d87399a13edfe446e785"
    ],
    "app/src/main/assets/easy-hindi/040.json": [
        "197218ea6e63966fe03533939169482814806691f26097f0cb21f2c74937f52e",
        "439af31308586974f8ad1d14d8625209cac144c36952ffaf853437e1f630f58d"
    ],
    "app/src/main/assets/easy-hindi/041.json": [
        "7fad2bac8b52851f3d5e823dbd75c8026643bf0d4f0f5c1eae52f8dfee037466",
        "ac383da7d306f1f39d662b090b5986f828bfd82ee75fd7b6429b9a93f5918e3d"
    ],
    "app/src/main/assets/easy-hindi/manifest.json": [
        "0f14a416cc81d9219028aa67e5f61ba27a89232727abbfa195879d46115bb215",
        "2cbc90615ad670e96f677d9d1af9a958bd07e55289bd955c15d735a1ec33a852"
    ],
    "data/easy-hindi/039.json": [
        "bd88134bcde3539fbed3dd7c99864823e002e237fd1075fa9f94b92db956b977",
        "dfc7cebe4e73ef93d0a2b56d539e32563b8daa84de6949f66d1aadb7eec25745"
    ],
    "data/easy-hindi/040.json": [
        "a4e849dfb167810447b1b1820a0cd11a2104328b85ebaed1577e3269111f6a79",
        "7b6b5af162dd55a3a6043430fdf66895b7e56da61a93b8020f69488f192e638d"
    ],
    "data/easy-hindi/041.json": [
        "98f3bc335bdb6fe1d5723093a8d5746cb570b72d827eb98b4503690672c60ff7",
        "3336673bd9792e370cf6e924ff3c26a266d11103bc3985be1782f4c893608bfc"
    ],
    "data/easy-hindi/manifest.json": [
        "0f14a416cc81d9219028aa67e5f61ba27a89232727abbfa195879d46115bb215",
        "2cbc90615ad670e96f677d9d1af9a958bd07e55289bd955c15d735a1ec33a852"
    ],
    "docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json": [
        "f3b6b5a1c02e983d45450f033e0adebb0585710d25b65e0ee4542a02f6b735f6",
        "633aac04c722984c13f1c1a15d00cefb41945473518b8fdeaba89d02339188b8"
    ],
    "docs/easy-hindi-reviews/juz-23-24-review/note-cases.json": [
        "6c308e7675e9d0e8a17f65debee584cef5d6e80ca4c4e186b578bf8ba97ccd0b",
        "39305f58041f60e5a6c5cddc246e605c2c51100d27ca4dcc96f4cb2037a89b76"
    ],
    "docs/easy-hindi-reviews/native-reader/ReaderHitTest.java": [
        "f3d01d4cff5d63e65aaf3f8d72afbd8c1357e822f860dafdbf34f5b5fe4df060",
        "9417974ae1644dcafe0e1d5f1bd92f1d1f01b74de77ff1c36d72205e479fa737"
    ],
    "source-vault/easy-hindi/surah-039.json": [
        "380068f6f4792c5a26d033c780445a42bacff54df11372963e3e7ff5dd53e595",
        "d6fcc9acd0e2643da912b9895e598c799b6ea5a433cdab5f16dd5d7f2ebde175"
    ],
    "source-vault/easy-hindi/surah-040.json": [
        "a51189d51207c8a21ee5758637bbe823335b9dec13e028364cd77a942c1d3816",
        "218fa838f8015a036aff52c093d3ad8a292f40bf0f79a9f87540544897da7fc4"
    ],
    "source-vault/easy-hindi/surah-041.json": [
        "43f963d8f618be719cd4f5f0a090ad00210b7fd7baa75e55b26e13d82e5d7324",
        "2d547f8c5bbba278c21835a5e0de45769e7026c18e7c8c8d5b2d609f07d76c6f"
    ],
    "tools/build_easy_hindi.py": [
        "9c56dca64405982b79c06089d8644cf46da167b055f4f60f60f22fef9f5f33ec",
        "0cc4d297ad9bd1698d36c6fba1ee2d278b610f8b57044f5fb7f1cec8723ceac6"
    ]
}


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


def rows_by_ref(raw, path):
    data = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        require(data['format'] == 2 and data['surah'] in (39, 40, 41), 'Unexpected runtime envelope: ' + path)
        return {f"{data['surah']}:{number}": row for number, row in data['verses'].items()}
    require(isinstance(data, list), 'Expected source/export array: ' + path)
    rows = {row['ref']: row for row in data}
    require(len(rows) == len(data), 'Duplicate ayah: ' + path)
    return rows


def verify_scope(before, after, path):
    original, current = rows_by_ref(before, path), rows_by_ref(after, path)
    require(list(original) == list(current), 'Changed ayah inventory/order: ' + path)
    changed = [ref for ref in original if original[ref] != current[ref]]
    require(all(ref in REFS for ref in changed), 'Outside-Para-24 row changed: ' + path)
    if path.startswith('app/src/main/assets/'):
        old, new = json.loads(before), json.loads(after)
        old.pop('verses')
        new.pop('verses')
        require(old == new, 'Runtime envelope changed: ' + path)
    return changed


def verify_legacy_cases(before, after, kind):
    original, current = json.loads(before), json.loads(after)
    total, in_para = LEGACY_COUNTS[kind]
    require(len(original) == len(current) == total, 'Historical fixture count changed: ' + kind)
    require(sum(case['ref'] in REFS for case in original) == in_para,
            'Accepted Para 24 fixture inventory differs: ' + kind)
    for old, new in zip(original, current):
        require((old['ref'], old['word']) == (new['ref'], new['word']),
                'Historical fixture identity/order changed: ' + kind)
        require(old == new or old['ref'] in REFS, 'Historical fixture outside Para 24 changed: ' + old['ref'])


def verify_manifest(before, after):
    original, current = json.loads(before), json.loads(after)
    changed = {key for key in set(original) | set(current) if original.get(key) != current.get(key)}
    require(changed == {'version', 'reviewStatus', 'surahs', 'latestAudit',
                        'paraTwentyFourWordReview', 'priorJuzEighteenWordReviewAudit'},
            'Unexpected manifest metadata change')
    require(current['priorJuzEighteenWordReviewAudit'] == original['latestAudit'],
            'Prior Para 18 audit metadata changed')
    require(set(original['reviewStatus'].split('; ')) <= set(current['reviewStatus'].split('; ')),
            'Prior review status was dropped')
    require(original['version'] == '1.3.59' and current['version'] == '1.3.60',
            'Unexpected edition transition')
    require(len(original['surahs']) == len(current['surahs']), 'Manifest surah count changed')
    for old, new in zip(original['surahs'], current['surahs']):
        require(old['surah'] == new['surah'], 'Manifest surah order changed')
        require(old == new or old['surah'] in (39, 40, 41), 'Manifest changed another surah')
    review = current['paraTwentyFourWordReview']
    require(review['firstRef'] == '39:32' and review['lastRef'] == '41:46' and
            review['ayahCount'] == 175 and review['wordCount'] == 2520 and review['openingWordCount'] == 8,
            'Para 24 manifest scope differs')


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


def load_baseline(repo=ROOT):
    directory = Path(repo) / HERE.relative_to(ROOT)
    archive_raw = (directory / 'baseline-ff72bb15.json.gz').read_bytes()
    require(sha(archive_raw) == ARCHIVE_SHA256, 'Pinned baseline archive changed')
    archive = json.loads(gzip.decompress(archive_raw))
    identity_raw = (directory / 'baseline-ff72bb15-identity.json').read_bytes()
    require(sha(identity_raw) == IDENTITY_SHA256, 'Pinned baseline identity changed')
    identity = json.loads(identity_raw)
    require(identity['baseCommit'] == archive['baseCommit'] == BASELINE and
            identity['baseTree'] == archive['baseTree'] == BASELINE_TREE and
            identity['baselineArchiveSha256'] == ARCHIVE_SHA256, 'Wrong accepted-main commit/tree')
    require(tree_sha(identity['files']) == BASELINE_TREE,
            'Baseline identity differs from the fixed accepted Git tree')
    require(len(identity['files']) == 2286, 'Accepted-main inventory count differs')
    require(set(archive['files']) == set(TRANSITIONS) and len(TRANSITIONS) == 16,
            'Unexpected publication transition inventory')
    return identity, archive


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
            require(False, 'Unexpected new input outside Para 24 review: ' + relative)


def authenticate_publication(repo=ROOT):
    """Check live bytes and scope before any historical replay is permitted."""
    repo = Path(repo)
    identity, archive = load_baseline(repo)
    verify_new_file_inventory(repo, identity['files'])
    restored = {}
    for path, (before_hash, after_hash) in TRANSITIONS.items():
        require(path in identity['files'], 'Transition is absent from accepted main: ' + path)
        before = archive['files'][path].encode()
        after = (repo / path).read_bytes()
        entry = identity['files'][path]
        require(sha(before) == before_hash == entry['sha256'] and git_blob(before) == entry['gitBlob']
                and sha(after) == after_hash, 'Wrong exact publication transition: ' + path)
        restored[path] = before
        if path in CONTENT_FILES:
            verify_scope(before, after, path)
        if path.endswith('/easy-hindi/manifest.json'):
            verify_manifest(before, after)
    for path, entry in identity['files'].items():
        target = repo / path
        require(target.is_file() and not target.is_symlink(), 'Missing or redirected accepted-main input: ' + path)
        mode = '100755' if target.stat().st_mode & 0o111 else '100644'
        require(mode == entry['mode'], 'Accepted-main file mode changed: ' + path)
        if path not in TRANSITIONS:
            raw = target.read_bytes()
            require(sha(raw) == entry['sha256'] and git_blob(raw) == entry['gitBlob'],
                    'Preserved input changed: ' + path)
    for kind in LEGACY_COUNTS:
        path = f'{LEGACY_DIRECTORY}/{kind}-cases.json'
        before = restored.get(path, (repo / path).read_bytes())
        verify_legacy_cases(before, (repo / path).read_bytes(), kind)
    baseline_methods = native_methods(restored[NATIVE_PATH])
    require(len(baseline_methods) == 180 and identity['baselineNativeMethods'] == baseline_methods,
            'Accepted native inventory differs from its authenticated Git object')
    current_methods = native_methods((repo / NATIVE_PATH).read_bytes())
    require(len(current_methods) == 184 and set(current_methods) == set(baseline_methods) | ADDED_METHODS,
            'All 180 accepted native methods and four named Para 24 additions must remain')
    baseline_bodies = native_test_bodies(restored[NATIVE_PATH])
    current_bodies = native_test_bodies((repo / NATIVE_PATH).read_bytes())
    require(set(baseline_bodies) == set(baseline_methods) and set(current_bodies) == set(current_methods),
            'Native test body inventory differs')
    require(all(current_bodies[name] == body for name, body in baseline_bodies.items()),
            'Accepted native test method body changed')
    return identity, archive, restored


def main():
    identity, archive, restored = authenticate_publication()
    print(json.dumps({'check': 'EXACT_PARA_24_PUBLICATION', 'status': 'PASS',
                      'acceptedMainCommit': BASELINE, 'acceptedMainTree': BASELINE_TREE,
                      'authenticatedAcceptedMainFiles': len(identity['files']),
                      'reviewedExistingFileTransitions': len(restored),
                      'allOtherAcceptedFilesPreserved': True,
                      'nativeMethods': 184, 'preservedNativeMethods': 180,
                      'preservedNativeMethodBodies': 180,
                      'retainedPara24Cases': {kind: count[1] for kind, count in LEGACY_COUNTS.items()}}, indent=2))


if __name__ == '__main__':
    main()
