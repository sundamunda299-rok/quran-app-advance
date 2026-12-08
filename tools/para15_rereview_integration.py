#!/usr/bin/env python3
"""Authenticate Para 15 with the exact published Para 16, 17 and 14 succession.

Neither sibling's original publication or reading receipts are rewritten.
Historical identity checks receive authenticated predecessor bytes only after
this gate checks the complete live union. Both semantic reviewers read live rows.
"""
import ast
import gzip
import json
from pathlib import Path
import re

import para15_rereview_publication as first
from para16_publication import TRANSITIONS as SECOND_TRANSITIONS
from para17_publication import TRANSITIONS as THIRD_TRANSITIONS
from para14_publication import TRANSITIONS as FOURTH_TRANSITIONS


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = first.DIRECTORY
BASELINE = first.BASELINE
FIRST_HEAD = 'a10e80ee24340dca8bae116825117b30b2a5b168'
FIRST_TREE = '7e3a326cdf37211b8c53bfc70e9d61b5dd78618d'
SECOND_HEAD = 'ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217'
SECOND_TREE = '48450c893acc2e68bd00051bcf890d4e70d7e08f'
THIRD_HEAD = '74f9135e608088e5083c45640a0d89f04fc62560'
THIRD_TREE = 'cc3be3b3827134b172d814ebe32cf5fedd8529d5'
FOURTH_HEAD = '7c424a436025a85fb3f4b3a94ca7425663fa7b84'
FOURTH_TREE = '9f4319cc7b06fd46f2ca426e8af9890069f39048'
PRIOR_INTEGRATION_HEAD = '7dca9b12140301a0a38a7bfe92ac44950de6b2d8'
PRIOR_INTEGRATION_TREE = 'eff7e30e778c4d2390b6d94aeac98f4299687c6c'
ARCHIVE_SHA256 = '19db991764098bc02b276e0eccb552ad981694fe8466825f96c0728d4b57e46d'
TRANSITION_SHA256 = 'efe9f21a3166bbb03df25fc4d802281ca9bee87df1a3738c441851e057f2551b'
SECOND_DIRECTORY = Path('docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08')
SECOND_ARCHIVE_SHA256 = '70fbbf671141c243a7a347755566983687ccf78ea36473a3f26b669e5d2e5bab'
SECOND_IDENTITY_SHA256 = '9641924dca1bc987d24e7fa2daad101cb16bcf02056e62ff2f86252efa0260d7'
ADAPTER_FILES = (
    'tools/para15_rereview_publication.py',
    str(DIRECTORY / 'test_publication.py'),
    str(SECOND_DIRECTORY / 'verify.py'),
    str(SECOND_DIRECTORY / 'test_review_gate.py'),
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_review_gate.py',
)
FILES = tuple(sorted(set(first.FILES) | set(SECOND_TRANSITIONS) | set(THIRD_TRANSITIONS)
                     | set(FOURTH_TRANSITIONS) | set(ADAPTER_FILES)))
CONTENT_FILES = tuple(f'{directory}/{prefix}{surah:03}.json'
                      for directory, prefix in (
                          ('source-vault/easy-hindi', 'surah-'),
                          ('data/easy-hindi', ''),
                          ('app/src/main/assets/easy-hindi', ''))
                      for surah in (15, 16, 17, 18, 19, 20, 21, 22))
METADATA_FILES = first.METADATA_FILES
READER = first.READER
HINDI_TESTS = 'tools/test_easy_hindi_validation.py'
PARA17_FIXTURES = 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json'
PARA2_TEST_ADAPTER = 'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_review_gate.py'
require, sha, native_methods, rows = first.require, first.sha, first.native_methods, first.rows
MERGED_TRAVERSAL_SIGNATURE = ('verifyTraversal(int firstSurah, int firstAyah, int lastSurah, int lastAyah, '
                              'int expectedAyahs, int expectedBody, int expectedOpening, int width, '
                              'boolean exhaustiveHindi)')
# Independently inspected merger of the two sibling traversal helpers. It keeps
# Para 15 tap/hold checks and the published Para 16 preselection/count checks.
MERGED_TRAVERSAL_SHA256 = 'bcf0a98f38bc9528af9243e919c055b7814b5a710c6ae49b4d3f0fa7042eac44'
PUBLISHED_CONTINUATION_WRAPPER = 'paraFifteenRepeatedVerbOpensThePreviousAyah()'


