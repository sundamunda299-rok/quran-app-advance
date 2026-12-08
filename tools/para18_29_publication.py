"""Exact Para18 / Para29 merge successors and authenticated replay inputs.

Original publication maps, archives, reading ledgers and runtime receipts stay
unchanged. This module authenticates the accepted branch union; it does not
claim that an earlier Android run exercised the merged application.
"""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '9eb563d055c4d515138cb4c1da32d8cfd959fb70'
UPSTREAM = 'ff72bb15fc462d1f83ea4fdd48703e4284871b50'
REPLAY_BASELINE = 'f13af502fe8d548843f4d1f4b8dbe600d68237b4'
EARLIER_BASELINE = '7c424a436025a85fb3f4b3a94ca7425663fa7b84'
ARCHIVE = 'tools/para18_29_predecessors.json.gz'
NATIVE = 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
CORRECTED_METHOD = 'reviewedJuzTenToTwentyPhrasesKeepCompleteMeanings'

# BEGIN FROZEN PARA18 PARA29 MERGE
ARCHIVE_SHA256 = '5ca6bd14c98e2c73f865e79325c05bf57f61db25b110b29c0994712498871ea6'
PRESERVED_PUBLICATIONS = {'appArchive': '8f813d0afb64bea17255571259a0ff37c07ce9350befcb545daf327ce6ca8988',
 'para18': '2ac4665ac4f2facc2283945e80814f8abb56eca6350563b3e630cc6d798da6fa',
 'para29_30': '001bbcba5b7b0c748c3e5855d8a812c4b7cadffa56562930f6a1a535a40c5af6'}
