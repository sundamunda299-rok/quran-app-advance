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
BASELINE = 'c01971899672866be8432a9c559a67a1c923ce9f'
BASELINE_TREE = '0eb77c78328b0bbe2a7c8294f37c6cc7335258b6'
ARCHIVE_SHA256 = '6c50318a1daefa99178c5accadf5b784490c9e73a6e9d7ff363924029031b132'
IDENTITY_SHA256 = 'fa5f0ac92607c8f2b645005bb043504a39eaaf77d7c0ae3368f2f82535bd422d'
RETAINED_EVIDENCE = {
    'baseline-ff72bb15.json.gz': '141d0e6134ed2f65e864d54d34cc1431b26a82969fa2ff02b45bc37884c9d0e5',
    'baseline-ff72bb15-identity.json': 'eb238d28db752cfef9da20336860bf1c58420ad6302461b29c2c7197ee715f59',
    'baseline-6a36f6e8.json.gz': 'd72473df2fdba09e6fbb2db93c60eb1de5ac2b5abb3c1fef7709b3dc5a9ef82c',
    'baseline-6a36f6e8-identity.json': '96ca277805e035bf02729ff2f7c0258ff2d0fd5d1f78fad014e5a74f98748b6e',
    'baseline-3550508d.json.gz': 'a21724f2f91c226467c4187182bb72cc9106598513ca01c63e9eed7eca717a35',
    'baseline-3550508d-identity.json': '716538eaf3d70196373e8b7ffbf4f4ab594d7e164b9479750ec8ae3f6fb582e6',
    'baseline-2613a2d9.json.gz': '442448789484990893f3c3dbab88f48d04fbe2b51f0a4f99ce5b62aa48ae2a7f',
    'baseline-2613a2d9-identity.json': '9d6542339646dc829f05c6c7717a384348b2d5beec41b06dc5c17e9a91b8caf2',
}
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
LOCAL_FILES = {'.git', 'local.properties', 'keystore.properties'}
LOCAL_DIRECTORIES = {'.git', '.gradle', '.idea', 'build', 'app/build', 'core/build', 'tmp',
                     'source-vault/quran-audio/active.tmp', 'source-vault/quran-audio/active.old'}
