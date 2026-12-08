"""Exact integration of the independently published Para 22 and Para 29 inputs.

Both original transition maps, archives and reading receipts remain immutable.
Only either branch's exact known identity can advance to the reviewed union.
"""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARA29_COMMIT = 'b3648ac661afbcfaa67cd6a9efa4a96f8999ac19'
PARA22_COMMIT = 'f977b4fb466a6efc5be9717185d7547c04df9a33'
ARCHIVE = 'tools/para22_29_native_predecessors.json.gz'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
STRENGTHENED_METHOD = 'productionTapsForEveryJuzTwentyOneAndTwentyTwoWord'

# BEGIN FROZEN PARA22 PARA29 MERGE
ARCHIVE_SHA256 = '709a99b17499a9be519f05dcfbfbefae31f1034af27d7d828fc7b9a91979f326'
TRANSITIONS = {'.github/workflows/verify-offline-content.yml': {'after': ('27e1d5a1b80a8e3e8e7fb7038646a79d1b6017e8674bd879932b253537267639',
                                                            '9905baa7bc281e462563f0d499da6df469850ba1'),
                                                  'before': (('0c66ae63f403afb2549db38628e649bced53f78ad7389092b4f3bef2271777d7',
                                                              '5c3ecc4ff13bdfdb0d3ae43c49171a85a14a381a'),
                                                             ('43c31eaf0ec38ac768370bdb99b08d1127d8afb0cb0f48da9d19236147fce185',
                                                              '0050b1162c6a268ca02f8029350e9f6c4b05dd0b'))},
 'app/src/main/assets/easy-hindi/manifest.json': {'after': ('6b1f1a1994c23880b3b0b9dcde6a420bbfb1cc2b5cb03d891fd520c4d05d9640',
                                                            '9cb0323d74d0e423bec9b040564323f5ca2d6314'),
                                                  'before': (('9c618466429f1fb436fd04784fa83ba92e20de0e9d9c56ce50b9d7e3d9dd3e9f',
                                                              '92cc042b634ef269d8854c785e66599ddea7f00c'),
                                                             ('59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d',
                                                              '4e2708e173d746843e0043e55a9bef37d85c2a78'))},
 'data/easy-hindi/manifest.json': {'after': ('6b1f1a1994c23880b3b0b9dcde6a420bbfb1cc2b5cb03d891fd520c4d05d9640',
                                             '9cb0323d74d0e423bec9b040564323f5ca2d6314'),
                                   'before': (('9c618466429f1fb436fd04784fa83ba92e20de0e9d9c56ce50b9d7e3d9dd3e9f',
                                               '92cc042b634ef269d8854c785e66599ddea7f00c'),
                                              ('59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d',
                                               '4e2708e173d746843e0043e55a9bef37d85c2a78'))},
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': {'after': ('dee3230fc8ea50e16ab2d7692d3a5f88bf9b4609d67b13478d02995647c90713',
                                                                                               '2275613a047cc661cfe3eeca6b2623a3b3227241'),
                                                                                     'before': (('dee3230fc8ea50e16ab2d7692d3a5f88bf9b4609d67b13478d02995647c90713',
                                                                                                 '2275613a047cc661cfe3eeca6b2623a3b3227241'),
                                                                                                ('03f890ddf5199b7f791baba8028ecb2a6a7f930b5c5b32168f360321fac5d25c',
                                                                                                 '351edf72d91a307cb0c1d48d845266c67c71acc0'))},
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': {'after': ('4b447bad817d60eff2fea85c2f75ac61e722950a5c64edf487778d48d487b930',
                                                                                    '8d0b23bbe81b80b7603160c3e187f96e923b7152'),
                                                                          'before': (('ef2daa1edafae0b9093daf859219d1a6901c3b1a0b6a2bda3215844e04fe47c9',
                                                                                      '1469a50cabbdadf4c7e8f6c08fbb1611d5c785ac'),
                                                                                     ('bdce4fc479e1f2c7dfb47e6e80c0116b0d17a73c05f286a976cd4d0520f8d10e',
                                                                                      'b62fddede75905c33a8960715876bf9ef6f097ce'))},
 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py': {'after': ('96e279e19acd8df679837e29a963f8884bbf0c6f147d2910736b79ae1f5d21b6',
                                                                               '11e32cdfe49e7390bddebb21c4684fb9f4d226a3'),
                                                                     'before': (('074ce46060d5020e8abfd4f4c7d105708bdb111e5ceaaa5d25d92181d2043069',
                                                                                 '2101656943c2c7847376d4a44ca09281c309f601'),)},
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': {'after': ('ab25e5821cd63b350c3200262a1090b4a5f379417ed9623990dd36799e8549bf',
                                                                        '89d2445ec40132180d9a27a60fdcc67dd1fcd681'),
                                                              'before': (('8a020fa228796ddef58d9cd9ff22dc93e324a53dff4182ecd8d28165610e50dd',
                                                                          '7566cc6c8aba8cb1ad50217ee99dac393895385c'),
                                                                         ('640f4afc5cf3a5e9270f80c3bbb24e5df2ed6f4d69aee71fa848011946fd7073',
                                                                          '718178828b4fb425262592e3b9cc3404184acf05'))},
 'tools/build_easy_hindi.py': {'after': ('cd58d7f51f008159e39eac4d2ee5588b2923b6a20f7d5a239f9c9aa08560c513',
                                         '690780fb5ca8cfa39459cfb9c4d3af981b79a81b'),
                               'before': (('212e3255ce3f469c940916335dfaa8c9336848220285fce93cb2f1e851c08952',
                                           '079db6dddb416046e0555e92ab9868fa35508dcc'),
                                          ('bccb565c8c20bb63d816eb1c8876734af3af46bc2452c4fc7a1d8bbe3238e7dc',
                                           'cc3d7a49954847d1fc653672616e490e167024ac'))},
 'tools/para22_publication.py': {'after': ('b028c8b92bbdaee69a85e5ff279a5a766ebbe1694013dbb1e6358dc59f8887e2',
                                           'bdc688e3c4bb35435e7a53a3c752711a20f89c62'),
                                 'before': (('8d901fb7f31666bc5caa474707fb5d96997b0d7de11d1f8d8f729ec0015d22e8',
                                             '6547d4d1d333ffd6e9627cc81c54f0f18db2f0d1'),)},
 'tools/para29_publication.py': {'after': ('eb74445d2330087692b4e3a8f4b7e2debf7fbccbadf1f266e47238ed139b00dc',
                                           '481d379a84edd22753637eec726ce85f68d05d1a'),
                                 'before': (('658963e859a90b6969317d4d31e10eea6626678d605007c45e0f9334831caf4a',
                                             '593c090011e72a7f2954d92dd9577e3d67265943'),)},
 'tools/test_para29_publication.py': {'after': ('06a659dd35f576dc4330da5ef4840e91c29ed7f6c8dd772e93b79242c3b16fd8',
                                                'c566f1796dbc18bd6fcc9c903007eecd1a3720cb'),
                                      'before': (('a89135f8b8e30677e5d6bbfafa54c47c43de68d9ccffbe902e2e155c81105e37',
                                                  'f56aee373669d2c806d2d7046b88c410e9d3112a'),)}}
