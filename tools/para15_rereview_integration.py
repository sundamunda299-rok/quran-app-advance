#!/usr/bin/env python3
"""Authenticate the exact concurrent Para 15 and published Para 16 union.

Neither sibling's original publication or reading receipts are rewritten.
Historical identity checks receive authenticated predecessor bytes only after
this gate checks the complete live union. Both semantic reviewers read live rows.
"""
import gzip
import json
from pathlib import Path
import re

import para15_rereview_publication as first
from para16_publication import TRANSITIONS as SECOND_TRANSITIONS


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = first.DIRECTORY
BASELINE = first.BASELINE
FIRST_HEAD = 'a10e80ee24340dca8bae116825117b30b2a5b168'
FIRST_TREE = '7e3a326cdf37211b8c53bfc70e9d61b5dd78618d'
SECOND_HEAD = 'ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217'
SECOND_TREE = '48450c893acc2e68bd00051bcf890d4e70d7e08f'
ARCHIVE_SHA256 = 'dba7ff4400eecea8ffd13763c2d48128d4867556918167b6848880a43e0c7716'
TRANSITION_SHA256 = '0cc9a68bde8eea79ddc749dd68f60b81315a758fc890877a3af784f042f57fc3'
SECOND_DIRECTORY = Path('docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08')
SECOND_ARCHIVE_SHA256 = '70fbbf671141c243a7a347755566983687ccf78ea36473a3f26b669e5d2e5bab'
SECOND_IDENTITY_SHA256 = '9641924dca1bc987d24e7fa2daad101cb16bcf02056e62ff2f86252efa0260d7'
ADAPTER_FILES = (
    'tools/para15_rereview_publication.py',
    str(DIRECTORY / 'test_publication.py'),
    str(SECOND_DIRECTORY / 'verify.py'),
    str(SECOND_DIRECTORY / 'test_review_gate.py'),
)
FILES = tuple(sorted(set(first.FILES) | set(SECOND_TRANSITIONS) | set(ADAPTER_FILES)))
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (17, 18, 19, 20))
METADATA_FILES = first.METADATA_FILES
READER = first.READER
require, sha, native_methods, rows = first.require, first.sha, first.native_methods, first.rows
MERGED_TRAVERSAL_SIGNATURE = ('verifyTraversal(int firstSurah, int firstAyah, int lastSurah, int lastAyah, '
                              'int expectedAyahs, int expectedBody, int expectedOpening, int width, '
                              'boolean exhaustiveHindi)')
# Independently inspected merger of the two sibling traversal helpers. It keeps
# Para 15 tap/hold checks and the published Para 16 preselection/count checks.
MERGED_TRAVERSAL_SHA256 = 'd30a7a75148810301f97b968a2964274c5b58a3d83e2bc2d90adf4d6e528ce09'


def ancestry():
    return {'baseCommit': BASELINE, 'para15Head': FIRST_HEAD, 'para15Tree': FIRST_TREE,
            'para16Head': SECOND_HEAD, 'para16Tree': SECOND_TREE}


def archive(repo=ROOT):
    raw = (Path(repo) / DIRECTORY / 'concurrent-publications.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned concurrent Para 15/16 archive')
    value = json.loads(gzip.decompress(raw))
    require(set(value) == set(ancestry()) | {'files', 'preservedSha256'}
            and {key: value[key] for key in ancestry()} == ancestry()
            and set(value['files']) == set(FILES), 'Exact concurrent sibling ancestry and paths')
    for path, versions in value['files'].items():
        require(set(versions) == {'baseline', 'para15', 'para16'}
                and all(text is None or isinstance(text, str) for text in versions.values()),
                'Exact archived sibling inputs: ' + path)
    require(not set(value['preservedSha256']).intersection(FILES),
            'Preserved inputs cannot also be integration paths')
    return value