TRANSITIONS = {
    ".github/workflows/verify-offline-content.yml": [
        "df5f53c138dd090419590a3f8e1b6b6be57398a2f3db031ba4620bc01b0f08ea",
        "b1f533f89e005592af3d0667d3f9a5ff1ea0068849d9a0748ca22eae66c5525b"
    ],
    "app/src/main/assets/easy-hindi/039.json": [
        "f067384f6eaf70bf8b7731718c833e11bfba294be13b35d461d1097f9784db2c",
        "06ef7cfea894e1def60d4748f05b836a7c12fe05a681e4de3307ee22cc534f99"
    ],
    "app/src/main/assets/easy-hindi/040.json": [
        "197218ea6e63966fe03533939169482814806691f26097f0cb21f2c74937f52e",
        "439af31308586974f8ad1d14d8625209cac144c36952ffaf853437e1f630f58d"
    ],
    "app/src/main/assets/easy-hindi/041.json": [
        "0551dfcbed0b596a53528b5502593a993bf544c8f8cd4ed5208f3056c0430d45",
        "4b21777cbb0e1cd52dd2575bbb9992780458254724728e098c40b01332f72090"
    ],
    "app/src/main/assets/easy-hindi/manifest.json": [
        "51f5765fe459eafd53a755a3b1098955e3a1bbfa692f71d00f7b739399171eae",
        "cf20766f12f07c32ef74edf8a73c04a7175f9107a23fff12046e83a4a0485c25"
    ],
    "data/easy-hindi/039.json": [
        "8b05f9a17f17e95c4de2a28074da0d91c3c7dec42271b8c5a1eba4ee2e4536c4",
        "5951decc35660e75835154722b56f1c5151f1917cf434dd4598b9c4f7c076d18"
    ],
    "data/easy-hindi/040.json": [
        "a4e849dfb167810447b1b1820a0cd11a2104328b85ebaed1577e3269111f6a79",
        "7b6b5af162dd55a3a6043430fdf66895b7e56da61a93b8020f69488f192e638d"
    ],
    "data/easy-hindi/041.json": [
        "4f59a1275a99d5876810dc0d99cfd2aa99d6ea9e6999456e10bcf97486be3db8",
        "7d5893e06c63fed5324f2afb0095990d1289efbe5f4073aa82ad543c71d84027"
    ],
    "data/easy-hindi/manifest.json": [
        "51f5765fe459eafd53a755a3b1098955e3a1bbfa692f71d00f7b739399171eae",
        "cf20766f12f07c32ef74edf8a73c04a7175f9107a23fff12046e83a4a0485c25"
    ],
    "docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json": [
        "20afe55050802618d8f8fbbfc2d5cfab7685d04a7e5d4800ac867eccda0d35b6",
        "bacc560a7d4e5bb40824f4d15aa85cc68edd26c88dda8b1442183f1903e34334"
    ],
    "docs/easy-hindi-reviews/juz-23-24-review/note-cases.json": [
        "11de85fbd5e0ee65e6a45bc3a94608a0a2cbd4bc457ec4a648657a3cae6c92fe",
        "fc2e646e93a204377b85a926335f358f3b109b985d55440ae77a51e4b92849ee"
    ],
    "docs/easy-hindi-reviews/native-reader/ReaderHitTest.java": [
        "d92f4f26910657b06abafc8a7abaf0365d0b2bee2ef66139882cfecac7455cf1",
        "653600dc285693b61d9f97c43fea61192db42aaf48f087365b9c9deb9d25fb85"
    ],
    "source-vault/easy-hindi/surah-039.json": [
        "249ca82be215aeaa856cc3ef60f6a643411592f49d877be19924bf17c154835b",
        "7b0a24640244e9c730e3b7f18772bea219176dc95dfba2b1e782aff027a2fc49"
    ],
    "source-vault/easy-hindi/surah-040.json": [
        "a51189d51207c8a21ee5758637bbe823335b9dec13e028364cd77a942c1d3816",
        "218fa838f8015a036aff52c093d3ad8a292f40bf0f79a9f87540544897da7fc4"
    ],
    "source-vault/easy-hindi/surah-041.json": [
        "e47a2086b611e75d9c1e810ccd257767e80e082fb84b0407429576de2a30985d",
        "d4f38ff648eb502b395c3718ea161054a5b196cecdecb3ad3d2e0801adc15fae"
    ],
    "tools/build_easy_hindi.py": [
        "6e2ebffa83977220e6db5c8f834310cee7905e8f5d110f102e5446fa84f42397",
        "3b5e69fb77f2a00b71c06d0613f7df73dd51344ca44f43f00a5779db4237067f"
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
    require(original['version'] == '1.3.63' and current['version'] == '1.3.64',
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
    for name, expected in RETAINED_EVIDENCE.items():
        require(sha((directory / name).read_bytes()) == expected, 'Retained baseline evidence changed: ' + name)
    archive_raw = (directory / 'baseline-c0197189.json.gz').read_bytes()
    require(sha(archive_raw) == ARCHIVE_SHA256, 'Pinned baseline archive changed')
    archive = json.loads(gzip.decompress(archive_raw))
    identity_raw = (directory / 'baseline-c0197189-identity.json').read_bytes()
    require(sha(identity_raw) == IDENTITY_SHA256, 'Pinned baseline identity changed')
    identity = json.loads(identity_raw)
    require(identity['baseCommit'] == archive['baseCommit'] == BASELINE and
            identity['baseTree'] == archive['baseTree'] == BASELINE_TREE and
            identity['baselineArchiveSha256'] == ARCHIVE_SHA256, 'Wrong accepted-main commit/tree')
    require(tree_sha(identity['files']) == BASELINE_TREE,
            'Baseline identity differs from the fixed accepted Git tree')
    require(len(identity['files']) == 2392, 'Accepted-main inventory count differs')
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
    require(len(baseline_methods) == 190 and identity['baselineNativeMethods'] == baseline_methods,
            'Accepted native inventory differs from its authenticated Git object')
    current_methods = native_methods((repo / NATIVE_PATH).read_bytes())
    require(len(current_methods) == 194 and set(current_methods) == set(baseline_methods) | ADDED_METHODS,
            'All 190 accepted native methods and four named Para 24 additions must remain')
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
                      'nativeMethods': 194, 'preservedNativeMethods': 190,
                      'preservedNativeMethodBodies': 190,
                      'previousFf72BaselineEvidencePreserved': True,
                      'previous6aBaselineEvidencePreserved': True,
                      'previous355BaselineEvidencePreserved': True,
                      'previous2613BaselineEvidencePreserved': True,
                      'retainedPara24Cases': {kind: count[1] for kind, count in LEGACY_COUNTS.items()}}, indent=2))


if __name__ == '__main__':
    main()
