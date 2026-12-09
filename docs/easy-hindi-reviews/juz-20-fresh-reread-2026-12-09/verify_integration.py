#!/usr/bin/env python3
"""Authenticate the fresh Para 20 review and replay preserved publication gates.

Live checks bind exact reviewed source successors to the accepted Git tree,
recompile all affected surahs, and check independently authored selections.
Earlier publication guards remain unchanged and run in their authenticated
accepted worktrees; the current Para 25/27 semantic cases also run on live data.
"""
from __future__ import annotations

import argparse
import ast
import copy
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIRECTORY = HERE.relative_to(ROOT).as_posix()
BASELINE = 'd11874a4b6bab6253733fcbd065a08bb7f6c1a7a'
BASELINE_TREE = 'b56a42dca93a3f3ac60b7ba1e9b666061503c608'
READING_BASELINE = '23dc4622397386c1f2b3b559bd116190f7648ad6'
READING_BASELINE_TREE = 'ea05a41690cf500a7b866c89b3c25eba6eb60b8c'
PARA25_PUBLICATION = READING_BASELINE
PARA25_PUBLICATION_TREE = READING_BASELINE_TREE
EDITION = '1.3.73'
STATUS_ADDITION = 'JUZ_20_FRESH_TWO_READINGS_AND_PRECISE_WORD_LINKS_COMPLETED'
PREVIOUS = 'docs/easy-hindi-reviews/juz-25-fresh-reread-2026-12-09'
SEMANTICS = 'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/verify.py'
HELPER = 'docs/easy-hindi-reviews/juz-27-second-review-2026-12-08/publication.py'
BUILDER = 'tools/build_easy_hindi.py'
WORKFLOW = '.github/workflows/verify-offline-content.yml'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
HISTORICAL_CASES = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
PYTHON_TESTS = 'tools/test_easy_hindi_validation.py'
MANIFEST = 'data/easy-hindi/manifest.json'
RUNTIME_MANIFEST = 'app/src/main/assets/easy-hindi/manifest.json'
CONTENT_MANIFEST = 'app/src/main/assets/content-manifest.json'
SURAHS = (27, 28, 29)
REFS = ([f'27:{n}' for n in range(56, 94)] + [f'28:{n}' for n in range(1, 89)]
        + [f'29:{n}' for n in range(1, 46)])
REF_SET = set(REFS)
SOURCE_PATHS = {f'source-vault/easy-hindi/surah-{s:03}.json' for s in SURAHS}
GENERATED_PATHS = {f'{directory}/{s:03}.json' for s in SURAHS
                   for directory in ('data/easy-hindi', 'app/src/main/assets/easy-hindi')}
MUTABLE_PATHS = SOURCE_PATHS | GENERATED_PATHS | {
    BUILDER, WORKFLOW, NATIVE, PYTHON_TESTS, MANIFEST, RUNTIME_MANIFEST, CONTENT_MANIFEST}