TRANSITIONS = {'.github/workflows/verify-offline-content.yml': {'after': ('6016acca137c994e51cff5aa2ceae6953e06473a91a137dcc8ccfa590279ce9d',
                                                            'e3b02f78510d9a531f3ccd830a4407ff64e731b4'),
                                                  'before': (('27e1d5a1b80a8e3e8e7fb7038646a79d1b6017e8674bd879932b253537267639',
                                                              '9905baa7bc281e462563f0d499da6df469850ba1'),
                                                             ('319b5ac11fb1421dac3673d78d91e777b75138b75101e420c2e629f4545b48a4',
                                                              '43f97f8734bcacf04e313aeb65992869a3b9b9a2'))},
 'app/src/main/assets/easy-hindi/023.json': {'after': ('237f56103ca9ab84be90366cf7057e54938c848b0f1558ae4fbb792402c7e1da',
                                                       'c33391733f6b6d3ea2a47a445c90337f88d134a8'),
                                             'before': (('3b59fb75fd8fcf9e91ec0460fcc7e0b507aff4356fdab7845efb0f250b6726b7',
                                                         '9ae432a8e861d754fa5a303733b424e57551836b'),
                                                        ('237f56103ca9ab84be90366cf7057e54938c848b0f1558ae4fbb792402c7e1da',
                                                         'c33391733f6b6d3ea2a47a445c90337f88d134a8'))},
 'app/src/main/assets/easy-hindi/024.json': {'after': ('179470c8a03fc43791b0229f4d3f8e4a9223bfb578ae2bb99d6511767f10e6e1',
                                                       '3f11efb4600ad074ea9e15271882a0ce499927ed'),
                                             'before': (('6418146f4660c78d6d6df98915b0e5517c323acdf5f7835e4b73fb5beb43aa59',
                                                         'f2c3a147c603f83ca8238e7f3e4e2fd46aa9846d'),
                                                        ('179470c8a03fc43791b0229f4d3f8e4a9223bfb578ae2bb99d6511767f10e6e1',
                                                         '3f11efb4600ad074ea9e15271882a0ce499927ed'))},
 'app/src/main/assets/easy-hindi/025.json': {'after': ('07f4bb87a788f407201495e28afc5617ae706607db411df585a8ab6ae1ac04de',
                                                       '99a153a5d03b0233807b0a96b1bac06531797f42'),
                                             'before': (('029c8fd6e929979f23765da05b53c139271b9159b657bf75df41ff2db5b134ec',
                                                         'e3e5859d1b6b07d2d8cf1e72f0977c67c1f57f88'),
                                                        ('07f4bb87a788f407201495e28afc5617ae706607db411df585a8ab6ae1ac04de',
                                                         '99a153a5d03b0233807b0a96b1bac06531797f42'))},
 'app/src/main/assets/easy-hindi/068.json': {'after': ('eb9e822b95acf4845eb300461a3c1be5bc37c1f9648eb7871ebb83e6cf643774',
                                                       'a275358f30286eea5b12166478f1b799baabd053'),
                                             'before': (('eb9e822b95acf4845eb300461a3c1be5bc37c1f9648eb7871ebb83e6cf643774',
                                                         'a275358f30286eea5b12166478f1b799baabd053'),
                                                        ('6ecbf31a78261eb2f96211bb9a663ede94f3041a4ccfbd5dcfad23eefabfe1bc',
                                                         '3f1588c7dd2c166b187a4dfda1466b0efc75db17'))},
 'app/src/main/assets/easy-hindi/069.json': {'after': ('4936f96cfaa66fcbedf16f75ab5031f4985b9443afef01e178a214989efe6947',
                                                       'afbd5078a0c0dad1a11828bde9c41ea66d0771c5'),
                                             'before': (('4936f96cfaa66fcbedf16f75ab5031f4985b9443afef01e178a214989efe6947',
                                                         'afbd5078a0c0dad1a11828bde9c41ea66d0771c5'),
                                                        ('1364a9652095279b98a3d0f23e0bcd94122f2ed9f1d116dbb2ea5e64dec92bed',
                                                         '5f626c53bf697aa701bbf0bc08192d3cbab12a90'))},
 'app/src/main/assets/easy-hindi/070.json': {'after': ('99165af809ff42d9d6c306c96bd175d3dceb93482b6aba68dd55863a38e43b68',
                                                       'c9f28528e129208a579966c7435f8338456866ce'),
                                             'before': (('99165af809ff42d9d6c306c96bd175d3dceb93482b6aba68dd55863a38e43b68',
                                                         'c9f28528e129208a579966c7435f8338456866ce'),
                                                        ('130d526efc4ce33cf482aaee29748a1f504760c54b1bfeee08a7526fe8877d90',
                                                         'c488bdf285cd06927109f0fc38adc4a8e86bc96b'))},
 'app/src/main/assets/easy-hindi/071.json': {'after': ('4e3c3006f3f2f2a7a08328847de85bc7f13d1d8c5faf2be9ca10a37beb638e31',
                                                       '1d376b5ee4c1f0868a116ec7dabd9301636caa99'),
                                             'before': (('4e3c3006f3f2f2a7a08328847de85bc7f13d1d8c5faf2be9ca10a37beb638e31',
                                                         '1d376b5ee4c1f0868a116ec7dabd9301636caa99'),
                                                        ('dd90cfc085fe2b9d6491bbefea0c3994517d2b5e3a1c72a5ab8b7996d955d10b',
                                                         '6e4b1afa01cef0e43ccd306811abe6d7afc32c1e'))},
 'app/src/main/assets/easy-hindi/072.json': {'after': ('7448edb00f36c1dd1c0881aa7c8ae721e007404c1506619948ec20fe45761942',
                                                       '7c3ea2dd7da6be9b7382b17587406c6e05d6b8ae'),
                                             'before': (('7448edb00f36c1dd1c0881aa7c8ae721e007404c1506619948ec20fe45761942',
                                                         '7c3ea2dd7da6be9b7382b17587406c6e05d6b8ae'),
                                                        ('7f7dcf4c8248589ea0002fe9d43ef5a8f633bb77fc62feec4b564473fe3c705b',
                                                         '0112038c69e9b5758e7517695184ab01d878b8d3'))},
 'app/src/main/assets/easy-hindi/073.json': {'after': ('05fae638efe4cc7755a4596bd3ef01390a07e499d77dfab4ce5ab847f4ee9c9f',
                                                       '94c1db633832e6df866948cdba119edefd3eb026'),
                                             'before': (('05fae638efe4cc7755a4596bd3ef01390a07e499d77dfab4ce5ab847f4ee9c9f',
                                                         '94c1db633832e6df866948cdba119edefd3eb026'),
                                                        ('d8ab114aa4d52535cd136bedd1b81ec81e32fa7ec66039e090c0bd5e3d0c0d60',
                                                         '4761a41c46b781e48c5d8c061a3b1d5066368880'))},
 'app/src/main/assets/easy-hindi/074.json': {'after': ('b7bf396789cf35804a162188cf7d492c30cf6cb2e714acce5f0b24c411c98ff8',
                                                       'b034f91e2812174d8891b9774ed3bc7baf185003'),
                                             'before': (('b7bf396789cf35804a162188cf7d492c30cf6cb2e714acce5f0b24c411c98ff8',
                                                         'b034f91e2812174d8891b9774ed3bc7baf185003'),
                                                        ('7ebbe19527a33c9d2adc7c22f56fe75571399815e63c4fee8e719d15f04c19f1',
                                                         '57763f3590ae59c0be1d288c3d238871229f6423'))},
 'app/src/main/assets/easy-hindi/075.json': {'after': ('e6d99b73eeaf9a5325db90b5eddbbf26f6bff68942780ff180317369c15cf051',
                                                       'd988074c50f7f89a8ff90ae75b711258e1521088'),
                                             'before': (('e6d99b73eeaf9a5325db90b5eddbbf26f6bff68942780ff180317369c15cf051',
                                                         'd988074c50f7f89a8ff90ae75b711258e1521088'),
                                                        ('bfebb84fcafa49f5a694bc62f3d0ab86bf70e1a151873f65301f688d8262380e',
                                                         '1a7c9ca13f0ba7d204c7d29b7af6fda743995436'))},
 'app/src/main/assets/easy-hindi/076.json': {'after': ('126a7f187f2fc7a254687e976cb0d7e3e01d05328946739c017fe2a075faafa2',
                                                       '74c23acf9515e2adad1ccf85c6b1662750f766d8'),
                                             'before': (('126a7f187f2fc7a254687e976cb0d7e3e01d05328946739c017fe2a075faafa2',
                                                         '74c23acf9515e2adad1ccf85c6b1662750f766d8'),
                                                        ('53ba2ec6355832efdc0171293b4712c15b3bf8cfcf1e6ab0c4231e82fea4a3db',
                                                         'e6862442410cc46762d835bb637605d4ab754d57'))},
 'app/src/main/assets/easy-hindi/077.json': {'after': ('47a9921b0b9fc101fc15ad910a50c7357268e2b1cd484ca5c1385f0bccb6f40a',
                                                       'a4daa82f43942ea5a5b3648b21b1ed439eba6d35'),
                                             'before': (('47a9921b0b9fc101fc15ad910a50c7357268e2b1cd484ca5c1385f0bccb6f40a',
                                                         'a4daa82f43942ea5a5b3648b21b1ed439eba6d35'),
                                                        ('57adab8815ec4f168b9a72fdf20460324fd62eed6a130a52019df596195425ae',
                                                         '0c3ab2a63ae4ac8a19a2b114c207f4804f1d9c52'))},
 'app/src/main/assets/easy-hindi/manifest.json': {'after': ('dce55d036e51a473c87f34cd99d64fcf53cb25e73ded52db76340a888dcd6490',
                                                            'b3fcb24977bac230e24d4b3c7f6bffa076492c5d'),
                                                  'before': (('5df5c04ffdc483ed5a464706c5f1a58d21345b5288a8f81736a8691560a974a2',
                                                              '20c1ed9d42bc6b4b66f8aaf2095a5c06308500e2'),
                                                             ('0f14a416cc81d9219028aa67e5f61ba27a89232727abbfa195879d46115bb215',
                                                              'd651b67301bd2ece73894512c78af4360ac44542'))},
 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java': {'after': ('e14d7fcbee09ac6c0eeef2f1056c2532f02cb2cc3253ac8babf4812a65c84f66',
                                                                            'a28d9fba3220c8170825ef440fb0e2dca2701c4d'),
                                                                  'before': (('e14d7fcbee09ac6c0eeef2f1056c2532f02cb2cc3253ac8babf4812a65c84f66',
                                                                              'a28d9fba3220c8170825ef440fb0e2dca2701c4d'),
                                                                             ('57d001edcdbed0e1c2bde883e1d8564fa7cf380db3da7bd5e53a0552a690befa',
                                                                              'd10ec975cb5ce25eb0f431a42104a71154a5f14f'))},
 'data/easy-hindi/023.json': {'after': ('3a204f7b31103b55a47bbc2e49000f47092e96990face066f5194a2b15578f5e',
                                        'da85f9b3ce05a2243b1ff2b893e61d9df0b0bd4e'),
                              'before': (('223fc819577e525a6f82fd10fdfe0bb78b1d9db86a37fcdd0055ddac42c67fa2',
                                          '3a02aa8d8f4d05e0dda3a449d6613e9cf6da36ad'),
                                         ('3a204f7b31103b55a47bbc2e49000f47092e96990face066f5194a2b15578f5e',
                                          'da85f9b3ce05a2243b1ff2b893e61d9df0b0bd4e'))},
 'data/easy-hindi/024.json': {'after': ('d17de6c0557c9569594263b4c5c14c0df851c8c2cd03153892075b4186100bca',
                                        '97973374d873757de2fa8c34f79ecb8e6779cd83'),
                              'before': (('af845379115643dc089cfe668cb7e2735272a4be363de918604fa0d92aa0865d',
                                          '10ef2ca1f745acb38a268729e0fd6daad95e31b2'),
                                         ('d17de6c0557c9569594263b4c5c14c0df851c8c2cd03153892075b4186100bca',
                                          '97973374d873757de2fa8c34f79ecb8e6779cd83'))},
 'data/easy-hindi/025.json': {'after': ('3c3cae176d7cf0e029f64ac2c906a907ac6b7516a3be3c32d54822cb2c3331e9',
                                        '4b117466e6a3fb42e962f9a85ea2fb1fadc1c7f0'),
                              'before': (('93f1aa0197b31a610f13204008263b1abe81270ea428b92caefc5664fe978741',
                                          '80df95ffd058def1dffd6cba8fbf907d67a68911'),
                                         ('3c3cae176d7cf0e029f64ac2c906a907ac6b7516a3be3c32d54822cb2c3331e9',
                                          '4b117466e6a3fb42e962f9a85ea2fb1fadc1c7f0'))},
 'data/easy-hindi/068.json': {'after': ('e12debb537c59ff340ad70ca36aaea033d6d9e39401ce6805246878a236877b9',
                                        '8ce5b81a5e8581d87a18ca5d2250c28ea0ce0d1f'),
                              'before': (('e12debb537c59ff340ad70ca36aaea033d6d9e39401ce6805246878a236877b9',
                                          '8ce5b81a5e8581d87a18ca5d2250c28ea0ce0d1f'),
                                         ('d4c2ed83a155cdb11505eb69d49a1ebc71259a8c4ecea9df054f20c2d93d336a',
                                          'a6a9af4cf8dc35cf4a5c85ab7606d3712a7a2c37'))},
 'data/easy-hindi/069.json': {'after': ('89293de1804d717f912b03ed8c86dda26203cce1f8a7a811fa8189ea4fa51a60',
                                        '41fcf19324f11fc07be9aca8e600bee51fbd3584'),
                              'before': (('89293de1804d717f912b03ed8c86dda26203cce1f8a7a811fa8189ea4fa51a60',
                                          '41fcf19324f11fc07be9aca8e600bee51fbd3584'),
                                         ('68138822d09e3c6693f20080779ad9f6016eabd95aff578823ecc99c3a5a6c36',
                                          '60e18c37dc67dde9438d59974f3204151ace6545'))},
 'data/easy-hindi/070.json': {'after': ('27164bf70153981fd34abe67e0933fae86a01824deab4d082f0d01f8209bcfa6',
                                        '6a0442cfd4f69f77ab2f35ef8a9ca774498eac96'),
                              'before': (('27164bf70153981fd34abe67e0933fae86a01824deab4d082f0d01f8209bcfa6',
                                          '6a0442cfd4f69f77ab2f35ef8a9ca774498eac96'),
                                         ('d6ec62ced83342a00e2ecaee72b19ad841f95645508c1bb1e01693a6758fde68',
                                          'a639f88fbfbc215da51e3d10f9df0395eda87fe7'))},
 'data/easy-hindi/071.json': {'after': ('653a4652f70d2b60da79cfc3364f32e85d859de5e5a253da1a05d3f213829750',
                                        '8594bb4b65cc8e51b9cb6119b3fb5e23ab13c024'),
                              'before': (('653a4652f70d2b60da79cfc3364f32e85d859de5e5a253da1a05d3f213829750',
                                          '8594bb4b65cc8e51b9cb6119b3fb5e23ab13c024'),
                                         ('cf4a6b1e7fa524f5c239f0cd06bc313ad643e61d9708451231309352fbc5a86a',
                                          '57fe6b666838ffdaabaac92b749f7d8c980b6f75'))},
 'data/easy-hindi/072.json': {'after': ('290ff83467a1d31d9855cdbd2a40844450e748c4414fd545bcbd7c66590c6d9c',
                                        '6ca70400c93681806dec0beeaf703e0dbe80ad5a'),
                              'before': (('290ff83467a1d31d9855cdbd2a40844450e748c4414fd545bcbd7c66590c6d9c',
                                          '6ca70400c93681806dec0beeaf703e0dbe80ad5a'),
                                         ('3f2f5b0c25120c12091a473499d5489c944384c037eb01cc1a89775677b3263d',
                                          'bff8466154da893778fcfcec2d6967afe586a300'))},
 'data/easy-hindi/073.json': {'after': ('fbd91d374a472a77173215ed716e99371a2b456cf6af9da1a34deb14c59d8148',
                                        '8f8664122517e1aaa1859db8354090b2a07f8bfc'),
                              'before': (('fbd91d374a472a77173215ed716e99371a2b456cf6af9da1a34deb14c59d8148',
                                          '8f8664122517e1aaa1859db8354090b2a07f8bfc'),
                                         ('9a7e8e12a57c7517c9e9cc0193cbef0c414a7e73ef13cb23597975349a75b54c',
                                          'decd267e3c2136ff4c36dc848f540ed90c5272bb'))},
 'data/easy-hindi/074.json': {'after': ('b5fdf4399bb5a735ac382d71a6535a86984a4710cc5d2bb9d0a03724d68c1a9b',
                                        '739307f9e75864f46ef85333915b9b63d928a1a8'),
                              'before': (('b5fdf4399bb5a735ac382d71a6535a86984a4710cc5d2bb9d0a03724d68c1a9b',
                                          '739307f9e75864f46ef85333915b9b63d928a1a8'),
                                         ('505263a09a341d7a5c7b4389025120418aee0272b1603e0076881acdefd4fe81',
                                          'a89faab832db5b77b220532c127e82e1baffad22'))},
 'data/easy-hindi/075.json': {'after': ('ee793c0b635213faa40469b55479544bc9d909a4a31cc53210fd411d43ca2ece',
                                        '5ec1db934cccd40274f9df3dc330a16f183cfc7c'),
                              'before': (('ee793c0b635213faa40469b55479544bc9d909a4a31cc53210fd411d43ca2ece',
                                          '5ec1db934cccd40274f9df3dc330a16f183cfc7c'),
                                         ('d5ea38b36eb62cd463fefbc0e617c8fa05cd2aced42538e95e48dd3d8a1b8d26',
                                          '5eb9f25dc29f22557f02bc4c675b5b37a3dc525c'))},
 'data/easy-hindi/076.json': {'after': ('86b915b2c3a6a74a31f188eddc7ff9eb2b422cc9e0e53a838d38b7026da044dc',
                                        '31798b4282d912e21ef10966c82ee9dcdd261f68'),
                              'before': (('86b915b2c3a6a74a31f188eddc7ff9eb2b422cc9e0e53a838d38b7026da044dc',
                                          '31798b4282d912e21ef10966c82ee9dcdd261f68'),
                                         ('bc03429ef8255ed23ace4416b0af5ef1f897fcd9fb871da9e605ddf71bcb4e18',
                                          '0f5e96a47496f6d7f3c4882ff4cc308d368af555'))},
 'data/easy-hindi/077.json': {'after': ('d18208985603912413f7d020526640949d747d5ff73c5acdb8a68c465d0f83ee',
                                        'c1bee3ed08da321981c87e9164884e3bf39dc66a'),
                              'before': (('d18208985603912413f7d020526640949d747d5ff73c5acdb8a68c465d0f83ee',
                                          'c1bee3ed08da321981c87e9164884e3bf39dc66a'),
                                         ('bc1e5f212e2832e39dfbb6ab64966525de35585055565416fc9de69676b5c7c1',
                                          '66553850654d3606f920225f2f844eb305bec2b1'))},
 'data/easy-hindi/manifest.json': {'after': ('dce55d036e51a473c87f34cd99d64fcf53cb25e73ded52db76340a888dcd6490',
                                             'b3fcb24977bac230e24d4b3c7f6bffa076492c5d'),
                                   'before': (('5df5c04ffdc483ed5a464706c5f1a58d21345b5288a8f81736a8691560a974a2',
                                               '20c1ed9d42bc6b4b66f8aaf2095a5c06308500e2'),
                                              ('0f14a416cc81d9219028aa67e5f61ba27a89232727abbfa195879d46115bb215',
                                               'd651b67301bd2ece73894512c78af4360ac44542'))},
 'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': {'after': ('d638d23bba3581dffab16d5b72e102485d7f4271893fdd6055a3582feedd00fc',
                                                                               '43ec0e167e1461f74b0a91ae0aa79b60383bb0a0'),
                                                                     'before': (('d638d23bba3581dffab16d5b72e102485d7f4271893fdd6055a3582feedd00fc',
                                                                                 '43ec0e167e1461f74b0a91ae0aa79b60383bb0a0'),
                                                                                ('ebf7248dd71a212d20224fc438819ea57b10300fc1fdbc441ff4e193c27bceaa',
                                                                                 'de9bee0f8e44a2727cf1066d7f4649b9003cf51b'))},
 'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': {'after': ('678f962b2401a2f2160ba4c8a83b0465f38c128d364f47943c06015b6146d2b6',
                                                                               '8f900b678f6f04ed4c053450e15f29b1935f751e'),
                                                                     'before': (('678f962b2401a2f2160ba4c8a83b0465f38c128d364f47943c06015b6146d2b6',
                                                                                 '8f900b678f6f04ed4c053450e15f29b1935f751e'),
                                                                                ('028150d65566110923d70f61493868b9562c28aacbfb9313d31c23d9c4b497d7',
                                                                                 '7792c17298f03dc0ccc4d20c5ace3e3017f826cb'))},
 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': {'after': ('a9a2aeda7bcea3f03610b0c4f51f6b50ffac6e8832c5391d9223bf62e00433a3',
                                                                               'b027ff865520172f3ac8adf00a6dca9616d532d0'),
                                                                     'before': (('a9a2aeda7bcea3f03610b0c4f51f6b50ffac6e8832c5391d9223bf62e00433a3',
                                                                                 'b027ff865520172f3ac8adf00a6dca9616d532d0'),
                                                                                ('510db3095f031e41938edd2921d9ca08f6dd2657ee2423fe9f1a2013811f89fe',
                                                                                 'dc5ad9e94781c69a0df29e92b25ee151d3805561'))},
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': {'after': ('dee3230fc8ea50e16ab2d7692d3a5f88bf9b4609d67b13478d02995647c90713',
                                                                                               '2275613a047cc661cfe3eeca6b2623a3b3227241'),
                                                                                     'before': (('dee3230fc8ea50e16ab2d7692d3a5f88bf9b4609d67b13478d02995647c90713',
                                                                                                 '2275613a047cc661cfe3eeca6b2623a3b3227241'),
                                                                                                ('03f890ddf5199b7f791baba8028ecb2a6a7f930b5c5b32168f360321fac5d25c',
                                                                                                 '351edf72d91a307cb0c1d48d845266c67c71acc0'))},
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': {'after': ('4b447bad817d60eff2fea85c2f75ac61e722950a5c64edf487778d48d487b930',
                                                                                    '8d0b23bbe81b80b7603160c3e187f96e923b7152'),
                                                                          'before': (('4b447bad817d60eff2fea85c2f75ac61e722950a5c64edf487778d48d487b930',
                                                                                      '8d0b23bbe81b80b7603160c3e187f96e923b7152'),
                                                                                     ('bdce4fc479e1f2c7dfb47e6e80c0116b0d17a73c05f286a976cd4d0520f8d10e',
                                                                                      'b62fddede75905c33a8960715876bf9ef6f097ce'))},
 'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': {'after': ('80d869badd499edd427c1063041e25d5810f2a0e8cad5ed689b683598d788f0a',
                                                                    'd6c69a52f2ac4858309dcf0b974d238fc697afaa'),
                                                          'before': (('4ca28c0932471b661936a5e825515ea8948123abb462ac88a051cf2fc3589f83',
                                                                      'dca08dcd273c72731ff5f7d545e6e8937c7988d2'),
                                                                     ('80d869badd499edd427c1063041e25d5810f2a0e8cad5ed689b683598d788f0a',
                                                                      'd6c69a52f2ac4858309dcf0b974d238fc697afaa'))},
 'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/prior_review.py': {'after': ('8e3eb2023ce1fdc3c1cdf475b21b40a1a011ed21406307d5b52e1a3cd3589085',
                                                                                     '0cd218f20238a51bc919ce4dcfe4d715707647b1'),
                                                                           'before': (('16172f06e9416f2a79ad6486608879f6d79a7d81fb57b7ccce5ae1ed9329015b',
                                                                                       '7a3778a0ad9979d1a098034f1a42571f7606de19'),)},
 'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/verify.py': {'after': ('4b4d9e8b24688e46e4f25dbdd5da805286725c76b4ea86c7c80d80f71cc82976',
                                                                               'a898c6a8597f79270b7eb7da459a83f72b6c3b07'),
                                                                     'before': (('13ec7e76092a98c33eac2a09fb259935d2961736521d0bb76a1253d23d5fb942',
                                                                                 'e654cdac823fb1bdbc826e4894cfd1878309a8f4'),)},
 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py': {'after': ('84df4f2e2386e6ee5817a956b3f9e171907ec6b0a7135703586e0c0ec4154e9f',
                                                                               '483fe769086e2b07aed72faade70c10efc5ebd72'),
                                                                     'before': (('a61c0edf839d63dbb7c198a8b3b479ea4273199bd55c3c923afac49031f66af4',
                                                                                 'c5baef4fd8788e69f24fd57f7afed997e58e2bd5'),
                                                                                ('67511616d5746d69192146e7d2eef678789cda87966d7b79c200ac21d599e146',
                                                                                 'c1a1df73e333280533bb94f214e9204cbc2eabce'))},
 'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json': {'after': ('6db9970121ac0367372fbc7c3ea5ffe00c76f2b2016cc781a59a65113e43682b',
                                                                           '2ae7f56c7ae7716d796ee94cbe45f2bc7cf4e857'),
                                                                 'before': (('6db9970121ac0367372fbc7c3ea5ffe00c76f2b2016cc781a59a65113e43682b',
                                                                             '2ae7f56c7ae7716d796ee94cbe45f2bc7cf4e857'),
                                                                            ('d09ad7562e828ba7002998b0e5df25727527803f3050e09e991ac87f2919427d',
                                                                             '09298421d89bdc10a22ceb31735291ccf4c6c03e'))},
 'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json': {'after': ('68875b0fccccf45d13495dfe269672e9f73529d32db7fb52864580fde910c700',
                                                                        'cfaed43d6a8c83eca0e24c7da0530fb4d53b570c'),
                                                              'before': (('68875b0fccccf45d13495dfe269672e9f73529d32db7fb52864580fde910c700',
                                                                          'cfaed43d6a8c83eca0e24c7da0530fb4d53b570c'),
                                                                         ('a5444dec15f5ffac380e60eeadeccbc69dd75c0472adcb6ef2f3569f327f894f',
                                                                          '57b6165aeaa60c030be652e4b7f26d5f7cc363d6'))},
 'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json': {'after': ('ed4fdd8bfe6031ae37bd05a3a0f5d115719fca15d044ea7c954dc75d7cb579da',
                                                                           '05706e8b07e0cbb1ef1b8f5bb9cc7c3e3c68a61f'),
                                                                 'before': (('ed4fdd8bfe6031ae37bd05a3a0f5d115719fca15d044ea7c954dc75d7cb579da',
                                                                             '05706e8b07e0cbb1ef1b8f5bb9cc7c3e3c68a61f'),
                                                                            ('27bbc55b8c465313a0e4d4809e6973c55f807662516d497d0b5feb609f797494',
                                                                             'c49a39a1ed8050699df17c50e319de5b06bff5e6'))},
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': {'after': ('5f53b74e4b61eaffd88e0343c3821241a7bf403951f5cc312a20b6431ecb270e',
                                                                        'c81a9f82637d39447f9dcf2199d0670889825d91'),
                                                              'before': (('442ed4bdb7ab9f7e437be5db584fc5b04d2bb01eed6e6bda36d81b0034503d82',
                                                                          '8c09a10901aa33b4dd07f300a3778ffd392ec9b5'),
                                                                         ('f3d01d4cff5d63e65aaf3f8d72afbd8c1357e822f860dafdbf34f5b5fe4df060',
                                                                          '644a36a4e62766424d1c368331912dad826f5ea6'))},
 'source-vault/easy-hindi/surah-023.json': {'after': ('1e2a90e5e55101c039b69138d3534587f0ff8f46b87df5658c591b9dd7fa1a58',
                                                      '829bf0f7e9a73771f312249d6548012e46edbab8'),
                                            'before': (('00d70cb0c51731764a0b6a4d14a40781ed82f42d76ba0181cda2c8a581e73543',
                                                        'c6ca44aba6614f705eb817800af5a62e3356e38c'),
                                                       ('1e2a90e5e55101c039b69138d3534587f0ff8f46b87df5658c591b9dd7fa1a58',
                                                        '829bf0f7e9a73771f312249d6548012e46edbab8'))},
 'source-vault/easy-hindi/surah-024.json': {'after': ('3695d1e1d463ccf6699b45be0f196cdef6da0dd45ac50867d53c3368cb6536ae',
                                                      '0d8256437b6722b405dd85159c0be13db095d7f7'),
                                            'before': (('70297fd1bbc9d1f91c3ebef3089988a8c578eae5d72aeaf6d8210c3ca2ce2e44',
                                                        'd9d24a95176b7940924c649b8af2a5d32da199a3'),
                                                       ('3695d1e1d463ccf6699b45be0f196cdef6da0dd45ac50867d53c3368cb6536ae',
                                                        '0d8256437b6722b405dd85159c0be13db095d7f7'))},
 'source-vault/easy-hindi/surah-025.json': {'after': ('b7dc7f0dc9370b8a955fa6402cb5eac3c81d57ec5a49bb013d3cd5059a53a57a',
                                                      'b35879696555f42be4620f43f77f4b66512154e8'),
                                            'before': (('9d73b142c956cb7667e87422700f5a83c7af3efad1016002f18a1f4e401f407a',
                                                        '88087f3a04c4957c7068d903331c136e7fd84e34'),
                                                       ('b7dc7f0dc9370b8a955fa6402cb5eac3c81d57ec5a49bb013d3cd5059a53a57a',
                                                        'b35879696555f42be4620f43f77f4b66512154e8'))},
 'source-vault/easy-hindi/surah-068.json': {'after': ('c1ae16fc5fb0de5e915807b4f9f52ac699c010e11a87a03f2145b99b61f2feab',
                                                      'ad5773b2bee81b65e0fd9c40a01737e86ce45904'),
                                            'before': (('c1ae16fc5fb0de5e915807b4f9f52ac699c010e11a87a03f2145b99b61f2feab',
                                                        'ad5773b2bee81b65e0fd9c40a01737e86ce45904'),
                                                       ('c5b4814901260d06e4f56b023a21bd77178a1821837dab646e44f55c74ccdd7a',
                                                        'c5c91b630f69dd19b81df759b418d6b4831b0d05'))},
 'source-vault/easy-hindi/surah-069.json': {'after': ('1a552ddea858a0fe4834f7ddaaf5bf173c338a0fae1974c5df27dafcb0f753f4',
                                                      '5168f50ebae225659864716c278835a204b6049e'),
                                            'before': (('1a552ddea858a0fe4834f7ddaaf5bf173c338a0fae1974c5df27dafcb0f753f4',
                                                        '5168f50ebae225659864716c278835a204b6049e'),
                                                       ('99235812a5920edb475e42f14430a0420462be9dce634f7039837923aceedfad',
                                                        'c364c3323ce1d12cab48d01317d57763d6d9be5f'))},
 'source-vault/easy-hindi/surah-070.json': {'after': ('c33164390d975bd8ee61d218255bab2bba2714851b9056bc9e4f9d79b855ff92',
                                                      '8f8bd7ddd0a5fed9a18bf5da5ba0f449a6f8dfba'),
                                            'before': (('c33164390d975bd8ee61d218255bab2bba2714851b9056bc9e4f9d79b855ff92',
                                                        '8f8bd7ddd0a5fed9a18bf5da5ba0f449a6f8dfba'),
                                                       ('ba03d2c90ec8fe6fbf705826ba2c8fcb57b48de075bb55302e3f4a5945d18fc8',
                                                        '5bbf2941aab845c111ba0db64a0ac9cd064696b2'))},
 'source-vault/easy-hindi/surah-071.json': {'after': ('ab1fc7ba458a44f9c11b5eb62e5bcb7df91922f545421597d45bf5cc33251979',
                                                      'f381fd7a6bf542648148899409aaa294871e498d'),
                                            'before': (('ab1fc7ba458a44f9c11b5eb62e5bcb7df91922f545421597d45bf5cc33251979',
                                                        'f381fd7a6bf542648148899409aaa294871e498d'),
                                                       ('c59c524d4f7c477d361eedf3236d537717220761d92f908b647e22983b73fd3a',
                                                        '3bf19de3b680814a7ed38136a02af7c95cdc24ba'))},
 'source-vault/easy-hindi/surah-072.json': {'after': ('c676ef5c17def54406e2359eee4a2d46ee6d1bec522a2c8fecdaa0cee553eaa2',
                                                      '1e995c16d9b8aa0433b3451ee08646698442c2d4'),
                                            'before': (('c676ef5c17def54406e2359eee4a2d46ee6d1bec522a2c8fecdaa0cee553eaa2',
                                                        '1e995c16d9b8aa0433b3451ee08646698442c2d4'),
                                                       ('ea8310c1bf2bce9b24a7f33e6abd0d9edd664d3553f9e42da2f42a03f22cdebf',
                                                        '37c7ab010f04ecbe1e50fca7d86059925e23fe4a'))},
 'source-vault/easy-hindi/surah-073.json': {'after': ('48b5d1222dd5fcab6df5f2e22eda0a9eeaf66c30110b628a286ae9c501957202',
                                                      'fc089953cf8476c2bd5557949af4d074dfec1645'),
                                            'before': (('48b5d1222dd5fcab6df5f2e22eda0a9eeaf66c30110b628a286ae9c501957202',
                                                        'fc089953cf8476c2bd5557949af4d074dfec1645'),
                                                       ('7edafe4d6ee5f6e5d6559e8912905874762e9a28c123fca3b5a8cbba3fa19a90',
                                                        '9f7b3fcc6edb827e78437ed96ec3e4747dba4ce8'))},
 'source-vault/easy-hindi/surah-074.json': {'after': ('816b59ef410b22f853ce417ca55f1e6b7890e82c7cde9de26840ba0fa813836c',
                                                      'e2e081e100cc086c7ca7966f3e7d865bb24a2d53'),
                                            'before': (('816b59ef410b22f853ce417ca55f1e6b7890e82c7cde9de26840ba0fa813836c',
                                                        'e2e081e100cc086c7ca7966f3e7d865bb24a2d53'),
                                                       ('0205489a4d5c5bed7128b752187bf91264426b06bc8127db7fac08b2fcc1358d',
                                                        '319b0d4806a6195a9bb0b2009ce7c70c15244848'))},
 'source-vault/easy-hindi/surah-075.json': {'after': ('fafce42a21549d009b7422f7a6ab02b894ec7b60d3682b760b2d1c1026221f3c',
                                                      'cfcf71ab0ad6b0c80893417b4797f4153c97a994'),
                                            'before': (('fafce42a21549d009b7422f7a6ab02b894ec7b60d3682b760b2d1c1026221f3c',
                                                        'cfcf71ab0ad6b0c80893417b4797f4153c97a994'),
                                                       ('63e668d1ed53cc8c5c952f845b44f0a1a5329ab6055fa078101524205b995bbf',
                                                        '8f76cb8f62686c1a8c5ce5fe5c8361e473fe2edb'))},
 'source-vault/easy-hindi/surah-076.json': {'after': ('15280bbc5fc6ce6355beef5170efb7d64afb4fc456f0cbfdb4bf7947138bceb7',
                                                      '0b44fdaf4dd5ec9ebd4ec24c1ca6f6d8f14ddee3'),
                                            'before': (('15280bbc5fc6ce6355beef5170efb7d64afb4fc456f0cbfdb4bf7947138bceb7',
                                                        '0b44fdaf4dd5ec9ebd4ec24c1ca6f6d8f14ddee3'),
                                                       ('d14d6b492aad0a10c52317c446c00beea036e4cfaded49daaf62e90d8f2d20cc',
                                                        '0b8d1f1aa741b8c023580f2bf8be02f622d347f8'))},
 'source-vault/easy-hindi/surah-077.json': {'after': ('4cb8b8c8ea0cc9731d8ae989e3f5b70dfc20b6822beca257a3f5a7f6b0191c33',
                                                      'ac0e67224324e1ee629de784860c448a40b98786'),
                                            'before': (('4cb8b8c8ea0cc9731d8ae989e3f5b70dfc20b6822beca257a3f5a7f6b0191c33',
                                                        'ac0e67224324e1ee629de784860c448a40b98786'),
                                                       ('06f97cd3d2720a1987a5aba8742fc31655c0cfc59938fc840eee860b7b129112',
                                                        '94e0602ecbc9663f646d8da723634d3fbe2e30b1'))},
 'tools/build_easy_hindi.py': {'after': ('62f9bc99a1c7b001b21aef86552f548049f662c7fefdd1f6a6060f803951bc80',
                                         'aa5a97054e633211915808adf8e312ab69ca0f5d'),
                               'before': (('173ae71d8ff803e51ecc40456ad1d71130f2545261e06f1dde469ddbf95cdaf5',
                                           'e628c8ad25b7cb9060085d714bc3325b4e4f2130'),
                                          ('9c56dca64405982b79c06089d8644cf46da167b055f4f60f60f22fef9f5f33ec',
                                           'f5632ab1b04eb381a4d4e43a274ec95ec4abbc71'))},
 'tools/para16_publication.py': {'after': ('8b81d38ad7da39411f6032a086900ffa1633186384f98d7c92f8660da99c3d7f',
                                           '6a4a823959064242ee90187ba309c3e9237c57bd'),
                                 'before': (('c20e5da8558fba27d68c57d2b0f8fcad89484257856b14278cf528c878019ea6',
                                             'f030b807ac038edaf65386def4112515e44409c4'),
                                            ('8b81d38ad7da39411f6032a086900ffa1633186384f98d7c92f8660da99c3d7f',
                                             '6a4a823959064242ee90187ba309c3e9237c57bd'))},
 'tools/para18_publication.py': {'after': ('d52eff3d13f6a5a1524eaa6a1f666de714f6d7573fc579a227d65b4c5069c20e',
                                           'a0c9671dd7b457c184d3606e9b1c587a36175a2b'),
                                 'before': (('f1e66436dcce4d6f4ea81180544a6bb5e1c5901b8bb21b574635af5b9d76b5a8',
                                             '97fa3a71e8eb81329acb1000e045a0984d09c8b7'),)},
 'tools/para19_publication.py': {'after': ('a316c68d207ee011b5816ea09d596bd0e664d5e668133f4743eacaa433cc5d5e',
                                           '9600ff907971251968ff421a01785d47c812f513'),
                                 'before': (('a316c68d207ee011b5816ea09d596bd0e664d5e668133f4743eacaa433cc5d5e',
                                             '9600ff907971251968ff421a01785d47c812f513'),
                                            ('8c6422ca188865496826fa91e91d129833d30279179fe0554514f05810111eb7',
                                             'ddd8e9f5cea5497714b6aed9d8f6532f14094161'))},
 'tools/para20_publication.py': {'after': ('0a11e21f7d8dd693bc5d8129658b9b5e6018799c1e13f8de9ec4cfb63e9caa91',
                                           '1f174e82d58bf93df5c1f57d17b18e8a574d489f'),
                                 'before': (('ef059b520f7e27f1385f406896c2b91e880ffafb6501cdf110ddf1a277b46e97',
                                             '43e34b7d519b3ed6c6653d1c9aa6a5403a7ae74f'),
                                            ('4f78242564f1c29f847f18a650f53ce1856777090b3b353a552d0273d8a71d8f',
                                             'd7a65c3f10059412a75cd66d48e46cc09eb8873d'))},
 'tools/para22_29_publication.py': {'after': ('cd05ed06fae4af884aa7182647c8b1adf858b2ab852b49e866b81a9f08769a14',
                                              '43360f0027b7d1e6cfd3d14c01bbfd6e99c94a76'),
                                    'before': (('b2a43519e41e970307c08490df6cc2a003c5450185385d421564d8d0b4dd1ef7',
                                                '44399cc0426aadc2f76c9e1509001bcfad426b6f'),)},
 'tools/para22_publication.py': {'after': ('8b3f63edeec557ba6dbf0cda6d3b426e5caf700f6adae75a98236df3c8cf665b',
                                           'da6f6e43806349edb3bcc998527bb0b771e7af2a'),
                                 'before': (('8b3f63edeec557ba6dbf0cda6d3b426e5caf700f6adae75a98236df3c8cf665b',
                                             'da6f6e43806349edb3bcc998527bb0b771e7af2a'),
                                            ('e1593d0a4887a72dc0f455188969448f257e661c61452ddbc3e5665d3a377701',
                                             '58f5f80a685407e8f0c2a7f2e2355f96b01ed016'))},
 'tools/para29_30_publication.py': {'after': ('38d9b4965a40d2f2a265552233cc6f0ebced3d6d019809c404dfe43184a59a0c',
                                              'f95d24b26630634bab7628091b628b5124824eca'),
                                    'before': (('6bede37509097194b4756ddf284a90973121a5a3b0b9b41e7157bef045d1ffa4',
                                                'cbda9e4d9e605cf27a0f4b531ca4c5273e299134'),)},
 'tools/para29_publication.py': {'after': ('7182c7abf51c2e9f67b10674b94dd21f49d323dcdfe936e2764e40d31b59939d',
                                           'e82df68d50c4368244275019cab0925b618f4de7'),
                                 'before': (('76f91eab2ef7aa497f2e9c33418daa4c4861818e4b7685095ea473b6be173ca8',
                                             '5a5caae4a0b02778ae440bc43295214720217663'),)},
 'tools/para30_publication.py': {'after': ('8f4257b8c95a4c581328eaa2d8fc8f570432ddeaca68a10a703571df57f0e1bc',
                                           'd6d26e5aa45fecadedbd16a9dd47d3012c1b4708'),
                                 'before': (('8f4257b8c95a4c581328eaa2d8fc8f570432ddeaca68a10a703571df57f0e1bc',
                                             'd6d26e5aa45fecadedbd16a9dd47d3012c1b4708'),
                                            ('e5424318b90c86213ba328ba3596b520db6a55bac116df545f90a76c8bc9de94',
                                             '57712dbf846d35b457ab8b06aaa98ae970963f04'))},
 'tools/test_easy_hindi_validation.py': {'after': ('7ac93e45f4dca29e9276ed5c4a05e27f4dd1f8bea1c183b0bf69f2c73cadb907',
                                                   '172037f26240a2e1977149b6f4bba27cf4faab0f'),
                                         'before': (('ec156c4c267cbe337cc28903b42cd8eab5f41eaa044f175caccaf426135b9dbe',
                                                     '2cb752c7817b3719b9905316de68b35d66c9b437'),
                                                    ('da7b01076dc6450e9937738e8c4be2041318a5a183be6a214185d0f82fc09216',
                                                     '83c65a7a808022489043c460652c480edca5896a'))},
 'tools/test_para29_publication.py': {'after': ('f138b7c321ac5e06218cedeaf66132173921552a672f22db389a4ee356c99379',
                                                'dde2e36a796cba2047d149695c04b006327de5a3'),
                                      'before': (('c0ac750b2b7a110a8befa87b903d211cb1e0146364ee0df6cb67aee4dca1177f',
                                                  'be2e9185cdf9cab8d392defaa27f0d5bdf985ea5'),)}}
