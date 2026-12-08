"""Exact Para 29 successors without rewriting historical review evidence.

This module authenticates publication inputs and unchanged native test bodies.
It does not claim that the historical native runs executed the new checkout.
The original accepted-main bytes are restored only for historical replay.
"""
import gzip
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'da72868e700a417f613155590fb3a2441bf17ccb'
ACCEPTED_MAIN = '7c424a436025a85fb3f4b3a94ca7425663fa7b84'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
ARCHIVE = 'tools/para29_previous_inputs.json.gz'
ADDED_METHODS = {
    'juzTwentyNineDeepReviewLiteralTargetsAtBothWidths',
    'juzTwentyNineDeepReviewReverseTargetsAtBothWidthsAndLayouts',
    'juzTwentyNineDeepReviewWordMeaningsAtBothWidths',
    'juzTwentyNineSuppliedPredicateDoesNotSelectANeighbor',
}
from para29_30_publication import ADDED_NATIVE_METHODS as CLAUSE_NOTE_ADDED_METHODS
CURRENT_ADDED_METHODS = ADDED_METHODS | CLAUSE_NOTE_ADDED_METHODS

# The publication map below is frozen only after the reviewed inputs settle.
# BEGIN FROZEN PARA29 IDENTITIES
ARCHIVE_SHA256 = 'f41b46665e0c90b02d9e3f2ab305e309727ac04be67c9be91d855ec691aa1b01'
TRANSITIONS = {'.github/workflows/verify-offline-content.yml': (('f8b105c4282aa38f07a1f78bb7d8d17d35104b6cc9531123f7de676231c7c76a',
                                                   '9d1dbbe55ef01e7e3539e6fa232db2dfacd2be15'),
                                                  ('0c66ae63f403afb2549db38628e649bced53f78ad7389092b4f3bef2271777d7',
                                                   '5c3ecc4ff13bdfdb0d3ae43c49171a85a14a381a')),
 'app/src/main/assets/easy-hindi/068.json': (('6ecbf31a78261eb2f96211bb9a663ede94f3041a4ccfbd5dcfad23eefabfe1bc',
                                              '3f1588c7dd2c166b187a4dfda1466b0efc75db17'),
                                             ('eb9e822b95acf4845eb300461a3c1be5bc37c1f9648eb7871ebb83e6cf643774',
                                              'a275358f30286eea5b12166478f1b799baabd053')),
 'app/src/main/assets/easy-hindi/069.json': (('1364a9652095279b98a3d0f23e0bcd94122f2ed9f1d116dbb2ea5e64dec92bed',
                                              '5f626c53bf697aa701bbf0bc08192d3cbab12a90'),
                                             ('4936f96cfaa66fcbedf16f75ab5031f4985b9443afef01e178a214989efe6947',
                                              'afbd5078a0c0dad1a11828bde9c41ea66d0771c5')),
 'app/src/main/assets/easy-hindi/070.json': (('130d526efc4ce33cf482aaee29748a1f504760c54b1bfeee08a7526fe8877d90',
                                              'c488bdf285cd06927109f0fc38adc4a8e86bc96b'),
                                             ('99165af809ff42d9d6c306c96bd175d3dceb93482b6aba68dd55863a38e43b68',
                                              'c9f28528e129208a579966c7435f8338456866ce')),
 'app/src/main/assets/easy-hindi/071.json': (('dd90cfc085fe2b9d6491bbefea0c3994517d2b5e3a1c72a5ab8b7996d955d10b',
                                              '6e4b1afa01cef0e43ccd306811abe6d7afc32c1e'),
                                             ('4e3c3006f3f2f2a7a08328847de85bc7f13d1d8c5faf2be9ca10a37beb638e31',
                                              '1d376b5ee4c1f0868a116ec7dabd9301636caa99')),
 'app/src/main/assets/easy-hindi/072.json': (('7f7dcf4c8248589ea0002fe9d43ef5a8f633bb77fc62feec4b564473fe3c705b',
                                              '0112038c69e9b5758e7517695184ab01d878b8d3'),
                                             ('7448edb00f36c1dd1c0881aa7c8ae721e007404c1506619948ec20fe45761942',
                                              '7c3ea2dd7da6be9b7382b17587406c6e05d6b8ae')),
 'app/src/main/assets/easy-hindi/073.json': (('d8ab114aa4d52535cd136bedd1b81ec81e32fa7ec66039e090c0bd5e3d0c0d60',
                                              '4761a41c46b781e48c5d8c061a3b1d5066368880'),
                                             ('05fae638efe4cc7755a4596bd3ef01390a07e499d77dfab4ce5ab847f4ee9c9f',
                                              '94c1db633832e6df866948cdba119edefd3eb026')),
 'app/src/main/assets/easy-hindi/074.json': (('7ebbe19527a33c9d2adc7c22f56fe75571399815e63c4fee8e719d15f04c19f1',
                                              '57763f3590ae59c0be1d288c3d238871229f6423'),
                                             ('b7bf396789cf35804a162188cf7d492c30cf6cb2e714acce5f0b24c411c98ff8',
                                              'b034f91e2812174d8891b9774ed3bc7baf185003')),
 'app/src/main/assets/easy-hindi/075.json': (('bfebb84fcafa49f5a694bc62f3d0ab86bf70e1a151873f65301f688d8262380e',
                                              '1a7c9ca13f0ba7d204c7d29b7af6fda743995436'),
                                             ('e6d99b73eeaf9a5325db90b5eddbbf26f6bff68942780ff180317369c15cf051',
                                              'd988074c50f7f89a8ff90ae75b711258e1521088')),
 'app/src/main/assets/easy-hindi/076.json': (('53ba2ec6355832efdc0171293b4712c15b3bf8cfcf1e6ab0c4231e82fea4a3db',
                                              'e6862442410cc46762d835bb637605d4ab754d57'),
                                             ('126a7f187f2fc7a254687e976cb0d7e3e01d05328946739c017fe2a075faafa2',
                                              '74c23acf9515e2adad1ccf85c6b1662750f766d8')),
 'app/src/main/assets/easy-hindi/077.json': (('57adab8815ec4f168b9a72fdf20460324fd62eed6a130a52019df596195425ae',
                                              '0c3ab2a63ae4ac8a19a2b114c207f4804f1d9c52'),
                                             ('47a9921b0b9fc101fc15ad910a50c7357268e2b1cd484ca5c1385f0bccb6f40a',
                                              'a4daa82f43942ea5a5b3648b21b1ed439eba6d35')),
 'app/src/main/assets/easy-hindi/manifest.json': (('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4',
                                                   'cb52882d210ade9d45505e62b799ac50384408fd'),
                                                  ('9c618466429f1fb436fd04784fa83ba92e20de0e9d9c56ce50b9d7e3d9dd3e9f',
                                                   '92cc042b634ef269d8854c785e66599ddea7f00c')),
 'data/easy-hindi/068.json': (('d4c2ed83a155cdb11505eb69d49a1ebc71259a8c4ecea9df054f20c2d93d336a',
                               'a6a9af4cf8dc35cf4a5c85ab7606d3712a7a2c37'),
                              ('e12debb537c59ff340ad70ca36aaea033d6d9e39401ce6805246878a236877b9',
                               '8ce5b81a5e8581d87a18ca5d2250c28ea0ce0d1f')),
 'data/easy-hindi/069.json': (('68138822d09e3c6693f20080779ad9f6016eabd95aff578823ecc99c3a5a6c36',
                               '60e18c37dc67dde9438d59974f3204151ace6545'),
                              ('89293de1804d717f912b03ed8c86dda26203cce1f8a7a811fa8189ea4fa51a60',
                               '41fcf19324f11fc07be9aca8e600bee51fbd3584')),
 'data/easy-hindi/070.json': (('d6ec62ced83342a00e2ecaee72b19ad841f95645508c1bb1e01693a6758fde68',
                               'a639f88fbfbc215da51e3d10f9df0395eda87fe7'),
                              ('27164bf70153981fd34abe67e0933fae86a01824deab4d082f0d01f8209bcfa6',
                               '6a0442cfd4f69f77ab2f35ef8a9ca774498eac96')),
 'data/easy-hindi/071.json': (('cf4a6b1e7fa524f5c239f0cd06bc313ad643e61d9708451231309352fbc5a86a',
                               '57fe6b666838ffdaabaac92b749f7d8c980b6f75'),
                              ('653a4652f70d2b60da79cfc3364f32e85d859de5e5a253da1a05d3f213829750',
                               '8594bb4b65cc8e51b9cb6119b3fb5e23ab13c024')),
 'data/easy-hindi/072.json': (('3f2f5b0c25120c12091a473499d5489c944384c037eb01cc1a89775677b3263d',
                               'bff8466154da893778fcfcec2d6967afe586a300'),
                              ('290ff83467a1d31d9855cdbd2a40844450e748c4414fd545bcbd7c66590c6d9c',
                               '6ca70400c93681806dec0beeaf703e0dbe80ad5a')),
 'data/easy-hindi/073.json': (('9a7e8e12a57c7517c9e9cc0193cbef0c414a7e73ef13cb23597975349a75b54c',
                               'decd267e3c2136ff4c36dc848f540ed90c5272bb'),
                              ('fbd91d374a472a77173215ed716e99371a2b456cf6af9da1a34deb14c59d8148',
                               '8f8664122517e1aaa1859db8354090b2a07f8bfc')),
 'data/easy-hindi/074.json': (('505263a09a341d7a5c7b4389025120418aee0272b1603e0076881acdefd4fe81',
                               'a89faab832db5b77b220532c127e82e1baffad22'),
                              ('b5fdf4399bb5a735ac382d71a6535a86984a4710cc5d2bb9d0a03724d68c1a9b',
                               '739307f9e75864f46ef85333915b9b63d928a1a8')),
 'data/easy-hindi/075.json': (('d5ea38b36eb62cd463fefbc0e617c8fa05cd2aced42538e95e48dd3d8a1b8d26',
                               '5eb9f25dc29f22557f02bc4c675b5b37a3dc525c'),
                              ('ee793c0b635213faa40469b55479544bc9d909a4a31cc53210fd411d43ca2ece',
                               '5ec1db934cccd40274f9df3dc330a16f183cfc7c')),
 'data/easy-hindi/076.json': (('bc03429ef8255ed23ace4416b0af5ef1f897fcd9fb871da9e605ddf71bcb4e18',
                               '0f5e96a47496f6d7f3c4882ff4cc308d368af555'),
                              ('86b915b2c3a6a74a31f188eddc7ff9eb2b422cc9e0e53a838d38b7026da044dc',
                               '31798b4282d912e21ef10966c82ee9dcdd261f68')),
 'data/easy-hindi/077.json': (('bc1e5f212e2832e39dfbb6ab64966525de35585055565416fc9de69676b5c7c1',
                               '66553850654d3606f920225f2f844eb305bec2b1'),
                              ('d18208985603912413f7d020526640949d747d5ff73c5acdb8a68c465d0f83ee',
                               'c1bee3ed08da321981c87e9164884e3bf39dc66a')),
 'data/easy-hindi/manifest.json': (('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4',
                                    'cb52882d210ade9d45505e62b799ac50384408fd'),
                                   ('9c618466429f1fb436fd04784fa83ba92e20de0e9d9c56ce50b9d7e3d9dd3e9f',
                                    '92cc042b634ef269d8854c785e66599ddea7f00c')),
 'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': (('ebf7248dd71a212d20224fc438819ea57b10300fc1fdbc441ff4e193c27bceaa',
                                                                      'de9bee0f8e44a2727cf1066d7f4649b9003cf51b'),
                                                                     ('efaf6ec0d3eca35d22a8887277ead065f378d8cbe53c733be9055a3a80eaae77',
                                                                      'a5f3659ebc3ffb51e91be7ecde3f6ffd2d83cb27')),
 'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': (('028150d65566110923d70f61493868b9562c28aacbfb9313d31c23d9c4b497d7',
                                                                      '7792c17298f03dc0ccc4d20c5ace3e3017f826cb'),
                                                                     ('163b3b9087761f2eeb8d35dfeb764c57cd24035b650d529dcaa650bdf2789faa',
                                                                      '28b60a2643a3a3d6a0715ef8b95376aee97e4835')),
 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': (('510db3095f031e41938edd2921d9ca08f6dd2657ee2423fe9f1a2013811f89fe',
                                                                      'dc5ad9e94781c69a0df29e92b25ee151d3805561'),
                                                                     ('991a5d8c0fe2592cde7ed71a83c11cb92d69141eaaa9c455fd8c4d054a163bf9',
                                                                      'e9018dfff7c4aec86592fe37f09e4458c5ecbffd')),
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': (('1f306f9eb48692251c06bbf1ba05bc73f9b5cbed9516cc4b49f272565dbcf64d',
                                                                                      'e1ba23a8005a18eabc0a7c6aca25c4fb9ae42b0c'),
                                                                                     ('dee3230fc8ea50e16ab2d7692d3a5f88bf9b4609d67b13478d02995647c90713',
                                                                                      '2275613a047cc661cfe3eeca6b2623a3b3227241')),
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': (('e8097c3b5042978e47f88a2c86d539682fd8960217f4ea5f5414759599425e5c',
                                                                           '5679da9c512a559f62a7a275785812f1aaea1afb'),
                                                                          ('ef2daa1edafae0b9093daf859219d1a6901c3b1a0b6a2bda3215844e04fe47c9',
                                                                           '1469a50cabbdadf4c7e8f6c08fbb1611d5c785ac')),
 'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json': (('32208cdedca33e254d10341a01b479e3f04c55855ed21d15bcb0f05465e693bb',
                                                                  '891207db94362c0dc9cd26ccff19fee194d5d987'),
                                                                 ('6c6966b6f5616c176e547016c24dbbe28f5c30fb9859a35878c862c4a22817ca',
                                                                  '989e260353620b8b3b341695fd9705b7bba9d5ae')),
 'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json': (('28d436cb303924e8709f8b28bde160fb8abc31cf18acbac243315e8185e388d8',
                                                               '85c3647cb2a4496f687996bf4a291abd0a1ed86d'),
                                                              ('88aa94102662db5f9ea994df714e8efe6bb1f80bb2367efc846ccee6cbf504fd',
                                                               '424a7087a3f862631c9a0705092cd0c761b465af')),
 'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json': (('6ad81a5349e95f4b30148126d1517850b031c005cf057851e50718f7ba533380',
                                                                  '142f8c9dfcdbf7d3d66b97f0e8d306761594ba94'),
                                                                 ('e27ab6a2b5b0174fc27bfb46161ac6d2a5fe8f39663a26d1749cf33f4c556a22',
                                                                  '41cbf3d3bea435a42380ec618d392d05eb56af60')),
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (('90a5f74426ef7712347c3b923545979bd098eedefedd13bd2b5420f05d315b5e',
                                                               'a72175a45074b2951f6e71fafaf80ef1742c4064'),
                                                              ('8a020fa228796ddef58d9cd9ff22dc93e324a53dff4182ecd8d28165610e50dd',
                                                               '7566cc6c8aba8cb1ad50217ee99dac393895385c')),
 'source-vault/easy-hindi/surah-068.json': (('c5b4814901260d06e4f56b023a21bd77178a1821837dab646e44f55c74ccdd7a',
                                             'c5c91b630f69dd19b81df759b418d6b4831b0d05'),
                                            ('c1ae16fc5fb0de5e915807b4f9f52ac699c010e11a87a03f2145b99b61f2feab',
                                             'ad5773b2bee81b65e0fd9c40a01737e86ce45904')),
 'source-vault/easy-hindi/surah-069.json': (('99235812a5920edb475e42f14430a0420462be9dce634f7039837923aceedfad',
                                             'c364c3323ce1d12cab48d01317d57763d6d9be5f'),
                                            ('1a552ddea858a0fe4834f7ddaaf5bf173c338a0fae1974c5df27dafcb0f753f4',
                                             '5168f50ebae225659864716c278835a204b6049e')),
 'source-vault/easy-hindi/surah-070.json': (('ba03d2c90ec8fe6fbf705826ba2c8fcb57b48de075bb55302e3f4a5945d18fc8',
                                             '5bbf2941aab845c111ba0db64a0ac9cd064696b2'),
                                            ('c33164390d975bd8ee61d218255bab2bba2714851b9056bc9e4f9d79b855ff92',
                                             '8f8bd7ddd0a5fed9a18bf5da5ba0f449a6f8dfba')),
 'source-vault/easy-hindi/surah-071.json': (('c59c524d4f7c477d361eedf3236d537717220761d92f908b647e22983b73fd3a',
                                             '3bf19de3b680814a7ed38136a02af7c95cdc24ba'),
                                            ('ab1fc7ba458a44f9c11b5eb62e5bcb7df91922f545421597d45bf5cc33251979',
                                             'f381fd7a6bf542648148899409aaa294871e498d')),
 'source-vault/easy-hindi/surah-072.json': (('ea8310c1bf2bce9b24a7f33e6abd0d9edd664d3553f9e42da2f42a03f22cdebf',
                                             '37c7ab010f04ecbe1e50fca7d86059925e23fe4a'),
                                            ('c676ef5c17def54406e2359eee4a2d46ee6d1bec522a2c8fecdaa0cee553eaa2',
                                             '1e995c16d9b8aa0433b3451ee08646698442c2d4')),
 'source-vault/easy-hindi/surah-073.json': (('7edafe4d6ee5f6e5d6559e8912905874762e9a28c123fca3b5a8cbba3fa19a90',
                                             '9f7b3fcc6edb827e78437ed96ec3e4747dba4ce8'),
                                            ('48b5d1222dd5fcab6df5f2e22eda0a9eeaf66c30110b628a286ae9c501957202',
                                             'fc089953cf8476c2bd5557949af4d074dfec1645')),
 'source-vault/easy-hindi/surah-074.json': (('0205489a4d5c5bed7128b752187bf91264426b06bc8127db7fac08b2fcc1358d',
                                             '319b0d4806a6195a9bb0b2009ce7c70c15244848'),
                                            ('816b59ef410b22f853ce417ca55f1e6b7890e82c7cde9de26840ba0fa813836c',
                                             'e2e081e100cc086c7ca7966f3e7d865bb24a2d53')),
 'source-vault/easy-hindi/surah-075.json': (('63e668d1ed53cc8c5c952f845b44f0a1a5329ab6055fa078101524205b995bbf',
                                             '8f76cb8f62686c1a8c5ce5fe5c8361e473fe2edb'),
                                            ('fafce42a21549d009b7422f7a6ab02b894ec7b60d3682b760b2d1c1026221f3c',
                                             'cfcf71ab0ad6b0c80893417b4797f4153c97a994')),
 'source-vault/easy-hindi/surah-076.json': (('d14d6b492aad0a10c52317c446c00beea036e4cfaded49daaf62e90d8f2d20cc',
                                             '0b8d1f1aa741b8c023580f2bf8be02f622d347f8'),
                                            ('15280bbc5fc6ce6355beef5170efb7d64afb4fc456f0cbfdb4bf7947138bceb7',
                                             '0b44fdaf4dd5ec9ebd4ec24c1ca6f6d8f14ddee3')),
 'source-vault/easy-hindi/surah-077.json': (('06f97cd3d2720a1987a5aba8742fc31655c0cfc59938fc840eee860b7b129112',
                                             '94e0602ecbc9663f646d8da723634d3fbe2e30b1'),
                                            ('4cb8b8c8ea0cc9731d8ae989e3f5b70dfc20b6822beca257a3f5a7f6b0191c33',
                                             'ac0e67224324e1ee629de784860c448a40b98786')),
 'tools/build_easy_hindi.py': (('f6ba09350a011263c474f424939e627e158553825def0cca2c9a6b943ad20d10',
                                'f189d30394143a7f3acd59088e0903a1d514311a'),
                               ('212e3255ce3f469c940916335dfaa8c9336848220285fce93cb2f1e851c08952',
                                '079db6dddb416046e0555e92ab9868fa35508dcc')),
 'tools/para19_publication.py': (('8c6422ca188865496826fa91e91d129833d30279179fe0554514f05810111eb7',
                                  'ddd8e9f5cea5497714b6aed9d8f6532f14094161'),
                                 ('a316c68d207ee011b5816ea09d596bd0e664d5e668133f4743eacaa433cc5d5e',
                                  '9600ff907971251968ff421a01785d47c812f513')),
 'tools/test_easy_hindi_validation.py': (('8d7efa428f0b52071ea4c6ae396fae5fbef35a544ceb41d61e0f7f25f15fe162',
                                          'de369e5495aadb71c6c5fc1018ad081c9c0e845e'),
                                         ('5bda53d985634db1137a57531339a58d4342538353c2d2e2bad11b6fe8488914',
                                          'f4f889f126269f6f2c8ff6aa45584e844cbd8f8c'))}