SELF_FILES = {'verify_integration.py', 'test_integration.py'}
NEW_NATIVE_METHODS = {
    'juzTwentyFreshRereadLiteralTargetsAtBothWidths',
    'juzTwentyFreshRereadReverseTargetsAtBothWidths',
    'juzTwentyFreshRereadWordCardsAtBothWidths',
    'juzTwentyFreshRereadSuppliedVerbsNeverSelectNeighbors',
    'juzTwentyFreshRereadOpeningWordsAtBothWidths',
}
NEUTRAL_FRAGMENTS = [
    ('27:83', 'याद करो'), ('27:87', 'याद करो'),
    ('28:62', 'याद करो'), ('28:65', 'याद करो'), ('28:74', 'याद करो'),
    ('28:76', 'याद करो,'), ('29:16', 'याद करो,'), ('29:28', 'याद करो,'),
    ('29:36', 'भेजा।'), ('29:38', 'तबाह किया।'), ('29:39', 'तबाह किया।'),
]
# Filled only after the independent reread of final proposed rows and fixtures.
# No verifier regenerates these seals from live rows, ledgers, or test output.
REVIEWED_ROWS = {
    "27:60": "d1324b494e2799425e96bdbbf72fa96594f8c15e8b1cfa6eaec4e731d770d18d",
    "27:63": "66a804f42d71c3f655cb7d761b89f8d9bdd466bf69ec7c35c5b82b4adc023beb",
    "27:67": "0b2bc143b70181e4c7fe011554579956bfb52b58a69f494a4994251529cdaee1",
    "27:68": "bb12184136e28087e8ff277eb9941dd8846ac2551db7e1d0935ce2092b02287b",
    "27:74": "cc9e79d0b173963a10b64745cf8d24c501db6d1828c4b6423e604d4a823a241f",
    "27:75": "8c95cadf7f749e80677bae21f69408b591d463811acccbe98a731b9134cd909c",
    "27:76": "570805dd813b5bb8661211b59f03b9328f0ebb40a3cb3e32e415f517c2b71e0a",
    "27:83": "237ce555e5fb53f3fd0a1b59ca9ac051be07222a3bdef9114150f1a17ebd8af2",
    "27:84": "0558df24757e0ad20c4100010586bda527468b071066f1dddfe946b46eef5993",
    "27:86": "630ef91a9b015669c933a1cbbb1a961f642c531728d747a2c95e148d981f13b1",
    "27:87": "bddda605a914062376296c9f9e9f8801fd56c1d11aa989a8bb8183d5b3838c06",
    "27:88": "30661f7b322b2cbdcf966c09abcef2119655b533f3f37e74b7ab6320e81906ec",
    "28:3": "56a739f63a35f39e38dc0842fddeb0e34bc1ad6a58fff342659a44ab66d91bae",
    "28:6": "94f3f36c8d178c4b48f7c72442a9c20d9fbc4f2cd80286cb749244b01bee2946",
    "28:8": "0eb9b17fcc7fa9d09a6d24ca6657f51e57d4690ec05fc24f31df66fa5f577c5a",
    "28:9": "3b31d00fa2e50cafa6617ac64911c79c37fdebc6dc96e5f505afb9d871b47427",
    "28:10": "c17f3e664f556d64b469bd9b2523e77ce1d87d25d518a8b36744149dd186c03c",
    "28:12": "09d611601811f28c56c9d846a640b2b5c033e6690537c3fa88a07ed2aabf2d66",
    "28:16": "82c0963f48b9e1cf5ed51f256347bb6e9aa457742fb4e42c798b7943a8e56aeb",
    "28:21": "67a6d8eb1324c2118a77f5afa95a7e30e07666dad5fff46298028847a2a3edc1",
    "28:23": "2f085402d4c01257f288df2bb81c04a421a03d410996cf0c464053646696a4d5",
    "28:24": "7442c928b1e6c557aa654a871ebd0db053d975d38993fc1f36fc7c269479bac6",
    "28:29": "4a1df91d51f84ee248707f2332a3127a64bad003a0a0aa68ad5b34094e6e5734",
    "28:30": "28b91ba51886a534061102ea784665d7ea5fec7efe8ab36b88bba74c390e0bf3",
    "28:32": "3c26f184d30ce5de78313e0cd31a84ac197f5d6b8d81d3fb80b42af4dd2a7ee3",
    "28:33": "54840f696b1b1025e056d2a24a925261263fd8d6fc65285559a8bb4765f8dc64",
    "28:43": "4072b249d7d413d32643939f52c599f3e14b5b4d5b15cc927a6719fcce7858bd",
    "28:45": "866a0887203cf3cc0cf15633a7e9b7bab833cbe83e7b89b6767778a058a6042c",
    "28:48": "f21472cb4284254be851147de5f0a44ff6b7a17138218f807b7ebff921fcafdf",
    "28:49": "b4a8b2f0233f0fb2d04956443ee556b7dc410569003ba6bbd438a73057b861a6",
    "28:52": "22ffd973a36932c3a1275d6bba94fbc1cb087dc235a9e06849576d007696a51b",
    "28:53": "77353a40301362c48e8e2c5fc5caa88de745ca46b8139a3e01a2071901978c76",
    "28:58": "04dd0cac05f7a04995209e492642007f7b82d8a150d18a806869522022be33ad",
    "28:59": "131f51302af06f8accd2dfdc64ac22ca655a01e093ef015e06d565ec1287637a",
    "28:62": "b87e132890aa9ee7867c0e1146d8c6d866b8a53b05b7234d9cc62455fa7a0333",
    "28:63": "a243dd7ca17511a699237f63e970a66dfdd3c5dd896ea0767bf3ad2f0591713a",
    "28:64": "505316920eec06194d9fecf16c93d91c0c5c95d6cdbf4b1bbb125e200f3f71d0",
    "28:65": "bd4a16b9659baf1d341df3dac703ee1aa0ad4c59123d20c70e2231cd7d78f36e",
    "28:73": "85293f25422faf571d06359e1b22d47f5ba84c93b71fd7224780a9d0e8b3aca8",
    "28:74": "11fd61ccdcd96ffb1541d1e0db9f6e9d195a71c7b46382eec4e012c047ce6b3d",
    "28:76": "86c480f6c166872f24130870443e4cc304b862d35bc38ddae49cec3498cd9250",
    "28:78": "8cdbd9803f948840dce36280b6c3f4b1b388a9be97b80fa6027d3ce07bcf3bc0",
    "28:79": "2952a885f505deae8db0faf85284093edeb4754a3e3179b5471f9031268f3aff",
    "28:80": "e191835797d26b31b93018d10be8fa2c69ba0c56cbb334c5ed7eef42265479ef",
    "28:82": "4479653b08bb2f00905f47d50303e435ab625beb6028dfea6fe6390628d14df1",
    "28:83": "154665150f737d02b874fd2f7c2568593aa5dec0da43cc21ac4905a2d5feee07",
    "28:87": "6e79e718a0547436b3892c59ac8eade4529d95224ed307665965bd268f3e3e04",
    "29:6": "0190589ef29a26ff3f30ffdaba08065375ccfccbc9486f9ac29a5ca4be415b4c",
    "29:8": "d6efa42c5d9eae8d3fdbf179a1671f40e1ba6d6fd1f5c6ec4e740d987bf6fa43",
    "29:10": "b485cc194537c5c4c9d9b87acb87278d2bf005813ca891e003778de763923f94",
    "29:11": "4b9c50fa169237ba003108d8f36ccc138cbd47652fff5cc3d227d898cfa35597",
    "29:16": "55a3195b2bf2df8c5a6ce697abaacf096d208eb2059ce82627aba136d4f6a692",
    "29:18": "f9b169b92f423d2da0cc40ce5feb78a3808a35f9e48d6612f92188a1dc9c5bce",
    "29:23": "10e9c56b44b4364bfd887397505114b0e803080e331b0dc5907dfb358c0376fe",
    "29:24": "e6bab58b92a413e30cb0668081ea593f28d907b21bbc4153edca1cc154c2cf0f",
    "29:26": "c8fa59ac49dbe6b5fef776d0bfd7121cee5fe8977bae9e6252ca0da31143fe4b",
    "29:28": "a1ece0b2372eba5c445efa9f3acc2fd0546521b38fbcc50d5a4c6fabdf56f9e5",
    "29:33": "4a105270d91b26c67c74e37b856ce520f83775715b5a63f4cb11f53a103cefe5",
    "29:38": "9d98e373d1e55d76a51344844f09bbbe5220f623b576262bc380fff6a6aeaaae",
    "29:39": "76394fd4ead01382656f7e6a6676a9cf46ba9606a232288da8a9b8c31dfadbe1",
    "29:40": "ef480b2ccb4d637259b4b73682521f90f18e27873917b3b9828d8c898c169512",
    "29:43": "cda6ac46bf00ae75640fd9ef0474110f5bf4b8edcaf2e12d2ad3a0d53dfb833e",
    "29:44": "05372f5607af6996de8830317cdaea451ef4dcee15e6e99a10046bf2ae1b1334"
}
MAIN_HINDI_REFS = {'28:21', '29:8', '28:73', '27:88', '29:44', '29:18', '29:33'}
EVIDENCE_SHA256 = {
    "README.md": "c8e5099c31711c369053f3ad6b5039c3a2764cf31912a3a022129e96d36dc4e9",
    "changes.json": "e9f897dae56de64bbb0c36914c201b17203370c8d624d8c0fd6c40f921f51972",
    "final-cross-review.json": "f48b5e8920e1509187f627300c3d7086190be64b64ab50e85f8ba49dc19aa2d5",
    "latest-audit.json": "59c78445973795196edc2457770eccb223aaf4a70ba5c21e7769ceceaf201cd2",
    "native-card-cases.json": "5b00c874fed61dde1dca74e7218fd9a6913959bfd6b05740b9618972773fd9f7",
    "native-fixture-transitions.json": "782be90da951e6cf9525826c10be4dece11d9428122e7a13ae30059cf140a5ab",
    "native-literal-cases.json": "2b6cedc2b1a737567e108f85d9a9b9e6a77aaef44925aa32b1cdfc491a5381f2",
    "native-neutral-cases.json": "6e0d6cff9345a46c573bf30ca26e2a2615ba3f5248460bf3efc81d53a5b117eb",
    "native-reverse-cases.json": "ac9cf328a939e6f2b035e447b792d90a3ae8589da9a16983158fd6335b1a7861",
    "reading-ankabut.json": "6069467855c2ec66b46aeda249d817deba6d09a5d4be1cb8b62c762c5d509012",
    "reading-naml.json": "3536e84099618bb149de6af1a38ec622496bee92b34ad568659b81b52c67c71d",
    "reading-qasas.json": "4fa014b8d432733e91fcaf7835ce35785b80a07cadad3277c4441ab1a90fb41e",
    "reading-root.json": "23b32ad1e5e33935a6ce37c9d781a0aab3f4a3fe3c0280e3b4d34d3a389b0e94",
    "sources.json": "ae483d9a43847ba4293a1fcf9f53280c4dda0d5f2a5a7d555fef2685a3676ae0",
    "test-input-transitions.json": "85f3fcfa2251822245af9f2c410f6e1d74826add6b06b85dd2c740fd648871d7",
    "word-card-transitions.json": "d39621d4592026ae79a9bf0125a8a5bab47f094de85efad418d95640f9161670"
}
NATIVE_SHA256 = '6a0c93db6df7a244087199efc671a064f1194bd23852b8d41ca5f6ed83e81ded'
PYTHON_TESTS_SHA256 = 'b4e49b53a480fecb2f6a738e8379390a99b886885eab311607456fecd2c226f1'


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def row_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def git(*args, root=ROOT):
    return subprocess.check_output(['git', '-C', str(root), *args])