def transition(repo=ROOT):
    raw = (Path(repo) / DIRECTORY / 'integration-publication.json').read_bytes()
    require(sha(raw) == TRANSITION_SHA256, 'Pinned concurrent Para 15/16 publication')
    value = json.loads(raw)
    require(set(value) == set(ancestry()) | {'archiveSha256', 'files', 'nativeMethods'}
            and {key: value[key] for key in ancestry()} == ancestry()
            and value['archiveSha256'] == ARCHIVE_SHA256 and set(value['files']) == set(FILES),
            'Exact concurrent publication ancestry and paths')
    return value


def version_inputs(value, side):
    return {path: versions[side].encode() for path, versions in value['files'].items()
            if versions[side] is not None}


def method_end(text, opening):
    """Find a Java method's closing brace without treating string/comment braces as code."""
    depth, index, state = 0, opening, 'code'
    while index < len(text):
        char, pair = text[index], text[index:index + 2]
        if state == 'code':
            if pair == '//':
                state, index = 'line', index + 2
                continue
            if pair == '/*':
                state, index = 'block', index + 2
                continue
            if char in ('"', "'"):
                state = char
            elif char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    return index + 1
        elif state == 'line':
            if char == '\n':
                state = 'code'
        elif state == 'block':
            if pair == '*/':
                state, index = 'code', index + 2
                continue
        elif char == '\\':
            index += 2
            continue
        elif char == state:
            state = 'code'
        index += 1
    raise ValueError('Unclosed native method declaration')


def native_declarations(raw, include_skeleton=False):
    text = raw.decode()
    result, skeleton, cursor = {}, [], 0
    expression = (r'(?m)^    (?:@\w+\s+)?(?:(?:public|private|protected|static|final)\s+)+'
                  r'[\w<>.,?\[\]\s]+?\s+(\w+)\(([^;{}]*?)\)\s*(?:throws[\w\s.,]+)?\{')
    for match in re.finditer(expression, text):
        signature = match[1] + '(' + re.sub(r'\s+', ' ', match[2]).strip() + ')'
        require(signature not in result, 'No duplicate native declarations')
        end = method_end(text, match.end() - 1)
        result[signature] = text[match.start():end]
        skeleton.append(text[cursor:match.start()])
        cursor = end
    skeleton.append(text[cursor:])
    if include_skeleton:
        return result, '\n'.join(line for line in ''.join(skeleton).splitlines() if line.strip())
    return result


def verify_native_bodies(versions):
    parsed = {side: native_declarations(raw, include_skeleton=True) for side, raw in versions.items()}
    declarations = {side: value[0] for side, value in parsed.items()}
    require(all(value[1] == parsed['baseline'][1] for value in parsed.values()),
            'Exact inherited native imports, API configuration, fields and class structure')
    require({side: len(value) for side, value in declarations.items()}
            == {'baseline': 220, 'para15': 227, 'para16': 225, 'current': 232},
            'Exact native test/helper declaration counts')
    baseline, para15, para16, current = (declarations[side]
                                       for side in ('baseline', 'para15', 'para16', 'current'))
    require(set(current) == set(para15) | set(para16) and set(baseline).issubset(current),
            'Every inherited and added native declaration is present')
    for signature, body in current.items():
        before, left, right = (source.get(signature) for source in (baseline, para15, para16))
        if signature == MERGED_TRAVERSAL_SIGNATURE:
            require(before is not None and left != before and right != before
                    and sha(body.encode()) == MERGED_TRAVERSAL_SHA256,
                    'Exact independently reviewed merged traversal helper')
            continue
        require(left == before or right == before or left == right,
                'No unreviewed native body conflict: ' + signature)
        expected = left if left != before else right
        require(body == expected, 'Exact inherited native method body: ' + signature)
    return {'declarations': len(current), 'inheritedSiblingBodies': len(current) - 1,
            'independentlyReviewedMergedHelpers': 1, 'unchangedClassConfiguration': True}


def in_para16(ref):
    surah, ayah = map(int, ref.split(':'))
    return ((surah == 18 and 75 <= ayah <= 110)
            or (surah == 19 and 1 <= ayah <= 98)
            or (surah == 20 and 1 <= ayah <= 135))