def ancestry():
    return {'baseCommit': BASELINE, 'para15Head': FIRST_HEAD, 'para15Tree': FIRST_TREE,
            'para16Head': SECOND_HEAD, 'para16Tree': SECOND_TREE,
            'para17Head': THIRD_HEAD, 'para17Tree': THIRD_TREE, 'para17Parent': SECOND_HEAD,
            'para14Head': FOURTH_HEAD, 'para14Tree': FOURTH_TREE, 'para14Parent': THIRD_HEAD,
            'priorIntegrationHead': PRIOR_INTEGRATION_HEAD, 'priorIntegrationTree': PRIOR_INTEGRATION_TREE}


def archive(repo=ROOT):
    raw = (Path(repo) / DIRECTORY / 'concurrent-publications.json.gz').read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Pinned concurrent Para 15/16 archive')
    value = json.loads(gzip.decompress(raw))
    require(set(value) == set(ancestry()) | {'files', 'preservedSha256'}
            and {key: value[key] for key in ancestry()} == ancestry()
            and set(value['files']) == set(FILES), 'Exact concurrent sibling ancestry and paths')
    for path, versions in value['files'].items():
        require(set(versions) == {'baseline', 'para15', 'para16', 'para17', 'para14'}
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
            == {'baseline': 220, 'para15': 227, 'para16': 225, 'para17': 225, 'para14': 227, 'current': 234},
            'Exact native test/helper declaration counts')
    baseline, para15, latest, current = (declarations[side]
                                       for side in ('baseline', 'para15', 'para14', 'current'))
    require(set(current) == set(para15) | set(latest) and set(baseline).issubset(current),
            'Every inherited and added native declaration is present')
    for signature, body in current.items():
        before, left, right = (source.get(signature) for source in (baseline, para15, latest))
        if signature == MERGED_TRAVERSAL_SIGNATURE:
            require(before is not None and left != before and right != before
                    and sha(body.encode()) == MERGED_TRAVERSAL_SHA256,
                    'Exact independently reviewed merged traversal helper')
            continue
        if signature == PUBLISHED_CONTINUATION_WRAPPER:
            # The published generic helper preserves taps/holds and adds an
            # explicit check that continuation navigation clears local selection.
            require(before is not None and left != before and right != before and body == right,
                    'Exact published strengthened continuation wrapper')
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


def in_para17(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 21 and 1 <= ayah <= 112) or (surah == 22 and 1 <= ayah <= 78)


def in_para14(ref):
    surah, ayah = map(int, ref.split(':'))
    return (surah == 15 and 1 <= ayah <= 99) or (surah == 16 and 1 <= ayah <= 128)


def validate_branch(path, before, current, side):
    old_data, old_rows = rows(before, path)
    new_data, new_rows = rows(current, path)
    require(list(old_rows) == list(new_rows), 'Unchanged sibling canonical row order: ' + path)
    permitted = {'para15': first.in_scope, 'para16': in_para16, 'para17': in_para17, 'para14': in_para14}[side]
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
    _, para17 = rows(versions['para17'].encode(), path)
    _, para14 = rows(versions['para14'].encode(), path)
    current_data, combined = rows(current, path)
    require(list(original) == list(combined), 'Exact combined canonical row order: ' + path)
    for ref in original:
        expected = (para15[ref] if first.in_scope(ref) else para16[ref] if in_para16(ref)
                    else para17[ref] if in_para17(ref) else para14[ref] if in_para14(ref) else original[ref])
        require(combined[ref] == expected, 'Exact reviewed sibling row union: ' + ref + ' ' + path)
    if isinstance(original_data, dict):
        require({key: value for key, value in original_data.items() if key != 'verses'}
                == {key: value for key, value in current_data.items() if key != 'verses'},
                'Combined runtime envelope changed: ' + path)


def published_digest(path, expected, repo=ROOT):
    """Advance only a digest belonging to one of the exact committed siblings."""
    entry = transition(repo)['files'].get(path)
    if entry and isinstance(expected, str) and expected in {
            entry['baselineSha256'], entry['para15Sha256'], entry['para16Sha256'], entry['para17Sha256'],
            entry['para14Sha256']}:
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