# END FROZEN PARA29 IDENTITIES


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0][0]:
        expected = transition[1][0]
    from para22_29_publication import published_digest as merged_digest
    return merged_digest(path, expected)


def published_identity(path, digest, blob):
    transition = TRANSITIONS.get(path)
    if transition and (digest, blob) == transition[0]:
        digest, blob = transition[1]
    from para22_29_publication import published_identity as merged_identity
    return merged_identity(path, digest, blob)


def read_archive(repo=ROOT):
    raw = (Path(repo) / ARCHIVE).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Immutable Para 29 predecessor archive changed')
    record = json.loads(gzip.decompress(raw))
    require(record['baselineCommit'] == BASELINE and record['acceptedMainCommit'] == ACCEPTED_MAIN,
            'Exact Para 29 predecessor ancestry required')
    native = record['predecessorNativeSource'].encode()
    require((sha(native), git_blob(native)) == TRANSITIONS[NATIVE][0],
            'Para 29 native predecessor differs from its published Git object')
    return record


def historical_inputs(repo=ROOT):
    """Only previously unarchived accepted-main files enter the old snapshot."""
    return {path: value.encode() for path, value in read_archive(repo)['replayFiles'].items()}


def published_native_methods(expected):
    """Keep the immutable inventory and both independently reviewed additions."""
    from para22_publication import ADDED_NATIVE_METHODS
    from para18_publication import ADDED_METHODS as added18
    additions = CURRENT_ADDED_METHODS | ADDED_NATIVE_METHODS | added18
    require(len(expected) == len(set(expected)) == 169
            and not set(expected) & additions, 'Exact accepted native inventory required')
    return list(expected) + sorted(additions)