REPLAY_PATHS = ('app/src/main/assets/easy-hindi/068.json',
 'app/src/main/assets/easy-hindi/069.json',
 'app/src/main/assets/easy-hindi/070.json',
 'app/src/main/assets/easy-hindi/071.json',
 'app/src/main/assets/easy-hindi/072.json',
 'app/src/main/assets/easy-hindi/073.json',
 'app/src/main/assets/easy-hindi/074.json',
 'app/src/main/assets/easy-hindi/075.json',
 'app/src/main/assets/easy-hindi/076.json',
 'app/src/main/assets/easy-hindi/077.json',
 'data/easy-hindi/068.json',
 'data/easy-hindi/069.json',
 'data/easy-hindi/070.json',
 'data/easy-hindi/071.json',
 'data/easy-hindi/072.json',
 'data/easy-hindi/073.json',
 'data/easy-hindi/074.json',
 'data/easy-hindi/075.json',
 'data/easy-hindi/076.json',
 'data/easy-hindi/077.json',
 'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py',
 'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py',
 'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py',
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py',
 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py',
 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py',
 'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json',
 'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json',
 'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json',
 'source-vault/easy-hindi/surah-068.json',
 'source-vault/easy-hindi/surah-069.json',
 'source-vault/easy-hindi/surah-070.json',
 'source-vault/easy-hindi/surah-071.json',
 'source-vault/easy-hindi/surah-072.json',
 'source-vault/easy-hindi/surah-073.json',
 'source-vault/easy-hindi/surah-074.json',
 'source-vault/easy-hindi/surah-075.json',
 'source-vault/easy-hindi/surah-076.json',
 'source-vault/easy-hindi/surah-077.json',
 'tools/para19_publication.py',
 'tools/para20_publication.py',
 'tools/para22_publication.py',
 'tools/para30_publication.py')