def verify_published_para17(value):
    """Check every original ae1-to-74 publication identity, including shared fixtures."""
    for path, (before_digest, after_digest) in THIRD_TRANSITIONS.items():
        versions = value['files'][path]
        require(sha(versions['para16'].encode()) == before_digest
                and sha(versions['para17'].encode()) == after_digest,
                'Exact published Para 17 predecessor/publication: ' + path)
    require(value['files'][READER]['para17'] == value['files'][READER]['para16'],
            'Published Para 17 retained the exact Para 16 native harness')
    before = json.loads(value['files'][PARA17_FIXTURES]['para16'])
    after = json.loads(value['files'][PARA17_FIXTURES]['para17'])
    require([case for case in before if not in_para17(case['ref'])]
            == [case for case in after if not in_para17(case['ref'])],
            'Published Para 17 kept every neighboring-para fixture in order')


def verify_published_para14(value):
    for path, (before_digest, after_digest) in FOURTH_TRANSITIONS.items():
        versions = value['files'][path]
        require(sha(versions['para17'].encode()) == before_digest
                and sha(versions['para14'].encode()) == after_digest,
                'Exact published Para 14 predecessor/publication: ' + path)
    require(value['files'][PARA17_FIXTURES]['para14'] == value['files'][PARA17_FIXTURES]['para17'],
            'Published Para 14 retained the exact Para 17 fixtures')


def verify_hindi_test_union(versions, current):
    """Keep every old assertion and the exact three Para 17 plus one Para 14 additions."""
    para15, para16, para17, para14 = (versions[side].encode()
                                    for side in ('para15', 'para16', 'para17', 'para14'))
    marker = b"\n\nif __name__ == '__main__':\n    unittest.main()\n"
    require(all(raw.count(marker) == 1 and raw.endswith(marker) for raw in (para15, para16, para17)),
            'Exact archived Hindi unittest entrypoints')
    prefix = para16[:-len(marker)]
    require(para17.startswith(prefix), 'Published Para 17 only appended its Hindi test class')
    addition = para17[len(prefix):-len(marker)]
    nodes = ast.parse(addition).body
    require(len(nodes) == 1 and isinstance(nodes[0], ast.ClassDef)
            and nodes[0].name == 'JuzSeventeenReaderDataGate'
            and sum(isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
                    for node in nodes[0].body) == 3, 'Exactly the three published Para 17 test methods')
    expected = para15[:-len(marker)] + addition + marker
    old_import = b'from validate_easy_hindi import InvalidContent, canonical_words, check_row\n'
    new_import = b'from validate_easy_hindi import InvalidContent, canonical_words, check_continuation, check_row\n'
    method_start = b'    def test_continuation_can_identify_an_earlier_word_beyond_the_previous_ayah(self):\n'
    following = b'    def test_previous_extension_keeps_all_1010_ayahs_through_taha(self):\n'
    require(para17.count(old_import) == para14.count(new_import) == expected.count(new_import) == 1
            and para14.count(method_start) == para14.count(following) == expected.count(following) == 1,
            'Exact published Para 14 Hindi import and method insertion points')
    method = para14[para14.index(method_start):para14.index(following)]
    require(para14 == para17.replace(old_import, new_import, 1).replace(following, method + following, 1),
            'Published Para 14 changed only its explicit import and one test')
    expected = expected.replace(following, method + following, 1)
    require(current == expected, 'Exact inherited Hindi assertions plus published test insertions')
    return {'preservedExistingTests': 99, 'publishedPara17AddedTests': 3,
            'publishedPara14AddedTests': 1, 'totalTests': 103, 'exactFileUnion': True}


def verify_metadata(repo, value):
    for path in ('data/easy-hindi/manifest.json', 'app/src/main/assets/easy-hindi/manifest.json'):
        current = json.loads((repo / path).read_bytes())
        para15 = json.loads(value['files'][path]['para15'])
        para16 = json.loads(value['files'][path]['para16'])
        para17 = json.loads(value['files'][path]['para17'])
        para14 = json.loads(value['files'][path]['para14'])
        require(current['latestAudit'] == para15['latestAudit']
                and current['priorJuzSixteenWordReviewAudit'] == para16['latestAudit']
                and current['priorJuzThirteenWordReviewAudit'] == para15['priorJuzThirteenWordReviewAudit']
                == para16['priorJuzThirteenWordReviewAudit'], 'Both sibling audit records remain exact: ' + path)
        require(current['paraSeventeenWordReview'] == para17['paraSeventeenWordReview'],
                'Exact published Para 17 review metadata: ' + path)
        require(current['paraFourteenWordReview'] == para14['paraFourteenWordReview'] == para15['paraFourteenWordReview'],
                'Original Para 14 review stamp remains exact: ' + path)
        require(current['version'] == '1.3.54' and para15['version'] == para17['version'] == '1.3.52'
                and para14['version'] == '1.3.53',
                'Combined delivery advances without relabeling original review editions: ' + path)
        status = set(current['reviewStatus'].split('; '))
        require(status == (set(para15['reviewStatus'].split('; ')) | set(para16['reviewStatus'].split('; '))
                           | set(para17['reviewStatus'].split('; ')) | set(para14['reviewStatus'].split('; '))),
                'Exact combined review-status markers: ' + path)