@lru_cache(maxsize=None)
def original(path, commit=BASELINE):
    return git('show', commit + ':' + path)


def safe_bytes(root, relative, mode=None):
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
            'Unsafe review path: ' + relative)
    current = Path(root)
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), 'Redirected review input: ' + relative)
    require(current.is_file(), 'Missing review input: ' + relative)
    if mode is not None:
        actual = '100755' if current.stat().st_mode & 0o111 else '100644'
        require(actual == mode, 'Review input mode differs: ' + relative)
    return current.read_bytes()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def baseline_entries(commit=BASELINE, expected_tree=BASELINE_TREE):
    require(git('rev-parse', commit + '^{tree}').decode().strip() == expected_tree,
            'Accepted-main tree differs')
    entries = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if not entry:
            continue
        metadata, path = entry.split(b'\t', 1)
        mode, kind, digest = metadata.decode().split()
        require(kind == 'blob' and mode in ('100644', '100755'), 'Unsupported accepted-main entry')
        require(path.decode() not in entries, 'Duplicate accepted-main path')
        entries[path.decode()] = (mode, digest)
    return entries


def content_manifest(raw, root, baseline=BASELINE):
    before, current = read_json(original(CONTENT_MANIFEST, baseline)), read_json(raw)
    require(set(before) == set(current) and
            {key for key in before if before[key] != current[key]} <= {'sqlite_sha256'},
            'Quran pack changed beyond host SQLite serialization')
    database = Path(root) / 'app/src/main/assets/quran.sqlite'
    if raw != original(CONTENT_MANIFEST, baseline) or database.exists():
        require(current['sqlite_sha256'] == sha(safe_bytes(root, 'app/src/main/assets/quran.sqlite')),
                'Quran SQLite hash does not match its generated pack')


def preserved_helper(root, entries):
    require(blob(safe_bytes(root, HELPER, entries[HELPER][0])) == entries[HELPER][1],
            'Accepted publication utilities changed')
    return module('para20_preserved_publication_utilities', Path(root) / HELPER)


def preserve_files(entries, root=ROOT):
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(root, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, root)
        elif path not in MUTABLE_PATHS:
            require(blob(raw) == digest, 'Unreviewed accepted file change: ' + path)
    new_files = set()
    for path in (Path(root) / DIRECTORY).rglob('*'):
        require(not path.is_symlink(), 'Redirected new review evidence')
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(root).as_posix()
            safe_bytes(root, relative, '100644')
            new_files.add(relative)
    expected_new = {DIRECTORY + '/' + name for name in set(EVIDENCE_SHA256) | SELF_FILES}
    require(new_files == expected_new, 'Unsealed or missing new review file')
    helper = preserved_helper(root, entries)
    helper.verify_extra_paths(root, set(entries) | new_files)
    return helper, len(entries) - len(MUTABLE_PATHS)


def check_source_transition(before, after, ledger):
    require([r['ref'] for r in before] == [r['ref'] for r in after],
            'Canonical source row inventory changed')
    changed = set()
    for old, new in zip(before, after):
        ref = old['ref']
        if old == new:
            continue
        require(ref in REF_SET and ref in REVIEWED_ROWS and ref in ledger,
                'Unreviewed source ayah change: ' + ref)
        require(row_hash(new) == REVIEWED_ROWS[ref], 'Independently reviewed successor differs: ' + ref)
        item = ledger[ref]
        reasons = item.get('reasons')
        require(item['ref'] == ref and item['before'] == old and item['after'] == new
                and isinstance(reasons, list) and reasons
                and all(isinstance(reason, str) and reason.strip() for reason in reasons),
                'Exact explained source transition differs: ' + ref)
        changed.add(ref)
    return changed