EARLIER_REPLAY_PATHS = ('app/src/main/assets/easy-hindi/023.json',
 'app/src/main/assets/easy-hindi/024.json',
 'data/easy-hindi/023.json',
 'data/easy-hindi/024.json',
 'source-vault/easy-hindi/surah-023.json',
 'source-vault/easy-hindi/surah-024.json')
# END FROZEN PARA18 PARA29 MERGE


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
        return entry['after'][0]
    return expected


def published_identity(path, digest, blob):
    entry = TRANSITIONS.get(path)
    if entry and (digest, blob) in entry['before']:
        return entry['after']
    return digest, blob


def published_edition(expected):
    return '1.3.60' if expected == '1.3.59' else expected


def read_archive(repo=ROOT):
    raw = (Path(repo) / ARCHIVE).read_bytes()
    require(sha(raw) == ARCHIVE_SHA256, 'Immutable Para18/29 predecessor archive changed')
    record = json.loads(gzip.decompress(raw))
    require(record['baselineCommit'] == BASELINE and record['upstreamCommit'] == UPSTREAM
            and record['replayCommit'] == REPLAY_BASELINE
            and record['earlierReplayCommit'] == EARLIER_BASELINE,
            'Exact accepted Para18/29 branch and replay commits required')
    for branch, count in (('para29', 179), ('para18', 180)):
        source = record[branch]['nativeSource'].encode()
        identity = (sha(source), git_blob(source))
        require(identity == tuple(record[branch]['nativeIdentity'])
                and identity in TRANSITIONS[NATIVE]['before'],
                'Native source differs from accepted branch: ' + branch)
        from para29_publication import native_method_bodies
        require(len(native_method_bodies(source.decode())) == count,
                'Wrong accepted native inventory: ' + branch)
    require(set(record['replayFiles']) == set(REPLAY_PATHS)
            and set(record['earlierReplayFiles']) == set(EARLIER_REPLAY_PATHS),
            'Exact additional historical restoration inventory required')
    return record