def verify_para2_test_adapter(versions, current):
    """Permit only the explicit test-process isolation around unchanged controls."""
    original = versions['baseline']
    require(isinstance(original, str) and set(versions.values()) == {original},
            'Exact original Para 2 negative-control snapshots')
    edits = (('    V.check_runtime_pack = lambda root: None\n',
      '    V.check_runtime_pack = lambda root: None\n'
      '    # Authenticate the complete real publication before private test overlays.\n'
      '    import para15_rereview_publication as current_publication\n'
      '    REAL_PUBLICATION = current_publication.verified_publication\n'
      '    AUTHENTICATED_PUBLICATION = REAL_PUBLICATION(ROOT)\n'),
     ("        overrides[(HERE / 'scope.json').resolve()] = payload(scope)\n", ''),
     ('        output = io.StringIO()\n'
      "        with patch.object(Path, 'read_bytes', read_bytes), patch.object(Path, 'read_text', "
      'read_text):\n',
      '        # Exercise live integrity with only the altered data file. The actual\n'
      '        # scope remains untouched so its hash cannot mask the intended path.\n'
      '        if changes:\n'
      '            assert len(changes) == 1\n'
      '            relative = next(iter(changes))\n'
      "            with patch.object(Path, 'read_bytes', read_bytes), patch.object(Path, 'read_text', "
      'read_text):\n'
      "                rejected(name + ' - live publication identity',\n"
      '                         lambda: REAL_PUBLICATION(ROOT),\n'
      "                         'Preserved upstream/review input changed: ' + relative)\n"
      '        # Then reach the original semantic guard using the original private\n'
      '        # scope refresh and only a previously authenticated successor view.\n'
      "        overrides[(HERE / 'scope.json').resolve()] = payload(scope)\n"
      '        output = io.StringIO()\n'
      "        with patch.object(current_publication, 'verified_publication', "
      'return_value=AUTHENTICATED_PUBLICATION), \\\n'
      "                patch.object(Path, 'read_bytes', read_bytes), patch.object(Path, 'read_text', "
      'read_text):\n'),
     ("              'productionFilesMutated': False}",
      "              'publicationIsolation': {'realPublicationAuthenticatedBeforeOverlays': True,\n"
      "                                       'liveDataOnlyRejections': 6,\n"
      "                                       'cachedSuccessorUsedOnlyForPrivateSemanticControls': "
      'True},\n'
      "              'productionFilesMutated': False}"))
    expected = original
    for before, after in edits:
        require(expected.count(before) == 1, 'Exact Para 2 test-isolation edit anchor')
        expected = expected.replace(before, after, 1)
    require(current == expected.encode(),
            'Exact original Para 2 controls with isolated successor authentication')
    return {'originalCases': 11, 'newDataOnlyIdentityRejections': 6,
            'originalMutationsAndAssertionsUnchanged': True}