def native_method_bodies(source):
    # The committed suite uses this uniform top-level method format. Reject
    # unrecognized/disabled annotations instead of silently overlooking them.
    pattern = re.compile(r'^    @Test[ \t]+public void (\w+)\([^\n]*\)[^\n{]*\{\n.*?^    \}', re.M | re.S)
    matches = list(pattern.finditer(source))
    result = {match.group(1): match.group(0) for match in matches}
    require(len(matches) == len(result) == len(re.findall(r'@Test\b', source))
            and not re.search(r'@Ignore\b', source),
            'Every native test must remain uniquely named and enabled')
    return result


def verify_native_source(source, predecessor):
    from para22_29_publication import verify_native_source as verify_merged_native_source
    return verify_merged_native_source(source, predecessor)


def validate_native_publication(repo=ROOT):
    record = read_archive(repo)
    return verify_native_source((Path(repo) / NATIVE).read_text(), record['predecessorNativeSource'])


def validate_publication(repo=ROOT):
    """Check exact current bytes; separate runtime receipts report actual runs."""
    from para22_29_publication import published_identity as merged_identity, validate_publication as validate_merge
    repo = Path(repo)
    require(TRANSITIONS, 'Para 29 publication identities have not been frozen')
    for path, (before, after) in TRANSITIONS.items():
        raw = (repo / path).read_bytes()
        require(before != after and (sha(raw), git_blob(raw)) == merged_identity(path, *after),
                'Reviewed Para 29 successor changed: ' + path)
    integration_files = validate_merge(repo)
    methods = validate_native_publication(repo)
    return {'reviewedSuccessorFiles': len(TRANSITIONS), 'integrationSuccessorFiles': integration_files,
            'retainedNativeTestBodies': 167, 'acceptedUpstreamNativeTestBodies': 180,
            'historicalPara22NativeTestBodies': 174,
            'upstreamStrengthenedNativeTestBodies': 1,
            'newNativeMethods': len(CURRENT_ADDED_METHODS), 'para18NativeMethods': 6,
            'para18CorrectedNativeTestBodies': 1, 'currentNativeMethods': methods,
            'historicalNativeRunReclaimed': False}


if __name__ == '__main__':
    print(json.dumps(validate_publication(), sort_keys=True))
