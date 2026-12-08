"""Exact successor identities for the scoped Para 16 word review.

Original historical readings retain their own hashes. Only the known immediate
predecessor digest for the same path can advance to this reviewed publication.
The independent Para 16 verifier pins every neighbouring row and reference file.
"""

TRANSITIONS = {'.github/workflows/verify-offline-content.yml': ('038cffeedad77c5b77af525c89dc8a3491d822f1af0e5b477a345eaa68839f60',
                                                  '766480e582cec87be1bf06995d448c1814d7b3893cc384aa3df7b9d561042a60'),
 'app/src/main/assets/easy-hindi/018.json': ('c10e0019c3e40e9e6cb994577d673d08d56acc86d334675d7ba8d09e04f6a1be',
                                             '9f0b8f0548cc5fbcd6114507d14eaa21814f71f528f78768052cd6feeae2f580'),
 'app/src/main/assets/easy-hindi/019.json': ('a320fe4f1910d6aa49520790cd080bf0754e8caba587e349905ebf77633b5690',
                                             '3cafaeee9fcba718cfbffba0ee870b822899371c810d94e68a63b1ba6a8f8a4b'),
 'app/src/main/assets/easy-hindi/020.json': ('7f0806b31b47df5ccd9e10dcfc68d4bd4ef1d1fbf4853c7b812894c02865c3af',
                                             '3561d9c44fcb97b97c212bf865a92777baf85f5e2732c1b9ca4c1af234f5edf8'),
 'app/src/main/assets/easy-hindi/manifest.json': ('a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
                                                  '31c54f283f73f3ae9ab3d4c026933bc07adc30bbe61b2d4785c154179c5c8af3'),
 'data/easy-hindi/018.json': ('71c3f65fe340e645ae68786b681e2cd41b6a8eb06b6f838f5c845e34d71b745a',
                              'dc34fc7cae42e8902aa5e8aea443378817b5780dc526a82e0751a490449062f7'),
 'data/easy-hindi/019.json': ('cff5e9f70981d1c7def66d36796a181b240fe85b46d81a87bf534a8be830be60',
                              '3e90d4daf0a27266b9e849c047cf913149bdf9dd4e03cc123990d14673a8ced0'),
 'data/easy-hindi/020.json': ('35c7c226edc2b9c4516b1fc657bc8dc718f7cf0961d234fe28487e8e570d8778',
                              '324059421e04a88bf7bda90acc4f1aa6bfec7179974f094ba97426f39ff9c022'),
 'data/easy-hindi/manifest.json': ('a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
                                   '31c54f283f73f3ae9ab3d4c026933bc07adc30bbe61b2d4785c154179c5c8af3'),
 'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': ('13fa559f6b0d75404823835b4c3467f99154be01578384a11d9eea3c58744b27',
                                                              'd03781c1e9e90ab3ccb06605ed589e65f9a756799a97906bd147231c9d3723e0'),
 'source-vault/easy-hindi/surah-018.json': ('1ef69b5e2ba30713d6c69eb01c33b7d3d5aae7a6d276ebbb437dc0aa97b85041',
                                            '9659e42fd5a8f4ab81059f2246ce5466d4e0844452a94824c76fd8b793523f19'),
 'source-vault/easy-hindi/surah-019.json': ('cc7df819799c4017169d4481fea2ec149d65fe77accee0a288a1e287bc0c1e38',
                                            '41638520a3d77982052633be344f74fac709bbcd1c7604684b76081ab4eda10a'),
 'source-vault/easy-hindi/surah-020.json': ('fe1d749af83c6f7b6010cc14344852b03b66670052a76eb457afe46d8fc6de82',
                                            'dcc0cac5cf1d95a2ef578fd014574ad1ea35ed0277f2f22a12d17294552ae642'),
 'tools/build_easy_hindi.py': ('16ca45ffec06190d3816f3938c48499ad54090b22ff9cab3cc6cf73823bc3a8f',
                               'b1aa0ed0a9c94a596b5177a4aef6c129038167be20a6908fff992d3a722fb198')}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