def verified_publication(repo=ROOT):
    repo = Path(repo)
    value, receipt = archive(repo), transition(repo)
    verify_preserved_inputs(repo, value)
    before = version_inputs(value, 'baseline')
    para15 = version_inputs(value, 'para15')
    para16 = version_inputs(value, 'para16')
    para17 = version_inputs(value, 'para17')
    para14 = version_inputs(value, 'para14')
    first._verified_original_publication(repo, para15)
    identity16 = verify_original_para16(repo, value)
    verify_published_para17(value)
    verify_published_para14(value)
    for path, entry in receipt['files'].items():
        require(set(entry) == {'baselineSha256', 'para15Sha256', 'para16Sha256', 'para17Sha256',
                               'para14Sha256', 'afterSha256', 'kind'},
                'Exact concurrent entry fields: ' + path)
        for side, inputs in (('baseline', before), ('para15', para15), ('para16', para16),
                             ('para17', para17), ('para14', para14)):
            require(entry[side + 'Sha256'] == (sha(inputs[path]) if path in inputs else None),
                    'Exact concurrent predecessor: ' + side + ' ' + path)
        current = (repo / path).read_bytes()
        require(entry['afterSha256'] == sha(current), 'Exact current concurrent identity: ' + path)
        kind = 'reviewed_content' if path in CONTENT_FILES else 'audit_metadata' if path in METADATA_FILES else 'review_integration'
        require(entry['kind'] == kind, 'Exact concurrent path kind: ' + path)
        if path in CONTENT_FILES:
            validate_branch(path, before[path], para15[path], 'para15')
            validate_branch(path, before[path], para16[path], 'para16')
            validate_branch(path, para16[path], para17[path], 'para17')
            validate_branch(path, para17[path], para14[path], 'para14')
            validate_union(path, value['files'][path], current)
            surah = int(Path(path).stem.removeprefix('surah-'))
            if surah == 17:
                require(current == para15[path], 'Exact reviewed Para 15 whole-Surah bytes: ' + path)
            elif surah in (19, 20):
                require(current == para16[path], 'Exact published Para 16 whole-Surah bytes: ' + path)
            elif surah in (21, 22):
                require(current == para17[path], 'Exact published Para 17 whole-Surah bytes: ' + path)
            elif surah in (15, 16):
                require(current == para14[path], 'Exact published Para 14 whole-Surah bytes: ' + path)
        elif path in ('tools/para15_publication.py', 'tools/para16_publication.py', 'tools/para17_publication.py'):
            require(current == para14[path], 'Exact published upstream publication module')
        elif path == PARA17_FIXTURES:
            require(current == para17[path], 'Exact published Para 17 fixture bytes')
        elif path == 'tools/validate_easy_hindi.py':
            require(current == para15[path], 'Exact stricter reviewed continuation validator')
    native = {side: native_methods(inputs[READER])
              for side, inputs in (('baseline', before), ('para15', para15), ('para16', para16),
                                   ('para17', para17), ('para14', para14))}
    native['current'] = native_methods((repo / READER).read_bytes())
    require(receipt['nativeMethods'] == native, 'Exact concurrent native method lists')
    baseline_methods = set(native['baseline'])
    first_added = set(native['para15']) - baseline_methods
    second_added = set(native['para16']) - baseline_methods
    require(len(baseline_methods) == 165 and len(native['para15']) == len(native['para16']) == 169
            and len(first_added) == len(second_added) == 4 and not first_added.intersection(second_added)
            and baseline_methods.issubset(native['para15']) and baseline_methods.issubset(native['para16'])
            and len(native['current']) == 173
            and native['para17'] == native['para16']
            and native['para14'] == native['para16']
            and set(native['current']) == baseline_methods | first_added | second_added
            and len(identity16['baselineNativeMethods']) == 165
            and set(identity16['baselineNativeMethods']) == baseline_methods,
            'Exactly 165 prior methods plus both independent sets of four additions')
    body_checks = verify_native_bodies({'baseline': before[READER], 'para15': para15[READER],
                                      'para16': para16[READER], 'para17': para17[READER], 'para14': para14[READER],
                                      'current': (repo / READER).read_bytes()})
    hindi_tests = verify_hindi_test_union(value['files'][HINDI_TESTS], (repo / HINDI_TESTS).read_bytes())
    para2_controls = verify_para2_test_adapter(value['files'][PARA2_TEST_ADAPTER], (repo / PARA2_TEST_ADAPTER).read_bytes())
    verify_metadata(repo, value)
    return {'files': receipt['files'], 'baselineInputs': before, 'para15Inputs': para15,
            'para16Inputs': para16, 'para17Inputs': para17, 'para14Inputs': para14,
            'baselineNativeMethods': native['baseline'],
            'nativeMethods': native['current'], 'nativeBodyChecks': body_checks,
            'hindiTestChecks': hindi_tests, 'para2TestIsolationChecks': para2_controls,
            'preservedInputs': len(value['preservedSha256'])}


if __name__ == '__main__':
    result = verified_publication()
    print(json.dumps({'integrationFiles': len(result['files']), 'preservedInputs': result['preservedInputs'],
                      'nativeMethods': len(result['nativeMethods']), 'nativeBodyChecks': result['nativeBodyChecks'],
                      'hindiTestChecks': result['hindiTestChecks'],
                      'para2TestIsolationChecks': result['para2TestIsolationChecks'],
                      **ancestry()}, indent=2))