# END FROZEN PARA22 PARA29 MERGE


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
    from para30_publication import published_digest as successor
    return successor(path, expected)


def published_identity(path, digest, blob):
    entry = TRANSITIONS.get(path)
    if entry and (digest, blob) in entry['before']:
        digest, blob = entry['after']
    from para30_publication import published_identity as successor
    return successor(path, digest, blob)


def published_edition(expected):
    from para29_30_publication import published_edition as successor
    return successor('1.3.58' if expected == '1.3.57' else expected)


def read_archive(repo=ROOT):
    raw = (Path(repo) / ARCHIVE).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Immutable Para 22/29 integration archive changed')
    record = json.loads(gzip.decompress(raw))
    require(record['para29Commit'] == PARA29_COMMIT and record['para22Commit'] == PARA22_COMMIT,
            'Exact accepted Para 22 and Para 29 predecessors required')
    for branch in ('para22', 'para29'):
        native = record[branch]['nativeSource'].encode()
        require((sha(native), git_blob(native)) == tuple(record[branch]['nativeIdentity'])
                and tuple(record[branch]['nativeIdentity']) in TRANSITIONS[NATIVE]['before'],
                'Native predecessor differs from its accepted branch: ' + branch)
    return record


def verify_native_source(source, predecessor, repo=ROOT):
    from para22_publication import ADDED_NATIVE_METHODS as added22
    from para29_publication import ADDED_METHODS as added29, native_method_bodies
    from para29_30_publication import ADDED_NATIVE_METHODS as clause_note_additions
    record = read_archive(repo)
    baseline = native_method_bodies(predecessor)
    ours = native_method_bodies(record['para29']['nativeSource'])
    upstream = native_method_bodies(record['para22']['nativeSource'])
    from para18_29_publication import accepted_para29_native, verify_native_source as verify_successor
    current = native_method_bodies(accepted_para29_native(repo))
    require(len(baseline) == 169 and set(ours) == set(baseline) | added29 and len(ours) == 173
            and set(upstream) == set(baseline) | added22 and len(upstream) == 174,
            'Exact original branch inventories required')
    require(all(ours[name] == body for name, body in baseline.items()),
            'Original Para 29 publication changed an accepted native body')
    changed = {name for name, body in baseline.items() if upstream[name] != body}
    require(changed == {STRENGTHENED_METHOD}, 'Only the accepted Para 22 traversal was strengthened')
    old_call = 'verifyTraversal(33, 31, 36, 27, 169, 2638, 12, width);'
    new_call = 'verifyTraversal(33, 31, 36, 27, 169, 2638, 12, width, true);'
    require(baseline[STRENGTHENED_METHOD].count(old_call) == 1
            and upstream[STRENGTHENED_METHOD] == baseline[STRENGTHENED_METHOD].replace(old_call, new_call),
            'Exact accepted Para 22 exhaustive traversal change required')
    expected = ours | upstream
    require(len(expected) == 178 and set(current) == set(expected) | clause_note_additions and len(current) == 179,
            'All 178 accepted native methods and the named clause-note regression are required')
    for name, body in expected.items():
        require(current[name] == body, 'Accepted native test body changed: ' + name)
    return verify_successor(source, repo)


def validate_publication(repo=ROOT):
    from para29_30_publication import published_identity as successor_identity, validate_publication as validate_successor
    from para22_publication import TRANSITIONS as transitions22, ARCHIVE_SHA256 as archive22
    from para29_publication import TRANSITIONS as transitions29, ARCHIVE_SHA256 as archive29
    record = read_archive(repo)
    for name, transitions, archive in (('para22', transitions22, archive22), ('para29', transitions29, archive29)):
        digest = sha(json.dumps(transitions, sort_keys=True, separators=(',', ':')).encode())
        require(digest == record[name]['transitionMapSha256']
                and archive == record[name]['originalArchiveSha256'],
                'An original publication map or archive identity changed: ' + name)
    require(TRANSITIONS, 'Reviewed merge transitions are required')
    for path, entry in TRANSITIONS.items():
        raw = (Path(repo) / path).read_bytes()
        require((sha(raw), git_blob(raw)) == successor_identity(path, *entry['after']), 'Reviewed integration input changed: ' + path)
    validate_successor(repo)
    return len(TRANSITIONS)
