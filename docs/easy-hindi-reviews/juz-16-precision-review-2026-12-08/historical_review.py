#!/usr/bin/env python3
"""Authenticate the live successor before replaying immutable PR151 evidence.

The historical overlay is used only for the original review and its controls.
The precision verifier and native Android suite always read the live checkout.
No network, Git repository or old Git objects are needed during verification.
"""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from para19_publication import historical_inputs as para19_historical_inputs
from para19_publication import published_digest as para19_digest

BASELINE = '7c424a436025a85fb3f4b3a94ca7425663fa7b84'
BASELINE_TREE = '9f4319cc7b06fd46f2ca426e8af9890069f39048'
ORIGINAL_REVIEW = 'ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217'
ORIGINAL_REVIEW_TREE = '48450c893acc2e68bd00051bcf890d4e70d7e08f'
PRECISION_REVIEW = '2abfa1a772c07800f036829daa195a827e11058e'
PRECISION_TREE = '477623cf2cfd5e682c6c17ff8b70d436f360d20a'
IDENTITY_NAME = 'accepted-main-7c424a-identity.json'
ARCHIVE_NAME = 'accepted-main-7c424a-overwritten.json.gz'
IDENTITY_SHA256 = 'e6bbc1159eec11bcdc370b085d934e464f8d66785edd17b39136d584fda9d5c8'
ARCHIVE_SHA256 = 'a7ba98b48d2b4328b53a41a7bd2cbdfe5a7af77d2889f2c6618ba89d4b18eb00'
PRIOR_IDENTITY_NAME = 'accepted-main-identity.json'
PRIOR_ARCHIVE_NAME = 'accepted-main-overwritten.json.gz'
PRIOR_IDENTITY_SHA256 = 'ae84f8fee8ed38721fb8eb6a97751bb1e62e4341b2758ac4aa3e0a4e3d85bf17'
PRIOR_ARCHIVE_SHA256 = '7642d6f71f3337d1f049e157c7bd756fd88c1e503929b887fc2eb448deb29585'
RETAINED_BASELINES = (
    {'label': 'original-review', 'commit': ORIGINAL_REVIEW, 'tree': ORIGINAL_REVIEW_TREE,
     'identityName': PRIOR_IDENTITY_NAME, 'archiveName': PRIOR_ARCHIVE_NAME,
     'identitySha256': PRIOR_IDENTITY_SHA256, 'archiveSha256': PRIOR_ARCHIVE_SHA256},
    {'label': 'previous-baseline', 'commit': '74f9135e608088e5083c45640a0d89f04fc62560',
     'tree': 'cc3be3b3827134b172d814ebe32cf5fedd8529d5',
     'identityName': 'accepted-main-74f9135-identity.json',
     'archiveName': 'accepted-main-74f9135-overwritten.json.gz',
     'identitySha256': '3a17fe85277743d52a816ab0d63ead7001c05fb73a70db55c853ba84310a4286',
     'archiveSha256': 'db2ca0edaaa6c449a30f4d93ef8aa2fd63c6bc66c5218c3b7e0e204536271fca'},
)
RETAINED_EVIDENCE_NAMES = tuple(entry[key] for entry in RETAINED_BASELINES
                                for key in ('identityName', 'archiveName'))
TRANSITION_SHA256 = '62673484d9341cfa6d92fc709a172878948e75bdeafa83fe77ab62dbc8a38622'
ORIGINAL_DIRECTORY = 'docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
REFS = ([f'18:{n}' for n in range(75, 111)] + [f'19:{n}' for n in range(1, 99)]
        + [f'20:{n}' for n in range(1, 136)])
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (('source-vault/easy-hindi', 'surah-'),
                                                ('data/easy-hindi', ''),
                                                ('app/src/main/assets/easy-hindi', ''))
                      for surah in (18, 19, 20))
ALLOWED_FILES = CONTENT_FILES + (
    'data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json',
    'tools/build_easy_hindi.py', NATIVE, '.github/workflows/verify-offline-content.yml',
    'tools/para16_publication.py',
)
KINDS = ('literal', 'reverse', 'note', 'clause', 'continuation', 'quotation')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def canonical_sha(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':')).encode())


def tree_sha(files):
    tree = {}
    for path, entry in files.items():
        parts = Path(path).parts
        require(not Path(path).is_absolute() and '..' not in parts, 'Unsafe baseline path')
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        require(parts[-1] not in node, 'Duplicate baseline tree path')
        node[parts[-1]] = (entry['mode'], entry['gitBlob'])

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