def verify_changes(root=ROOT):
    require(REVIEWED_ROWS and set(REVIEWED_ROWS) <= REF_SET, 'Final reviewed successor seals are missing')
    ledger = read_json(safe_bytes(root, DIRECTORY + '/changes.json'))
    require((ledger['baselineCommit'], ledger['baselineTree']) == (BASELINE, BASELINE_TREE)
            and ledger['readingBaselineCommit'] == READING_BASELINE
            and ledger['scope'] == {'firstRef': '27:56', 'lastRef': '29:45'},
            'Para 20 change receipt has the wrong baseline/scope')
    changes = {item['ref']: item for item in ledger['changes']}
    require(len(changes) == len(ledger['changes']) and set(changes) == set(REVIEWED_ROWS),
            'Exactly the independently reviewed source changes are required')
    actual, paragraphs = set(), set()
    for path in sorted(SOURCE_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        actual |= check_source_transition(before, after, changes)
        paragraphs.update(old['ref'] for old, new in zip(before, after)
                          if old['fullAyahEasy'] != new['fullAyahEasy'])
    require(actual == set(REVIEWED_ROWS) and paragraphs == MAIN_HINDI_REFS,
            'Changed source rows or main Hindi paragraphs differ')
    for path in sorted(GENERATED_PATHS):
        before, after = read_json(original(path)), read_json(safe_bytes(root, path))
        if path.startswith('app/'):
            require(set(after) == set(before) and after['format'] == before['format']
                    and after['surah'] == before['surah'], 'Runtime pack shape changed')
            old_rows, new_rows = before['verses'], after['verses']
            prefix = str(before['surah']) + ':'
        else:
            old_rows, new_rows = ({row['ref']: row for row in rows} for rows in (before, after))
            require(len(old_rows) == len(before) and len(new_rows) == len(after), 'Duplicate expanded ayah')
            prefix = ''
        require(list(old_rows) == list(new_rows), 'Generated ayah inventory changed: ' + path)
        for ref in old_rows:
            if prefix + ref not in actual:
                require(old_rows[ref] == new_rows[ref], 'Unreviewed generated ayah changed: ' + prefix + ref)
    return actual, paragraphs


def verify_evidence(root=ROOT):
    required = {'changes.json', 'latest-audit.json', 'native-literal-cases.json',
                'native-reverse-cases.json', 'native-card-cases.json', 'native-neutral-cases.json',
                'native-fixture-transitions.json',
                'test-input-transitions.json', 'word-card-transitions.json',
                'final-cross-review.json', 'reading-root.json', 'reading-naml.json',
                'reading-qasas.json', 'reading-ankabut.json', 'sources.json', 'README.md'}
    require(required <= set(EVIDENCE_SHA256), 'Final independent evidence seals are missing')
    for name, digest in EVIDENCE_SHA256.items():
        require(len(digest) == 64 and sha(safe_bytes(root, DIRECTORY + '/' + name)) == digest,
                'Independently reviewed evidence changed: ' + name)


def verify_metadata(helper, root=ROOT):
    before, current = read_json(original(MANIFEST)), read_json(safe_bytes(root, MANIFEST))
    status = before['reviewStatus'].split('; ')
    require(status[-1] == 'HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED', 'Accepted provenance marker changed')
    updates = {'version': EDITION,
               'reviewStatus': '; '.join(status[:-1] + [STATUS_ADDITION, status[-1]]),
               'priorJuzTwentyNineSecondReadingAudit': before['latestAudit'],
               'latestAudit': read_json(safe_bytes(root, DIRECTORY + '/latest-audit.json'))}
    expected = copy.deepcopy(before)
    expected.update(updates)
    for entry in expected['surahs']:
        if entry['surah'] in SURAHS:
            entry['sha256'] = sha(safe_bytes(root, f'app/src/main/assets/easy-hindi/{entry["surah"]:03}.json'))
            entry['sourceSha256'] = sha(safe_bytes(root, f'source-vault/easy-hindi/surah-{entry["surah"]:03}.json'))
    require(current == expected, 'Manifest history or unaffected surah metadata changed')
    require(safe_bytes(root, MANIFEST) == safe_bytes(root, RUNTIME_MANIFEST), 'Published manifests differ')
    old_logic, old_values = helper.python_manifest(original(BUILDER))
    new_logic, new_values = helper.python_manifest(safe_bytes(root, BUILDER))
    require(new_logic == old_logic, 'Builder executable logic changed')
    expected_values = {**old_values, **{key: ast.parse(repr(value), mode='eval').body
                                     for key, value in updates.items()}}
    require({key: ast.dump(value) for key, value in new_values.items()} ==
            {key: ast.dump(value) for key, value in expected_values.items()},
            'Builder metadata differs from its receipt')


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def runs(text):
    return sum(yes for yes, _ in itertools.groupby(text, lexical))


def verify_compilation(root=ROOT):
    sys.path.insert(0, str(Path(root) / 'tools'))
    import build_easy_hindi as builder
    canonical = builder.canonical_words(Path(root))
    layers = {name: {} for name in ('source', 'runtime', 'expanded')}
    for surah in SURAHS:
        rows = read_json(safe_bytes(root, f'source-vault/easy-hindi/surah-{surah:03}.json'))
        runtime, exported = {'format': 2, 'surah': surah, 'verses': {}}, []
        for authored in rows:
            ref = authored['ref']
            arabic = canonical[ref]
            builder.check_row(authored, canonical)
            row = builder.enrich(builder.refine(copy.deepcopy(authored)), arabic)
            builder.check_row(row, canonical)
            compiled = {'fullAyahEasy': row['fullAyahEasy'], 'teacherSummary': row['teacherSummary'],
                        'wordCount': len(arabic),
                        'clauses': [builder.runtime_clause(c, row.get('wordMeanings', {}), arabic)
                                    for c in row['clauses']]}
            export = builder.expanded(row, arabic)
            builder.check_row(export, canonical)
            runtime['verses'][ref.split(':')[1]] = compiled
            exported.append(export)
            if ref in REF_SET:
                for name, value in (('source', authored), ('runtime', compiled), ('expanded', export)):
                    require(ref not in layers[name], 'Duplicate Para 20 ayah')
                    layers[name][ref] = value
        for path, value in ((f'app/src/main/assets/easy-hindi/{surah:03}.json', runtime),
                            (f'data/easy-hindi/{surah:03}.json', exported)):
            require(safe_bytes(root, path) == builder.encode(value), 'Stale generated content: ' + path)
    require(all(list(rows) == REFS for rows in layers.values()), 'Complete 171-ayah order is required')
    return layers, verify_runtime_inventory(layers, canonical)


def verify_runtime_inventory(layers, canonical):
    words = clauses = fragments = local_runs = neutral_runs = 0
    neutral = []
    for ref, row in layers['runtime'].items():
        visible, covered = set(), []
        for clause in row['clauses']:
            clauses += 1
            for part in clause['hindi']:
                meaningful = runs(part[1])
                fragments += 1
                if part[0]:
                    local_runs += meaningful
                    if meaningful:
                        visible.update([part[0]] + (part[2] if len(part) == 3 else []))
                elif meaningful:
                    require(len(part) == 2, 'Unexpected previous-ayah target in Para 20: ' + ref)
                    require('अलग अरबी शब्द' in clause['note'], 'Supplied text lacks its visible explanation: ' + ref)
                    neutral.append((ref, part[1].strip()))
                    neutral_runs += meaningful
            for first, last, context, note, base in clause['links']:
                require(first == last and all(isinstance(value, str) and value.strip()
                                             for value in (context, note, base)),
                        'Every canonical word needs its individual complete card: ' + ref)
                covered.append(first)
        require(covered == list(range(1, len(canonical[ref]) + 1)) and visible == set(covered),
                'Missing, grouped, duplicate, or invisible canonical word: ' + ref)
        words += len(covered)
    require(words == 2554 and neutral == NEUTRAL_FRAGMENTS,
            'Canonical word or exact supplied-text inventory differs')
    return {'ayahs': len(REFS), 'bodyWords': words, 'openingWords': 8,
            'authoredClauses': sum(len(row['clauses']) for row in layers['source'].values()),
            'clauses': clauses, 'hindiFragments': fragments, 'localHindiLexicalTargets': local_runs,
            'neutralHindiLexicalTargets': neutral_runs, 'neutralHindiFragments': len(neutral)}


def verify_semantic_fixtures(layers, root=ROOT):
    checks = module('para20_exact_semantic_utilities', Path(root) / SEMANTICS)
    cards = {(ref, link[0]): link for ref, row in layers['runtime'].items()
             for clause in row['clauses'] for link in clause['links']}
    coverage, card_keys, total = {}, set(), 0
    for kind in ('literal', 'reverse', 'card'):
        cases = read_json(safe_bytes(root, DIRECTORY + f'/native-{kind}-cases.json'))
        require(isinstance(cases, list) and cases, 'Missing independent semantic cases')
        coverage[kind] = {case['ref'] for case in cases}
        require(coverage[kind] <= set(REVIEWED_ROWS), 'New semantic fixture left changed scope')
        for case in cases:
            total += 1
            require(type(case['word']) is int and (case['ref'], case['word']) in cards,
                    'Unknown semantic Arabic target')
            if kind in ('literal', 'reverse'):
                check = checks.verify_literal if kind == 'literal' else checks.verify_reverse
                for layer in ('source', 'runtime'):
                    check(layers[layer][case['ref']], case)
            else:
                key = case['ref'], case['word']
                card = cards[key]
                needles = case['noteContains']
                needles = [needles] if isinstance(needles, str) else needles
                require((case['base'], case['context']) == (card[4], card[2]) and needles
                        and all(isinstance(needle, str) and needle and needle in card[3] for needle in needles),
                        'Independent word card expectation differs: ' + str(key))
                card_keys.add(key)
    require(coverage['literal'] == coverage['reverse'] == set(REVIEWED_ROWS),
            'Each changed ayah needs independent forward and reverse cases')
    old_cards = {}
    for surah in SURAHS:
        for row in read_json(original(f'data/easy-hindi/{surah:03}.json')):
            if row['ref'] in REF_SET:
                for clause in row['clauses']:
                    for word in clause['arTokens']:
                        old_cards[row['ref'], int(word['id'][1:])] = tuple(
                            word[field] for field in ('baseMeaning', 'contextMeaning', 'teacherNote'))
    changed = {key for key, before in old_cards.items()
               if before != (cards[key][4], cards[key][2], cards[key][3])}
    require(changed <= card_keys, 'A changed card lacks independent base/context/note expectations')
    transition_receipt = read_json(safe_bytes(root, DIRECTORY + '/word-card-transitions.json'))
    require(transition_receipt['baselineCommit'] == BASELINE
            and transition_receipt['readingBaselineCommit'] == READING_BASELINE,
            'Word card receipt preservation or reading baseline differs')
    transitions = transition_receipt['changes']
    require(len(transitions) == len(changed)
            and {(item['ref'], item['word']) for item in transitions} == changed,
            'Exact effective word card transition inventory differs')
    fields = ('baseMeaning', 'contextMeaning', 'teacherNote')
    for item in transitions:
        key = item['ref'], item['word']
        before = dict(zip(fields, old_cards[key]))
        after = dict(zip(fields, (cards[key][4], cards[key][2], cards[key][3])))
        require(item['before'] == before and item['after'] == after
                and item['changedFields'] == [field for field in fields if before[field] != after[field]],
                'Exact effective word card transition differs: ' + str(key))
    return {'newSemanticCases': total, 'changedWordCards': len(changed),
            'changedStandaloneBaseMeanings': sum(old_cards[key][0] != cards[key][4] for key in changed)}


def verify_neutral_fixtures(layers, root=ROOT):
    cases = read_json(safe_bytes(root, DIRECTORY + '/native-neutral-cases.json'))
    require([(case['ref'], case['sourceFragment']) for case in cases] == NEUTRAL_FRAGMENTS,
            'Independent neutral fixture inventory differs')
    checks = module('para20_neutral_semantic_utilities', Path(root) / SEMANTICS)
    for case in cases:
        row = layers['runtime'][case['ref']]
        clauses = [clause for clause in row['clauses']
                   if (clause['links'][0][0], clause['links'][-1][1])
                   == (case['startWord'], case['endWord'])]
        require(len(clauses) == 1, 'Neutral fixture clause identity differs')
        clause = clauses[0]
        require(case['noteContains'] == 'अलग अरबी शब्द' and case['noteContains'] in clause['note']
                and case['anchor'] in ''.join(part[1] for part in clause['hindi'])
                and len(case['seedWords']) == len(set(case['seedWords'])) == 2
                and all(type(word) is int and case['startWord'] <= word <= case['endWord']
                        for word in case['seedWords']),
                'Neutral fixture lost its exact visible explanation or neighboring state seeds')
        require(''.join(c for c in case['text'] if lexical(c)) ==
                ''.join(c for c in case['sourceFragment'] if lexical(c)),
                'Neutral fixture omits a supplied lexical target')
        first, last = checks.locate(row['fullAyahEasy'], case['anchor'], case['text'])
        found = 0
        for left, right, primary, owners, part in checks.owned_ranges(row):
            for index in range(max(first, left), min(last, right)):
                if not lexical(row['fullAyahEasy'][index]):
                    continue
                require(not primary and not owners and len(part) == 2 and part[0] == 0
                        and part[1].strip() == case['sourceFragment'],
                        'Supplied Hindi fixture selects a local or continued Arabic word')
                found += 1
        require(found > 0, 'Neutral fixture has no lexical content')
    return len(cases)


def verify_reading_coverage(layers, root=ROOT):
    records = []
    configurations = [('reading-naml.json', 'verses', 'wordCount', REFS[:38]),
                      ('reading-qasas.json', 'entries', 'body_word_count', REFS[38:126]),
                      ('reading-ankabut.json', 'coveredAyahs', 'arabicWords', REFS[126:])]
    for filename, key, word_key, refs in configurations:
        receipt = read_json(safe_bytes(root, DIRECTORY + '/' + filename))
        rows = receipt[key]
        require([row['ref'] for row in rows] == refs, 'Independent per-ayah reading inventory differs')
        require(all(row[word_key] == layers['runtime'][row['ref']]['wordCount'] for row in rows),
                'Independent per-ayah reading word counts differ')
        records.extend(row['ref'] for row in rows)
    require(records == REFS, 'Independent readers did not cover all 171 ayahs')
    root_receipt = read_json(safe_bytes(root, DIRECTORY + '/reading-root.json'))
    require(root_receipt['completedRanges'] == ['27:56-93', '28:1-88', '29:1-45']
            and (root_receipt['ayahCount'], root_receipt['bodyWordCount'], root_receipt['openingWordCount'])
            == (171, 2554, 8), 'The integrating reread did not cover the full Para 20 scope')
    return len(records)


def check_method_transitions(before, current, contract, expected_additions, label):
    require(set(contract) == {'changes', 'additions'}
            and set(contract['additions']) == set(expected_additions)
            and len(contract['additions']) == len(set(contract['additions'])),
            label + ' method transition/addition schema differs')
    require(set(current) == set(before) | set(expected_additions)
            and not set(before) & set(expected_additions), label + ' inherited method inventory differs')
    changes = {}
    for item in contract['changes']:
        name = item['method']
        require(name in before and name not in changes and item['before'] == before[name]
                and item['after'] == current[name] and item['before'] != item['after']
                and isinstance(item['reason'], str) and item['reason'].strip(),
                label + ' exact explained method transition differs')
        changes[name] = item
    require({name for name in before if before[name] != current[name]} == set(changes),
            label + ' unreviewed inherited method changed')
    return len(changes)


def apply_historical_fixture_transitions(before, contract):
    require(set(contract) == {'path', 'sourceSha256', 'caseCount', 'transitions'}
            and contract['path'] == HISTORICAL_CASES
            and contract['sourceSha256'] == sha(original(HISTORICAL_CASES))
            and contract['caseCount'] == len(before) == 1527,
            'Historical fixture identity, shape, or complete inventory differs')
    after, changed = copy.deepcopy(before), set()
    for item in contract['transitions']:
        require(set(item) == {'index', 'before', 'after', 'reason'},
                'Historical fixture transition schema differs')
        index = item['index']
        require(type(index) is int and 0 <= index < len(before) and index not in changed,
                'Historical fixture successor index is invalid or duplicated')
        old, new = item['before'], item['after']
        require(old == before[index] and old != new and old['ref'] in REVIEWED_ROWS
                and (old['ref'], old['word']) == (new['ref'], new['word'])
                and isinstance(item['reason'], str) and item['reason'].strip(),
                'Historical fixture exact explained Para 20 successor differs')
        require(set(old) == set(new)
                and all(isinstance(new[key], list) and len(old[key]) <= len(new[key])
                        for key in ('noteContains', 'reverse') if key in old)
                and ('reverse' not in old or len(old['reverse']) == len(new['reverse']))
                and ('noteContains' not in new or len(set(new['noteContains'])) == len(new['noteContains'])),
                'Historical fixture successor lost an inherited assertion')
        after[index] = new
        changed.add(index)
    require(changed and len(after) == len(before), 'No explained inherited fixture successors')
    return after, len(changed)


def verify_historical_fixtures(root=ROOT):
    raw = safe_bytes(root, HISTORICAL_CASES)
    require(raw == original(HISTORICAL_CASES), 'Historical fixture bytes were edited')
    contract = read_json(safe_bytes(root, DIRECTORY + '/native-fixture-transitions.json'))
    cases, transitions = apply_historical_fixture_transitions(read_json(raw), contract)
    checks = module('para20_inherited_semantic_utilities', Path(root) / SEMANTICS)
    runtime = {}
    for surah in range(21, 30):
        pack = read_json(safe_bytes(root, f'app/src/main/assets/easy-hindi/{surah:03}.json'))
        runtime.update({f'{surah}:{number}': row for number, row in pack['verses'].items()})
    reverse_count, para20_count = 0, 0
    for case in cases:
        row, word = runtime[case['ref']], case['word']
        require(type(word) is int, 'Inherited fixture has a noninteger Arabic identity')
        para20_count += case['ref'] in REF_SET
        text = row['fullAyahEasy']
        actual = ''.join(text[index] for first, last, _, owners, _ in checks.owned_ranges(row)
                         if word in owners for index in range(first, last) if lexical(text[index]))
        expected = ''.join(character for character in case['hindi'] if lexical(character))
        require(actual == expected and expected,
                'Retained inherited Hindi selection differs: ' + case['ref'] + ' w' + str(word))
        cards = [(clause, link) for clause in row['clauses'] for link in clause['links']
                 if link[0] <= word <= link[1]]
        require(len(cards) == 1, 'Inherited fixture Arabic card is ambiguous')
        clause, card = cards[0]
        base, note = historical_learning_card(clause, card, word)
        if 'base' in case:
            require(case['base'] == base, 'Retained inherited base differs: ' + case['ref'])
        if 'noteContains' in case:
            require(case['noteContains'] and all(isinstance(needle, str) and needle
                    and needle in note for needle in case['noteContains']),
                    'Retained inherited note differs: ' + case['ref'] + ' w' + str(word))
        if 'reverse' in case:
            require(case['reverse'], 'Retained inherited reverse cases are empty')
            for reverse in case['reverse']:
                checks.verify_reverse(row, {'ref': case['ref'], **reverse})
                reverse_count += 1
    return {'retainedPara17To20FixtureCases': len(cases),
            'retainedPara20FixtureCases': para20_count,
            'retainedPara17To20ExplicitReverseCases': reverse_count,
            'explainedHistoricalFixtureTransitions': transitions}


def historical_learning_card(clause, link, word):
    """Mirror the unchanged reader's explicit member card and visible note.

    Earlier paras retain authored phrase groups with individual wordMeanings.
    Their actual displayed notes merge member, link and clause explanations.
    Para 20 itself still requires a complete singleton link for every word.
    """
    specific = clause.get('wordMeanings', {}).get(str(word))
    notes = []
    for candidate in (specific['teacherNote'] if specific else '', link[3], clause['note']):
        candidate = candidate.strip()
        if not candidate or any(candidate in note for note in notes):
            continue
        notes = [note for note in notes if note not in candidate]
        notes.append(candidate)
    note, context = '\n'.join(notes), link[2]
    display_base = link[4] if link[0] == link[1] else ''
    if specific:
        if specific['contextMeaning'] and specific['contextMeaning'] != context:
            context = specific['contextMeaning']
            note = 'इस शब्द का संदर्भ में अर्थ है ' + context + '।\n' + note
        display_base = specific['baseMeaning']
    if display_base and display_base != context:
        note = 'आम अर्थ: ' + display_base + '\n' + note
    return specific['baseMeaning'] if specific else link[4], note


def verify_test_inputs(helper, root=ROOT):
    contract = read_json(safe_bytes(root, DIRECTORY + '/test-input-transitions.json'))
    require((contract['baselineCommit'], contract['baselineTree']) == (BASELINE, BASELINE_TREE)
            and contract['readingBaselineCommit'] == READING_BASELINE,
            'Test transition baseline differs')
    native = safe_bytes(root, NATIVE)
    before_native, _ = helper.native_methods(original(NATIVE))
    current_native, _ = helper.native_methods(native)
    require(len(before_native) == 224, 'Accepted native test inventory differs')
    native_changes = check_method_transitions(before_native, current_native, contract['native'],
                                              NEW_NATIVE_METHODS, 'Native')
    require(sha(native) == NATIVE_SHA256, 'Reviewed native helpers or assertions changed')
    python = safe_bytes(root, PYTHON_TESTS)
    before_python, _ = helper.python_tests(original(PYTHON_TESTS))
    current_python, _ = helper.python_tests(python)
    python_changes = check_method_transitions(before_python, current_python, contract['python'], set(), 'Python')
    require(sha(python) == PYTHON_TESTS_SHA256
            and helper.python_test_cases(python) == helper.python_test_cases(original(PYTHON_TESTS)),
            'Python helpers or inherited concrete test inventory changed')
    return {'nativeMethods': len(current_native), 'pythonTests': len(helper.python_test_cases(python)),
            'explainedNativeMethodTransitions': native_changes, 'explainedPythonMethodTransitions': python_changes}


def incoming_baseline_transition():
    reading = baseline_entries(READING_BASELINE, READING_BASELINE_TREE)
    accepted = baseline_entries()
    parents = [line.split()[1] for line in git('cat-file', '-p', BASELINE).decode().splitlines()
               if line.startswith('parent ')]
    require(parents == [READING_BASELINE], 'Incoming accepted main has an unexpected parent')
    paths = sorted(SOURCE_PATHS | GENERATED_PATHS)
    require(all(reading[path] == accepted[path] for path in paths),
            'The incoming accepted main changed a Para 20 source or generated pack')
    return {
        'readingBaselineCommit': READING_BASELINE, 'readingBaselineTree': READING_BASELINE_TREE,
        'preservationBaselineCommit': BASELINE, 'preservationBaselineTree': BASELINE_TREE,
        'incomingParentCommit': READING_BASELINE, 'unchangedPara20Paths': paths,
        'incomingChanges': [
            {'path': path,
             'before': list(reading[path]) if path in reading else None,
             'after': list(accepted[path]) if path in accepted else None}
            for path in sorted(set(reading) | set(accepted)) if reading.get(path) != accepted.get(path)],
    }


def check_baseline_transition(contract):
    require(set(contract) == {'readingBaselineCommit', 'readingBaselineTree',
                             'preservationBaselineCommit', 'preservationBaselineTree',
                             'incomingParentCommit', 'unchangedPara20Paths', 'incomingChanges', 'reason'}
            and isinstance(contract['reason'], str) and contract['reason'].strip(),
            'Incoming accepted-main transition record is incomplete')
    require({key: value for key, value in contract.items() if key != 'reason'} == incoming_baseline_transition(),
            'Exact incoming accepted-main transition differs')
    return len(contract['incomingChanges'])


def verify_baseline_transition(root=ROOT):
    receipt = read_json(safe_bytes(root, DIRECTORY + '/test-input-transitions.json'))
    return check_baseline_transition(receipt['acceptedBaselineTransition'])


def verify_final_reread(layers, root=ROOT):
    review = read_json(safe_bytes(root, DIRECTORY + '/final-cross-review.json'))
    require((review['baselineCommit'], review['baselineTree']) == (BASELINE, BASELINE_TREE)
            and review['readingBaselineCommit'] == READING_BASELINE and review['verdict'] == 'accepted'
            and review['blockingFindingCount'] == 0 and not review['blockingFindings'],
            'Final independent reread has unresolved findings')
    rows = review['rows']
    require(len(rows) == len(REVIEWED_ROWS) and {row['ref'] for row in rows} == set(REVIEWED_ROWS),
            'Final independent reread does not cover every changed ayah')
    for row in rows:
        require(row['verdict'] == 'accepted', 'Final changed ayah was not accepted')
        for layer in ('source', 'runtime', 'expanded'):
            require(row[layer + 'RowSha256'] == row_hash(layers[layer][row['ref']]),
                    'Final independently reread row is stale: ' + row['ref'] + ' ' + layer)
    return len(rows)


def verify_retained_semantics(root=ROOT):
    previous = module('para20_preserved_para25_semantics', Path(root) / PREVIOUS / 'verify_integration.py')
    layers, _ = previous.verify_compilation(root)
    overlays, _ = previous.transitioned_fixtures(root)
    para25 = previous.verify_para25_fixtures(layers, overlays, root)
    para27 = previous.verify_retained_para27(root)
    return {**para25, **para27}


def expected_workflow():
    text = original(WORKFLOW).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    require(text.count(anchor) == 2, 'Accepted workflow path filters changed')
    text = text.replace(anchor, anchor + f"      - '{DIRECTORY}/**'\n")
    anchor = '      - name: Rebuild and verify all evidence with networking disabled\n'
    require(text.count(anchor) == 1, 'Accepted offline verification step changed')
    preparation = f'''      - name: Fetch accepted main for the fresh Para 20 reread
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {BASELINE_TREE}
'''
    text = text.replace(anchor, preparation + anchor)
    anchor = '          # The Para 25 integration checks attest the exact accepted publication.\n'
    require(text.count(anchor) == 1, 'Accepted Para 25 publication block changed')
    live = (f'          python3 {DIRECTORY}/verify_integration.py\n'
            f'          python3 {DIRECTORY}/test_integration.py\n')
    text = text.replace(anchor, live + anchor, 1)
    anchor = ('          # SQLite serialization varies by host; core checks authenticate the\n'
              '          # current generated pack and manifest together after this rebuild.\n'
              '          python3 tools/build_content.py\n')
    require(text.count(anchor) == 1, 'Accepted live content rebuild changed')
    return text.replace(anchor, anchor + f'          python3 {DIRECTORY}/verify_integration.py\n', 1).encode()


def verify(root=ROOT):
    entries = baseline_entries()
    helper, preserved = preserve_files(entries, root)
    verify_evidence(root)
    incoming = verify_baseline_transition(root)
    changed, paragraphs = verify_changes(root)
    verify_metadata(helper, root)
    require(safe_bytes(root, WORKFLOW) == expected_workflow(), 'Workflow differs beyond exact historical routing')
    layers, counts = verify_compilation(root)
    semantics = verify_semantic_fixtures(layers, root)
    neutral_fixtures = verify_neutral_fixtures(layers, root)
    readings = verify_reading_coverage(layers, root)
    reread = verify_final_reread(layers, root)
    tests = verify_test_inputs(helper, root)
    inherited = verify_historical_fixtures(root)
    retained = verify_retained_semantics(root)
    return {'status': 'PASS', 'baselineCommit': BASELINE, 'baselineTree': BASELINE_TREE,
            'readingBaselineCommit': READING_BASELINE, 'preservedIncomingChangedFiles': incoming,
            'edition': EDITION, **counts, **semantics, **tests, **inherited,
            'retainedCurrentOtherParaSemantics': retained,
            'changedAyahs': len(changed), 'changedMainHindi': len(paragraphs),
            'finalCrossReviewedAyahs': reread, 'preservedAcceptedFiles': preserved,
            'individuallyDocumentedAyahReadings': readings, 'neutralSemanticCases': neutral_fixtures,
            'physicalDeviceTestPerformed': False}


def check_publication_snapshot_identity(commit, tree):
    require((commit, tree) == (PARA25_PUBLICATION, PARA25_PUBLICATION_TREE),
            'Historical Para 25 replay requires its exact publication, not the preservation baseline')


def authenticate_snapshot(snapshot, entries):
    snapshot = Path(snapshot).resolve()
    require(snapshot != ROOT and git('rev-parse', '--show-toplevel', root=snapshot).decode().strip() == str(snapshot),
            'Historical replay requires a separate accepted publication worktree')
    check_publication_snapshot_identity(git('rev-parse', 'HEAD', root=snapshot).decode().strip(),
                                        git('rev-parse', 'HEAD^{tree}', root=snapshot).decode().strip())
    for path, (mode, digest) in entries.items():
        raw = safe_bytes(snapshot, path, mode)
        if path == CONTENT_MANIFEST:
            content_manifest(raw, snapshot, PARA25_PUBLICATION)
        else:
            require(blob(raw) == digest, 'Accepted-main replay input changed: ' + path)
    preserved_helper(snapshot, entries).verify_extra_paths(snapshot, set(entries))


def replay(snapshot, para25_fresh, para27_fresh, para27_second):
    snapshot = Path(snapshot).resolve()
    entries = baseline_entries(PARA25_PUBLICATION, PARA25_PUBLICATION_TREE)
    verify()
    authenticate_snapshot(snapshot, entries)
    commands = [
        ['tools/build_easy_hindi.py'],
        [PREVIOUS + '/verify_integration.py'],
        [PREVIOUS + '/test_integration.py'],
        [PREVIOUS + '/verify_integration.py', '--accepted-snapshot', str(Path(para25_fresh).resolve()),
         '--para27-fresh-snapshot', str(Path(para27_fresh).resolve()),
         '--para27-second-snapshot', str(Path(para27_second).resolve())],
        ['tools/build_content.py'],
        [PREVIOUS + '/verify_integration.py'],
    ]
    environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    environment.pop('PYTHONPATH', None)
    try:
        for command in commands:
            print('Accepted ' + PARA25_PUBLICATION[:8] + ': ' + ' '.join(command), flush=True)
            subprocess.run([sys.executable, '-B', str(snapshot / command[0]), *command[1:]],
                           cwd=snapshot, env=environment, check=True)
    finally:
        try:
            authenticate_snapshot(snapshot, entries)
        finally:
            verify()
    return {'status': 'PASS', 'acceptedCommit': PARA25_PUBLICATION, 'acceptedTree': PARA25_PUBLICATION_TREE,
            'preservationBaselineCommit': BASELINE, 'preservationBaselineTree': BASELINE_TREE,
            'historicalCommands': commands, 'liveAndHistoricalInputsAuthenticatedBeforeAndAfter': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accepted-snapshot', type=Path,
                        help='The exact 23dc462 Para 25 publication worktree, not the d11874a preservation baseline')
    parser.add_argument('--para25-fresh-snapshot', type=Path)
    parser.add_argument('--para27-fresh-snapshot', type=Path)
    parser.add_argument('--para27-second-snapshot', type=Path)
    args = parser.parse_args()
    snapshots = (args.accepted_snapshot, args.para25_fresh_snapshot,
                 args.para27_fresh_snapshot, args.para27_second_snapshot)
    require(all(snapshots) or not any(snapshots), 'Historical replay needs all four accepted worktrees')
    print(json.dumps(replay(*snapshots) if all(snapshots) else verify(), ensure_ascii=False, indent=2))
