"""Exact integration of Para 30 with the already reviewed Para 22/29 union."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'f89cd9ea54140c6f2c39439f6807fc3243fd44be'
UPSTREAM = 'f13af502fe8d548843f4d1f4b8dbe600d68237b4'
ADDED_NATIVE_METHODS = {'juzTwentyNineDistinctClauseNotesRemainVisibleAtBothWidths'}
APP = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
APP_PREDECESSOR = ('3ffc4bd3065b3ad645a614b31d4e0f99c59a24c40c20424d2a9fe986b07d0ea2',
                   '600e64e0548edbd262e746a18cfa3b507bc24b75')
APP_ARCHIVE = 'tools/para29_clause_note_predecessors.json.gz'
APP_ARCHIVE_SHA256 = '8f813d0afb64bea17255571259a0ff37c07ce9350befcb545daf327ce6ca8988'
NEW_INPUT_SHA256 = {'docs/easy-hindi-reviews/juz-29-deep-review-2026-12-08/clause-note-cases.json': '23629d3e772b2eb43868e8a5b1292d984fe132b0fc43f4ec137e0b32dcf10d12'}
SHARED_HISTORICAL_SHA256 = {
    'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json': '32208cdedca33e254d10341a01b479e3f04c55855ed21d15bcb0f05465e693bb',
    'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json': '28d436cb303924e8709f8b28bde160fb8abc31cf18acbac243315e8185e388d8',
    'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json': '6ad81a5349e95f4b30148126d1517850b031c005cf057851e50718f7ba533380',
}

# BEGIN FROZEN PARA29 PARA30 MERGE
PRESERVED_PUBLICATIONS = {'para22_29': {'archiveSha256': '709a99b17499a9be519f05dcfbfbefae31f1034af27d7d828fc7b9a91979f326',
               'mapSha256': '5654e099fc7b7368563dae5bb291288a233dfab98302576b68172ab2db850d2d'},
 'para30': {'archiveSha256': '60e35d1715a8e001964bc9d332127fe58112c804137a63be5e20b7028dd3ff4f',
            'mapSha256': '9ce46222287f0bedd32cbd4bbf4ae63ec8504fc3a1db35b1252a2a3024691dcc'}}
TRANSITIONS = {'app/src/main/assets/easy-hindi/manifest.json': {'after': ('5df5c04ffdc483ed5a464706c5f1a58d21345b5288a8f81736a8691560a974a2',
                                                            '20c1ed9d42bc6b4b66f8aaf2095a5c06308500e2'),
                                                  'before': (('6b1f1a1994c23880b3b0b9dcde6a420bbfb1cc2b5cb03d891fd520c4d05d9640',
                                                              '9cb0323d74d0e423bec9b040564323f5ca2d6314'),
                                                             ('7d7ca974415ca4b35ef8eec4faf51e9abb31d6e8e4e77cf8934ada3120bc207f',
                                                              'ef5cdf6a5af5a80f3fc5af41ffda9dff0867cde7'))},
 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java': {'after': ('e14d7fcbee09ac6c0eeef2f1056c2532f02cb2cc3253ac8babf4812a65c84f66',
                                                                            'a28d9fba3220c8170825ef440fb0e2dca2701c4d'),
                                                                  'before': (('3ffc4bd3065b3ad645a614b31d4e0f99c59a24c40c20424d2a9fe986b07d0ea2',
                                                                              '600e64e0548edbd262e746a18cfa3b507bc24b75'),)},
 'data/easy-hindi/manifest.json': {'after': ('5df5c04ffdc483ed5a464706c5f1a58d21345b5288a8f81736a8691560a974a2',
                                             '20c1ed9d42bc6b4b66f8aaf2095a5c06308500e2'),
                                   'before': (('6b1f1a1994c23880b3b0b9dcde6a420bbfb1cc2b5cb03d891fd520c4d05d9640',
                                               '9cb0323d74d0e423bec9b040564323f5ca2d6314'),
                                              ('7d7ca974415ca4b35ef8eec4faf51e9abb31d6e8e4e77cf8934ada3120bc207f',
                                               'ef5cdf6a5af5a80f3fc5af41ffda9dff0867cde7'))},
 'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': {'after': ('d638d23bba3581dffab16d5b72e102485d7f4271893fdd6055a3582feedd00fc',
                                                                               '43ec0e167e1461f74b0a91ae0aa79b60383bb0a0'),
                                                                     'before': (('efaf6ec0d3eca35d22a8887277ead065f378d8cbe53c733be9055a3a80eaae77',
                                                                                 'a5f3659ebc3ffb51e91be7ecde3f6ffd2d83cb27'),
                                                                                ('ebf7248dd71a212d20224fc438819ea57b10300fc1fdbc441ff4e193c27bceaa',
                                                                                 'de9bee0f8e44a2727cf1066d7f4649b9003cf51b'))},
 'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': {'after': ('678f962b2401a2f2160ba4c8a83b0465f38c128d364f47943c06015b6146d2b6',
                                                                               '8f900b678f6f04ed4c053450e15f29b1935f751e'),
                                                                     'before': (('163b3b9087761f2eeb8d35dfeb764c57cd24035b650d529dcaa650bdf2789faa',
                                                                                 '28b60a2643a3a3d6a0715ef8b95376aee97e4835'),
                                                                                ('028150d65566110923d70f61493868b9562c28aacbfb9313d31c23d9c4b497d7',
                                                                                 '7792c17298f03dc0ccc4d20c5ace3e3017f826cb'))},
 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': {'after': ('a9a2aeda7bcea3f03610b0c4f51f6b50ffac6e8832c5391d9223bf62e00433a3',
                                                                               'b027ff865520172f3ac8adf00a6dca9616d532d0'),
                                                                     'before': (('991a5d8c0fe2592cde7ed71a83c11cb92d69141eaaa9c455fd8c4d054a163bf9',
                                                                                 'e9018dfff7c4aec86592fe37f09e4458c5ecbffd'),
                                                                                ('510db3095f031e41938edd2921d9ca08f6dd2657ee2423fe9f1a2013811f89fe',
                                                                                 'dc5ad9e94781c69a0df29e92b25ee151d3805561'))},
 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py': {'after': ('a61c0edf839d63dbb7c198a8b3b479ea4273199bd55c3c923afac49031f66af4',
                                                                               'c5baef4fd8788e69f24fd57f7afed997e58e2bd5'),
                                                                     'before': (('96e279e19acd8df679837e29a963f8884bbf0c6f147d2910736b79ae1f5d21b6',
                                                                                 '11e32cdfe49e7390bddebb21c4684fb9f4d226a3'),
                                                                                ('67511616d5746d69192146e7d2eef678789cda87966d7b79c200ac21d599e146',
                                                                                 'c1a1df73e333280533bb94f214e9204cbc2eabce'))},
 'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json': {'after': ('6db9970121ac0367372fbc7c3ea5ffe00c76f2b2016cc781a59a65113e43682b',
                                                                           '2ae7f56c7ae7716d796ee94cbe45f2bc7cf4e857'),
                                                                 'before': (('6c6966b6f5616c176e547016c24dbbe28f5c30fb9859a35878c862c4a22817ca',
                                                                             '989e260353620b8b3b341695fd9705b7bba9d5ae'),
                                                                            ('d09ad7562e828ba7002998b0e5df25727527803f3050e09e991ac87f2919427d',
                                                                             '09298421d89bdc10a22ceb31735291ccf4c6c03e'))},
 'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json': {'after': ('68875b0fccccf45d13495dfe269672e9f73529d32db7fb52864580fde910c700',
                                                                        'cfaed43d6a8c83eca0e24c7da0530fb4d53b570c'),
                                                              'before': (('88aa94102662db5f9ea994df714e8efe6bb1f80bb2367efc846ccee6cbf504fd',
                                                                          '424a7087a3f862631c9a0705092cd0c761b465af'),
                                                                         ('a5444dec15f5ffac380e60eeadeccbc69dd75c0472adcb6ef2f3569f327f894f',
                                                                          '57b6165aeaa60c030be652e4b7f26d5f7cc363d6'))},
 'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json': {'after': ('ed4fdd8bfe6031ae37bd05a3a0f5d115719fca15d044ea7c954dc75d7cb579da',
                                                                           '05706e8b07e0cbb1ef1b8f5bb9cc7c3e3c68a61f'),
                                                                 'before': (('e27ab6a2b5b0174fc27bfb46161ac6d2a5fe8f39663a26d1749cf33f4c556a22',
                                                                             '41cbf3d3bea435a42380ec618d392d05eb56af60'),
                                                                            ('27bbc55b8c465313a0e4d4809e6973c55f807662516d497d0b5feb609f797494',
                                                                             'c49a39a1ed8050699df17c50e319de5b06bff5e6'))},
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': {'after': ('442ed4bdb7ab9f7e437be5db584fc5b04d2bb01eed6e6bda36d81b0034503d82',
                                                                        '8c09a10901aa33b4dd07f300a3778ffd392ec9b5'),
                                                              'before': (('ab25e5821cd63b350c3200262a1090b4a5f379417ed9623990dd36799e8549bf',
                                                                          '89d2445ec40132180d9a27a60fdcc67dd1fcd681'),
                                                                         ('88353771fc952b755d8760de2ecbc58d275f349e604f66747916408ce7503c98',
                                                                          'fd522e3ea991c8424150bb3e0a0b8cfc621940f8'))},
 'tools/build_easy_hindi.py': {'after': ('173ae71d8ff803e51ecc40456ad1d71130f2545261e06f1dde469ddbf95cdaf5',
                                         'e628c8ad25b7cb9060085d714bc3325b4e4f2130'),
                               'before': (('cd58d7f51f008159e39eac4d2ee5588b2923b6a20f7d5a239f9c9aa08560c513',
                                           '690780fb5ca8cfa39459cfb9c4d3af981b79a81b'),
                                          ('ee5692cc84119c15fcae287ad8943a158806f8735836ab0de352f0af9dd2a911',
                                           'dc2ead2cd4be6d2b0bc63a80bae42e5dd36617e9'))},
 'tools/para20_publication.py': {'after': ('ef059b520f7e27f1385f406896c2b91e880ffafb6501cdf110ddf1a277b46e97',
                                           '43e34b7d519b3ed6c6653d1c9aa6a5403a7ae74f'),
                                 'before': (('4f78242564f1c29f847f18a650f53ce1856777090b3b353a552d0273d8a71d8f',
                                             'd7a65c3f10059412a75cd66d48e46cc09eb8873d'),)},
 'tools/para22_29_publication.py': {'after': ('b2a43519e41e970307c08490df6cc2a003c5450185385d421564d8d0b4dd1ef7',
                                              '44399cc0426aadc2f76c9e1509001bcfad426b6f'),
                                    'before': (('1ea256e6eef50f10ac54b4341f940bb62b286ef3154fd0b83a728963cebeb743',
                                                '5fbbd886986a492e7e2bd9eba9c2f5e57ed11d25'),)},
 'tools/para22_publication.py': {'after': ('8b3f63edeec557ba6dbf0cda6d3b426e5caf700f6adae75a98236df3c8cf665b',
                                           'da6f6e43806349edb3bcc998527bb0b771e7af2a'),
                                 'before': (('b028c8b92bbdaee69a85e5ff279a5a766ebbe1694013dbb1e6358dc59f8887e2',
                                             'bdc688e3c4bb35435e7a53a3c752711a20f89c62'),
                                            ('e1593d0a4887a72dc0f455188969448f257e661c61452ddbc3e5665d3a377701',
                                             '58f5f80a685407e8f0c2a7f2e2355f96b01ed016'))},
 'tools/para29_publication.py': {'after': ('76f91eab2ef7aa497f2e9c33418daa4c4861818e4b7685095ea473b6be173ca8',
                                           '5a5caae4a0b02778ae440bc43295214720217663'),
                                 'before': (('eb74445d2330087692b4e3a8f4b7e2debf7fbccbadf1f266e47238ed139b00dc',
                                             '481d379a84edd22753637eec726ce85f68d05d1a'),)},
 'tools/para30_publication.py': {'after': ('8f4257b8c95a4c581328eaa2d8fc8f570432ddeaca68a10a703571df57f0e1bc',
                                           'd6d26e5aa45fecadedbd16a9dd47d3012c1b4708'),
                                 'before': (('e5424318b90c86213ba328ba3596b520db6a55bac116df545f90a76c8bc9de94',
                                             '57712dbf846d35b457ab8b06aaa98ae970963f04'),)},
 'tools/test_easy_hindi_validation.py': {'after': ('ec156c4c267cbe337cc28903b42cd8eab5f41eaa044f175caccaf426135b9dbe',
                                                   '2cb752c7817b3719b9905316de68b35d66c9b437'),
                                         'before': (('5bda53d985634db1137a57531339a58d4342538353c2d2e2bad11b6fe8488914',
                                                     'f4f889f126269f6f2c8ff6aa45584e844cbd8f8c'),
                                                    ('0b1d68de377369871441f0fac42e0d8e59a7fded2ee71c1f8054b276ae377f06',
                                                     '2c61f42de84f6cf0ec01cc523094222d3620f0fc'))},
 'tools/test_para29_publication.py': {'after': ('c0ac750b2b7a110a8befa87b903d211cb1e0146364ee0df6cb67aee4dca1177f',
                                                'be2e9185cdf9cab8d392defaa27f0d5bdf985ea5'),
                                      'before': (('06a659dd35f576dc4330da5ef4840e91c29ed7f6c8dd772e93b79242c3b16fd8',
                                                  'c566f1796dbc18bd6fcc9c903007eecd1a3720cb'),)}}
# END FROZEN PARA29 PARA30 MERGE


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def published_digest(path, expected):
    entry = TRANSITIONS.get(path)
    if entry and any(expected == before[0] for before in entry['before']):
        expected = entry['after'][0]
    from para18_29_publication import published_digest as successor
    return successor(path, expected)


def published_identity(path, digest, blob):
    entry = TRANSITIONS.get(path)
    if entry and (digest, blob) in entry['before']:
        digest, blob = entry['after']
    from para18_29_publication import published_identity as successor
    return successor(path, digest, blob)


def published_edition(expected):
    from para18_29_publication import published_edition as successor
    return successor('1.3.59' if expected == '1.3.58' else expected)


def merge_historical_inputs(prior, additional):
    """Deduplicate only the three identical accepted-main fixture originals."""
    overlap = prior.keys() & additional.keys()
    require(overlap == SHARED_HISTORICAL_SHA256.keys(),
            'Only the three reviewed historical fixture overlaps are permitted')
    for path in overlap:
        require(prior[path] == additional[path] and sha(prior[path]) == SHARED_HISTORICAL_SHA256[path],
                'Shared historical fixture bytes differ: ' + path)
    return prior | additional


def historical_inputs(repo=ROOT):
    raw = (Path(repo) / APP_ARCHIVE).read_bytes()
    require(sha(raw) == APP_ARCHIVE_SHA256, 'Immutable clause-note app predecessor archive changed')
    record = json.loads(gzip.decompress(raw))
    require(record['baselineCommit'] == '7c424a436025a85fb3f4b3a94ca7425663fa7b84'
            and set(record['files']) == {APP}, 'Only the accepted clause-note app predecessor is restored')
    original = record['files'][APP].encode()
    require((sha(original), git_blob(original)) == APP_PREDECESSOR
            and APP_PREDECESSOR in TRANSITIONS[APP]['before'], 'Exact accepted app Git object required')
    return {APP: original}


def validate_publication(repo=ROOT):
    from para18_29_publication import published_identity as successor_identity, validate_publication as validate_successor
    from para22_29_publication import TRANSITIONS as previous, ARCHIVE as previous_archive
    from para30_publication import transitions, ARCHIVE as upstream_archive
    for name, mapping, archive in (('para22_29', previous, previous_archive), ('para30', transitions(), upstream_archive)):
        expected = PRESERVED_PUBLICATIONS[name]
        require(sha(json.dumps(mapping, sort_keys=True, separators=(',', ':')).encode()) == expected['mapSha256']
                and sha((Path(repo) / archive).read_bytes()) == expected['archiveSha256'],
                'An accepted publication map or archive changed: ' + name)
    require(TRANSITIONS, 'Reviewed Para 30 integration transitions are required')
    for path, entry in TRANSITIONS.items():
        raw = (Path(repo) / path).read_bytes()
        require((sha(raw), git_blob(raw)) == successor_identity(path, *entry['after']), 'Reviewed Para 30 integration input changed: ' + path)
    require(set(NEW_INPUT_SHA256) == {'docs/easy-hindi-reviews/juz-29-deep-review-2026-12-08/clause-note-cases.json'},
            'Exactly the independently authored clause-note fixture is required')
    for path, expected in NEW_INPUT_SHA256.items():
        require(sha((Path(repo) / path).read_bytes()) == expected, 'Reviewed clause-note fixture changed: ' + path)
    historical_inputs(repo)
    validate_successor(repo)
    return len(TRANSITIONS)