def authenticated_baseline(directory=HERE):
    # Every prior reconciliation snapshot remains a separate immutable receipt.
    # Advancing accepted main never rewrites or silently re-pins that evidence.
    for prior in RETAINED_BASELINES:
        label = prior['label']
        prior_raw = (directory / prior['identityName']).read_bytes()
        require(sha(prior_raw) == prior['identitySha256'], f'Immutable {label} identity changed')
        prior_identity = json.loads(prior_raw)
        require(prior_identity['baselineCommit'] == prior['commit']
                and prior_identity['baselineTree'] == prior['tree']
                and tree_sha(prior_identity['files']) == prior['tree'],
                f'{label} identity differs from its fixed Git tree')
        prior_raw = (directory / prior['archiveName']).read_bytes()
        require(sha(prior_raw) == prior['archiveSha256'], f'Immutable {label} archive changed')
        prior_archive = json.loads(gzip.decompress(prior_raw))
        require(prior_archive['baselineCommit'] == prior['commit']
                and prior_archive['baselineTree'] == prior['tree'],
                f'{label} archive ancestry differs')
    raw = (directory / IDENTITY_NAME).read_bytes()
    require(sha(raw) == IDENTITY_SHA256, 'Immutable accepted-main identity changed')
    identity = json.loads(raw)
    require(identity['baselineCommit'] == BASELINE and identity['baselineTree'] == BASELINE_TREE,
            'Wrong accepted-main ancestry')
    require(tree_sha(identity['files']) == BASELINE_TREE, 'Baseline tree does not match accepted Git tree')
    raw = (directory / ARCHIVE_NAME).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Immutable accepted-main archive changed')
    archive = json.loads(gzip.decompress(raw))
    require(archive['baselineCommit'] == BASELINE and archive['baselineTree'] == BASELINE_TREE,
            'Wrong archive ancestry')
    require(set(archive['files']) == set(ALLOWED_FILES), 'Exact historical replacement path inventory')
    restored = {}
    for path, text in archive['files'].items():
        before = base64.b64decode(text, validate=True)
        entry = identity['files'][path]
        require(sha(before) == entry['sha256'] and git_blob(before) == entry['gitBlob'],
                'Archived predecessor differs from accepted Git object: ' + path)
        restored[path] = before
    require(identity['nativeMethods'] == native_methods(restored[NATIVE].decode()),
            'Accepted native method inventory differs from its archived Git object')
    require(archive['precisionReviewCommit'] == PRECISION_REVIEW
            and archive['precisionReviewTree'] == PRECISION_TREE,
            'Wrong additional precision-review identity')
    require(archive['precisionReviewedSourceRows'] == identity['precisionReviewedSourceRows'],
            'Precision reading identities differ')
    require(archive['precisionFixturesSha256'] == identity['precisionFixturesSha256'],
            'Precision fixture identities differ')
    for kind, cases in archive['precisionFixtures'].items():
        require(canonical_sha(cases) == identity['precisionFixturesSha256'][kind],
                'Original precision fixtures changed: ' + kind)
    return identity, archive, restored


def transition():
    raw = (HERE / 'publication-transition.json').read_bytes()
    require(sha(raw) == TRANSITION_SHA256, 'Pinned successor transition changed')
    record = json.loads(raw)
    require(record['baselineCommit'] == BASELINE and record['baselineTree'] == BASELINE_TREE,
            'Wrong successor ancestry')
    require(record['identitySha256'] == IDENTITY_SHA256 and record['archiveSha256'] == ARCHIVE_SHA256,
            'Successor archive/identity binding differs')
    require(set(record['files']) == set(ALLOWED_FILES), 'Unexpected successor path exception')
    return record


def published_digest(path, expected):
    """Advance only this exact accepted-main identity, never arbitrary hashes."""
    entry = transition()['files'].get(path)
    if entry and expected == entry['beforeSha256']:
        return entry['afterSha256']
    return expected


def rows(raw, path):
    value = json.loads(raw)
    if path.startswith('app/src/main/assets/easy-hindi/'):
        return {f"{value['surah']}:{number}": row for number, row in value['verses'].items()}
    return {row['ref']: row for row in value}