def validate_branch(path, before, current, side):
    old_data, old_rows = rows(before, path)
    new_data, new_rows = rows(current, path)
    require(list(old_rows) == list(new_rows), 'Unchanged sibling canonical row order: ' + path)
    permitted = first.in_scope if side == 'para15' else in_para16
    changed = [ref for ref in old_rows if old_rows[ref] != new_rows[ref]]
    require(all(permitted(ref) for ref in changed), 'Outside-' + side + ' sibling row changed: ' + path)
    if isinstance(old_data, dict):
        require({key: value for key, value in old_data.items() if key != 'verses'}
                == {key: value for key, value in new_data.items() if key != 'verses'},
                'Sibling runtime envelope changed: ' + path)
    elif path.startswith('data/easy-hindi/'):
        for ref in old_rows:
            def arabic(row):
                return [(word['id'], word['text']) for clause in row['clauses']
                        for word in clause['arTokens']]
            require(arabic(old_rows[ref]) == arabic(new_rows[ref]),
                    'Sibling canonical Arabic identity changed: ' + ref)
    return changed


def validate_union(path, versions, current):
    original_data, original = rows(versions['baseline'].encode(), path)
    _, para15 = rows(versions['para15'].encode(), path)
    _, para16 = rows(versions['para16'].encode(), path)
    current_data, combined = rows(current, path)
    require(list(original) == list(combined), 'Exact combined canonical row order: ' + path)
    for ref in original:
        expected = para15[ref] if first.in_scope(ref) else para16[ref] if in_para16(ref) else original[ref]
        require(combined[ref] == expected, 'Exact reviewed sibling row union: ' + ref + ' ' + path)
    if isinstance(original_data, dict):
        require({key: value for key, value in original_data.items() if key != 'verses'}
                == {key: value for key, value in current_data.items() if key != 'verses'},
                'Combined runtime envelope changed: ' + path)


def published_digest(path, expected, repo=ROOT):
    """Advance only a digest belonging to one of the exact committed siblings."""
    entry = transition(repo)['files'].get(path)
    if entry and isinstance(expected, str) and expected in {
            entry['baselineSha256'], entry['para15Sha256'], entry['para16Sha256']}:
        return entry['afterSha256']
    return expected


def verify_preserved_inputs(repo, value):
    for path, expected in value['preservedSha256'].items():
        require(sha((repo / path).read_bytes()) == expected, 'Preserved upstream/review input changed: ' + path)


def verify_original_para16(repo, value):
    raw = (repo / SECOND_DIRECTORY / 'baseline.json.gz').read_bytes()
    require(sha(raw) == SECOND_ARCHIVE_SHA256, 'Original Para 16 baseline archive')
    baseline = json.loads(gzip.decompress(raw))
    require(baseline['baseCommit'] == BASELINE and set(baseline['files']) == set(SECOND_TRANSITIONS),
            'Exact original Para 16 transition paths')
    identity_raw = (repo / SECOND_DIRECTORY / 'baseline-identity.json').read_bytes()
    require(sha(identity_raw) == SECOND_IDENTITY_SHA256, 'Original Para 16 baseline identity')
    identity = json.loads(identity_raw)
    require(identity['baseCommit'] == BASELINE and identity['baselineArchiveSha256'] == SECOND_ARCHIVE_SHA256,
            'Exact original Para 16 baseline ancestry')
    for path, (before_digest, after_digest) in SECOND_TRANSITIONS.items():
        versions = value['files'][path]
        require(versions['baseline'] == baseline['files'][path]
                and sha(versions['baseline'].encode()) == before_digest
                and sha(versions['para16'].encode()) == after_digest,
                'Exact committed Para 16 predecessor/publication: ' + path)
    return identity


def verify_metadata(repo, value):
    for path in ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'):
        current = json.loads((repo / path).read_bytes())
        para15 = json.loads(value['files'][path]['para15'])
        para16 = json.loads(value['files'][path]['para16'])
        require(current['latestAudit'] == para15['latestAudit']
                and current['priorJuzSixteenWordReviewAudit'] == para16['latestAudit']
                and current['priorJuzThirteenWordReviewAudit'] == para15['priorJuzThirteenWordReviewAudit']
                == para16['priorJuzThirteenWordReviewAudit'], 'Both sibling audit records remain exact: ' + path)
        require(current['version'] == para15['version'] == '1.3.52', 'Combined edition identity: ' + path)
        status = set(current['reviewStatus'].split('; '))
        require(status == set(para15['reviewStatus'].split('; ')) | set(para16['reviewStatus'].split('; ')),
                'Exact combined review-status markers: ' + path)


