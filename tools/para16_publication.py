"""Exact successor identities for the scoped Para 16 word review.

Original historical readings retain their own hashes. Only the known immediate
predecessor digest for the same path can advance to this reviewed publication.
The independent Para 16 verifier pins every neighbouring row and reference file.
"""

TRANSITIONS = {'.github/workflows/verify-offline-content.yml': ('038cffeedad77c5b77af525c89dc8a3491d822f1af0e5b477a345eaa68839f60',
                                                  '766480e582cec87be1bf06995d448c1814d7b3893cc384aa3df7b9d561042a60'),
 'app/src/main/assets/easy-hindi/018.json': ('c10e0019c3e40e9e6cb994577d673d08d56acc86d334675d7ba8d09e04f6a1be',
                                             '50919591d8a1884ef27f427cc5a79ac7e8a48924a78594deb2bbf3e60f053dcc'),
 'app/src/main/assets/easy-hindi/019.json': ('a320fe4f1910d6aa49520790cd080bf0754e8caba587e349905ebf77633b5690',
                                             '1f635377edebd6d0d346399cf358a5bfe271865c45aeb75236c25c271a7d1067'),
 'app/src/main/assets/easy-hindi/020.json': ('7f0806b31b47df5ccd9e10dcfc68d4bd4ef1d1fbf4853c7b812894c02865c3af',
                                             '4a79cd4be3de650ee583f18c17e7dbc3c3e6be2186512f73a530944197a5b462'),
 'app/src/main/assets/easy-hindi/manifest.json': ('a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
                                                  'c9336743041ee892e1def613cda2219cc0f0c215631f43c1ca07d95678c703a7'),
 'data/easy-hindi/018.json': ('71c3f65fe340e645ae68786b681e2cd41b6a8eb06b6f838f5c845e34d71b745a',
                              '61cc79ddeec2b7a890d7a60b25f17bb23aac8cf1447c98462035db15d593d301'),
 'data/easy-hindi/019.json': ('cff5e9f70981d1c7def66d36796a181b240fe85b46d81a87bf534a8be830be60',
                              '065681271e37d1906708ba404503a13aa0c5aa140ad9744bedc3aa3e17cacb01'),
 'data/easy-hindi/020.json': ('35c7c226edc2b9c4516b1fc657bc8dc718f7cf0961d234fe28487e8e570d8778',
                              '5b1d9c67a956d43a933f42db6c360bd482348c00e8dba122f61aa4e2307530bf'),
 'data/easy-hindi/manifest.json': ('a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
                                   'c9336743041ee892e1def613cda2219cc0f0c215631f43c1ca07d95678c703a7'),
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': ('13fa559f6b0d75404823835b4c3467f99154be01578384a11d9eea3c58744b27',
                                                              'd03781c1e9e90ab3ccb06605ed589e65f9a756799a97906bd147231c9d3723e0'),
 'source-vault/easy-hindi/surah-018.json': ('1ef69b5e2ba30713d6c69eb01c33b7d3d5aae7a6d276ebbb437dc0aa97b85041',
                                            'f6bd6ecc22667fe65935cc1ad751384b92c7292b298df5c8994e26d5b3f6967f'),
 'source-vault/easy-hindi/surah-019.json': ('cc7df819799c4017169d4481fea2ec149d65fe77accee0a288a1e287bc0c1e38',
                                            '986e5fbeca735e1892dca68db2a37fcb3a7a6c21a46fa808fc2a6a9d2733a218'),
 'source-vault/easy-hindi/surah-020.json': ('fe1d749af83c6f7b6010cc14344852b03b66670052a76eb457afe46d8fc6de82',
                                            '1b534b4774387b08f0e490a4ac28e63aa4f169ae72e17b1aa1b16d53afb1daf0'),
 'tools/build_easy_hindi.py': ('16ca45ffec06190d3816f3938c48499ad54090b22ff9cab3cc6cf73823bc3a8f',
                               'b1aa0ed0a9c94a596b5177a4aef6c129038167be20a6908fff992d3a722fb198')}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