def validate_scope(path, before, after):
    old, current = rows(before, path), rows(after, path)
    require(list(old) == list(current), 'Canonical row order changed: ' + path)
    require(all(ref in REFS or old[ref] == current[ref] for ref in old),
            'Outside-Para-16 content changed: ' + path)
    if path.startswith('app/src/main/assets/'):
        old_envelope, current_envelope = json.loads(before), json.loads(after)
        old_envelope.pop('verses')
        current_envelope.pop('verses')
        require(old_envelope == current_envelope, 'Runtime envelope changed: ' + path)


def native_methods(source):
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    methods = re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(', source)
    require(len(methods) == len(re.findall(r'@Test\b', source)) == len(set(methods)),
            'Every native annotation must identify a unique enabled method')
    return methods


def verify_native_methods(source, expected):
    methods = native_methods(source)
    require(expected and len(expected) == len(set(expected))
            and len(methods) == len(expected) and set(methods) == set(expected),
            f'All {len(expected)} accepted native methods must remain exactly once')
    return methods


def verify_preserved_file(path, raw, expected):
    # The SHA-256 receipt and the tree-authenticated Git object must identify
    # the same actual bytes, even if an outer receipt hash is refreshed.
    require(sha(raw) == expected['sha256'] and git_blob(raw) == expected['gitBlob'],
            'Preserved accepted-main file changed: ' + path)


def validate_live(repo=ROOT):
    """Authenticate every accepted tracked file before any historical replay."""
    repo = Path(repo)
    scope = json.loads((repo / HERE.relative_to(ROOT) / 'scope.json').read_text())
    mandatory = {str(HERE.relative_to(ROOT) / name) for name in (
        'verify.py', 'test_review_gate.py', 'historical_review.py', 'finalize_publication.py',
        IDENTITY_NAME, ARCHIVE_NAME, *RETAINED_EVIDENCE_NAMES, 'publication-transition.json',
        'literal-cases.json', 'reverse-cases.json', 'note-cases.json', 'clause-cases.json',
        'continuation-cases.json', 'continuation-segments.json', 'quotation-cases.json', 'case-lineage.json')}
    require(mandatory <= set(scope['finalFileSha256']), 'A required live review pin was dropped')
    for path, expected in scope['finalFileSha256'].items():
        require(sha((repo / path).read_bytes()) == para19_digest(path, expected),
                'Live reviewed input changed: ' + path)
    identity, archive, restored = authenticated_baseline()
    record = transition()
    para19_before = para19_historical_inputs(repo)
    expected_history = {path for path, before in identity['files'].items() if path not in ALLOWED_FILES
                        and para19_digest(path, before['sha256']) != before['sha256']}
    require(set(para19_before) == expected_history, 'Wrong Para 19 historical input inventory')
    for path, before in identity['files'].items():
        raw = (repo / path).read_bytes()
        if path in ALLOWED_FILES:
            entry = record['files'][path]
            require(entry['beforeSha256'] == before['sha256']
                    and entry['beforeGitBlob'] == before['gitBlob'],
                    'Exact accepted predecessor required: ' + path)
            require(sha(raw) == para19_digest(path, entry['afterSha256']),
                    'Live successor changed after publication: ' + path)
            if path in CONTENT_FILES:
                validate_scope(path, restored[path], raw)
        elif path in para19_before:
            verify_preserved_file(path, para19_before[path], before)
            require(sha(raw) == para19_digest(path, before['sha256']),
                    'Live Para 19 successor changed after publication: ' + path)
            restored[path] = para19_before[path]
        else:
            verify_preserved_file(path, raw, before)
    verify_native_methods((repo / NATIVE).read_text(), identity['nativeMethods'])
    return identity, archive, restored


def original_fixtures(repo=ROOT):
    identity, archive, _ = authenticated_baseline()
    original = {'main': {}, 'precision': archive['precisionFixtures']}
    for kind in KINDS:
        path = ORIGINAL_DIRECTORY + '/' + kind + '-cases.json'
        raw = (Path(repo) / path).read_bytes()
        require(sha(raw) == identity['files'][path]['sha256'], 'Original accepted-main fixture changed: ' + kind)
        original['main'][kind] = json.loads(raw)
    return original


def verify_lineage(current, lineage, repo=ROOT):
    require(lineage['baselineCommit'] == BASELINE
            and lineage['originalReviewCommit'] == ORIGINAL_REVIEW
            and lineage['additionalReviewCommit'] == PRECISION_REVIEW,
            'Lineage must name the exact accepted main and both original reviews')
    original = original_fixtures(repo)
    expected = {(source, kind, canonical_sha(case)): case
                for source, categories in original.items()
                for kind, cases in categories.items() for case in cases}
    replacements = {kind: {canonical_sha(case): case for case in cases}
                    for kind, cases in current.items()}
    seen = set()
    for entry in lineage['entries']:
        key = (entry['source'], entry['kind'], entry['originalCaseSha256'])
        require(key in expected and key not in seen, 'Unrecognized or repeated original fixture lineage')
        seen.add(key)
        require(entry['rationale'].strip() and entry['replacements'], 'Every retained/replaced fixture needs a reason')
        before = expected[key]
        for digest in entry['replacements']:
            require(digest in replacements.get(entry['kind'], {}), 'Lineage replacement is not a live fixture')
            after = replacements[entry['kind']][digest]
            require((before.get('ref'), before.get('firstRef'), before.get('lastRef'))
                    == (after.get('ref'), after.get('firstRef'), after.get('lastRef')),
                    'Fixture replacement silently changes ayah scope')
            if entry['kind'] in ('literal', 'note'):
                require(before['word'] == after['word'], 'Fixture replacement silently changes Arabic word')
    require(seen == set(expected), 'An original reviewed fixture was dropped without lineage')
    return len(seen)


def verify_readings(source, scope, repo=ROOT):
    identity, _, restored = authenticated_baseline()
    ledger_path = ORIGINAL_DIRECTORY + '/reading-ledger.json'
    ledger_raw = (Path(repo) / ledger_path).read_bytes()
    require(sha(ledger_raw) == identity['files'][ledger_path]['sha256'], 'Original accepted-main reading ledger changed')
    previous = {entry['ref']: entry['finalSourceRowSha256'] for entry in
                json.loads(ledger_raw)}
    actual_previous = {}
    for surah in (18, 19, 20):
        path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        actual_previous.update({ref: canonical_sha(row) for ref, row in rows(restored[path], path).items()
                                if ref in REFS})
    require(previous == actual_previous, 'Original accepted-main readings do not describe the accepted source')
    additional = identity['precisionReviewedSourceRows']
    accepted = {ref: canonical_sha(row) for ref, row in source.items()}
    require(list(scope['refs']) == REFS and set(accepted) == set(REFS), 'Complete current reading scope')
    require(accepted == scope['acceptedSourceRows'], 'Final row differs from accepted reading')
    reread = scope.get('reconciledReadingRows', {})
    required = {ref for ref in REFS if accepted[ref] not in (previous[ref], additional[ref])}
    require(required <= set(reread), 'A reconciled row lacks a new actual reading')
    for ref, entry in reread.items():
        require(ref in REFS and entry['finalSourceRowSha256'] == accepted[ref], 'Stale reconciled reading')
        require(entry['reader'].strip() and entry['independentReader'].strip()
                and entry['reader'] != entry['independentReader'], 'Independent reconciliation reader required')
        require(entry['notes'], 'Reconciled reading needs verse-specific notes')
    return len(required)


def replay(repo=ROOT):
    repo = Path(repo)
    identity, _, restored = validate_live(repo)
    with tempfile.TemporaryDirectory(prefix='para16-accepted-main-') as temporary:
        snapshot = Path(temporary)
        for path, entry in identity['files'].items():
            target = snapshot / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if path in restored:
                target.write_bytes(restored[path])
            elif path.endswith('.py'):
                # Keep module __file__ roots inside the historical snapshot.
                shutil.copyfile(repo / path, target)
            else:
                target.symlink_to(repo / path)
        # Identity validation precedes replay; validate again afterwards so a
        # historical process cannot conceal a mutation of the live checkout.
        for name in ('verify.py', 'test_review_gate.py'):
            command = [sys.executable, str(snapshot / ORIGINAL_DIRECTORY / name)]
            print('Historical PR151 evidence at accepted main ' + BASELINE[:7] + ': ' + name, flush=True)
            subprocess.run(command, cwd=snapshot, check=True,
                           env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        validate_live(repo)
    print('PASS: retained PR151 verifier and all original controls replayed against authenticated accepted-main bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    if args.validate_only:
        validate_live()
        print('PASS: exact live successor and immutable accepted-main inputs')
    else:
        replay()