def verified_publication(repo=ROOT):
    repo = Path(repo)
    value, receipt = archive(repo), transition(repo)
    verify_preserved_inputs(repo, value)
    before = version_inputs(value, 'baseline')
    para15 = version_inputs(value, 'para15')
    para16 = version_inputs(value, 'para16')
    first._verified_original_publication(repo, para15)
    identity16 = verify_original_para16(repo, value)
    for path, entry in receipt['files'].items():
        require(set(entry) == {'baselineSha256', 'para15Sha256', 'para16Sha256', 'afterSha256', 'kind'},
                'Exact concurrent entry fields: ' + path)
        for side, inputs in (('baseline', before), ('para15', para15), ('para16', para16)):
            require(entry[side + 'Sha256'] == (sha(inputs[path]) if path in inputs else None),
                    'Exact concurrent predecessor: ' + side + ' ' + path)
        current = (repo / path).read_bytes()
        require(entry['afterSha256'] == sha(current), 'Exact current concurrent identity: ' + path)
        kind = 'reviewed_content' if path in CONTENT_FILES else 'audit_metadata' if path in METADATA_FILES else 'review_integration'
        require(entry['kind'] == kind, 'Exact concurrent path kind: ' + path)
        if path in CONTENT_FILES:
            validate_branch(path, before[path], para15[path], 'para15')
            validate_branch(path, before[path], para16[path], 'para16')
            validate_union(path, value['files'][path], current)
            surah = int(Path(path).stem.removeprefix('surah-'))
            if surah == 17:
                require(current == para15[path], 'Exact reviewed Para 15 whole-Surah bytes: ' + path)
            elif surah in (19, 20):
                require(current == para16[path], 'Exact published Para 16 whole-Surah bytes: ' + path)
        elif path == 'tools/para15_publication.py':
            require(current == para16[path], 'Exact published upstream publication module')
    native = {side: native_methods(inputs[READER])
              for side, inputs in (('baseline', before), ('para15', para15), ('para16', para16))}
    native['current'] = native_methods((repo / READER).read_bytes())
    require(receipt['nativeMethods'] == native, 'Exact concurrent native method lists')
    baseline_methods = set(native['baseline'])
    first_added = set(native['para15']) - baseline_methods
    second_added = set(native['para16']) - baseline_methods
    require(len(baseline_methods) == 165 and len(native['para15']) == len(native['para16']) == 169
            and len(first_added) == len(second_added) == 4 and not first_added.intersection(second_added)
            and baseline_methods.issubset(native['para15']) and baseline_methods.issubset(native['para16'])
            and len(native['current']) == 173
            and set(native['current']) == baseline_methods | first_added | second_added
            and len(identity16['baselineNativeMethods']) == 165
            and set(identity16['baselineNativeMethods']) == baseline_methods,
            'Exactly 165 prior methods plus both independent sets of four additions')
    body_checks = verify_native_bodies({'baseline': before[READER], 'para15': para15[READER],
                                      'para16': para16[READER], 'current': (repo / READER).read_bytes()})
    verify_metadata(repo, value)
    return {'files': receipt['files'], 'baselineInputs': before, 'para15Inputs': para15,
            'para16Inputs': para16, 'baselineNativeMethods': native['baseline'],
            'nativeMethods': native['current'], 'nativeBodyChecks': body_checks,
            'preservedInputs': len(value['preservedSha256'])}


if __name__ == '__main__':
    result = verified_publication()
    print(json.dumps({'integrationFiles': len(result['files']), 'preservedInputs': result['preservedInputs'],
                      'nativeMethods': len(result['nativeMethods']), 'nativeBodyChecks': result['nativeBodyChecks'],
                      **ancestry()}, indent=2))