def historical_inputs(repo=ROOT):
    """The exact f13 files changed by our branch beyond Para18's18 originals."""
    return {path: text.encode() for path, text in read_archive(repo)['replayFiles'].items()}


def earlier_historical_inputs(repo=ROOT):
    """Only previously unarchived7c files changed by the incoming Para18 work."""
    return {path: text.encode() for path, text in read_archive(repo)['earlierReplayFiles'].items()}


def accepted_para29_native(repo=ROOT):
    return read_archive(repo)['para29']['nativeSource']


def verify_native_source(source, repo=ROOT):
    from para18_publication import ADDED_METHODS as added18
    from para29_publication import CURRENT_ADDED_METHODS as added29, native_method_bodies
    record = read_archive(repo)
    ours = native_method_bodies(record['para29']['nativeSource'])
    upstream = native_method_bodies(record['para18']['nativeSource'])
    current = native_method_bodies(source)
    require(len(ours) == 179 and len(upstream) == 180
            and set(ours) - set(upstream) == added29
            and set(upstream) - set(ours) == added18,
            'Exact accepted Para18 and Para29 additions required')
    changed = {name for name in ours.keys() & upstream.keys() if ours[name] != upstream[name]}
    old = '                o(23,83,6,p("पहले भी")),\n'
    new = ('                // مِن shares the temporal relation; contextual भी belongs to قَبْل.\n'
           '                o(23,83,6,p("पहले भी", "पहले")),\n'
           '                o(23,83,7,p("पहले भी")),\n')
    require(changed == {CORRECTED_METHOD}
            and ours[CORRECTED_METHOD].count(old) == 1
            and upstream[CORRECTED_METHOD] == ours[CORRECTED_METHOD].replace(old, new),
            'Only the exact accepted23:83 word-ownership oracle correction is permitted')
    expected = ours | upstream
    require(len(expected) == 185 and set(current) == set(expected),
            'All180 accepted Para18 native methods and the five Para29 regressions are required')
    for name, body in expected.items():
        require(current[name] == body, 'Accepted native test body changed: ' + name)
    return len(current)


def validate_publication(repo=ROOT):
    from para18_publication import TRANSITIONS as incoming
    from para29_30_publication import TRANSITIONS as previous, APP_ARCHIVE
    for name, mapping in (('para18', incoming), ('para29_30', previous)):
        expected = PRESERVED_PUBLICATIONS[name]
        require(sha(json.dumps(mapping, sort_keys=True, separators=(',', ':')).encode()) == expected,
                'An original Para18/29 publication map changed: ' + name)
    require(sha((Path(repo) / APP_ARCHIVE).read_bytes()) == PRESERVED_PUBLICATIONS['appArchive'],
            'Original historical app archive changed')
    require(TRANSITIONS, 'Reviewed Para18/29 integration transitions are required')
    for path, entry in TRANSITIONS.items():
        raw = (Path(repo) / path).read_bytes()
        require((sha(raw), git_blob(raw)) == entry['after'],
                'Reviewed Para18/29 integration input changed: ' + path)
    read_archive(repo)
    verify_native_source((Path(repo) / NATIVE).read_text(), repo)
    return len(TRANSITIONS)
